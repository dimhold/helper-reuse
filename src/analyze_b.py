"""Stage B (CRITERIA, "Analysis", Stage B): exploratory, no verdicts.

    python analyze_b.py [--draws 10000]

Cells are distance (D0, D1, D2) x hint (H0, H1, H2) x size (Z0, Z1); models haiku and sonnet.
Reports, from valid sessions of finished blocks:
  - the reuse share of every cell, pooled and per model, with a 95% bootstrap interval over families;
  - the simple effects: the difference made by one factor inside each cell of the other 2, paired by
    instance (model, family, seed), with the interval and sign flip p of analyze.py;
  - the 3 two-factor interactions as differences of differences on the same instances, pooled over
    the level of the third factor (D2 vs D0, H2 vs H0, Z1 vs Z0, and D1 vs D0, H1 vs H0).
The logistic model with the 3 two-factor interactions is fitted by b.R on results/b/sessions.csv.
Writes results/b/analysis.json and results/b/sessions.csv.
"""
import argparse
import json
import sys
from collections import Counter
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze  # noqa: E402

TOPIC = Path(__file__).resolve().parent.parent
LEVELS = {"D": ("D0", "D1", "D2"), "H": ("H0", "H1", "H2"), "Z": ("Z0", "Z1")}


def cell(d, h, z):
    return f"{d}{h}{z}"


def reuse_map(valid):
    return {(r["model"], r["family"], r["seed"], r["cond_name"]): int(r["outcome"] == "reuse") for r in valid}


def paired(by, c1, c0, models=None):
    """(family, model, reuse(c1) - reuse(c0), seed) on instances with both cells valid."""
    return [(f, m, v - by[(m, f, s, c0)], s) for (m, f, s, c), v in by.items()
            if c == c1 and (m, f, s, c0) in by and (models is None or m in models)]


def did(by, a1, a0, b1, b0, models=None):
    """Difference of differences on the same instance: (a1 - a0) - (b1 - b0)."""
    out = []
    for (m, f, s, c), v in by.items():
        if c != a1 or (models is not None and m not in models):
            continue
        k = [(m, f, s, x) for x in (a0, b1, b0)]
        if all(x in by for x in k):
            out.append((f, m, (v - by[k[0]]) - (by[k[1]] - by[k[2]]), s))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws", type=int, default=10000)
    a = ap.parse_args()
    rng = np.random.default_rng(analyze.SEED)
    rows, runs = analyze.load("b")
    blocks = analyze.finished_blocks("b", runs)
    errors = [r for r in rows if "error" in r]
    rows = [r for r in rows if "error" not in r and r["block"] in blocks]
    valid = [r for r in rows if not r["invalid"]]
    models = sorted({r["model"] for r in valid})
    by = reuse_map(valid)
    st = lambda pr: analyze.cluster_stats(pr, a.draws, rng)  # noqa: E731
    res = {"stage": "b", "exploratory": True, "finished_blocks": sorted(blocks), "n_sessions": len(rows),
           "n_eval_errors": len(errors), "n_invalid": len(rows) - len(valid),
           "invalid_reasons": dict(Counter("timeout" if r.get("timeout") else "cli_error" if r.get("is_error")
                                           else "harness_denied" if r.get("harness_denied") else "escape"
                                           for r in rows if r["invalid"]))}
    cells = [cell(d, h, z) for d, h, z in product(*LEVELS.values())]
    res["reuse"] = {c: {"pooled": analyze.share_ci([r for r in valid if r["cond_name"] == c],
                                                   lambda r: r["outcome"] == "reuse", a.draws, rng),
                        **{m: analyze.share_ci([r for r in valid if r["cond_name"] == c and r["model"] == m],
                                               lambda r: r["outcome"] == "reuse", a.draws, rng) for m in models}}
                    for c in cells}
    simple = {}
    for f, lv in LEVELS.items():
        others = [k for k in LEVELS if k != f]
        for hi in lv[1:]:
            for o in product(*(LEVELS[k] for k in others)):
                fix = dict(zip(others, o))
                c1 = cell(*(({**fix, f: hi})[k] for k in "DHZ"))
                c0 = cell(*(({**fix, f: lv[0]})[k] for k in "DHZ"))
                key = f"{hi}-{lv[0]} | {''.join(o)}"
                simple[key] = {"pooled": st(paired(by, c1, c0)),
                               **{m: st(paired(by, c1, c0, {m})) for m in models}}
    res["simple_effects"] = simple
    inter = {}
    for (f1, f2) in (("D", "H"), ("D", "Z"), ("H", "Z")):
        third = next(k for k in LEVELS if k not in (f1, f2))
        for x1 in LEVELS[f1][1:]:
            for x2 in LEVELS[f2][1:]:
                pr, prm = [], {m: [] for m in models}
                for t in LEVELS[third]:
                    def c(l1, l2):
                        return cell(*({f1: l1, f2: l2, third: t}[k] for k in "DHZ"))
                    # effect of f1 at level x2 of f2, minus its effect at the first level of f2
                    q = did(by, c(x1, x2), c(LEVELS[f1][0], x2), c(x1, LEVELS[f2][0]),
                            c(LEVELS[f1][0], LEVELS[f2][0]))
                    pr += q
                    for m in models:
                        prm[m] += [x for x in q if x[1] == m]
                inter[f"{x1}x{x2}"] = {"pooled": st(pr), **{m: st(prm[m]) for m in models}}
    res["interactions"] = inter
    res["secondary"] = {c: {"outcomes": dict(Counter(r["outcome"] for r in valid if r["cond_name"] == c)),
                            "failure_kind_among_non_reuse": dict(Counter(
                                r.get("failure_kind") for r in valid
                                if r["cond_name"] == c and r["outcome"] != "reuse")),
                            "decoy": sum(r["outcome"] == "decoy" for r in valid if r["cond_name"] == c)}
                        for c in cells}
    res["agreement"] = {"name_rule": analyze.share_ci(valid, lambda r: r["agree_name"], a.draws, rng),
                        "pycg": analyze.share_ci(valid, lambda r: r["agree_pycg"], a.draws, rng)}
    dest = TOPIC / "results" / "b"
    dest.mkdir(parents=True, exist_ok=True)
    lines = ["id,model,family,seed,instance,cond_name,D,H,Z,invalid,outcome"]
    for r in rows:
        c = r["cond_name"]
        lines.append(",".join(map(str, [r["id"], r["model"], r["family"], r["seed"], f"{r['family']}:{r['seed']}",
                                        c, c[:2], c[2:4], c[4:6], r["invalid"], r["outcome"]])))
    (dest / "sessions.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (dest / "analysis.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    for c in cells:
        v = res["reuse"][c]
        print(c, v["pooled"]["share"], {m.split("-")[1]: v[m]["share"] for m in models})
    for k, v in inter.items():
        print(k, v["pooled"]["estimate"], v["pooled"]["ci95"])


if __name__ == "__main__":
    main()
