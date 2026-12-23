"""Run Claude Code sessions of one stage (CRITERIA, "Plan", "Running a session", "Budget").

    python -I run.py --stage p2 [--jobs 3] [--limit N] [--dry]

Laptop side: renders each job into a fresh folder under the clean room, starts the
CLI of the session's account (work account only, through the science CLI helper),
keeps the stream-json log and the final repository, deletes the folder. Evaluation
of the final repositories runs later on the server (evaluate_runs.py).

Stops, and does not resume by itself, at 99.8% of the weekly limit of the account,
on a refusal because of a limit, or on an authorisation error. Restart only on the
owner's command; a restart skips jobs already done (out/<stage>/runs.jsonl).
"""
import argparse
import hashlib
import io
import json
import os
import random
import shutil
import subprocess
import sys
import tarfile
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPIC = HERE.parent
sys.path.insert(0, str(HERE))
import claude_cli  # noqa: E402
import families  # noqa: E402
import render  # noqa: E402
import stages  # noqa: E402

# Clean room: a folder with no instruction file anywhere above it (CRITERIA, "Running a session").
CLEAN = Path(os.environ.get("HR_CLEAN_FOLDER") or (Path(HERE.anchor) / "hr-clean"))
STOP_AT = 99.8
TIMEOUT = 15 * 60
LIMIT_MARKS = ("usage limit", "rate limit", "429", "quota", "limit reached", "hit your", "usage_limit_reached")
AUTH_MARKS = ("authenticate", "oauth", "login", "401", "invalid api key")
QUOTA_DIR = Path.home() / ".cache" / "claude-statusbar" / "quota"

lock = threading.Lock()
stop = threading.Event()


def quota():
    """Status-bar quota snapshot of this account only."""
    try:
        cfg = Path(claude_cli.claude_env()["CLAUDE_CONFIG_DIR"])
        o = json.load(open(cfg / ".claude.json", encoding="utf-8"))["oauthAccount"]
        owner = "account:%s:%s" % (o["accountUuid"], o["organizationUuid"])
        f = QUOTA_DIR / (hashlib.sha256(owner.encode()).hexdigest() + ".json")
        return json.load(open(f, encoding="utf-8")).get("rate_limits", {})
    except (OSError, ValueError, KeyError):
        return {}


def weekly_pct():
    return (quota().get("seven_day") or {}).get("used_percentage")


def cli_flags(model, settings):
    f = ["-p", "--model", model, "--output-format", "stream-json", "--verbose",
         "--tools", "Bash,Read,Grep,Glob,Edit,Write",
         "--setting-sources", "project", "--strict-mcp-config", "--mcp-config", str(CLEAN / "no-mcp.json"),
         "--disable-slash-commands", "--no-session-persistence",
         "--permission-mode", settings["permission_mode"]]
    if settings.get("allowed_tools"):
        f += ["--allowedTools", *settings["allowed_tools"]]
    if settings.get("disallowed_tools"):
        f += ["--disallowedTools", *settings["disallowed_tools"]]
    f += settings.get("extra_flags", [])
    return f


def env():
    e = claude_cli.claude_env()
    e["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"
    e["CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS"] = "1"
    e["DISABLE_AUTOUPDATER"] = "1"
    return e


def kill_tree(pid):
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(pid)], capture_output=True)
    else:
        try:
            os.killpg(pid, 9)
        except OSError:
            pass


