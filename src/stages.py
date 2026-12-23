"""Job lists of each stage, in the block order of CRITERIA ("Order of running").

A block is 1 seed of all families under all conditions of a stage for 1 model.
Blocks go sonnet, haiku, opus, fable for seed 1, then the same for the next seed.

Seeds: P0 uses 1 to 5 (no model); P2 uses 101 to 103 and P3 uses 111 to 113, so that pilot
instances are not stage instances; stages A and A' use 1 to 3 (the same instances, other
conditions); stage B uses 4 and 5; the repeat uses 6 to 8.

P3 and A' were added on 2026-12-20 after the material review (CRITERIA, dated section).
"""
import json
from pathlib import Path

import families

TOPIC = Path(__file__).resolve().parent.parent
MODELS = {"sonnet": "claude-sonnet-5-5", "haiku": "claude-haiku-5-5",
          "opus": "claude-opus-5-5", "fable": "claude-fable-5-2"}
ORDER = ["sonnet", "haiku", "opus", "fable"]
P2_FAMILIES = ["f01_duration", "f05_business_days", "f09_truthy", "f13_temperature", "f17_tax"]


def baseline():
    """Baseline condition chosen by the pilot rule; default D1 with everything else at baseline."""
    f = TOPIC / "results" / "baseline.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    return {"D": "D1", "N": "N0"}


def stage_a_conds():
    b = baseline()
    dists = [d for d in ("D0", "D1", "D2") if d != b["D"]]
    name_var = "N0" if b.get("N") == "N1" else "N1"
    out = {"base": dict(b)}
    for d in dists:
        out[d] = dict(b, D=d)
    out[name_var] = dict(b, N=name_var)
    out["S1"] = dict(b, S="S1")
    out["Z1"] = dict(b, Z="Z1")
    for h in ("H1", "H2", "H3"):
        out[h] = dict(b, H=h)
    out["H3task"] = dict(b, H="H3", CH="task")
    out["T1"] = dict(b, T="T1")
    out["C"] = dict(b, C=True)
    return out


def stage_b_conds():
    b = baseline()
    out = {}
    for d in ("D0", "D1", "D2"):
        for h in ("H0", "H1", "H2"):
            for z in ("Z0", "Z1"):
                out[f"{d}{h}{z}"] = dict(b, D=d, H=h, Z=z)
    return out


# P3 candidates for a baseline off the ceiling (CRITERIA, dated section 2026-12-20), in tie order
P3_CANDIDATES = {"D1T1": {"D": "D1", "T": "T1"}, "D1H1": {"D": "D1", "H": "H1"}, "D1H2": {"D": "D1", "H": "H2"}}


def a2_design():
    """Stage A' design chosen by the P3 rule (results/a2-design.json, written by analyze_p3.py)."""
    f = TOPIC / "results" / "a2-design.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def stage_a2_conds():
    """Baseline B' from P3 plus 8 variations, each changing one factor of B' (CRITERIA, 2026-12-20)."""
    d = a2_design()
    if not d or not d.get("baseline"):
        raise SystemExit("stage a2: no baseline chosen by P3 (results/a2-design.json)")
    b = dict(P3_CANDIDATES[d["baseline"]])
    out = {"base": dict(b), "D2": dict(b, D="D2"), "N1": dict(b, N="N1"), "S1": dict(b, S="S1"),
           "Z1": dict(b, Z="Z1")}
    for h in ("H0", "H1", "H2", "H3"):
        if h != b.get("H", "H0"):
            out[h] = dict(b, H=h)
    t = "T0" if b.get("T") == "T1" else "T1"
    out[t] = dict(b, T=t)
    return out


def _jobs(stage, conds, fams, seeds, models):
    out = []
    keys = {m: families.load([m])[0].key for m in fams}
    for seed in seeds:
        for model in [m for m in ORDER if m in models]:
            block = f"s{seed}-{model}"
            for m in fams:
                for cname, cond in conds.items():
                    out.append({"id": f"{stage}-{model}-{keys[m]}-s{seed}-{cname}", "stage": stage,
                                "model": MODELS[model], "family": keys[m], "seed": seed,
                                "cond_name": cname, "cond": cond, "block": block})
    return out


def jobs(stage):
    if stage == "p2":
        conds = {d: {"D": d} for d in ("D0", "D1", "D2")}
        return _jobs("p2", conds, P2_FAMILIES, [101, 102, 103], ["sonnet", "haiku"])
    if stage == "a":
        return _jobs("a", stage_a_conds(), families.MODULES, [1, 2, 3], ORDER)
    if stage == "b":
        return _jobs("b", stage_b_conds(), families.MODULES, [4, 5], ["sonnet", "haiku"])
    if stage == "p3":
        return _jobs("p3", P3_CANDIDATES, P2_FAMILIES, [111, 112, 113], ["sonnet", "haiku"])
    if stage == "a2":
        return _jobs("a2", stage_a2_conds(), families.MODULES, [1, 2, 3], ORDER)
    if stage == "rep" and a2_design() and a2_design().get("baseline"):
        # the repeat follows stage A' when it exists (CRITERIA, dated section 2026-12-20)
        a2 = stage_a2_conds()
        hint = next(k for k in ("H1", "H0", "H2") if k in a2)
        conds = {k: a2[k] for k in ("base", "D2", "N1", hint)}
        return _jobs("rep", conds, families.MODULES, [6, 7, 8], ["sonnet", "haiku"])
    if stage == "rep":
        b = baseline()
        name_var = "N0" if b.get("N") == "N1" else "N1"
        far = "D2" if b["D"] != "D2" else "D1"
        conds = {"base": dict(b), far: dict(b, D=far), name_var: dict(b, N=name_var), "H1": dict(b, H="H1")}
        return _jobs("rep", conds, families.MODULES, [6, 7, 8], ["sonnet", "haiku"])
    raise SystemExit(f"unknown stage {stage}")
