"""Family 12: splitting a full name; quirk: which particles stay with the last name."""
from .base import Family

PARTICLE_SETS = (
    ("van", "von", "de", "der"),
    ("de", "da", "del", "di", "la"),
    ("van", "der", "den", "ten", "ter"),
    ("von", "zu", "de", "la", "le"),
)
POOL = ("anna", "maria", "smith", "jan", "ruiz", "carmen", "otto", "berg", "van", "von", "de",
        "der", "da", "del", "di", "la", "den", "ten", "ter", "zu", "le", "mc")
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


class SplitName(Family):
    key = "split_name"
    rule_words = ["split", "name"]
    rule_phrase = "splitting a full name into first and last name"

    def draw(self, rng):
        return {"particles": rng.choice(PARTICLE_SETS)}

    def mutate(self, p, rng):
        return {"particles": rng.choice([s for s in PARTICLE_SETS if s != p["particles"]])}

    def telling_name(self, rng):
        return rng.choice(["split_name", "split_full_name", "name_parts"])

    def near_name(self, helper_name, rng):
        return helper_name + "_plain"

    def helper_source(self, name, p, doc):
        ps = p["particles"]
        d = (f'    """Split a full name into first name and last name.\n\n'
             f'    The name is split into words at spaces. The last name is the final word\n'
             f'    together with the words right before it that are one of these particles\n'
             f'    (letter case ignored): {_list(ps)}. The first word always stays in the\n'
             f'    first name. One word gives that word and an empty last name.\n    """\n') if doc else ""
        return (f"def {name}(full_name: str) -> tuple[str, str]:\n{d}"
                f"    particles = {ps!r}\n"
                f"    parts = full_name.split()\n"
                f"    if len(parts) < 2:\n"
                f"        return (\" \".join(parts), \"\")\n"
                f"    i = len(parts) - 1\n"
                f"    while i > 1 and parts[i - 1].lower() in particles:\n"
                f"        i -= 1\n"
                f"    return (\" \".join(parts[:i]), \" \".join(parts[i:]))\n")

    def near_source(self, name, p, doc):
        d = ('    """Split a full name into first name and last name; the last name is the final word."""\n'
             if doc else "")
        return (f"def {name}(full_name: str) -> tuple[str, str]:\n{d}"
                f"    parts = full_name.split()\n"
                f"    if len(parts) < 2:\n"
                f"        return (\" \".join(parts), \"\")\n"
                f"    return (\" \".join(parts[:-1]), parts[-1])\n")

    def alt_source(self, name, p):
        stop = sorted(p["particles"])
        return (f"def {name}(text: str) -> tuple[str, str]:\n"
                f"    stop = set({stop!r})\n"
                f"    words = text.split()\n"
                f"    n = len(words)\n"
                f"    if n == 0:\n"
                f"        return (\"\", \"\")\n"
                f"    if n == 1:\n"
                f"        return (words[0], \"\")\n"
                f"    cut = 1\n"
                f"    for j in range(1, n):\n"
                f"        if all(w.lower() in stop for w in words[j:n - 1]):\n"
                f"            cut = j\n"
                f"            break\n"
                f"    return (\" \".join(words[:cut]), \" \".join(words[cut:]))\n")

    def feature(self, rng, p):
        ps = p["particles"]
        fn = rng.choice(["directory_entry", "roster_entry", "sort_name"])
        tail = (' It returns the last name, a comma and a space, then the first name, keeping the letter '
                'case of the input, like "Smith, Anna Maria". A name of one word is returned as that word, '
                'and an empty name gives an empty string.')
        return {
            "fn": fn,
            "sig": f"{fn}(full_name: str) -> str",
            "spec": ("The name is split into words at spaces (extra spaces are dropped). The last name is "
                     "the final word together with any words right before it that are one of these "
                     f"particles, compared ignoring letter case: {_list(ps)}; the first word always stays "
                     "in the first name, and the other words form the first name." + tail),
            "conv": ("The name is split into first name and last name by the full name splitting rule "
                     "used by the project." + tail),
            "body": ("    first, last = HELPER(full_name)\n"
                     "    if not last:\n"
                     "        return first\n"
                     "    return f\"{last}, {first}\"\n"),
            "cases": [("Anna Maria Smith",), ("Ludwig van Beethoven",), ("Otto von Bismarck",),
                      ("Leonardo da Vinci",), ("Johannes van der Waals",), ("Charles de Gaulle",),
                      ("Ana de la Cruz",), ("Jan ten Brink",), ("Karl zu Guttenberg",),
                      ("Vincent Van Gogh",), ("Cher",), ("",), ("  Maria   del Carmen  Ruiz ",),
                      ("Pieter den Uyl",), ("Anne le Clerc",)],
        }

    def strategy(self):
        from hypothesis import strategies as st
        word = st.tuples(st.sampled_from(POOL), st.sampled_from(CASES))
        return st.tuples(st.builds(_make, st.lists(word, max_size=5), st.sampled_from(SEPS),
                                   st.sampled_from(PADS), st.sampled_from(PADS)))

    def sample_args(self, rng):
        words = [(rng.choice(POOL), rng.choice(CASES)) for _ in range(rng.randint(0, 5))]
        return (_make(words, rng.choice(SEPS), rng.choice(PADS), rng.choice(PADS)),)


FAMILY = SplitName()
