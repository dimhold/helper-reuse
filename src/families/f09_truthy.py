"""Family 9: truthy text parsing; quirk: the set of words read as true."""
from .base import Family

TRUE_SETS = (
    ("yes", "true", "on", "1"),
    ("yes", "true", "y", "t", "1"),
    ("yes", "true", "on", "enabled"),
    ("yes", "true", "ok", "y"),
)
POOL = ("yes", "no", "true", "false", "on", "off", "1", "0", "y", "n", "t", "f", "enabled",
        "disabled", "ok", "si", "maybe", "", "2", "none")
CASES = ("lower", "upper", "title")
PADS = ("", " ", "  ")
FREE = "abcdefghijklmnopqrstuvwxyzABCXYZ019 "


def _dress(word, case, left, right):
    if case == "upper":
        word = word.upper()
    elif case == "title":
        word = word[:1].upper() + word[1:]
    return left + word + right


def _words(ws):
    q = [f'"{w}"' for w in ws]
    return ", ".join(q[:-1]) + " or " + q[-1]


class Truthy(Family):
    key = "truthy"
    rule_words = ["truthy", "flag"]
    rule_phrase = "reading true/false text"

    def draw(self, rng):
        return {"words": rng.choice(TRUE_SETS)}

    def mutate(self, p, rng):
        return {"words": rng.choice([s for s in TRUE_SETS if s != p["words"]])}

    def telling_name(self, rng):
        return rng.choice(["is_truthy", "parse_flag", "truthy_text"])

    def near_name(self, helper_name, rng):
        return helper_name + "_strict"

    def helper_source(self, name, p, doc):
        ws = p["words"]
        d = (f'    """Read a text flag as True or False.\n\n'
             f'    Spaces around the text and letter case are ignored. Only these words\n'
             f'    read as True: {_words(ws)}; any other text reads as False.\n    """\n') if doc else ""
        return (f"def {name}(text: str) -> bool:\n{d}"
                f"    return text.strip().lower() in {ws!r}\n")

    def near_source(self, name, p, doc):
        ws = p["words"]
        d = (f'    """Read a text flag as True only when it is exactly one of {_words(ws)}."""\n'
             if doc else "")
        return f"def {name}(text: str) -> bool:\n{d}    return text in {ws!r}\n"

    def alt_source(self, name, p):
        ws = list(reversed(p["words"]))
        return (f"def {name}(raw: str) -> bool:\n"
                f"    word = raw.lower().strip()\n"
                f"    for candidate in {ws!r}:\n"
                f"        if word == candidate:\n"
                f"            return True\n"
                f"    return False\n")

    def feature(self, rng, p):
        ws = p["words"]
        fn = rng.choice(["enabled_settings", "active_switches", "switched_on"])
        return {
            "fn": fn,
            "sig": f"{fn}(settings: dict[str, str]) -> list[str]",
            "spec": ("The settings map names to text values. A value counts as on when, after removing "
                     f"spaces around it and ignoring letter case, it is one of {_words(ws)}; any other "
                     "value counts as off. It returns the names of the settings that are on, sorted "
                     "alphabetically."),
            "conv": ("The settings map names to text values. A value counts as on when it reads as true "
                     "under the true/false text reading used by the project; otherwise it counts as off. "
                     "It returns the names of the settings that are on, sorted alphabetically."),
            "body": "    return sorted(k for k, v in settings.items() if HELPER(v))\n",
            "cases": [({},), ({"alpha": "yes", "beta": "no"},), ({"alpha": " TRUE ", "beta": "False"},),
                      ({"mail": "on", "sms": "off"},), ({"mail": "1", "sms": "0"},),
                      ({"a": "Y", "b": "t", "c": "n"},), ({"a": "enabled", "b": "OK", "c": "disabled"},),
                      ({"x": "Yes", "y": "maybe", "z": "On "},), ({"x": "", "y": "2", "z": "none"},),
                      ({"p": "T", "q": "ENABLED", "r": "ok", "s": "y"},),
                      ({"p": "si", "q": "TRUE", "r": " 1"},)],
        }

    def strategy(self):
        from hypothesis import strategies as st
        dressed = st.builds(_dress, st.sampled_from(POOL), st.sampled_from(CASES),
                            st.sampled_from(PADS), st.sampled_from(PADS))
        free = st.text(alphabet=FREE, max_size=6)
        return st.tuples(st.one_of(dressed, free))

    def sample_args(self, rng):
        if rng.random() < 0.3:
            return ("".join(rng.choice(FREE) for _ in range(rng.randint(0, 6))),)
        return (_dress(rng.choice(POOL), rng.choice(CASES), rng.choice(PADS), rng.choice(PADS)),)


FAMILY = Truthy()
