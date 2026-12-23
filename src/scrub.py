"""Remove machine paths from anything written to results/ (the topic folder is a public repository).

The clean folder becomes <clean>, the home folder becomes ~ . Works on JSON-escaped text too.
"""
import re
from pathlib import Path

HOME = str(Path.home())


def _variants(p):
    p = p.rstrip("\\/")
    fw = p.replace("\\", "/")
    bs = p.replace("/", "\\")
    return {bs.replace("\\", "\\\\\\\\"), bs.replace("\\", "\\\\"), bs, fw}


def scrub(text, clean_root):
    for root, mark in ((str(clean_root), "<clean>"), (HOME, "~")):
        for v in sorted(_variants(root), key=len, reverse=True):
            text = re.sub(re.escape(v), mark, text, flags=re.I)
    return text


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from run import CLEAN
    for f in sys.argv[1:]:
        p = Path(f)
        p.write_text(scrub(p.read_text(encoding="utf-8"), CLEAN), encoding="utf-8", newline="\n")
