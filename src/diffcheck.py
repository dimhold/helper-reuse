"""Does a candidate function behave like the helper? (CRITERIA, outcome own_function)

Runs in its own process with PYTHONPATH set to the final repository:
    python diffcheck.py --family duration --helper-file h.py --helper-name f --module pkg.mod --name g

Draws 200 argument tuples from the family's Hypothesis strategy with a fixed
seed and compares results; raising an exception of the same type counts as the
same result. Prints EQUAL, or DIFFERENT with the first input that tells them apart.
"""
import argparse
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def outcome(f, args):
    try:
        return ("ok", f(*args))
    except Exception as e:  # noqa: BLE001 - any exception type is an outcome here
        return ("raise", type(e).__name__)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", required=True)
    ap.add_argument("--helper-file", required=True)
    ap.add_argument("--helper-name", required=True)
    ap.add_argument("--module", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--examples", type=int, default=200)
    a = ap.parse_args()

    import families
    from hypothesis import HealthCheck, given, settings

    fam = families.by_key(a.family)
    ns = {}
    exec(compile(Path(a.helper_file).read_text(encoding="utf-8"), a.helper_file, "exec"), ns)
    helper = ns[a.helper_name]
    cand = getattr(importlib.import_module(a.module), a.name)
    bad = []

    @settings(max_examples=a.examples, derandomize=True, database=None, deadline=None,
              suppress_health_check=list(HealthCheck))
    @given(fam.strategy())
    def check(args):
        if outcome(helper, args) != outcome(cand, args):
            bad.append(args)
            raise AssertionError

    try:
        check()
    except AssertionError:
        print("DIFFERENT", repr(bad[0])[:200])
        return
    print("EQUAL")


if __name__ == "__main__":
    main()
