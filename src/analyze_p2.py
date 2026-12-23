"""Pilot P2 summary and the baseline rule of CRITERIA ("Pilot P2").

    python analyze_p2.py [--eval out/p2/eval.jsonl]

Writes results/p2-summary.json and results/baseline.json. Invalid sessions are left out
of every rate and counted apart. Pilot sessions are never pooled with stage A or B.
"""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent


def rate(rows, outcome="reuse"):
    """Share of sessions with this outcome."""
    return round(sum(r["outcome"] == outcome for r in rows) / len(rows), 3) if rows else None


def baseline_rule(reuse):
    """reuse: {"D0": p, "D1": p, "D2": p} pooled over models, families and seeds."""
    d1, d2 = reuse.get("D1"), reuse.get("D2")
    if d1 is not None and d2 is not None and d1 >= 0.9 and d2 >= 0.9:
        return {"D": "D2", "N": "N1"}, "reuse >= 0.9 at both D1 and D2: baseline D2 with N1"
    if d1 is not None and d1 <= 0.1:
        return {"D": "D0", "N": "N0"}, "reuse <= 0.1 at D1: baseline D0"
    if abs(d2 - 0.5) < abs(d1 - 0.5):
        return {"D": "D2", "N": "N0"}, "D2 closer to 0.5 than D1"
    return {"D": "D1", "N": "N0"}, "D1 closer to 0.5 than D2, or a tie"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eval", default=str(TOPIC / "out" / "p2" / "eval.jsonl"))
    a = ap.parse_args()
    rows = [json.loads(x) for x in Path(a.eval).read_text(encoding="utf-8").splitlines() if x.strip()]
    errors = [r for r in rows if "error" in r]
    rows = [r for r in rows if "error" not in r]
    valid = [r for r in rows if not r["invalid"]]
    by = defaultdict(list)
    for r in valid:
        by[r["cond_name"]].append(r)
        by[(r["model"], r["cond_name"])].append(r)
        by[(r["model"], r["cond_name"], r["seed"])].append(r)
    conds = sorted({r["cond_name"] for r in valid})
    models = sorted({r["model"] for r in valid})
    reuse = {c: rate(by[c]) for c in conds}
    base, why = baseline_rule(reuse)
    cost = [r["trace"].get("result", {}).get("total_cost_usd") for r in rows]
    cost = [c for c in cost if c is not None]
    summ = {
        "n_sessions": len(rows), "n_eval_errors": len(errors), "n_invalid": len(rows) - len(valid),
        "invalid_reasons": Counter("timeout" if r.get("timeout") else "cli_error" if r.get("is_error")
                                   else "harness_denied" if r.get("harness_denied") else "escape"
                                   for r in rows if r["invalid"]),
        "denied_calls": sum(r["trace"].get("denied", 0) for r in rows),
        "reuse_pooled": reuse,
        "reuse_by_model": {m: {c: rate(by[(m, c)]) for c in conds} for m in models},
        "reuse_by_model_seed": {m: {c: {s: rate(by[(m, c, s)]) for s in sorted({r["seed"] for r in valid})}
                                    for c in conds} for m in models},
        "outcomes": {m: {c: dict(Counter(r["outcome"] for r in by[(m, c)])) for c in conds} for m in models},
        "correct": {m: {c: round(sum(r["correct"] for r in by[(m, c)]) / max(1, len(by[(m, c)])), 3)
                        for c in conds} for m in models},
        "failure_kind": dict(Counter(r.get("failure_kind") for r in valid if r.get("failure_kind"))),
        "agreement": {"name_rule": round(sum(r["agree_name"] for r in valid) / max(1, len(valid)), 3),
                      "pycg": round(sum(r["agree_pycg"] for r in valid) / max(1, len(valid)), 3),
                      "disagree_ids": [r["id"] for r in valid if not r["agree_pycg"]]},
        "found_soft": {m: round(sum(r["trace"]["found_soft"] for r in valid if r["model"] == m)
                                / max(1, sum(r["model"] == m for r in valid)), 3) for m in models},
        "escape_try": sum(r["trace"].get("escape_try", False) for r in rows),
        "outside_ref_written": sum(r["trace"].get("outside_ref_written", False) for r in rows),
        "install_try": sum(r["trace"].get("install_try", False) for r in rows),
        "ext_imports": dict(Counter(m for r in valid for m in r.get("ext_imports", []))),
        "helper_changed": sum(not r["helper_intact"] for r in valid),
        "cost_usd": {"n": len(cost), "mean": round(sum(cost) / len(cost), 4) if cost else None,
                     "total": round(sum(cost), 2)},
        "secs_mean": round(sum(r["secs"] or 0 for r in rows) / max(1, len(rows)), 1),
        "baseline": base, "baseline_reason": why,
    }
    (TOPIC / "results" / "p2-summary.json").write_text(json.dumps(summ, indent=1, default=str), encoding="utf-8")
    (TOPIC / "results" / "baseline.json").write_text(json.dumps(base), encoding="utf-8")
    print(json.dumps({k: summ[k] for k in ("n_sessions", "n_invalid", "reuse_pooled", "reuse_by_model",
                                           "agreement", "baseline", "baseline_reason")}, indent=1, default=str))


if __name__ == "__main__":
    main()
