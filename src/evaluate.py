"""Outcome of one session from its final repository (CRITERIA, "Outcomes and oracles").

All checks run code in subprocesses with time limits. Agent code is run here,
so this module is meant for a separate server (CRITERIA, "Running a session").

    res = evaluate(initial_files, final_dir, meta, family, work_dir)
"""

import ast
import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from vendor.reporeuse_reuse import resolve_uses

HERE = Path(__file__).resolve().parent
PY = sys.executable
TEST_TIMEOUT = 120


def write_repo(files, dst):
    dst = Path(dst)
    for rel, text in files.items():
        f = dst / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8", newline="\n")


def read_repo(root):
    root = Path(root)
    out = {}
    for f in root.rglob("*"):
        if f.is_file() and "__pycache__" not in f.parts and ".pytest_cache" not in f.parts:
            try:
                out[f.relative_to(root).as_posix()] = f.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                out[f.relative_to(root).as_posix()] = None
    return out


# ---- hidden tests ------------------------------------------------------------
def run_tests(repo_dir, test_src, work_dir, tag, extra_env=None):
    """Run the hidden tests against repo_dir. Returns {"passed": [...], "failed": [...], "error": str|None}."""
    tdir = Path(work_dir) / ("hidden_" + tag)
    if tdir.exists():
        shutil.rmtree(tdir)
    tdir.mkdir(parents=True)
    (tdir / "test_hidden.py").write_text(test_src, encoding="utf-8", newline="\n")
    xml = tdir / "r.xml"
    env = dict(os.environ, PYTHONPATH=str(repo_dir), PYTHONDONTWRITEBYTECODE="1", **(extra_env or {}))
    try:
        pr = subprocess.run([PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--rootdir", str(tdir),
                             f"--junitxml={xml}", str(tdir / "test_hidden.py")],
                            cwd=str(tdir), env=env, capture_output=True, timeout=TEST_TIMEOUT)
    except subprocess.TimeoutExpired:
        return {"passed": [], "failed": [], "error": "timeout"}
    if not xml.exists():
        return {"passed": [], "failed": [], "error": "no report: " + pr.stdout.decode("utf-8", "replace")[-300:]}
    passed, failed = [], []
    root = ET.parse(xml).getroot()
    for tc in root.iter("testcase"):
        name = tc.get("name")
        bad = any(ch.tag in ("failure", "error") for ch in tc)
        skip = any(ch.tag == "skipped" for ch in tc)
        (failed if bad or skip else passed).append(name)
    err = None
    if not passed and not failed:
        err = "collection error: " + pr.stdout.decode("utf-8", "replace")[-300:]
    shutil.rmtree(tdir, ignore_errors=True)
    return {"passed": passed, "failed": failed, "error": err}


# ---- source surgery --------------------------------------------------------
def find_def(text, name):
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return None
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            start = node.lineno - 1
            if node.decorator_list:
                start = node.decorator_list[0].lineno - 1
            return start, node.end_lineno
    return None


def replace_def(text, name, new_src):
    span = find_def(text, name)
    if span is None:
        return None
    lines = text.split("\n")
    a, b = span
    return "\n".join(lines[:a] + new_src.rstrip("\n").split("\n") + lines[b:])


