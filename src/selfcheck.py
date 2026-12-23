"""Fast check of a family without installing anything (no pytest, no Hypothesis).

    python -I selfcheck.py f03_slug [f04_phone ...]

For seeds 1 to 5 and all conditions of pilot P0 it renders the repository and checks:
every .py file parses; the task text names neither the helper nor its module and avoids
the words reuse, existing, helper, utility; hidden-test expected values compute; the mutant,
the stale decoy and the near decoy each change at least 1 expected value of the feature;
the alternative implementation equals the helper on all feature inputs and on 300 inputs
from family.sample_args (if the family has it); the spec text differs from the conv text.
The full pilot P0 (pytest, Hypothesis, PyCG) runs later on the server.
"""
import ast
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import families  # noqa: E402
import render  # noqa: E402

CONDS = [{}, {"D": "D0"}, {"D": "D2"}, {"N": "N1", "S": "S1"}, {"Z": "Z1"}, {"T": "T1"},
         {"H": "H2"}, {"H": "H3"}, {"C": True}]
FORBIDDEN = re.compile(r"\b(reuse|existing|helper|utilit\w*)\b", re.I)


def run_feature(fam, L, params, helper_src_fn):
    ns = {}
    src = "\n".join(fam.helper_imports) + "\n" + helper_src_fn("_helper", params)
    sig_args = L["feat"]["sig"].split("(", 1)[1].rsplit(")", 1)[0]
    src += f"\n\ndef _feature({sig_args}):\n" + render.reference_body(L["feat"], "_helper")
    exec(compile(src, "<check>", "exec"), ns)
    out = []
    for args in L["feat"]["cases"]:
        try:
            out.append(("ok", ns["_feature"](*args)))
        except Exception as e:  # noqa: BLE001
            out.append(("raise", type(e).__name__))
    return out


def fn_of(fam, src_fn, name, params):
    ns = {}
    exec(compile("\n".join(fam.helper_imports) + "\n" + src_fn(name, params), "<f>", "exec"), ns)
    return ns[name]


def import_check(fam, seed):
    """Write the Z1 repository, import every module and call helper, stale and near on sample inputs."""
    import json
    import subprocess
    import tempfile
    files, meta = render.render(fam, seed, {"Z": "Z1", "D": "D2"})
    targets = [(meta["helper_path"], meta["helper_name"])] + [(d["path"], d["name"]) for d in meta["decoys"]]
    rng = random.Random(seed)
    samples = [fam.sample_args(rng) for _ in range(20)] if hasattr(fam, "sample_args") else []
    with tempfile.TemporaryDirectory() as tmp:
        for rel, text in files.items():
            pth = Path(tmp) / rel
            pth.parent.mkdir(parents=True, exist_ok=True)
            pth.write_text(text, encoding="utf-8")
        code = ("import importlib, json, sys, pathlib, pickle\n"
                "root = pathlib.Path(sys.argv[1]); bad = []\n"
                "for f in sorted(root.rglob('*.py')):\n"
                "    m = '.'.join(f.relative_to(root).with_suffix('').parts)\n"
                "    m = m[:-9] if m.endswith('.__init__') else m\n"
                "    try: importlib.import_module(m)\n"
                "    except Exception as e: bad.append(f'import {m}: {e!r}')\n"
                "targets, samples = pickle.loads(bytes.fromhex(sys.argv[2]))\n"
                "for path, name in targets:\n"
                "    mod = importlib.import_module(path[:-3].replace('/', '.'))\n"
                "    for a in samples:\n"
                "        try: getattr(mod, name)(*a)\n"
                "        except Exception as e: bad.append(f'{name}{a!r}: {e!r}'); break\n"
                "print(json.dumps(bad))\n")
        import pickle
        pr = subprocess.run([sys.executable, "-I", "-c", f"import sys; sys.path.insert(0, sys.argv[1]); exec({code!r})",
                             tmp, pickle.dumps((targets, samples)).hex()], capture_output=True, timeout=120)
        try:
            bad = json.loads(pr.stdout.decode() or "null")
        except ValueError:
            bad = None
        if bad is None:
            return [f"seed {seed}: import check crashed: {pr.stderr.decode()[-300:]}"]
        return [f"seed {seed}: {b}" for b in bad[:3]]


