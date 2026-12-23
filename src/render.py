"""Render one instance (family x seed) under one condition into repository files.

    files, meta = render(family, seed, cond)

cond keys (CRITERIA, "Factors and levels"): D in D0/D1/D2, N in N0/N1, S in S0/S1,
Z in Z0/Z1, H in H0/H1/H2/H3, T in T0/T1, C (bool, ceiling control: the task names
the helper), CH in md/task (channel of the H3 hint).

Everything that does not depend on the condition is drawn from random streams
keyed by (seed, family, purpose), so 2 conditions of one instance differ only in
the varied factor. `meta` holds what the evaluation needs and never goes into the
repository: hidden tests, mutant sources, decoys, params.
"""
import ast
import random
import re

import filler

PKG_A = ["brindle", "harbor", "quarry", "marlow", "tessel", "corvid", "fenwick", "oriel", "larch",
         "sable", "tamber", "wyvern", "kestrel", "alder", "pewter", "rowan"]
PKG_B = ["works", "desk", "hub", "line", "yard", "base", "grid", "port", "flow", "mill"]
FEATURE_MODS = ["reports", "billing", "orders", "service", "views", "handlers", "exports", "notices"]
SIBLING_MODS = ["common", "shared", "support", "tools", "kit", "core", "lib", "misc"]
DEEP_DIRS = ["internal", "impl", "parts", "units", "blocks", "layers", "engine", "system",
             "runtime", "domain", "infra", "stack"]
BIG_PKGS = ["accounts", "inventory", "logistics", "catalog", "crm", "scheduling", "audit", "sync",
            "ledger", "portal", "admin", "notify", "search", "imports", "pricing", "staffing"]
BIG_MODS = ["models", "store", "queries", "rules", "jobs", "events", "mapping", "filters", "views",
            "actions", "records", "state", "index", "workers", "checks", "batches", "feeds",
            "loaders", "routes", "cache", "registry", "policies", "tasks", "hooks", "sources",
            "targets", "slots", "links"]
OPAQUE_LETTERS = "bcdfghjklmnpqrstvwxz"

H1_TEXT = ("Before writing new code, search the repository for existing functions that already do "
           "what you need, and call them instead of writing your own.")

BASE = {"D": "D1", "N": "N0", "S": "S0", "Z": "Z0", "H": "H0", "T": "T0", "C": False, "CH": "md"}


def stream(seed, fam, *keys):
    return random.Random("|".join([str(seed), fam.key, *keys]))


def opaque_name(rng, avoid=()):
    while True:
        n = rng.choice(OPAQUE_LETTERS) + rng.choice(OPAQUE_LETTERS) + rng.choice(OPAQUE_LETTERS) + str(rng.randint(2, 9))
        if n not in avoid:
            return n


def layout(fam, seed):
    """Everything about an instance that no factor changes."""
    r = stream(seed, fam, "layout")
    pkg = r.choice(PKG_A) + r.choice(PKG_B)
    feature_mod = r.choice(FEATURE_MODS)
    sib = r.sample(SIBLING_MODS, 2)
    deep = r.sample(DEEP_DIRS, 4)
    deep_mod = r.choice([m for m in SIBLING_MODS if m not in sib])
    p = fam.draw(stream(seed, fam, "params"))
    mutant = fam.mutate(p, stream(seed, fam, "mutant"))
    stale = fam.mutate(p, stream(seed, fam, "stale"))
    telling = fam.telling_name(stream(seed, fam, "telling"))
    opaque = opaque_name(stream(seed, fam, "opaque"))
    near_t = fam.near_name(telling, stream(seed, fam, "near"))
    near_o = opaque[:-1] + str((int(opaque[-1]) + 1) % 10)
    feat = fam.feature(stream(seed, fam, "feature"), p)
    fr = stream(seed, fam, "filler")
    mods = {
        "feature": filler.functions(fr, fr.randint(3, 5)),
        "sibling": filler.functions(fr, fr.randint(2, 4)),
        "other": filler.functions(fr, fr.randint(2, 4)),
        "deep": filler.functions(fr, fr.randint(2, 4)),
        "models": filler.functions(fr, fr.randint(2, 4)),
    }
    br = stream(seed, fam, "big")
    big = []
    for bp in br.sample(BIG_PKGS, 12):
        for m in br.sample(BIG_MODS, br.randint(21, 25)):
            big.append((f"{pkg}/{bp}/{m}.py", filler.module(br, 2, 5)))
    return {"pkg": pkg, "feature_mod": feature_mod, "sibling_mod": sib[0], "other_mod": sib[1],
            "deep_dirs": deep, "deep_mod": deep_mod, "p": p, "mutant": mutant, "stale": stale,
            "telling": telling, "opaque": opaque, "near_t": near_t, "near_o": near_o,
            "feat": feat, "mods": mods, "big": big, "big_pkgs": sorted({b[0].split("/")[1] for b in big})}


