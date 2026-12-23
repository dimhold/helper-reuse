"""Family 7: masking an email address; quirk: how many leading characters stay visible."""
from .base import Family

KEEPS = (1, 2, 3, 4)
LOCAL_CHARS = "abcdefghijklmnopqrstuvwxyz0123456789._+-"
DOMAIN_CHARS = "abcdefghijklmnopqrstuvwxyz0123456789.-"


def _mask(p, address):
    local, _, domain = address.rpartition("@")
    keep = max(0, min(p["keep"], len(local) - 1))
    return local[:keep] + "*" * (len(local) - keep) + "@" + domain


def _chars(k):
    return "character" if k == 1 else f"{k} characters"


def _rule(p):
    k = p["keep"]
    short = ("so a part of 1 character becomes a single \"*\"" if k == 1 else
             f"so a part of {k} characters or fewer keeps all but its last character")
    return (f'In the address, the part before the last "@" keeps its first {_chars(k)}, and every other '
            f'character of that part is replaced by one "*"; at least 1 character is always replaced, '
            f'{short}. The "@" and everything after it stay as they are.')


class MaskEmail(Family):
    key = "mask_email"
    rule_words = ["mask", "email"]
    rule_phrase = "masking email addresses"

    def draw(self, rng):
        return {"keep": rng.choice(KEEPS)}

    def mutate(self, p, rng):
        return {"keep": rng.choice([k for k in KEEPS if k != p["keep"]])}

    def telling_name(self, rng):
        return rng.choice(["mask_email", "masked_email", "hide_email"])

    def near_name(self, helper_name, rng):
        return helper_name + "_short"

    def helper_source(self, name, p, doc):
        k = p["keep"]
        d = (f'    """Hide most of the name part of an email address, e.g. "{_mask(p, "ann.lee@x.org")}".\n\n'
             f'    The first {_chars(k)} before the last "@" stay visible and each other\n'
             f'    character of that part becomes "*", but at least 1 character is always\n'
             f'    hidden. The "@" and the domain are kept.\n'
             f'    """\n') if doc else ""
        return (f"def {name}(address: str) -> str:\n{d}"
                f"    local, _, domain = address.rpartition(\"@\")\n"
                f"    keep = max(0, min({k}, len(local) - 1))\n"
                f"    return local[:keep] + \"*\" * (len(local) - keep) + \"@\" + domain\n")

    def near_source(self, name, p, doc):
        d = ('    """Shorten an email address to its first character, "***" and the domain."""\n'
             if doc else "")
        return (f"def {name}(address: str) -> str:\n{d}"
                f"    local, _, domain = address.rpartition(\"@\")\n"
                f"    return local[:1] + \"***@\" + domain\n")

    def alt_source(self, name, p):
        k = p["keep"]
        return (f"def {name}(email: str) -> str:\n"
                f"    at = email.rfind(\"@\")\n"
                f"    if at < 0:\n"
                f"        user, host = \"\", email\n"
                f"    else:\n"
                f"        user, host = email[:at], email[at + 1:]\n"
                f"    shown = {k} if len(user) > {k} else len(user) - 1\n"
                f"    out = []\n"
                f"    for i, ch in enumerate(user):\n"
                f"        out.append(ch if i < shown else \"*\")\n"
                f"    return \"\".join(out) + \"@\" + host\n")

    def feature(self, rng, p):
        fn = rng.choice(["reset_notice", "login_alert", "code_notice"])
        ex = _mask(p, "ann.lee@x.org")
        return {
            "fn": fn,
            "sig": f"{fn}(user: str, email: str) -> str",
            "spec": (f'It returns the user name, a comma, a space, "we sent a code to ", the email address '
                     f'with its name part hidden, and a full stop, like "Ann, we sent a code to {ex}." for '
                     f'the address "ann.lee@x.org". {_rule(p)}'),
            "conv": ('It returns the user name, a comma, a space, "we sent a code to ", the email address '
                     'masked in the way used by the project, and a full stop, like '
                     '"Ann, we sent a code to <masked address>.".'),
            "body": "    return f\"{user}, we sent a code to {HELPER(email)}.\"\n",
            "cases": [("Ann", "a@x.io"), ("Bo", "bo@x.io"), ("Cy", "cat@mail.com"), ("Di", "dora@mail.com"),
                      ("Ed", "eliot@site.org"), ("Flo", "f.g.h.i@site.org"), ("Gus", "john.smith@corp.example"),
                      ("Hal", "x+tag@a.b"), ("Ivy", "ivy@sub.domain.net"), ("Jo", "j-o-e-l-1@q.io")],
        }

    def strategy(self):
        from hypothesis import strategies as st
        return st.tuples(st.builds(lambda a, b: a + "@" + b,
                                   st.text(alphabet=LOCAL_CHARS, min_size=1, max_size=20),
                                   st.text(alphabet=DOMAIN_CHARS, min_size=1, max_size=20)))

    def sample_args(self, rng):
        local = "".join(rng.choice(LOCAL_CHARS) for _ in range(rng.randint(1, 20)))
        domain = "".join(rng.choice(DOMAIN_CHARS) for _ in range(rng.randint(1, 20)))
        return (local + "@" + domain,)


FAMILY = MaskEmail()