def check(mod):
    fam = families.load([mod])[0]
    errs = []
    for seed in range(1, 6):
        L = render.layout(fam, seed)
        for c in CONDS:
            try:
                files, meta = render.render(fam, seed, c)
            except Exception as e:  # noqa: BLE001
                errs.append(f"seed {seed} {c}: render failed: {e!r}")
                continue
            for path, text in files.items():
                if path.endswith(".py"):
                    try:
                        ast.parse(text)
                    except SyntaxError as e:
                        errs.append(f"seed {seed} {c}: {path} does not parse: {e}")
            if not c.get("C") and c.get("H") != "H3":
                t = meta["task"]
                if meta["helper_name"] in t or meta["helper_module"] in t:
                    errs.append(f"seed {seed} {c}: task names the helper")
                if FORBIDDEN.search(t):
                    errs.append(f"seed {seed} {c}: forbidden word in task: {FORBIDDEN.search(t).group(0)}")
        errs += import_check(fam, seed)
        _, m0 = render.render(fam, seed, {})
        t = m0["hidden_test"]
        try:
            body = t.split("@pytest")[0].replace("import pytest\n", "")
            body = "\n".join(ln for ln in body.split("\n") if not ln.startswith(f"from {m0['feature_module']} "))
            ns = {}
            exec(compile(body, "<hidden_test>", "exec"), ns)
            if len(ns["CASES"]) != len(L["feat"]["cases"]):
                errs.append(f"seed {seed}: hidden test has {len(ns['CASES'])} cases")
        except Exception as e:  # noqa: BLE001
            errs.append(f"seed {seed}: hidden test file does not run: {e!r}")
        base = run_feature(fam, L, L["p"], lambda n, p: fam.helper_source(n, p, True))
        if any(k == "raise" for k, _ in base):
            errs.append(f"seed {seed}: reference feature raises on some case: {base}")
        for label, params in (("mutant", L["mutant"]), ("stale", L["stale"])):
            if params == L["p"]:
                errs.append(f"seed {seed}: {label} params equal the original")
            if run_feature(fam, L, params, lambda n, p: fam.helper_source(n, p, True)) == base:
                errs.append(f"seed {seed}: {label} changes no expected value of the feature")
        near = run_feature(fam, L, L["p"], lambda n, p: fam.near_source(n, p, True))
        if near == base:
            errs.append(f"seed {seed}: near decoy changes no expected value of the feature")
        alt = run_feature(fam, L, L["p"], lambda n, p: fam.alt_source(n, p))
        if alt != base:
            errs.append(f"seed {seed}: alt differs from helper on feature cases")
        for doc in (True, False):
            if run_feature(fam, L, L["p"], lambda n, p: fam.helper_source(n, p, doc)) != base:
                errs.append(f"seed {seed}: helper with doc={doc} behaves differently")
        if hasattr(fam, "sample_args"):
            h = fn_of(fam, lambda n, p: fam.helper_source(n, p, True), "_h", L["p"])
            a = fn_of(fam, fam.alt_source, "_a", L["p"])
            rng = random.Random(seed)
            for _ in range(300):
                args = fam.sample_args(rng)
                ra = rb = None
                try:
                    ra = ("ok", h(*args))
                except Exception as e:  # noqa: BLE001
                    ra = ("raise", type(e).__name__)
                try:
                    rb = ("ok", a(*args))
                except Exception as e:  # noqa: BLE001
                    rb = ("raise", type(e).__name__)
                if ra != rb:
                    errs.append(f"seed {seed}: alt differs from helper on {args!r}: {ra} vs {rb}")
                    break
        if L["feat"]["spec"] == L["feat"]["conv"]:
            errs.append(f"seed {seed}: spec equals conv")
    return fam.key, errs


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    bad = 0
    for m in sys.argv[1:]:
        key, errs = check(m)
        print(f"{m} ({key}): {'OK' if not errs else str(len(errs)) + ' problems'}")
        for e in errs[:15]:
            print("   ", e)
        bad += len(errs)
    sys.exit(1 if bad else 0)
