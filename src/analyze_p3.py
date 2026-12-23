"""Pilot P3 and the rule that picks the baseline of stage A' (CRITERIA, dated section 2026-12-20).

    python analyze_p3.py      (reads out/p3/eval.jsonl)

Rule: pooled reuse share over valid sessions (haiku and sonnet) per candidate; the baseline B' is
the candidate closest to 0.5 among those with a share from 0.2 to 0.8; ties go to the first in
stages.P3_CANDIDATES. If no candidate is in that range, there is no stage A'.
Writes results/p3-summary.json and results/a2-design.json.
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stages  # noqa: E402

TOPIC = Path(__file__).resolve().parent.parent


def main():
    out = TOPIC / "out" / "p3"
    rows = [json.loads(x) for x in (out / "eval.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    errors = [r for r in rows if "error" in r]
    valid = [r for r in rows if "error" not in r and not r["invalid"]]
    shares = {}
    for c in stages.P3_CANDIDATES:
        rc = [r for r in valid if r["cond_name"] == c]
        shares[c] = {"n": len(rc), "reuse": round(sum(r["outcome"] == "reuse" for r in rc) / len(rc), 4) if rc else None,
                     "by_model": {m: round(sum(r["outcome"] == "reuse" for r in rc if r["model"] == m)
                                           / max(1, sum(1 for r in rc if r["model"] == m)), 4)
                                  for m in sorted({r["model"] for r in rc})},
                     "outcomes": dict(Counter(r["outcome"] for r in rc))}
    inside = [c for c in stages.P3_CANDIDATES if shares[c]["reuse"] is not None and 0.2 <= shares[c]["reuse"] <= 0.8]
    best = min(inside, key=lambda c: (abs(shares[c]["reuse"] - 0.5), list(stages.P3_CANDIDATES).index(c))) \
        if inside else None
    summary = {"n_sessions": len(rows), "n_eval_errors": len(errors), "n_invalid": len(rows) - len(errors) - len(valid),
               "shares": shares, "rule": __doc__.split("Rule: ")[1].split("Writes")[0].strip(), "baseline": best}
    res = TOPIC / "results"
    (res / "p3-summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    (res / "a2-design.json").write_text(json.dumps({"baseline": best, "cond": stages.P3_CANDIDATES.get(best)},
                                                   indent=1), encoding="utf-8")
    print(json.dumps({c: shares[c]["reuse"] for c in shares}), "->", best)


if __name__ == "__main__":
    main()
