"""Family 10: invoice number check digit; quirk: modulus and weights."""
from .base import Family

SCHEMES = (
    (10, (3, 1)),
    (10, (7, 3, 1)),
    (11, (2, 3, 4, 5, 6, 7)),
    (11, (1, 3, 7)),
)
BODIES = ("100234", "4711", "20260019", "555", "9876543", "31", "1000000", "48213", "70707",
          "123456789")


def _cd(digits, mod, weights):
    total = sum(int(ch) * weights[i % len(weights)] for i, ch in enumerate(reversed(digits)))
    v = (mod - total % mod) % mod
    return "X" if v == 10 else str(v)


def _wrong(c):
    return "0" if c == "X" else str((int(c) + 1) % 10)


def _x_body(mod, weights, start):
    i = start
    while _cd(str(i), mod, weights) != "X":
        i += 1
    return str(i)


def _rule_text(mod, weights):
    w = ", ".join(str(x) for x in weights)
    x = ' A check value of 10 is written as "X", other values as the digit itself.' if mod == 11 else ""
    return (f"going from the rightmost digit to the left, each digit is multiplied by the weights {w} "
            f"in turn (starting again from the first weight after the last one), the products are "
            f"added, and the check value is {mod} minus the remainder of the sum divided by {mod}, or 0 "
            f"when that remainder is 0.{x}")


class CheckDigit(Family):
    key = "check_digit"
    rule_words = ["check", "digit"]
    rule_phrase = "check digits of invoice numbers"

    def draw(self, rng):
        m, w = rng.choice(SCHEMES)
        return {"mod": m, "weights": w}

    def mutate(self, p, rng):
        m, w = rng.choice([s for s in SCHEMES if s != (p["mod"], p["weights"])])
        return {"mod": m, "weights": w}

    def telling_name(self, rng):
        return rng.choice(["check_digit", "invoice_check_digit", "compute_check_digit"])

    def near_name(self, helper_name, rng):
        return helper_name + "_simple"

    def helper_source(self, name, p, doc):
        m, w = p["mod"], p["weights"]
        d = (f'    """Check character of a string of digits, used for invoice numbers.\n\n'
             f'    Going from the rightmost digit to the left, the digits are multiplied by\n'
             f'    the weights {", ".join(str(x) for x in w)} in turn (repeating), the products are summed,\n'
             f'    and the check value is ({m} - sum % {m}) % {m}. A check value of 10 is\n'
             f'    written "X".\n    """\n') if doc else ""
        return (f"def {name}(number: str) -> str:\n{d}"
                f"    weights = {w!r}\n"
                f"    total = 0\n"
                f"    for i, ch in enumerate(reversed(number)):\n"
                f"        total += int(ch) * weights[i % len(weights)]\n"
                f"    value = ({m} - total % {m}) % {m}\n"
                f"    return \"X\" if value == 10 else str(value)\n")

    def near_source(self, name, p, doc):
        d = '    """Check character of a string of digits: the last digit of their sum."""\n' if doc else ""
        return (f"def {name}(number: str) -> str:\n{d}"
                f"    return str(sum(int(ch) for ch in number) % 10)\n")

    def alt_source(self, name, p):
        m, w = p["mod"], list(p["weights"])
        return (f"def {name}(digits: str) -> str:\n"
                f"    w = {w!r}\n"
                f"    n = len(digits)\n"
                f"    s = sum(int(digits[n - 1 - k]) * w[k % {len(w)}] for k in range(n))\n"
                f"    return \"0123456789X\"[-s % {m}]\n")

    def feature(self, rng, p):
        m, w = p["mod"], p["weights"]
        fn = rng.choice(["valid_invoice_numbers", "accepted_invoices", "checked_invoice_numbers"])
        good = [b + _cd(b, m, w) for b in BODIES]
        every = [[b + _cd(b, sm, sw) for sm, sw in SCHEMES] for b in BODIES]
        xs = [_x_body(sm, sw, 1000) + "X" for sm, sw in SCHEMES if sm == 11]
        head = "Each number is a string of digits followed by one check character. "
        tail = (" It returns the numbers whose check character is right, in the given order; "
                "a number shorter than 2 characters is never right.")
        return {
            "fn": fn,
            "sig": f"{fn}(numbers: list[str]) -> list[str]",
            "spec": head + "The check character is computed from the digits before it: " + _rule_text(m, w) + tail,
            "conv": (head + "The check character is computed from the digits before it by the invoice "
                     "check digit rule used by the project." + tail),
            "body": "    return [n for n in numbers if len(n) >= 2 and HELPER(n[:-1]) == n[-1]]\n",
            "cases": [([],), ([good[0]],), ([good[1], BODIES[1] + _wrong(good[1][-1])],),
                      (every[2],), (every[3],), (every[4],), (every[5],), (every[6] + every[7],),
                      (every[8] + ["7"],), (xs,), (every[9] + xs,),
                      ([good[3], good[4], BODIES[0] + _wrong(good[0][-1]), "5"],)],
        }

    def strategy(self):
        from hypothesis import strategies as st
        return st.tuples(st.text(alphabet="0123456789", min_size=1, max_size=14))

    def sample_args(self, rng):
        return ("".join(rng.choice("0123456789") for _ in range(rng.randint(1, 14))),)


FAMILY = CheckDigit()