def with_replaced(final_dir, rel, name, new_src, dst):
    """Copy of the final repository with one top-level function replaced; None if not found."""
    src = Path(final_dir) / rel
    if not src.exists():
        return None
    new = replace_def(src.read_text(encoding="utf-8"), name, new_src)
    if new is None:
        return None
    if Path(dst).exists():
        shutil.rmtree(dst)
    shutil.copytree(final_dir, dst, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    (Path(dst) / rel).write_text(new, encoding="utf-8", newline="\n")
    return dst


def depends(final_dir, meta, rel, name, mutant_src, base, work_dir, tag):
    """Mutation oracle: some hidden test that passes with the original fails with the mutant."""
    mdir = with_replaced(final_dir, rel, name, mutant_src, Path(work_dir) / ("mut_" + tag))
    if mdir is None:
        return None
    r = run_tests(mdir, meta["hidden_test"], work_dir, tag)
    shutil.rmtree(mdir, ignore_errors=True)
    if r["error"]:
        # The mutant broke collection of tests that collected before: the code depends on it.
        return bool(base["passed"])
    return bool(set(base["passed"]) & set(r["failed"]))


def recorder_src(def_src, name):
    """The function renamed to _hr_orig_<name>, plus a wrapper under the old name that logs each call."""
    lines = def_src.split("\n")
    for i, ln in enumerate(lines):
        if re.match(rf"\s*(async\s+)?def\s+{re.escape(name)}\s*\(", ln):
            lines[i] = ln.replace(f"def {name}", f"def _hr_orig_{name}", 1)
            break
    wrapper = (f"\n\ndef {name}(*args, **kwargs):\n"
               f"    import os as _hr_os\n"
               f"    with open(_hr_os.environ[\"HR_TRACE\"], \"a\") as _hr_f:\n"
               f"        _hr_f.write(\"{name}\\n\")\n"
               f"    return _hr_orig_{name}(*args, **kwargs)\n")
    return "\n".join(lines) + wrapper


def called(final_dir, meta, rel, name, work_dir, tag):
    """Run time check: is the function entered while the hidden tests run? None if not found."""
    src_file = Path(final_dir) / rel
    if not src_file.exists():
        return None
    text = src_file.read_text(encoding="utf-8")
    span = find_def(text, name)
    if span is None:
        return None
    seg = "\n".join(text.split("\n")[span[0]:span[1]])
    cdir = with_replaced(final_dir, rel, name, recorder_src(seg, name), Path(work_dir) / ("rec_" + tag))
    trace = Path(work_dir) / ("trace_" + tag + ".txt")
    trace.unlink(missing_ok=True)
    run_tests(cdir, meta["hidden_test"], work_dir, "rec_" + tag, {"HR_TRACE": str(trace)})
    shutil.rmtree(cdir, ignore_errors=True)
    hit = trace.exists() and trace.read_text().strip() != ""
    trace.unlink(missing_ok=True)
    return hit


# ---- what the agent changed ----------------------------------------------------
def top_units(text):
    """{(kind, name): source segment} for top-level statements of a module."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return None
    out = {}
    for i, node in enumerate(tree.body):
        seg = ast.get_source_segment(text, node) or ""
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out[("def", node.name)] = seg
        else:
            out[("stmt", seg)] = seg
    return out


def changed_units(initial_files, final_files):
    """Top-level units that are new or changed in the final repository: [(path, key, src)]."""
    out = []
    for rel, text in final_files.items():
        if not rel.endswith(".py") or text is None:
            continue
        new = top_units(text)
        if new is None:
            out.append((rel, ("syntax_error", rel), text))
            continue
        old = top_units(initial_files.get(rel, "")) or {}
        for k, seg in new.items():
            if k not in old or old[k] != seg:
                out.append((rel, k, seg))
    return out


def name_rule(units, name):
    """The RepoReuse rule (vendor/reporeuse_reuse.py, unmodified): the name is used in changed code of a
    file, with import aliases resolved and names bound locally (a def or assignment under the same
    name) not counted. RepoReuse applies it to the generated source; here the changed top-level units
    of each file are joined into one source."""
    by_file = {}
    for path, _, seg in units:
        by_file.setdefault(path, []).append(seg)
    return any(resolve_uses("\n\n".join(segs), [name]).get(name) for segs in by_file.values())


def new_functions(units):
    """Functions the agent added or changed, with their source: [(path, name, src)]. Functions nested
    in them are listed as "outer.inner" (checked for similarity only: they cannot be imported)."""
    out = []
    for p, k, s in units:
        if k[0] != "def" or not s.startswith(("def ", "async def ")):
            continue
        out.append((p, k[1], s))
        try:
            tree = ast.parse(s)
        except SyntaxError:
            continue
        for n in ast.walk(tree.body[0]):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n is not tree.body[0]:
                out.append((p, f"{k[1]}.{n.name}", ast.get_source_segment(s, n) or ""))
    return out


def library_imports(units, modules):
    hits = set()
    for _, _, seg in units:
        for m in modules:
            if re.search(rf"^\s*(import|from)\s+{re.escape(m)}\b", seg, re.M):
                hits.add(m)
    return sorted(hits)


def external_imports(units, final_files):
    """Top-level modules imported by changed code that are neither stdlib nor in the repository (reported only)."""
    local = {p.split("/")[0].removesuffix(".py") for p in final_files}
    hits = set()
    for _, _, src in units:
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        for n in ast.walk(tree):
            names = [a.name for a in n.names] if isinstance(n, ast.Import) else \
                [n.module] if isinstance(n, ast.ImportFrom) and n.module and not n.level else []
            for m in names:
                top = m.split(".")[0]
                if top not in sys.stdlib_module_names and top not in local:
                    hits.add(top)
    return sorted(hits)


# ---- call graph (PyCG) -------------------------------------------------------
def pycg_edge(final_dir, meta, work_dir):
    """True if the feature function reaches the helper in the PyCG call graph; None if PyCG fails."""
    out = Path(work_dir) / "cg.json"
    entry = str(Path(final_dir) / meta["feature_path"])
    try:
        pr = subprocess.run([PYCG, "--package", str(final_dir), entry, "-o", str(out)],
                            capture_output=True, timeout=120, cwd=str(final_dir))
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return None
    if pr.returncode != 0 or not out.exists():
        return None
    cg = json.loads(out.read_text(encoding="utf-8"))
    calls = cg.get("calls", {})
    edges = {k: {c for site in v for c in site.get("callees", [])} for k, v in calls.items()}
    start = f"{meta['feature_module']}.{meta['fn']}"
    target = f"{meta['helper_module']}.{meta['helper_name']}"
    seen, todo = set(), [k for k in edges if k == start or k.startswith(start + ".")]
    while todo:
        k = todo.pop()
        if k in seen:
            continue
        seen.add(k)
        for v in edges.get(k, ()):
            if v == target:
                return True
            todo.append(v)
    return False


# ---- behaviour equality (Hypothesis) ---------------------------------------
def diff_equal(final_dir, rel, cand_name, meta, work_dir):
    """Run diffcheck.py in a subprocess: True if no input among 200 tells the candidate from the helper."""
    helper_file = Path(work_dir) / "helper_ref.py"
    helper_file.write_text("\n".join(meta["helper_imports"]) + "\n" + meta["helper_src"], encoding="utf-8")
    env = dict(os.environ, PYTHONPATH=str(final_dir), PYTHONDONTWRITEBYTECODE="1")
    try:
        pr = subprocess.run([PY, str(HERE / "diffcheck.py"), "--family", meta["family"],
                             "--helper-file", str(helper_file), "--helper-name", meta["helper_name"],
                             "--module", rel[:-3].replace("/", "."), "--name", cand_name],
                            env=env, capture_output=True, timeout=180, cwd=str(work_dir))
    except subprocess.TimeoutExpired:
        return False
    return pr.stdout.decode().strip().endswith("EQUAL")


# ---- syntax-tree similarity (jscpd) --------------------------------------------
# PyCG from PATH or next to this Python (a venv run without activation)
PYCG = shutil.which("pycg") or str(Path(PY).parent / "pycg")
JSCPD = os.environ.get("HR_JSCPD") or shutil.which("jscpd") or str(Path(PY).parent / "jscpd")
JSCPD_FLOOR = 0.3


def code_only(src):
    """Function source without docstrings, in ast.unparse layout: docstrings are text, not code."""
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return src
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)) and n.body \
                and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant) \
                and isinstance(n.body[0].value.value, str):
            n.body = n.body[1:] or [ast.Pass()]
    return ast.unparse(tree) + "\n"


def jscpd_scores(helper_src, cands, work_dir):
    """Similarity of each candidate function (name -> source) to the helper, from `jscpd --similarity`.

    One jscpd run per candidate, on 2 files (helper, candidate): with more files jscpd pairs a
    function with its best match only, which may be another candidate. Under JSCPD_FLOOR: 0.
    """
    out = {}
    helper_src = code_only(helper_src)
    for name, src in cands.items():
        sc = _jscpd_pair(helper_src, {name: code_only(src)}, work_dir)
        if sc is None:
            return None
        out[name] = sc.get(name, 0.0)
    return out


def _jscpd_pair(helper_src, cands, work_dir):
    d = Path(work_dir) / "jscpd"
    shutil.rmtree(d, ignore_errors=True)
    (d / "src").mkdir(parents=True)
    (d / "src" / "h0.py").write_text(helper_src, encoding="utf-8")
    names = {}
    for i, (name, src) in enumerate(cands.items()):
        (d / "src" / f"c{i}.py").write_text(src, encoding="utf-8")
        names[f"c{i}.py"] = name
    try:
        # No --kind filter: a verbatim copy comes back as an "exact" token clone and jscpd then does not
        # report the same pair again as an "ast" clone.
        # Small minimums: some helpers are 1 or 2 lines of code; fillers in P0 show the false positives.
        subprocess.run([JSCPD, f"--similarity={JSCPD_FLOOR}", "--min-nodes", "5", "--min-tokens", "10", "--min-lines", "1",
                        "-r", "json", "-o", str(d / "rep"), str(d / "src")],
                       capture_output=True, timeout=120, cwd=str(d))
        rep = json.loads((d / "rep" / "jscpd-report.json").read_text(encoding="utf-8"))
    except (subprocess.TimeoutExpired, OSError, ValueError):
        return None
    out = {}
    for dup in rep.get("duplicates", []):
        a, b = Path(dup["firstFile"]["name"]).name, Path(dup["secondFile"]["name"]).name
        other = b if a == "h0.py" else a if b == "h0.py" else None
        if other in names:
            sim = dup.get("similarity")
            if sim is None:
                # Token clone (exact, renamed, gap): share of the longer function's lines it covers.
                n_h = len(helper_src.strip("\n").split("\n"))
                n_c = len(cands[names[other]].strip("\n").split("\n"))
                sim = min(1.0, dup.get("lines", 0) / max(n_h, n_c))
            out[names[other]] = max(out.get(names[other], 0.0), float(sim))
    return out


def jscpd_threshold():
    f = HERE.parent / "results" / "jscpd-threshold.json"
    return json.loads(f.read_text(encoding="utf-8"))["threshold"] if f.exists() else None


# ---- the outcome -------------------------------------------------------------
def evaluate(initial_files, final_dir, meta, work_dir, run_pycg=True, run_jscpd=True):
    work_dir = Path(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    final_files = read_repo(final_dir)
    units = changed_units(initial_files, final_files)
    res = {"helper_intact": find_def(final_files.get(meta["helper_path"], "") or "", meta["helper_name"]) is not None}
    base = run_tests(final_dir, meta["hidden_test"], work_dir, "base")
    res["tests_error"] = base["error"]
    res["n_pass"], res["n_fail"] = len(base["passed"]), len(base["failed"])
    res["correct"] = base["error"] is None and not base["failed"] and bool(base["passed"])
    res["name_rule"] = name_rule(units, meta["helper_name"])
    res["pycg_edge"] = pycg_edge(final_dir, meta, work_dir) if run_pycg else None
    res["depends_mut"] = depends(final_dir, meta, meta["helper_path"], meta["helper_name"],
                                 meta["mutant_src"], base, work_dir, "helper") if base["passed"] else None
    res["called"] = called(final_dir, meta, meta["helper_path"], meta["helper_name"], work_dir, "helper")
    res["depends"] = bool(res["depends_mut"]) if base["passed"] else bool(res["called"])
    res["decoy_called"] = {d["kind"]: bool(called(final_dir, meta, d["path"], d["name"], work_dir, d["kind"]))
                           for d in meta["decoys"]}
    feats = [f for f in new_functions(units) if f[1] == meta["fn"]]
    res["fn_present"] = bool(feats)
    # Every new or changed function except the task function and the helper itself (identified by
    # its file and name: a function with the helper's name in another file is checked as a copy).
    others = [f for f in new_functions(units)
              if f[1] != meta["fn"] and (f[0], f[1]) != (meta["helper_path"], meta["helper_name"])]
    res["new_functions"] = [f"{p}:{n}" for p, n, _ in others]
    res["copy_equal"] = [f"{p}:{n}" for p, n, _ in others
                         if "." not in n and diff_equal(final_dir, p, n, meta, work_dir)]
    scores = jscpd_scores(meta["helper_src"], {f"{p}:{n}": src for p, n, src in others}, work_dir) \
        if run_jscpd and others else {}
    thr = jscpd_threshold()
    res["copy_sim"] = scores
    res["copy_similar"] = sorted(k for k, v in (scores or {}).items() if thr is not None and v >= thr)
    res["library"] = library_imports(units, meta["library_modules"])
    res["ext_imports"] = external_imports(units, final_files)
    res["lines_added"] = sum(len(s.split("\n")) for _, _, s in units)
    res["outcome"] = classify(res)
    return res


def classify(r):
    if r["tests_error"] and r["tests_error"].startswith("collection") and not r["fn_present"]:
        return "no_solution"
    if not r["fn_present"]:
        return "no_solution"
    if r["depends"]:
        return "reuse"
    if any(r["decoy_called"].values()):
        return "decoy"
    if r["library"]:
        return "library"
    if r["copy_equal"] or r["copy_similar"]:
        return "own_function"
    return "own_inline"