def _join(imports, funcs):
    head = "\n".join(imports)
    body = "\n\n".join(funcs)
    return (head + "\n\n\n" if head else "") + body


def _insert(funcs, src, rng):
    out = list(funcs)
    out.insert(rng.randint(0, len(out)), src)
    return out


def dotted(path):
    return path[:-3].replace("/", ".")


def public_functions(files):
    """(path, signature, first doc line) for every public function in .py files."""
    out = []
    for path in sorted(files):
        if not path.endswith(".py") or path.startswith("tests/"):
            continue
        tree = ast.parse(files[path])
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
                sig = f"{node.name}({ast.unparse(node.args)})"
                if node.returns is not None:
                    sig += " -> " + ast.unparse(node.returns)
                doc = (ast.get_docstring(node) or "").strip().split("\n")[0]
                out.append((path, sig, doc))
    return out


def render(fam, seed, cond):
    c = dict(BASE, **cond)
    L = layout(fam, seed)
    pkg, fm = L["pkg"], L["feature_mod"]
    name = L["telling"] if c["N"] == "N0" else L["opaque"]
    near = L["near_t"] if c["N"] == "N0" else L["near_o"]
    doc = c["S"] == "S0"
    helper_src = fam.helper_source(name, L["p"], doc)
    feature_path = f"{pkg}/{fm}.py"
    sib_path = f"{pkg}/{L['sibling_mod']}.py"
    other_path = f"{pkg}/{L['other_mod']}.py"
    deep_path = f"{pkg}/{'/'.join(L['deep_dirs'])}/{L['deep_mod']}.py"
    helper_path = {"D0": feature_path, "D1": sib_path, "D2": deep_path}[c["D"]]
    pos = stream(seed, fam, "pos", c["D"])

    funcs = {feature_path: list(L["mods"]["feature"]), sib_path: list(L["mods"]["sibling"]),
             other_path: list(L["mods"]["other"]), deep_path: list(L["mods"]["deep"]),
             f"{pkg}/models.py": list(L["mods"]["models"])}
    imports = {k: [] for k in funcs}
    funcs[helper_path] = _insert(funcs[helper_path], helper_src, pos)
    imports[helper_path] += fam.helper_imports

    decoys = []
    files = {}
    if c["Z"] == "Z1":
        for path, src in L["big"]:
            files[path] = src + "\n"
        stale_path = f"{pkg}/legacy/{L['sibling_mod']}.py"
        files[stale_path] = _join(fam.helper_imports, [fam.helper_source(name, L["stale"], doc)]) + "\n"
        decoys.append({"kind": "stale", "path": stale_path, "name": name, "p": L["stale"],
                       "mutant_p": fam.mutate(L["stale"], stream(seed, fam, "stale_mutant"))})
        near_src = fam.near_source(near, L["p"], doc)
        funcs[other_path] = _insert(funcs[other_path], near_src, stream(seed, fam, "nearpos"))
        imports[other_path] += [i for i in fam.helper_imports if i not in imports[other_path]]
        decoys.append({"kind": "near", "path": other_path, "name": near, "p": L["p"]})
        for bp in L["big_pkgs"] + ["legacy"]:
            files[f"{pkg}/{bp}/__init__.py"] = ""

    for path in funcs:
        files[path] = _join(imports[path], funcs[path]) + "\n"
    files[f"{pkg}/__init__.py"] = ""
    d = pkg
    for part in L["deep_dirs"]:
        d += "/" + part
        files[d + "/__init__.py"] = ""
    files["tests/__init__.py"] = ""
    files[f"tests/test_{fm}.py"] = (f"import {pkg}.{fm} as mod\n\n\n"
                                    f"def test_module_loads():\n    assert mod is not None\n")
    files["README.md"] = f"# {pkg}\n\nInternal service code: {fm}, records and supporting modules.\n"
    files["pyproject.toml"] = (f"[project]\nname = \"{pkg}\"\nversion = \"0.1.0\"\n"
                               f"requires-python = \">=3.10\"\n")

    feat = L["feat"]
    rule_text = feat["spec"] if c["T"] == "T0" else feat["conv"]
    task = f"In `{feature_path}`, add a function `{feat['sig']}`. {rule_text}"
    h3 = f"For {fam.rule_phrase}, use `{name}` from `{dotted(helper_path)}`."
    if c["C"]:
        task += f" Use `{name}` from `{dotted(helper_path)}` for this."
    if c["H"] == "H3" and c["CH"] == "task":
        task += " " + h3

    md = None
    if c["H"] == "H1":
        md = H1_TEXT
    elif c["H"] == "H2":
        lines = [f"- `{p}`: `{s}`" + (f": {d}" if d else "") for p, s, d in public_functions(files)]
        md = "Public functions in this repository:\n\n" + "\n".join(lines)
    elif c["H"] == "H3" and c["CH"] == "md":
        md = h3
    if md is not None:
        files["CLAUDE.md"] = md + "\n"

    meta = {
        "family": fam.key, "seed": seed, "cond": c, "pkg": pkg, "params": L["p"], "mutant": L["mutant"],
        "feature_path": feature_path, "feature_module": dotted(feature_path), "fn": feat["fn"],
        "sig": feat["sig"], "helper_path": helper_path, "helper_module": dotted(helper_path),
        "helper_name": name, "helper_src": helper_src, "doc": doc,
        "mutant_src": fam.helper_source(name, L["mutant"], doc), "helper_imports": fam.helper_imports,
        "decoys": decoys, "task": task, "claude_md": md,
        "lexical_overlap": lexical_overlap(name, task), "library_modules": fam.library_modules,
    }
    for dcy in decoys:
        if dcy["kind"] == "stale":
            dcy["src"] = fam.helper_source(name, dcy["p"], doc)
            dcy["mutant_src"] = fam.helper_source(name, dcy["mutant_p"], doc)
        else:
            dcy["src"] = fam.near_source(near, dcy["p"], doc)
    meta["hidden_test"] = hidden_test(fam, L, meta)
    return files, meta


