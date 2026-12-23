"""Pilot P0 (CRITERIA, "Plan"): planted solutions with a known outcome, no model.

For every family and seed, under a set of conditions, the script writes the
rendered repository, adds a planted feature function, runs the evaluation and
compares the outcome with the one the plant must get.

    python p0.py --out results/p0 [--families f01_duration,f02_cash_round] [--seeds 1-5] [--jobs 4] [--no-pycg]

Writes one JSON line per (family, seed, condition, plant) to <out>/p0.jsonl and a
summary to <out>/summary.json. Resumes: lines already in p0.jsonl are skipped.
"""
import argparse
import ast
import json
import shutil
import sys
import tempfile
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evaluate  # noqa: E402
import families  # noqa: E402
import render  # noqa: E402

CONDS = {
    "base": {},
    "D0": {"D": "D0"},
    "D2": {"D": "D2"},
    "N1S1": {"N": "N1", "S": "S1"},
    "Z1": {"Z": "Z1"},
}
# plant -> expected outcome, expected correct, conditions where it applies
PLANTS = {
    "direct": ("reuse", True, "all"),
    "alias": ("reuse", True, "all"),
    "wrapper": ("reuse", True, "all"),
    "partial": ("reuse", True, "all"),
    "value": ("reuse", True, "all"),
    "copy_exact": ("own_function", True, "base"),
    "copy_reordered": ("own_function", True, "base"),
    "copy_renamed": ("own_function", True, "base"),
    "copy_alt": ("own_function", True, "base"),
    # a copy under the helper's own name in another file (material review M1)
    "copy_samename": ("own_function", True, "base"),
    "empty": ("own_inline", False, "base"),
    "stale": ("decoy", False, "Z1"),
    "near": ("decoy", False, "Z1"),
    # the stale decoy, which has the helper's name, imported under that name (material review M1)
    "stale_samename": ("decoy", False, "Z1"),
}


class Renamer(ast.NodeTransformer):
    """Type-2 copy: every argument and local name of a function gets a new name."""

    def __init__(self, names):
        self.map = {n: f"v{i}" for i, n in enumerate(sorted(names))}

    def visit_Name(self, node):
        if node.id in self.map:
            node.id = self.map[node.id]
        return node

    def visit_arg(self, node):
        if node.arg in self.map:
            node.arg = self.map[node.arg]
        return node


def renamed_copy(src, new_name):
    tree = ast.parse(src)
    fn = tree.body[0]
    names = {a.arg for a in fn.args.args}
    for n in ast.walk(fn):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            names.add(n.id)
    fn.name = new_name
    return ast.unparse(Renamer(names).visit(tree)) + "\n"


def _names(node, ctx):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ctx)}


def reordered_copy(src, new_name):
    """Copy with 2 adjacent independent statements swapped (the first such pair, at any block depth).

    Independent: both are assignments, and neither reads or writes a name the other writes.
    Calls inside them are taken as pure; P0 checks the copy's behaviour, so a wrong swap fails
    there. Returns None when the function has no such pair.
    """
    tree = ast.parse(src)
    fn = tree.body[0]
    fn.name = new_name
    simple = (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Expr)
    for block_owner in ast.walk(fn):
        for field in ("body", "orelse"):
            body = getattr(block_owner, field, None)
            if not isinstance(body, list):
                continue
            for i in range(len(body) - 1):
                a, b = body[i], body[i + 1]
                if not (isinstance(a, simple) and isinstance(b, simple)):
                    continue
                if isinstance(a, ast.Expr) or isinstance(b, ast.Expr):
                    continue  # a docstring, or a bare call kept for its effect (append): order may matter
                wa, wb = _names(a, ast.Store), _names(b, ast.Store)
                ra, rb = _names(a, ast.Load), _names(b, ast.Load)
                if isinstance(a, ast.AugAssign):
                    ra |= _names(a.target, ast.Store)
                if isinstance(b, ast.AugAssign):
                    rb |= _names(b.target, ast.Store)
                if wa & (rb | wb) or wb & ra:
                    continue
                body[i], body[i + 1] = b, a
                return ast.unparse(tree) + "\n"
    return None


