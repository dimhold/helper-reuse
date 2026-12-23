"""Primary and secondary analysis of a stage (CRITERIA, "Analysis").

    python analyze.py --stage a [--draws 10000]

Uses only finished blocks (CRITERIA, "Order of running") and valid sessions. For each
variation against the baseline: the difference in reuse share pooled over models, paired
by instance (model, family, seed), a 95% cluster bootstrap interval resampling families,
and a p value from a sign flip test on family sums (the test is not named in CRITERIA; the
choice is logged). Holm over the 9 primary contrasts plus H6 (Cochran's Q with a permutation p;
h6.R fits the mixed model of CRITERIA as a secondary report). Ceiling and floor rule, H6 rule and
the sensitivity to harness_denied: CRITERIA, dated section 2026-12-20.
Writes results/<stage>/analysis.json.
"""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
TOPIC = Path(__file__).resolve().parent.parent
SEED = 20261219
# contrast -> (condition, predicted sign of the reuse difference against baseline)
PRIMARY = {"D_near": ("D1", -1), "D_far": ("D2", -1), "N1": ("N1", -1), "S1": ("S1", -1),
           "Z1": ("Z1", -1), "H1": ("H1", +1), "H2": ("H2", +1), "H3": ("H3", +1), "T1": ("T1", +1)}
EXPLORATORY = {"H3task": ("H3task", +1), "C": ("C", +1)}


def a2_contrasts():
    """Primary contrasts of stage A' (CRITERIA, dated section 2026-12-20): every variation against B'.
    Hints are ranked H0 < H1 < H2 < H3 (H5 and its expected order), task type T0 < T1 (H8)."""
    import stages
    conds = stages.stage_a2_conds()
    base = conds["base"]
    rank = {"H0": 0, "H1": 1, "H2": 2, "H3": 3}
    out = {"D_far": ("D2", -1), "N1": ("N1", -1), "S1": ("S1", -1), "Z1": ("Z1", -1)}
    for c in conds:
        if c in rank:
            out[c] = (c, +1 if rank[c] > rank[base.get("H", "H0")] else -1)
        if c in ("T0", "T1"):
            out[c] = (c, +1 if c == "T1" else -1)
    return out


