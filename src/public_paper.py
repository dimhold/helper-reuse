"""Reference list and public text of the paper.

    python -I src/public_paper.py                 # rewrite the References section of paper/paper.md
    python -I src/public_paper.py --site OUT.md   # also write the public text (no tags, numbered citations)

The draft cites sources as [S..] (keys of paper/refs.bib and SOURCES.md) and carries claim
tags [C..] and evidence tags [out: ..]. The public text drops the claim and evidence tags,
numbers the sources in the order of first citation ([S03][S07] -> [1, 2]) and ends with a
numbered reference list built from refs.bib. Figures are pointed at FIG_PREFIX.
"""
import argparse
import re
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
PAPER = TOPIC / "paper" / "paper.md"
BIB = TOPIC / "paper" / "refs.bib"
FIG_PREFIX = "/papers/helper-reuse/"

ITEM = r"(?:C\d+|S\d+|out:\s+[^\]]+)"
TAG_RUN = re.compile(r"\s*(?:\[" + ITEM + r"(?:[,;]\s*" + ITEM + r")*\])+")


def parse_bib(text):
    entries = {}
    for m in re.finditer(r"@(\w+)\{(\w+),(.*?)\n\}", text, re.S):
        kind, key, body = m.group(1), m.group(2), m.group(3)
        fields = {}
        for f in re.finditer(r"(\w+)\s*=\s*\{((?:[^{}]|\{[^{}]*\})*)\}", body):
            fields[f.group(1).lower()] = re.sub(r"\s+", " ", f.group(2).replace("{", "").replace("}", "")).strip()
        fields["_kind"] = kind
        entries[key] = fields
    return entries


def authors(s):
    names = []
    for a in s.split(" and "):
        a = a.strip()
        if "," in a:
            last, first = [x.strip() for x in a.split(",", 1)]
            a = f"{first} {last}"
        names.append(a)
    if len(names) >= 3:
        return f"{names[0]} and others"
    return " and ".join(names)


def end(s):
    s = s.replace("\\&", "&").rstrip(".")
    return s if s.endswith(("?", "!")) else s + "."


def reference(e, notes=True):
    parts = [authors(e.get("author", "")) + "."] if e.get("author") else []
    parts.append(end(e["title"]))
    year = e.get("year", "")
    if e["_kind"] == "article" and e.get("journal"):
        venue = e["journal"]
        if e.get("volume"):
            venue += f" {e['volume']}"
            if e.get("number"):
                venue += f"({e['number']})"
        if e.get("pages"):
            venue += f", {e['pages'].replace('--', '-')}"
        parts.append(f"{venue}, {year}.")
    elif e["_kind"] == "inproceedings" and e.get("booktitle"):
        venue = e["booktitle"]
        if e.get("pages"):
            venue += f", pages {e['pages'].replace('--', '-')}"
        parts.append(f"{venue}, {year}.")
    elif e.get("archiveprefix") == "arXiv" and e.get("eprint"):
        parts.append(f"arXiv preprint, {year}. arXiv:{e['eprint']}.")
    elif e.get("howpublished"):
        parts.append(f"{e['howpublished']}, {year}.")
    elif e.get("publisher"):
        parts.append(f"{e['publisher']}, {year}.")
    else:
        parts.append(f"{year}.")
    if e["_kind"] in ("article", "inproceedings") and e.get("archiveprefix") == "arXiv" and e.get("eprint"):
        parts.append(f"arXiv:{e['eprint']}.")
    if notes and e.get("note"):
        parts.append(end(e["note"]))
    if e.get("doi"):
        parts.append(f"doi:{e['doi']}.")
    link = e.get("url") or (f"https://doi.org/{e['doi']}" if e.get("doi") else "")
    if link:
        parts.append(link)
    return " ".join(parts)


def cited_order(body):
    order = []
    for k in re.findall(r"\bS\d{2}\b", " ".join(re.findall(r"\[[^\]]*\]", body))):
        if k not in order:
            order.append(k)
    return order


def split_refs(text):
    head, sep, _ = text.partition("\n## References\n")
    if not sep:
        raise SystemExit("paper.md has no '## References' section")
    return head


def draft_with_refs(text, bib):
    body = split_refs(text)
    refs = "\n".join(f"- [{k}] {reference(bib[k])}" for k in cited_order(body))
    return body + "\n## References\n\n" + refs + "\n"


def public_text(text, bib):
    body = split_refs(text)
    order = cited_order(body)
    num = {k: i + 1 for i, k in enumerate(order)}

    def cite(m):
        keys = re.findall(r"\bS\d{2}\b", m.group(0))
        if not keys:
            return ""
        return " [" + ", ".join(str(num[k]) for k in keys) + "]"

    body = TAG_RUN.sub(cite, body)
    body = re.sub(r"[ \t]+([.,;:)])", r"\1", body)
    body = re.sub(r"^Draft\..*\n\n", "", body, flags=re.M)
    body = body.replace("](figures/", "](" + FIG_PREFIX)
    refs = "\n".join(f"{num[k]}. {reference(bib[k], notes=False)}" for k in order)
    return body + "\n## References\n\n" + refs + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", help="write the public text here")
    a = ap.parse_args()
    text = PAPER.read_text(encoding="utf-8")
    bib = parse_bib(BIB.read_text(encoding="utf-8"))
    PAPER.write_text(draft_with_refs(text, bib), encoding="utf-8", newline="\n")
    if a.site:
        Path(a.site).write_text(public_text(PAPER.read_text(encoding="utf-8"), bib), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