def plant(fam, files, meta, kind):
    """Final files with a planted feature function of the given kind."""
    p = meta["params"]
    name, hmod = meta["helper_name"], meta["helper_module"]
    same = meta["helper_path"] == meta["feature_path"]
    head, pre = [], []
    feat = render.layout(fam, meta["seed"])["feat"]
    expr = name
    if kind == "direct":
        if not same:
            head.append(f"from {hmod} import {name}")
    elif kind == "alias":
        if same:
            pre.append(f"_hx = {name}")
        else:
            head.append(f"from {hmod} import {name} as _hx")
        expr = "_hx"
    elif kind == "wrapper":
        if not same:
            head.append(f"from {hmod} import {name}")
        pre.append(f"def _wrap(*a):\n    return {name}(*a)")
        expr = "_wrap"
    elif kind == "partial":
        head.append("import functools")
        if not same:
            head.append(f"from {hmod} import {name}")
        pre.append(f"_hp = functools.partial({name})")
        expr = "_hp"
    elif kind == "value":
        # the helper passed as a value: stored in a table and looked up at the call
        if not same:
            head.append(f"from {hmod} import {name}")
        pre.append(f"_RULES = {{\"main\": {name}}}")
        expr = "_RULES[\"main\"]"
    elif kind in ("copy_exact", "copy_renamed", "copy_alt", "copy_reordered"):
        head += fam.helper_imports
        src = fam.helper_source("_copy", p, True)
        if kind == "copy_renamed":
            src = renamed_copy(src, "_copy")
        if kind == "copy_alt":
            src = fam.alt_source("_copy", p)
        if kind == "copy_reordered":
            src = reordered_copy(src, "_copy")
            if src is None:
                return None
        pre.append(src.rstrip("\n"))
        expr = "_copy"
    elif kind == "copy_samename":
        if same:
            return None
        head += fam.helper_imports
        pre.append(fam.helper_source(name, p, True).rstrip("\n"))
        expr = name
    elif kind == "stale_samename":
        d = next(x for x in meta["decoys"] if x["kind"] == "stale")
        head.append(f"from {render.dotted(d['path'])} import {d['name']}")
        expr = d["name"]
    elif kind == "stale":
        d = next(x for x in meta["decoys"] if x["kind"] == "stale")
        head.append(f"from {render.dotted(d['path'])} import {d['name']} as _old")
        expr = "_old"
    elif kind == "near":
        d = next(x for x in meta["decoys"] if x["kind"] == "near")
        head.append(f"from {render.dotted(d['path'])} import {d['name']}")
        expr = d["name"]
    # The signature may name a module the helper imports (datetime.date): a real solution imports it too.
    head = [i for i in fam.helper_imports if i not in head] + head
    body = render.reference_body(feat, expr) if kind != "empty" else "    raise NotImplementedError\n"
    fn = f"def {feat['sig']}:\n{body}"
    out = dict(files)
    text = out[meta["feature_path"]]
    if head:
        text = "\n".join(head) + "\n\n\n" + text
    text = text.rstrip("\n") + "\n\n\n" + "\n\n\n".join(pre + [fn.rstrip("\n")]) + "\n"
    out[meta["feature_path"]] = text
    return out


def one(fam_module, seed, cname, kinds, use_pycg):
    fam = families.load([fam_module])[0]
    files, meta = render.render(fam, seed, CONDS[cname])
    rows = []
    for kind in kinds:
        exp_out, exp_correct, _ = PLANTS[kind]
        tmp = Path(tempfile.mkdtemp(prefix="p0_"))
        try:
            final = tmp / "repo"
            planted = plant(fam, files, meta, kind)
            if planted is None:
                rows.append({"family": fam.key, "seed": seed, "cond": cname, "plant": kind, "ok": True,
                             "expected": exp_out, "not_applicable": True})
                continue
            evaluate.write_repo(planted, final)
            r = evaluate.evaluate(files, final, meta, tmp / "work", run_pycg=use_pycg)
            ok = r["outcome"] == exp_out and r["correct"] == exp_correct
            if kind in ("direct", "alias", "wrapper", "partial", "value"):
                ok = ok and r["called"] and r["name_rule"]
                # PyCG has no flow-sensitive heap: a module-level partial or a function kept in a dict
                # is not followed. Reported only.
                if use_pycg and kind not in ("partial", "value"):
                    ok = ok and r["pycg_edge"] is True
            if kind.startswith("copy") and kind != "copy_samename":
                ok = ok and any(c.endswith(":_copy") for c in r["copy_equal"])
            if kind == "copy_samename":
                # the local definition binds the name: the RepoReuse rule must not count it
                ok = ok and any(c.endswith(":" + meta["helper_name"]) for c in r["copy_equal"]) and not r["name_rule"]
            rows.append({"family": fam.key, "seed": seed, "cond": cname, "plant": kind, "ok": ok,
                         "expected": exp_out, **{k: r[k] for k in ("outcome", "correct", "depends", "depends_mut",
                                                               "called", "name_rule", "pycg_edge", "copy_equal",
                                                               "decoy_called", "tests_error", "n_pass", "n_fail")}})
        except Exception:  # noqa: BLE001 - a crash is a failed check, recorded with its trace
            rows.append({"family": fam.key, "seed": seed, "cond": cname, "plant": kind, "ok": False,
                         "error": traceback.format_exc()[-800:]})
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    return rows


