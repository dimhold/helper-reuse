"""Family 11: title case; quirk: the list of short words kept lower case."""
from .base import Family

SMALL_SETS = (
    ("a", "an", "the", "and", "or", "of"),
    ("a", "an", "the", "and", "but", "or", "for", "nor", "on", "at", "to", "by"),
    ("a", "an", "the", "of", "in", "on", "to", "for", "with"),
    ("and", "or", "of", "the"),
)
POOL = ("a", "an", "the", "and", "or", "of", "but", "for", "nor", "on", "at", "to", "by", "in",
        "with", "river", "moon", "star", "night", "garden", "rock'n'roll", "2nd", "x", "o'neil")
CASES = ("lower", "upper", "title")
SEPS = (" ", "  ")
PADS = ("", " ")


def _make(words, sep, lead, trail):
    out = []
    for w, c in words:
        out.append(w.upper() if c == "upper" else (w[:1].upper() + w[1:] if c == "title" else w))
    return lead + sep.join(out) + trail


def _list(ws):
    return ", ".join(ws)


class TitleCase(Family):
    key = "title_case"
    rule_words = ["title", "case"]
    rule_phrase = "title case of titles"

    def draw(self, rng):
        return {"small": rng.choice(SMALL_SETS)}

    def mutate(self, p, rng):
        return {"small": rng.choice([s for s in SMALL_SETS if s != p["small"]])}

    def telling_name(self, rng):
        return rng.choice(["title_case", "to_title_case", "titlecase_text"])

    def near_name(self, helper_name, rng):
        return helper_name + "_all"

    def helper_source(self, name, p, doc):
        ws = p["small"]
        d = (f'    """Write a title in title case.\n\n'
             f'    Words are split at spaces and joined with single spaces. Every word gets\n'
             f'    a capital first letter and the rest in lower case, except these short\n'
             f'    words, which stay all lower case unless they come first: {_list(ws)}.\n    """\n'
             ) if doc else ""
        return (f"def {name}(text: str) -> str:\n{d}"
                f"    small = {ws!r}\n"
                f"    words = []\n"
                f"    for i, word in enumerate(text.split()):\n"
                f"        low = word.lower()\n"
                f"        if i > 0 and low in small:\n"
                f"            words.append(low)\n"
                f"        else:\n"
                f"            words.append(low[:1].upper() + low[1:])\n"
                f"    return \" \".join(words)\n")

    def near_source(self, name, p, doc):
        d = ('    """Write a title with a capital first letter on every word, the rest in lower case."""\n'
             if doc else "")
        return (f"def {name}(text: str) -> str:\n{d}"
                f"    return \" \".join(w[:1].upper() + w[1:].lower() for w in text.split())\n")

    def alt_source(self, name, p):
        keep = sorted(p["small"])
        return (f"def {name}(s: str) -> str:\n"
                f"    keep = set({keep!r})\n"
                f"    parts = s.split()\n"
                f"    out = [part.capitalize() for part in parts]\n"
                f"    for j in range(1, len(parts)):\n"
                f"        if parts[j].lower() in keep:\n"
                f"            out[j] = parts[j].lower()\n"
                f"    return \" \".join(out)\n")

    def feature(self, rng, p):
        ws = p["small"]
        fn = rng.choice(["book_heading", "chapter_heading", "catalogue_heading"])
        tail = ' The year follows after a space in round brackets, like "Silent River (2004)".'
        return {
            "fn": fn,
            "sig": f"{fn}(title: str, year: int) -> str",
            "spec": ("The title is written in title case: it is split into words at spaces and the words "
                     "are joined with single spaces; every word gets a capital first letter and the rest "
                     "in lower case, except these short words, which are written all in lower case unless "
                     f"they are the first word: {_list(ws)}." + tail),
            "conv": "The title is written in the title case style used by the project." + tail,
            "body": "    return f\"{HELPER(title)} ({year})\"\n",
            "cases": [("the lord of the rings", 1954), ("A TALE OF TWO CITIES", 1859),
                      ("war and peace", 1869), ("gone with the wind", 1936),
                      ("  the   old man and the sea ", 1952), ("north by northwest", 1959),
                      ("a room with a view", 1908), ("journey to the center of the earth", 1864),
                      ("a wrinkle in time", 1962), ("slow but sure", 1990),
                      ("neither here nor there", 1999), ("the man at the top", 1958),
                      ("brave new world", 1932), ("for whom the bell tolls", 1940)],
        }

    def strategy(self):
        from hypothesis import strategies as st
        word = st.tuples(st.sampled_from(POOL), st.sampled_from(CASES))
        return st.tuples(st.builds(_make, st.lists(word, max_size=6), st.sampled_from(SEPS),
                                   st.sampled_from(PADS), st.sampled_from(PADS)))

    def sample_args(self, rng):
        words = [(rng.choice(POOL), rng.choice(CASES)) for _ in range(rng.randint(0, 6))]
        return (_make(words, rng.choice(SEPS), rng.choice(PADS), rng.choice(PADS)),)


FAMILY = TitleCase()
