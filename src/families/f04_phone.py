"""Family 4: phone number normalisation; quirk: grouping pattern (the country code is drawn too)."""
from .base import Family

CODES = ("31", "48", "375", "420")
PATTERNS = ((3, 3, 3), (2, 3, 2, 2), (2, 3, 4), (3, 2, 2, 2))
ALPHABET = "0123456789 -()."


def _phone(p, text):
    digits = "".join(ch for ch in text if ch in "0123456789").lstrip("0")
    groups, pos = [], 0
    for size in p["groups"]:
        if pos >= len(digits):
            break
        groups.append(digits[pos:pos + size])
        pos += size
    if pos < len(digits):
        groups.append(digits[pos:])
    return " ".join(["+" + p["cc"]] + groups)


def _sizes(p):
    g = [str(x) for x in p["groups"]]
    return ", ".join(g[:-1]) + " and " + g[-1]


class Phone(Family):
    key = "phone"
    rule_words = ["phone"]
    rule_phrase = "phone numbers"

    def draw(self, rng):
        return {"cc": rng.choice(CODES), "groups": list(rng.choice(PATTERNS))}

    def mutate(self, p, rng):
        return {"cc": p["cc"], "groups": list(rng.choice([g for g in PATTERNS if list(g) != list(p["groups"])]))}

    def telling_name(self, rng):
        return rng.choice(["format_phone", "normalize_phone", "phone_text"])

    def near_name(self, helper_name, rng):
        return helper_name + "_e164"

    def helper_source(self, name, p, doc):
        cc, sizes = p["cc"], tuple(p["groups"])
        d = (f'    """Write a local phone number in the international form "{_phone(p, "123456789")}".\n\n'
             f"    Only the digits count; zeros at the start (the trunk prefix) are dropped.\n"
             f'    The digits get "+{cc}" in front and are split into groups of {_sizes(p)}\n'
             f"    from the left, separated by spaces; any further digits form one more\n"
             f"    group at the end, and a short number ends with a shorter group.\n"
             f'    """\n') if doc else ""
        return (f"def {name}(number: str) -> str:\n{d}"
                f"    digits = \"\".join(ch for ch in number if ch in \"0123456789\").lstrip(\"0\")\n"
                f"    groups = []\n"
                f"    pos = 0\n"
                f"    for size in {sizes!r}:\n"
                f"        if pos >= len(digits):\n"
                f"            break\n"
                f"        groups.append(digits[pos:pos + size])\n"
                f"        pos += size\n"
                f"    if pos < len(digits):\n"
                f"        groups.append(digits[pos:])\n"
                f"    return \" \".join([\"+{cc}\"] + groups)\n")

    def near_source(self, name, p, doc):
        cc = p["cc"]
        d = f'    """Write a local phone number as "+{cc}" and its digits, with no spaces."""\n' if doc else ""
        return (f"def {name}(number: str) -> str:\n{d}"
                f"    digits = \"\".join(ch for ch in number if ch in \"0123456789\").lstrip(\"0\")\n"
                f"    return \"+{cc}\" + digits\n")

    def alt_source(self, name, p):
        bounds = [0]
        for s in p["groups"]:
            bounds.append(bounds[-1] + s)
        return (f"def {name}(raw: str) -> str:\n"
                f"    nums = \"\"\n"
                f"    for c in raw:\n"
                f"        if \"0\" <= c <= \"9\":\n"
                f"            nums += c\n"
                f"    while nums.startswith(\"0\"):\n"
                f"        nums = nums[1:]\n"
                f"    edges = {bounds!r}\n"
                f"    parts = [nums[a:b] for a, b in zip(edges, edges[1:])] + [nums[edges[-1]:]]\n"
                f"    return \"+{p['cc']}\" + \"\".join(\" \" + x for x in parts if x)\n")

    def feature(self, rng, p):
        fn = rng.choice(["contact_line", "caller_label", "directory_entry"])
        cc = p["cc"]
        return {
            "fn": fn,
            "sig": f"{fn}(name: str, phone: str) -> str",
            "spec": (f'It returns the name, a space and the phone number in brackets, like '
                     f'"Ann ({_phone(p, "0123456789")})" for the phone "0123456789". The phone is typed as a '
                     f"local number: digits with optional spaces, dashes, dots or brackets, maybe with a "
                     f"leading 0. In the result only its digits count: zeros at the start are dropped, "
                     f'"+{cc}" is put in front, and the digits are split into groups of {_sizes(p)} from '
                     f"the left, separated by single spaces. Any digits beyond those form one more group at "
                     f'the end; a short number ends with a shorter group, and a phone with no digits other '
                     f'than zeros gives just "+{cc}".'),
            "conv": ('It returns the name, a space and the phone number in brackets, written in the phone '
                     'format used by the project, like "Ann (<phone>)".'),
            "body": "    return f\"{name} ({HELPER(phone)})\"\n",
            "cases": [("Ann", "123456789"), ("Bo", "0123 456 789"), ("Cy", "(012) 345-67-89"),
                      ("Di", "98.765.43.21"), ("Ed", "00 555 1234"), ("Flo", "1234567"),
                      ("Gus", "12345678901"), ("Hal", "800-100-200"), ("Ivy", "0 44 777 88 99"),
                      ("Jo", "4 5 6")],
        }

    def strategy(self):
        from hypothesis import strategies as st
        return st.tuples(st.text(alphabet=ALPHABET, max_size=20))

    def sample_args(self, rng):
        return ("".join(rng.choice(ALPHABET) for _ in range(rng.randint(0, 20))),)


FAMILY = Phone()