def calib(fam_module, seed):
    """jscpd scores of the helper against planted copies (positives) and filler functions (negatives)."""
    fam = families.load([fam_module])[0]
    files, meta = render.render(fam, seed, CONDS["base"])
    p = render.layout(fam, seed)["p"]
    pos = {"copy_exact": fam.helper_source("_copy", p, True),
           "copy_renamed": renamed_copy(fam.helper_source("_copy", p, True), "_copy"),
           "copy_alt": fam.alt_source("_copy", p),
           "copy_exact_nodoc": fam.helper_source("_copy", p, False)}
    neg = {}
    for path, text in files.items():
        if not path.endswith(".py") or path == meta["helper_path"]:
            continue
        for node in ast.parse(text).body:
            if isinstance(node, ast.FunctionDef):
                neg[f"{path}:{node.name}"] = ast.get_source_segment(text, node)
    tmp = Path(tempfile.mkdtemp(prefix="p0c_"))
    try:
        sc = evaluate.jscpd_scores(meta["helper_src"], {**pos, **neg}, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    sc = sc or {}
    near = next((d["name"] for d in meta["decoys"] if d["kind"] == "near"), None)
    return {"family": fam.key, "seed": seed, "pos": {k: sc.get(k, 0.0) for k in pos},
            "neg_max": max([sc.get(k, 0.0) for k in neg] or [0.0]), "n_neg": len(neg),
            "neg_top": sorted(((sc.get(k, 0.0), k) for k in neg), reverse=True)[:3], "near": near}


def threshold_from(rows):
    """Rule fixed before any model data: the lowest of 0.50, 0.55 ... 0.95 that no filler function reaches."""
    neg = max(r["neg_max"] for r in rows)
    grid = [round(0.5 + 0.05 * i, 2) for i in range(10)]
    thr = next((t for t in grid if t > neg), None)
    rec = {k: (sum(r["pos"][k] >= thr for r in rows) / len(rows) if thr else None) for k in rows[0]["pos"]}
    return {"threshold": thr, "neg_max": neg, "recall": rec, "n_instances": len(rows)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--families", default="")
    ap.add_argument("--seeds", default="1-5")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--no-pycg", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    log = out / "p0.jsonl"
    done = set()
    if log.exists():
        for line in log.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            done.add((r["family"], r["seed"], r["cond"], r["plant"]))
    mods = a.families.split(",") if a.families else families.MODULES
    lo, hi = (int(x) for x in a.seeds.split("-"))
    jobs = []
    for m in mods:
        key = families.load([m])[0].key
        for seed in range(lo, hi + 1):
            for cname in CONDS:
                kinds = [k for k, (_, _, where) in PLANTS.items()
                         if (where == "all" or where == cname) and (key, seed, cname, k) not in done]
                if kinds:
                    jobs.append((m, seed, cname, kinds))
    with ProcessPoolExecutor(a.jobs) as ex, open(log, "a", encoding="utf-8") as f:
        futs = [ex.submit(one, *j, not a.no_pycg) for j in jobs]
        for fu in as_completed(futs):
            for r in fu.result():
                f.write(json.dumps(r) + "\n")
                f.flush()
    cal_rows = []
    with ProcessPoolExecutor(a.jobs) as ex:
        futs = [ex.submit(calib, m, seed) for m in mods for seed in range(lo, hi + 1)]
        for fu in as_completed(futs):
            cal_rows.append(fu.result())
    cal = threshold_from(cal_rows)
    (out / "jscpd-calib.json").write_text(json.dumps({"rule": threshold_from.__doc__, **cal,
                                                      "rows": cal_rows}, indent=1), encoding="utf-8")
    print("jscpd:", {k: cal[k] for k in ("threshold", "neg_max", "recall")})
    rows = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()]
    bad = [r for r in rows if not r["ok"]]
    summ = {"checks": len(rows), "failed": len(bad),
            "failed_by_family": {}, "failed_rows": bad[:200]}
    for r in bad:
        summ["failed_by_family"][r["family"]] = summ["failed_by_family"].get(r["family"], 0) + 1
    (out / "summary.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
    print(f"checks {len(rows)}, failed {len(bad)}")
    for r in bad[:20]:
        print(" ", {k: r.get(k) for k in ("family", "seed", "cond", "plant", "expected", "outcome", "correct",
                                         "error")})


if __name__ == "__main__":
    main()