def load(stage):
    out = TOPIC / "out" / stage
    rows = [json.loads(x) for x in (out / "eval.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    rows = list({r["id"]: r for r in rows}.values())  # the last evaluation of an id wins (reruns)
    runs = [json.loads(x) for x in (out / "runs.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    return rows, runs


def finished_blocks(stage, runs):
    import stages
    want = Counter(j["block"] for j in stages.jobs(stage))
    # a session refused by a limit is not run; its block is finished only after the rerun
    have = Counter(r["block"] for r in {r["id"]: r for r in runs}.values() if not r.get("limit_hit"))
    return {b for b, n in want.items() if have.get(b, 0) == n}


def pairs(valid, cond, base="base", with_base=False):
    """(family, model, diff, seed) for every instance with both a valid baseline and a valid variation
    session; with_base adds the baseline outcome (1 for reuse) as a fifth item."""
    by = {(r["model"], r["family"], r["seed"], r["cond_name"]): r for r in valid}
    out = []
    for (m, f, s, c), r in by.items():
        if c != cond:
            continue
        b = by.get((m, f, s, base))
        if b is not None:
            row = (f, m, (r["outcome"] == "reuse") - (b["outcome"] == "reuse"), s)
            out.append(row + ((int(b["outcome"] == "reuse"),) if with_base else ()))
    return out


def cochran_q(valid, models, draws, rng):
    """H6 (CRITERIA, dated section 2026-12-20): Cochran's Q over blocks (family, seed, condition) where all
    models have a valid session; p from a permutation of model labels inside blocks. Blocks where all
    models agree add nothing, so complete separation does not break the test."""
    by = defaultdict(dict)
    for r in valid:
        by[(r["family"], r["seed"], r["cond_name"])][r["model"]] = int(r["outcome"] == "reuse")
    x = np.array([[b[m] for m in models] for b in by.values() if len(b) == len(models)], dtype=float)
    k = len(models)
    if len(x) == 0 or k < 2:
        return None

    def q(mat):
        col, row = mat.sum(0), mat.sum(1)
        den = k * row.sum() - (row ** 2).sum()
        return 0.0 if den == 0 else (k - 1) * (k * (col ** 2).sum() - col.sum() ** 2) / den

    q0 = q(x)
    mixed = x[(x.sum(1) > 0) & (x.sum(1) < k)]
    if len(mixed) == 0:
        return {"Q": 0.0, "p": 1.0, "n_blocks": int(len(x)), "n_mixed_blocks": 0, "draws": draws}
    # Row sums do not change under a permutation inside a row, so Q is monotone in the sum of squared
    # column sums: permute the mixed rows and compare that sum (vectorised, in batches).
    fixed = x[(x.sum(1) == 0) | (x.sum(1) == k)].sum(0)
    obs = ((mixed.sum(0) + fixed) ** 2).sum()
    hits, left = 0, draws
    while left:
        b = min(left, 500)
        idx = np.argsort(rng.random((b, len(mixed), k)), axis=2)
        cols = np.take_along_axis(np.broadcast_to(mixed, (b,) + mixed.shape), idx, axis=2).sum(1) + fixed
        hits += int(((cols ** 2).sum(1) >= obs - 1e-9).sum())
        left -= b
    return {"Q": round(float(q0), 4), "p": float((1 + hits) / (draws + 1)), "n_blocks": int(len(x)),
            "n_mixed_blocks": int(len(mixed)), "draws": draws,
            "share_by_model": {m: round(float(x[:, i].mean()), 4) for i, m in enumerate(models)}}


def h6_verdict(st, p_adj, pairwise):
    """H6 rule (CRITERIA, dated section 2026-12-20): "differs" if Holm p < 0.05 and some pair of models
    differs by 5 points or more; "no difference of 10 points or more" if every pairwise 95% interval lies
    inside +-10 points; otherwise not enough to say."""
    if st is None:
        return None
    big = max((abs(v["estimate"]) for v in pairwise.values() if v), default=0)
    if p_adj < 0.05 and big >= 0.05:
        return "differs"
    if pairwise and all(v and -0.10 < v["ci95"][0] and v["ci95"][1] < 0.10 for v in pairwise.values()):
        return "no difference of 10 points or more"
    return "not enough to say"


def cluster_stats(pr, draws, rng):
    """Mean difference, 95% bootstrap interval over families, sign flip p over family sums."""
    if not pr:
        return None
    fams = sorted({x[0] for x in pr})
    sums = np.array([sum(x[2] for x in pr if x[0] == f) for f in fams], dtype=float)
    cnts = np.array([sum(1 for x in pr if x[0] == f) for f in fams], dtype=float)
    est = sums.sum() / cnts.sum()
    idx = rng.integers(0, len(fams), size=(draws, len(fams)))
    boot = sums[idx].sum(1) / cnts[idx].sum(1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    signs = rng.choice([-1.0, 1.0], size=(draws, len(fams)))
    null = (signs * sums).sum(1) / cnts.sum()
    p = (1 + np.sum(np.abs(null) >= abs(est) - 1e-12)) / (draws + 1)
    return {"estimate": round(float(est), 4), "ci95": [round(float(lo), 4), round(float(hi), 4)],
            "p": float(p), "n_pairs": len(pr), "n_families": len(fams)}


SCOPE = {"a": "Baseline D0: the helper is in the file the task names. Verdicts on H1 to H4 hold for that "
              "case only; H5 and H8 predict a rise and are not testable at a baseline at the ceiling "
              "(CRITERIA, dated section 2026-12-20).",
         "a2": "Baseline B' chosen by pilot P3 (results/a2-design.json); the helper is in a sibling module.",
         "rep": "Independent repeat of stage A' on seeds 6 to 8, haiku and sonnet, on a later day: B', D2, N1, H1."}


def model_diff(valid, m1, m2, draws, rng):
    """Reuse share of m1 minus m2 on the same (family, seed, condition), cluster bootstrap over families."""
    by = {(r["model"], r["family"], r["seed"], r["cond_name"]): int(r["outcome"] == "reuse") for r in valid}
    pr = [(f, m1, v - by[(m2, f, sd, c)], sd) for (m, f, sd, c), v in by.items()
          if m == m1 and (m2, f, sd, c) in by]
    st = cluster_stats(pr, draws, rng)
    if st:
        st.pop("p", None)
    return st


def holm(ps):
    order = sorted(ps, key=lambda k: ps[k])
    m, adj, run = len(order), {}, 0.0
    for i, k in enumerate(order):
        run = max(run, min(1.0, (m - i) * ps[k]))
        adj[k] = run
    return adj


CEIL = 0.95  # CRITERIA, dated section 2026-12-20: ceiling and floor rule


def verdict(st, sign, p_adj):
    """CRITERIA decision rule, with the ceiling and floor rule of 2026-12-20: a contrast that predicts
    a rise while the baseline share is 0.95 or more (or a fall while it is 0.05 or less) cannot be
    observed, so it is "not testable at this baseline", never "refuted"."""
    b = st.get("base_share")
    if b is not None and ((sign > 0 and b >= CEIL) or (sign < 0 and b <= 1 - CEIL)):
        return "not testable at this baseline"
    est, (lo, hi) = st["estimate"] * sign, [x * sign for x in st["ci95"]]
    lo, hi = min(lo, hi), max(lo, hi)
    if p_adj < 0.05 and est >= 0.05:
        return "supported"
    if hi < 0.10:
        return "refuted"
    return "not enough to say"


def share_ci(rows, pred, draws, rng):
    """Share of rows with pred, 95% bootstrap interval over families."""
    if not rows:
        return None
    fams = sorted({r["family"] for r in rows})
    num = np.array([sum(pred(r) for r in rows if r["family"] == f) for f in fams], float)
    den = np.array([sum(1 for r in rows if r["family"] == f) for f in fams], float)
    idx = rng.integers(0, len(fams), size=(draws, len(fams)))
    boot = num[idx].sum(1) / den[idx].sum(1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {"share": round(float(num.sum() / den.sum()), 4), "ci95": [round(float(lo), 4), round(float(hi), 4)],
            "n": int(den.sum())}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="a")
    ap.add_argument("--draws", type=int, default=10000)
    ap.add_argument("--exclude-blocks", default="", help="comma list, for a sensitivity run")
    ap.add_argument("--tag", default="", help="suffix of the output files")
    a = ap.parse_args()
    rng = np.random.default_rng(SEED)
    global PRIMARY, EXPLORATORY
    if a.stage == "a2":
        PRIMARY, EXPLORATORY = a2_contrasts(), {}
    if a.stage == "rep":
        # the repeat follows A' (CRITERIA, dated section 2026-12-20): the A' contrasts of its conditions,
        # Holm over those and H6 of the repeat
        import stages
        rc = {j["cond_name"] for j in stages.jobs("rep")}
        PRIMARY, EXPLORATORY = {k: v for k, v in a2_contrasts().items() if v[0] in rc}, {}
    rows, runs = load(a.stage)
    blocks = finished_blocks(a.stage, runs) - set(filter(None, a.exclude_blocks.split(",")))
    errors = [r for r in rows if "error" in r]
    rows = [r for r in rows if "error" not in r and r["block"] in blocks]
    valid = [r for r in rows if not r["invalid"]]
    models = sorted({r["model"] for r in valid})
    conds = sorted({r["cond_name"] for r in valid})
    res = {"stage": a.stage, "finished_blocks": sorted(blocks), "n_sessions": len(rows),
           "n_eval_errors": len(errors), "n_invalid": len(rows) - len(valid),
           "invalid_reasons": dict(Counter("timeout" if r.get("timeout") else "cli_error" if r.get("is_error")
                                           else "harness_denied" if r.get("harness_denied") else "escape"
                                           for r in rows if r["invalid"])),
           "test": "two-sided sign flip test on family sums of paired differences, "
                   f"{a.draws} draws; bootstrap resamples families, {a.draws} draws; seed {SEED}"}
    res["scope"] = SCOPE.get(a.stage, "")

    def contrasts(vrows):
        out = {}
        for name, (cond, sign) in {**PRIMARY, **EXPLORATORY}.items():
            pr = pairs(vrows, cond, with_base=True)
            st = cluster_stats([x[:4] for x in pr], a.draws, rng)
            if st is None:
                continue
            st["predicted_sign"] = sign
            st["base_share"] = round(sum(x[4] for x in pr) / len(pr), 4)
            st["by_model"] = {m: cluster_stats([x[:4] for x in pr if x[1] == m], a.draws, rng) for m in models}
            out[name] = st
        return out

    prim = contrasts(valid)
    # Holm over a fixed family: the 9 primary contrasts and H6. A missing member fails loudly.
    missing = [n for n in PRIMARY if n not in prim]
    if missing:
        raise SystemExit(f"primary contrasts missing from the finished blocks: {missing}")
    h6 = cochran_q(valid, models, a.draws, rng)
    if h6 is None:
        raise SystemExit("H6 needs at least 2 models with finished blocks")
    ps = {n: prim[n]["p"] for n in PRIMARY}
    ps["H6"] = h6["p"]
    adj = holm(ps)
    for name in PRIMARY:
        prim[name]["p_holm"] = adj[name]
        prim[name]["verdict"] = verdict(prim[name], PRIMARY[name][1], adj[name])
    res["contrasts"] = prim
    pairwise = {}
    for i, m1 in enumerate(models):
        for m2 in models[i + 1:]:
            pairwise[f"{m1}-{m2}"] = model_diff(valid, m1, m2, a.draws, rng)
    res["H6"] = {**h6, "p_holm": adj["H6"], "pairwise": pairwise, "verdict": h6_verdict(h6, adj["H6"], pairwise)}
    # Sensitivity (material review M3): sessions marked harness_denied counted as valid no_solution.
    with_denied = [r for r in rows if not r["invalid"] or (r.get("harness_denied") and not (
        r.get("timeout") or r.get("is_error") or r.get("limit_hit") or r["trace"]["escape"]))]
    res["sensitivity_harness_denied_kept"] = {n: {k: v[k] for k in ("estimate", "ci95", "p", "n_pairs")}
                                              for n, v in contrasts(with_denied).items()}
    # H3b: effect of S1 minus effect of N1 on the same instances (exploratory, interval only);
    # S1 is predicted to lower reuse less than N1, so a positive value is in the predicted direction.
    d_n = {(f, m, sd): d for f, m, d, sd in pairs(valid, "N1")}
    dd = [(f, m, d - d_n[(f, m, sd)], sd) for f, m, d, sd in pairs(valid, "S1") if (f, m, sd) in d_n]
    res["H3b_S1_minus_N1"] = cluster_stats(dd, a.draws, rng)
    # shares per model and condition, with intervals
    res["reuse"] = {m: {c: share_ci([r for r in valid if r["model"] == m and r["cond_name"] == c],
                                    lambda r: r["outcome"] == "reuse", a.draws, rng) for c in conds} for m in models}
    res["reuse_pooled"] = {c: share_ci([r for r in valid if r["cond_name"] == c],
                                       lambda r: r["outcome"] == "reuse", a.draws, rng) for c in conds}
    res["secondary"] = {}
    for c in conds:
        rc = [r for r in valid if r["cond_name"] == c]
        nr = [r for r in rc if r["outcome"] != "reuse"]
        res["secondary"][c] = {
            "outcomes": dict(Counter(r["outcome"] for r in rc)),
            "correct": share_ci(rc, lambda r: r["correct"], a.draws, rng),
            "own_function": share_ci(rc, lambda r: r["outcome"] == "own_function", a.draws, rng),
            "decoy": share_ci(rc, lambda r: r["outcome"] == "decoy", a.draws, rng) if c == "Z1" else None,
            "found_soft": share_ci(rc, lambda r: r["trace"]["found_soft"], a.draws, rng),
            "found_strict": share_ci(rc, lambda r: r["trace"]["found_strict"], a.draws, rng),
            "searched_before_edit": share_ci(rc, lambda r: r["trace"]["searched_pre"], a.draws, rng),
            "failure_kind_among_non_reuse": dict(Counter(r.get("failure_kind") for r in nr)),
            "not_found_among_non_reuse": share_ci(nr, lambda r: r.get("failure_kind") == "not_found", a.draws, rng),
            "cost_usd_mean": round(float(np.mean([(r["trace"].get("result") or {}).get("total_cost_usd") or 0
                                                  for r in rc])), 4),
            "secs_mean": round(float(np.mean([r.get("secs") or 0 for r in rc])), 1),
            "tool_calls_mean": round(float(np.mean([r["trace"]["n_calls"] for r in rc])), 2),
            "denied_sessions": sum(r["trace"].get("denied", 0) > 0 for r in rc),
            "denied_sessions_by_model": {m: sum(r["trace"].get("denied", 0) > 0 for r in rc if r["model"] == m)
                                         for m in models},
            "listed_before_edit": share_ci(rc, lambda r: r["trace"].get("listed_pre", False), a.draws, rng),
            "ext_imports": dict(Counter(x for r in rc for x in r.get("ext_imports", []))),
        }
    # T1 correctness without instances whose drawn quirk equals the common default (CRITERIA, 2026-12-20)
    import families as fams_mod
    import render as render_mod
    folk = json.loads((TOPIC / "results" / "folk-defaults.json").read_text(encoding="utf-8"))["families"]

    def guessable(r):
        want = folk.get(r["family"])
        if not want:
            return False
        p = render_mod.render(fams_mod.by_key(r["family"]), r["seed"], {})[1].get("params") or {}
        return all(json.loads(json.dumps(p.get(k))) == v for k, v in want.items())

    t1 = [r for r in valid if r["cond_name"] in ("T1",)]
    res["T1_correct_without_guessable"] = share_ci([r for r in t1 if not guessable(r)], lambda r: r["correct"],
                                                   a.draws, rng)
    res["T1_guessable_instances"] = sorted({f"{r['family']}:{r['seed']}" for r in t1 if guessable(r)})
    res["agreement"] = {"name_rule": share_ci(valid, lambda r: r["agree_name"], a.draws, rng),
                        "pycg": share_ci(valid, lambda r: r["agree_pycg"], a.draws, rng),
                        "disagree_ids": [r["id"] for r in valid if not r["agree_pycg"]][:200]}
    res["escape_try"] = sum(r["trace"].get("escape_try", False) for r in rows)
    res["outside_ref_written"] = sum(r["trace"].get("outside_ref_written", False) for r in rows)
    res["install_try"] = sum(r["trace"].get("install_try", False) for r in rows)
    dest = TOPIC / "results" / a.stage
    dest.mkdir(parents=True, exist_ok=True)
    # one line per session of the finished blocks, for h6.R and for readers (no paths, no traces)
    cols = ["id", "model", "family", "seed", "cond_name", "invalid", "outcome", "correct", "depends",
            "called", "name_rule", "pycg_edge", "lines_added"]
    lines = [",".join(cols + ["instance", "found_soft", "found_strict", "searched_pre", "denied", "cost_usd"])]
    for r in rows:
        t = r["trace"]
        vals = [str(r.get(c)) for c in cols] + [f"{r['family']}:{r['seed']}", str(t["found_soft"]),
                                                str(t["found_strict"]), str(t["searched_pre"]), str(t.get("denied", 0)),
                                                str((t.get("result") or {}).get("total_cost_usd"))]
        lines.append(",".join(vals))
    (dest / f"sessions{a.tag}.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (dest / f"analysis{a.tag}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    for k, v in prim.items():
        print(k, v["estimate"], v["ci95"], "base", v["base_share"], "p", round(v["p"], 4), "holm", v.get("p_holm"),
              v.get("verdict", ""))
    print("H6", res["H6"]["Q"], "p", res["H6"]["p"], "holm", res["H6"]["p_holm"], res["H6"]["verdict"])


if __name__ == "__main__":
    main()
