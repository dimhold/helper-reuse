"""Numbers asked for by the science review (reviews/02-science.md), from out/<stage>/eval.jsonl and the
raw session logs. Run on the analysis server:

    python review_numbers.py        -> results/review-numbers.json

1. stage A, D1 and D2: searches before the first edit among all valid sessions and among sessions
   without reuse, and reuse among the sessions that searched (B1);
2. correct share of the sessions without reuse, per stage (B3);
3. stage B, map: the effect of the large repository at D2 minus that at D1, paired by instance,
   95% bootstrap interval over families (B4);
4. reuse among sessions that read the helper's file before the first edit, per stage (M6);
5. sessions with a refused tool call, per stage (M7);
6. size of the first request (input, cache creation and cache read tokens of the first assistant
   message) per stage, model and hint level, as evidence that the context did not change (B6);
7. CLI versions and dates per stage (B5, B6).
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze  # noqa: E402

TOPIC = Path(__file__).resolve().parent.parent
STAGES = ["p2", "p3", "a", "a2", "b", "rep"]


def rows_of(stage):
    rows, runs = analyze.load(stage)
    blocks = analyze.finished_blocks(stage, runs)
    rows = [r for r in rows if "error" not in r and r["block"] in blocks]
    return rows, [r for r in rows if not r["invalid"]], runs


def hint(r):
    c = r["cond_name"]
    if r["stage"] == "b":
        return c[2:4]
    if r["stage"] in ("a2", "rep"):
        return {"base": "H2", "H0": "H0", "H1": "H1", "H3": "H3"}.get(c, "H2")
    if r["stage"] == "p3":
        return {"D1H1": "H1", "D1H2": "H2"}.get(c, "H0")
    return c if c in ("H1", "H2", "H3") else "H0"


def first_request(stage, rid):
    f = TOPIC / "out" / stage / "sessions" / rid / "stream.jsonl"
    if not f.exists():
        return None
    for line in f.open(encoding="utf-8"):
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if ev.get("type") == "assistant":
            u = (ev.get("message") or {}).get("usage") or {}
            return sum(int(u.get(k) or 0) for k in ("input_tokens", "cache_creation_input_tokens",
                                                     "cache_read_input_tokens"))
    return None


def main():
    rng = np.random.default_rng(analyze.SEED)
    out = {}
    data = {s: rows_of(s) for s in STAGES}
    # 1
    _, va, _ = data["a"]
    dd = [r for r in va if r["cond_name"] in ("D1", "D2")]
    nr = [r for r in dd if r["outcome"] != "reuse"]
    srch = [r for r in dd if r["trace"]["searched_pre"]]
    out["a_D1D2_search"] = {"valid": len(dd), "searched_pre": len(srch),
                            "searched_pre_by_cond": dict(Counter(r["cond_name"] for r in srch)),
                            "reuse_among_searched": sum(r["outcome"] == "reuse" for r in srch),
                            "non_reuse": len(nr), "non_reuse_searched_pre": sum(r["trace"]["searched_pre"] for r in nr),
                            "non_reuse_searched_pre_by_cond": dict(Counter(r["cond_name"] for r in nr
                                                                           if r["trace"]["searched_pre"])),
                            "H6_blocks": json.loads((TOPIC / "results" / "a" / "analysis.json")
                                                    .read_text(encoding="utf-8"))["H6"]["n_blocks"]}
    # 2, 4, 5, 7
    out["per_stage"] = {}
    for s in STAGES:
        rows, v, runs = data[s]
        nr = [r for r in v if r["outcome"] != "reuse"]
        rd = [r for r in v if r["trace"].get("found_strict_pre")]
        last = {r["id"]: r for r in runs}.values()
        out["per_stage"][s] = {
            "sessions": len(rows), "valid": len(v),
            "non_reuse": len(nr), "non_reuse_correct": sum(bool(r["correct"]) for r in nr),
            "own_function_among_non_reuse": sum(r["outcome"] == "own_function" for r in nr),
            "read_helper_before_first_edit": len(rd), "reuse_among_them": sum(r["outcome"] == "reuse" for r in rd),
            "denied_sessions": sum(r["trace"].get("denied", 0) > 0 for r in v),
            "versions": dict(Counter(r.get("version") for r in last)),
            "limit_hit_records": sum(1 for r in runs if r.get("limit_hit")),
            "dates": sorted({str(r.get("start") or "")[:10] for r in last} - {""}),
        }
    # 3
    _, vb, _ = data["b"]
    by = analyze_b_map(vb)
    pr = []
    for (m, f, sd, c), v in by.items():
        if c != "D2H2Z1":
            continue
        k = [(m, f, sd, x) for x in ("D2H2Z0", "D1H2Z1", "D1H2Z0")]
        if all(x in by for x in k):
            pr.append((f, m, (v - by[k[0]]) - (by[k[1]] - by[k[2]]), sd))
    out["b_size_at_D2_minus_D1_with_map"] = analyze.cluster_stats(pr, 10000, rng)
    # 6
    sizes = defaultdict(list)
    for s in STAGES:
        for r in data[s][1]:
            n = first_request(s, r["id"])
            if n:
                sizes[(s, r["model"], hint(r))].append(n)
    out["first_request_tokens"] = {f"{s}|{m}|{h}": {"n": len(x), "min": min(x), "max": max(x)}
                                   for (s, m, h), x in sorted(sizes.items())}
    dest = TOPIC / "results" / "review-numbers.json"
    dest.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "first_request_tokens"}, indent=1))
    for k, v in out["first_request_tokens"].items():
        print(k, v)


def analyze_b_map(valid):
    return {(r["model"], r["family"], r["seed"], r["cond_name"]): int(r["outcome"] == "reuse") for r in valid}


if __name__ == "__main__":
    main()
