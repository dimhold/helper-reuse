"""Family 16: colour code normalisation; quirk: letter case and the 3-digit short form (expand or shrink)."""
import textwrap

from .base import Family

CASES = ("lower", "upper")
SHORTS = ("expand", "shrink")
QUIRKS = [(c, s) for c in CASES for s in SHORTS]
HEX = "0123456789abcdefABCDEF"


def _docstring(first, paras):
    lines = ['    """' + first, ""]
    for para in paras:
        lines += textwrap.wrap(para, 88, initial_indent="    ", subsequent_indent="    ")
    return "\n".join(lines + ['    """']) + "\n"


def _short_words(short):
    if short == "expand":
        return ("a 3-digit code is expanded to 6 digits by doubling each digit; "
                "a 6-digit code keeps its 6 digits")
    return ("a 6-digit code whose 3 pairs each repeat one digit is written in the 3-digit short form "
            "(one digit per pair); other 6-digit codes and all 3-digit codes keep their number of digits")


def _example(case, short):
    src, out = ("F0a", "ff00aa") if short == "expand" else ("AABBcc", "abc")
    return src, (out if case == "lower" else out.upper())


class Colour(Family):
    key = "colour"
    rule_words = ["colour", "code"]
    rule_phrase = "normalising colour codes"

    def draw(self, rng):
        case, short = rng.choice(QUIRKS)
        return {"case": case, "short": short}

    def mutate(self, p, rng):
        case, short = rng.choice([q for q in QUIRKS if q != (p["case"], p["short"])])
        return {"case": case, "short": short}

    def telling_name(self, rng):
        return rng.choice(["normalize_colour", "colour_code", "clean_colour"])

    def near_name(self, helper_name, rng):
        return helper_name + "_raw"

    def helper_source(self, name, p, doc):
        case, short = p["case"], p["short"]
        src, out = _example(case, short)
        d = _docstring('Normalise a hex colour code of 3 or 6 digits, with or without a leading "#".',
                       [f'The result starts with "#" and its letters are in {case} case; '
                        f"{_short_words(short)}.",
                        f'Example: "{src}" gives "#{out}".']) if doc else ""
        if short == "expand":
            form = ('    if len(digits) == 3:\n'
                    '        digits = "".join(ch * 2 for ch in digits)\n')
        else:
            form = ('    if len(digits) == 6 and digits[0] == digits[1] and digits[2] == digits[3] '
                    'and digits[4] == digits[5]:\n'
                    '        digits = digits[0] + digits[2] + digits[4]\n')
        return (f"def {name}(code: str) -> str:\n{d}"
                f'    digits = code[1:] if code.startswith("#") else code\n'
                f"    digits = digits.{case}()\n"
                f"{form}"
                f'    return "#" + digits\n')

    def near_source(self, name, p, doc):
        d = '    """Put a "#" in front of a hex colour code, keeping its digits as given."""\n' if doc else ""
        return (f"def {name}(code: str) -> str:\n{d}"
                f'    return "#" + code.lstrip("#")\n')

    def alt_source(self, name, p):
        case, short = p["case"], p["short"]
        if short == "expand":
            form = "    if len(s) < 6:\n        s = s[0] + s[0] + s[1] + s[1] + s[2] + s[2]\n"
        else:
            form = "    if len(s) == 6 and s[::2] == s[1::2]:\n        s = s[::2]\n"
        return (f"def {name}(value: str) -> str:\n"
                f'    s = value.lstrip("#").{case}()\n'
                f"{form}"
                f'    return f"#{{s}}"\n')

    def feature(self, rng, p):
        case, short = p["case"], p["short"]
        src, out = _example(case, short)
        fn = rng.choice(["css_rule", "style_rule", "colour_rule"])
        return {
            "fn": fn,
            "sig": f"{fn}(selector: str, colour: str) -> str",
            "spec": ("The colour is a hex code of 3 or 6 digits, with or without a leading \"#\", in any "
                     "letter case. It returns the selector, a space, then \"{ color: \", the colour, "
                     "and \"; }\", like \"a { color: <colour>; }\". In the rule the colour starts with \"#\" "
                     f"and its letters are in {case} case; {_short_words(short)}. "
                     f"For example \"{src}\" is written \"#{out}\"."),
            "conv": ("The colour is a hex code of 3 or 6 digits, with or without a leading \"#\", in any "
                     "letter case. It returns the selector, a space, then \"{ color: \", the colour, "
                     "and \"; }\", like \"a { color: <colour>; }\", with the colour written in the colour "
                     "code format used by the project."),
            "body": "    return selector + \" { color: \" + HELPER(colour) + \"; }\"\n",
            "cases": [("a", "#FFF"), ("p", "abc"), ("h1", "#AaBbCc"), ("div", "#1a2b3c"), ("span", "0F0"),
                      ("li", "#ffcc00"), ("td", "ABCDEF"), ("em", "#000"), ("b", "112233"), ("i", "#9Ab"),
                      ("th", "#C0FFEE")],
        }

    def strategy(self):
        from hypothesis import strategies as st
        ch = st.sampled_from(HEX)
        three = st.lists(ch, min_size=3, max_size=3).map("".join)
        six = st.lists(ch, min_size=6, max_size=6).map("".join)
        pairs = st.lists(ch, min_size=3, max_size=3).map(lambda cs: "".join(c + c for c in cs))
        return st.tuples(st.builds(lambda h, s: ("#" if h else "") + s, st.booleans(),
                                   st.one_of(three, six, pairs)))

    def sample_args(self, rng):
        kind = rng.choice(["three", "six", "pairs"])
        if kind == "three":
            s = "".join(rng.choice(HEX) for _ in range(3))
        elif kind == "six":
            s = "".join(rng.choice(HEX) for _ in range(6))
        else:
            s = "".join(c + c for c in (rng.choice(HEX) for _ in range(3)))
        return (("#" if rng.random() < 0.5 else "") + s,)


FAMILY = Colour()