def tar_dir(root):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as t:
        for f in sorted(Path(root).rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts and ".pytest_cache" not in f.parts:
                t.add(f, arcname=f.relative_to(root).as_posix())
    return buf.getvalue()


def run_job(job, out_dir, settings):
    fam = families.by_key(job["family"])
    files, meta = render.render(fam, job["seed"], job["cond"])
    work = CLEAN / ("w" + hashlib.sha1(f"{job['id']}|{time.time()}".encode()).hexdigest()[:10])
    proj = work / "proj"
    for rel, text in files.items():
        p = proj / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")
    sdir = out_dir / "sessions" / job["id"]
    sdir.mkdir(parents=True, exist_ok=True)
    stream_f = sdir / "stream.jsonl"
    rec = {"id": job["id"], "stage": job["stage"], "model": job["model"], "family": job["family"],
           "seed": job["seed"], "cond_name": job["cond_name"], "cond": job["cond"], "block": job["block"],
           "workdir": work.name, "account": claude_cli.account(), "start": time.strftime("%Y-%m-%dT%H:%M:%S"),
           "weekly_pct_before": weekly_pct(), "render_sha": render.render_sha(files)}
    t0 = time.time()
    argv = claude_cli.claude_argv(*cli_flags(job["model"], settings))
    with open(stream_f, "wb") as sf:
        pr = subprocess.Popen(argv, cwd=str(proj), env=env(), stdin=subprocess.PIPE, stdout=sf,
                              stderr=subprocess.PIPE)
        try:
            _, err = pr.communicate(meta["task"].encode("utf-8"), timeout=TIMEOUT)
            rec["timeout"] = False
        except subprocess.TimeoutExpired:
            kill_tree(pr.pid)
            _, err = pr.communicate()
            rec["timeout"] = True
    rec["secs"] = round(time.time() - t0, 1)
    rec["exit"] = pr.returncode
    rec["stderr"] = err.decode("utf-8", "replace")[-1000:]
    (sdir / "final.tar.gz").write_bytes(tar_dir(proj))
    shutil.rmtree(work, ignore_errors=True)
    last = None
    for ln in stream_f.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            ev = json.loads(ln)
        except ValueError:
            continue
        if ev.get("type") == "result":
            last = ev
        if ev.get("type") == "system" and ev.get("subtype") == "init":
            rec["version"] = ev.get("claude_code_version")
            rec["model_init"] = ev.get("model")
            rec["permission_mode"] = ev.get("permissionMode")
    rec["is_error"] = bool(last.get("is_error")) if last else True
    rec["result_subtype"] = last.get("subtype") if last else None
    rec["model_usage"] = list((last or {}).get("modelUsage") or {})
    # Any model other than the requested one in the usage (a fallback, an alias) makes the run stop.
    rec["model_mismatch"] = bool(rec["model_usage"]) and any(
        not (k == job["model"] or k.startswith(job["model"] + "-")) for k in rec["model_usage"])
    text = ((last or {}).get("result") or "") + " " + rec["stderr"]
    # The CLI reports a refusal of the 5-hour or weekly window as an api_error with status 429 in the
    # result event, with subtype "success" (seen in stage A on 2026-12-19); the text says "hit your ... limit".
    api_limit = bool(last) and (last.get("api_error_status") == 429 or last.get("api_error") == "usage_limit_reached"
                                or last.get("api_error_type") == "rate_limit_error")
    rec["api_error"] = (last or {}).get("api_error")
    rec["limit_hit"] = rec["is_error"] and (api_limit or any(m in text.lower() for m in LIMIT_MARKS))
    rec["auth_error"] = rec["is_error"] and any(m in text.lower() for m in AUTH_MARKS)
    rec["weekly_pct_after"] = weekly_pct()
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--limit", type=int, default=0, help="run at most N jobs (0: all)")
    ap.add_argument("--only", default="", help="comma list of job ids")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--accept-version", default="",
                    help="continue the stage on this CLI version (the author's decision, recorded in CRITERIA)")
    a = ap.parse_args()
    out_dir = TOPIC / "out" / a.stage
    out_dir.mkdir(parents=True, exist_ok=True)
    settings = json.loads((TOPIC / "results" / "cli-settings.json").read_text(encoding="utf-8"))
    log = out_dir / "runs.jsonl"
    done = set()
    if log.exists():
        for ln in log.read_text(encoding="utf-8").splitlines():
            r = json.loads(ln)
            if not r.get("limit_hit") and not r.get("auth_error") and not r.get("model_mismatch"):
                done.add(r["id"])
    # CRITERIA: the run stops if the CLI version changes inside a stage (the first recorded version rules).
    versions = [json.loads(ln).get("version") for ln in log.read_text(encoding="utf-8").splitlines()] \
        if log.exists() else []
    stage_version = [a.accept_version or next((v for v in versions if v), None)]
    jobs = [j for j in stages.jobs(a.stage) if j["id"] not in done]
    if a.only:
        keep = set(a.only.split(","))
        jobs = [j for j in jobs if j["id"] in keep]
    if a.limit:
        jobs = jobs[:a.limit]
    print(f"{a.stage}: {len(jobs)} jobs to run, {len(done)} done; weekly {weekly_pct()}%", flush=True)
    if a.dry:
        for j in jobs[:10]:
            print(" ", j["id"])
        return
    CLEAN.mkdir(parents=True, exist_ok=True)
    (CLEAN / "no-mcp.json").write_text('{"mcpServers": {}}', encoding="utf-8")
    todo = list(jobs)
    n_done = [0]

    def worker():
        while not stop.is_set():
            with lock:
                if not todo:
                    return
                pct = weekly_pct()
                if pct is not None and pct >= STOP_AT:
                    stop.set()
                    print(f"STOP: weekly use {pct}% >= {STOP_AT}%; restart only on the owner's command", flush=True)
                    return
                job = todo.pop(0)
            rec = run_job(job, out_dir, settings)
            with lock:
                with open(log, "a", encoding="utf-8") as f:
                    f.write(json.dumps(rec) + "\n")
                n_done[0] += 1
                print(f"[{n_done[0]}/{len(jobs)}] {job['id']} {rec['secs']}s err={rec['is_error']} "
                      f"weekly={rec['weekly_pct_after']}", flush=True)
                if rec["limit_hit"]:
                    stop.set()
                    print("STOP: limit refusal; restart only on the owner's command", flush=True)
                if rec["model_mismatch"]:
                    stop.set()
                    print(f"STOP: model mismatch: asked {job['model']}, got {rec['model_usage']}", flush=True)
                if rec["auth_error"]:
                    stop.set()
                    print("STOP: authorisation error", flush=True)
                if rec.get("version"):
                    if stage_version[0] is None:
                        stage_version[0] = rec["version"]
                    elif rec["version"] != stage_version[0]:
                        stop.set()
                        print(f"STOP: CLI version changed {stage_version[0]} -> {rec['version']}; "
                              "the owner decides", flush=True)

    threads = [threading.Thread(target=worker) for _ in range(a.jobs)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print(("STOPPED" if stop.is_set() else "finished") + f": {n_done[0]} of {len(jobs)} run", flush=True)
    sys.exit(2 if stop.is_set() else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
