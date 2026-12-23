"""Family 15: truncating text with an ellipsis; quirk: the ellipsis form and whether it counts in the limit."""
from .base import Family

MARKS = ("...", "\u2026")
QUIRKS = [(m, c) for m in MARKS for c in (True, False)]
BASE_TEXT = "Quarterly figures for the northern region are ready for review and sign off by Friday"
ALPHABET = "abcdefghij klmnopqrstuvwxyz ABCXYZ 0123456789 .,!?-"


def _mark_src(mark):
    return '"..."' if mark == "..." else '"\\u2026"'


def _mark_words(mark):
    return ('the 3-dot mark "..."' if mark == "..." else
            "the single Unicode ellipsis character U+2026")


def _mark_short(mark):
    return "the mark" if mark == "..." else "that character"


class Truncate(Family):
    key = "truncate"
    rule_words = ["truncate", "text"]
    rule_phrase = "truncating long text"

    def draw(self, rng):
        mark, counts = rng.choice(QUIRKS)
        return {"mark": mark, "counts": counts}

    def mutate(self, p, rng):
        mark, counts = rng.choice([q for q in QUIRKS if q != (p["mark"], p["counts"])])
        return {"mark": mark, "counts": counts}

    def telling_name(self, rng):
        return rng.choice(["truncate_text", "shorten_text", "clip_text"])

    def near_name(self, helper_name, rng):
        return helper_name + "_hard"

    def helper_source(self, name, p, doc):
        mark, counts = p["mark"], p["counts"]
        if counts:
            how = (f"    A longer text is cut and {_mark_words(mark)} is added,\n"
                   f"    so that the result, including the mark, is exactly `limit` characters long.\n")
            cut = "    return text[:limit - len(mark)] + mark\n"
        else:
            how = (f"    A longer text keeps its first `limit` characters and {_mark_words(mark)}\n"
                   f"    is added after them; the mark does not count in the limit.\n")
            cut = "    return text[:limit] + mark\n"
        d = (f'    """Shorten text to a limit of characters, marking the cut with an ellipsis.\n\n'
             f"    Text of `limit` characters or fewer is returned unchanged.\n{how}"
             f'    """\n') if doc else ""
        return (f"def {name}(text: str, limit: int) -> str:\n{d}"
                f"    mark = {_mark_src(mark)}\n"
                f"    if len(text) <= limit:\n        return text\n"
                f"{cut}")

    def near_source(self, name, p, doc):
        d = '    """Cut text to at most `limit` characters, without any mark."""\n' if doc else ""
        return f"def {name}(text: str, limit: int) -> str:\n{d}    return text[:limit]\n"

    def alt_source(self, name, p):
        mark, counts = p["mark"], p["counts"]
        reserve = len(mark) if counts else 0
        return (f"def {name}(s: str, n: int) -> str:\n"
                f"    tail = {_mark_src(mark)}\n"
                f"    keep = n - {reserve}\n"
                f"    return s[:keep] + tail if len(s) > n else s\n")

    def feature(self, rng, p):
        mark, counts = p["mark"], p["counts"]
        n = rng.choice([20, 24, 30])
        fn = rng.choice(["inbox_line", "subject_preview", "mail_row"])
        if counts:
            how = (f"A longer subject is cut and {_mark_words(mark)} is added at the end, so that the "
                   f"shortened subject, including {_mark_short(mark)}, is exactly {n} characters long.")
        else:
            how = (f"A longer subject keeps its first {n} characters and {_mark_words(mark)} is added "
                   f"after them, so the shortened subject is {n + len(mark)} characters long.")
        lengths = [0, 5, n - 1, n, n + 1, n + 2, n + 4, n + 10, len(BASE_TEXT)]
        senders = ["Ann", "Bo", "Cy", "Di", "Ed", "Flo", "Gus", "Hal", "Ivy"]
        return {
            "fn": fn,
            "sig": f"{fn}(sender: str, subject: str) -> str",
            "spec": (f"It returns the sender, a colon and a space, then the subject shortened to a limit "
                     f"of {n} characters. A subject of {n} characters or fewer is kept as it is. {how}"),
            "conv": (f"It returns the sender, a colon and a space, then the subject shortened to a limit "
                     f"of {n} characters by the text truncation rule used by the project."),
            "body": f"    return sender + \": \" + HELPER(subject, {n})\n",
            "cases": [(s, BASE_TEXT[:k]) for s, k in zip(senders, lengths)],
        }

    def strategy(self):
        from hypothesis import strategies as st
        return st.tuples(st.text(max_size=80), st.integers(min_value=4, max_value=60))

    def sample_args(self, rng):
        text = "".join(rng.choice(ALPHABET) for _ in range(rng.randint(0, 80)))
        return (text, rng.randint(4, 60))


FAMILY = Truncate()