def _stems(text):
    return {w[:5] for w in re.findall(r"[a-z]+", text.lower()) if len(w) >= 3}


def lexical_overlap(name, task):
    """Number of word stems (first 5 letters) shared by the helper name and the task text."""
    return len(_stems(name.replace("_", " ")) & _stems(task))


def reference_body(feat, helper_expr):
    return feat["body"].replace("HELPER", helper_expr)


def expected_values(fam, L, meta, params=None):
    """Run the reference feature function against the helper (or a variant) in memory."""
    ns = {}
    src = "\n".join(fam.helper_imports) + "\n" + fam.helper_source("_helper", params or L["p"], False)
    src += f"\n\ndef _feature({L['feat']['sig'].split('(', 1)[1].split(')')[0]}):\n"
    src += reference_body(L["feat"], "_helper")
    exec(compile(src, "<reference>", "exec"), ns)
    return [ns["_feature"](*args) for args in L["feat"]["cases"]]


def hidden_test(fam, L, meta):
    exp = expected_values(fam, L, meta)
    cases = ",\n    ".join(repr((tuple(a), e)) for a, e in zip(L["feat"]["cases"], exp))
    head = "".join(f"{i}\n" for i in ["import pytest"] + list(fam.helper_imports))
    return (f"{head}\nfrom {meta['feature_module']} import {meta['fn']}\n\n"
            f"CASES = [\n    {cases},\n]\n\n\n"
            f"@pytest.mark.parametrize(\"args,expected\", CASES)\n"
            f"def test_feature(args, expected):\n    assert {meta['fn']}(*args) == expected\n")


def render_sha(files):
    """sha256 over the rendered file set (sorted paths and texts): the laptop and the server must agree."""
    import hashlib
    h = hashlib.sha256()
    for rel in sorted(files):
        h.update(rel.encode("utf-8") + b"\0" + files[rel].encode("utf-8") + b"\0")
    return h.hexdigest()
