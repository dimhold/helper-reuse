"""Write out/<stage>/render-sha.json: sha256 of the rendered repository of every session in runs.jsonl,
computed on the laptop that ran them (for sessions run before run.py stored the field).
evaluate_runs.py on the server compares its own render against it. Usage: python -I render_sha.py --stage a"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import families  # noqa: E402
import render  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True)
    a = ap.parse_args()
    out = HERE.parent / "out" / a.stage
    runs = [json.loads(x) for x in (out / "runs.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    shas = {}
    for r in runs:
        files, _ = render.render(families.by_key(r["family"]), r["seed"], r["cond"])
        shas[r["id"]] = render.render_sha(files)
    (out / "render-sha.json").write_text(json.dumps(shas, indent=0), encoding="utf-8")
    print(f"{a.stage}: {len(shas)} sessions, python {sys.version.split()[0]}")


if __name__ == "__main__":
    main()
