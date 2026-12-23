"""Evaluate the sessions of one stage (server side): outcome, oracles and trace measures.

    python evaluate_runs.py --stage p2 [--jobs 4]

Reads out/<stage>/runs.jsonl and out/<stage>/sessions/<id>/{stream.jsonl,final.tar.gz}
(copied from the laptop), renders the starting repository again from (family, seed,
condition), runs evaluate.evaluate on the final repository and tracelog.measures on
the stream. Writes out/<stage>/eval.jsonl; a restart skips sessions already there.
"""
import argparse
import json
import shutil
import sys
import tarfile
import tempfile
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import evaluate  # noqa: E402
import families  # noqa: E402
import render  # noqa: E402
import tracelog  # noqa: E402

TOPIC = HERE.parent


def expected_sha(out):
    """render_sha per session id: from runs.jsonl, or from render-sha.json made on the laptop for sessions
    run before the field existed (render_sha.py)."""
    f = out / "render-sha.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def one(run, sdir, want_sha=None):
    fam = families.by_key(run["family"])
    files, meta = render.render(fam, run["seed"], run["cond"])
    want = run.get("render_sha") or want_sha
    if want and render.render_sha(files) != want:
        return {"id": run["id"], "error": "render mismatch: the server renders a different repository"}
    tmp = Path(tempfile.mkdtemp(prefix="ev_"))
    try:
        final = tmp / "repo"
        final.mkdir()
        with tarfile.open(sdir / "final.tar.gz") as t:
            for m in t.getmembers():
                if not m.isfile() or m.name.startswith(("/", "..")) or "/../" in m.name:
                    continue
                t.extract(m, final, filter="data")
        res = evaluate.evaluate(files, final, meta, tmp / "work")
        row = {k: run[k] for k in ("id", "stage", "model", "family", "seed", "cond_name", "block")}
        row.update({"timeout": run.get("timeout"), "is_error": run.get("is_error"), "secs": run.get("secs"),
                    "run_start": run.get("start"), "limit_hit": run.get("limit_hit"),
                    "lexical_overlap": meta.get("lexical_overlap")})
        row.update(res)
        row["render_sha_checked"] = bool(want)
        row["agree_name"] = res["name_rule"] == res["depends"]
        row["agree_pycg"] = res["pycg_edge"] == res["depends"]
        # invalid (CRITERIA, outcome 1): CLI error, timeout, limit refusal, escape. A changed helper is
        # reported only. Harness error (fixed after P2, before stage A): the permission system denied a
        # call and the function is missing, so the session measured the harness, not the agent's choice.
        return trace_fields(row, run, sdir, meta, files)
    except Exception:  # noqa: BLE001
        return {"id": run["id"], "error": traceback.format_exc()[-1500:]}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def trace_fields(row, run, sdir, meta, files):
    """Trace measures and the fields that depend on them (also used by --retrace)."""
    lines = (sdir / "stream.jsonl").read_text(encoding="utf-8", errors="replace").splitlines()
    tm = tracelog.measures(lines, meta, run["workdir"], files)
    tm.pop("final_text", None)
    row["trace"] = tm
    row["harness_denied"] = bool(tm.get("denied")) and row["outcome"] == "no_solution"
    row["invalid"] = bool(run.get("timeout") or run.get("is_error") or run.get("limit_hit") or tm["escape"]
                          or row["harness_denied"])
    row.pop("failure_kind", None)
    if row["outcome"] not in ("reuse", "no_solution"):
        row["failure_kind"] = tracelog.failure_kind(tm)
    return row


def retrace(out, runs):
    """Recompute only the trace fields of evaluated rows (no tests are run again)."""
    ev = out / "eval.jsonl"
    by_id = {r["id"]: r for r in runs}
    rows = [json.loads(x) for x in ev.read_text(encoding="utf-8").splitlines() if x.strip()]
    for row in rows:
        if "error" in row:
            continue
        run = by_id[row["id"]]
        files, meta = render.render(families.by_key(run["family"]), run["seed"], run["cond"])
        trace_fields(row, run, out / "sessions" / row["id"], meta, files)
    ev.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    print(f"retraced {len(rows)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--retrace", action="store_true", help="recompute trace fields of evaluated rows only")
    a = ap.parse_args()
    out = TOPIC / "out" / a.stage
    runs = [json.loads(x) for x in (out / "runs.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    # the last record of an id wins (a rerun after a stop replaces the stopped one)
    runs = list({r["id"]: r for r in runs}.values())
    if a.retrace:
        retrace(out, runs)
        return
    ev = out / "eval.jsonl"
    # An id is evaluated again when its latest run is newer than the evaluated one (a session rerun after
    # a limit refusal). Rows written before run_start existed count as current unless the run had failed.
    done = {}
    if ev.exists():
        for x in ev.read_text(encoding="utf-8").splitlines():
            if x.strip() and "error" not in json.loads(x):
                row = json.loads(x)
                done[row["id"]] = row.get("run_start") or ("legacy-error" if row.get("is_error") else "legacy-ok")

    def current(r):
        d = done.get(r["id"])
        return d == "legacy-ok" or (d is not None and d == r.get("start"))

    todo = [r for r in runs if not current(r) and (out / "sessions" / r["id"] / "final.tar.gz").exists()]
    print(f"{a.stage}: {len(todo)} to evaluate, {len(done)} done", flush=True)
    with ProcessPoolExecutor(a.jobs) as ex, open(ev, "a", encoding="utf-8") as f:
        shas = expected_sha(out)
        futs = [ex.submit(one, r, out / "sessions" / r["id"], shas.get(r["id"])) for r in todo]
        for i, fu in enumerate(as_completed(futs), 1):
            row = fu.result()
            f.write(json.dumps(row) + "\n")
            f.flush()
            if i % 10 == 0 or "error" in row:
                print(i, row["id"], row.get("outcome"), row.get("error", "")[-200:], flush=True)


if __name__ == "__main__":
    main()
