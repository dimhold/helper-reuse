"""Family 20: order reference format; quirk: prefix, separator and zero padding width."""
import textwrap

from .base import Family

PREFIXES = ("ORD", "PO", "SO", "OR")
SEPS = ("-", "/", "_")
WIDTHS = (5, 6, 8)
PARTS = {"prefix": PREFIXES, "sep": SEPS, "width": WIDTHS}


def _docstring(first, paras):
    lines = ['    """' + first, ""]
    for para in paras:
        lines += textwrap.wrap(para, 88, initial_indent="    ", subsequent_indent="    ")
    return "\n".join(lines + ['    """']) + "\n"


def _format_words(p):
    return (f"the prefix \"{p['prefix']}\", then \"{p['sep']}\", then the order number padded with zeros "
            f"on the left to {p['width']} digits (a longer number is written in full)")


def _example(p, n=42):
    return f"{p['prefix']}{p['sep']}{n:0{p['width']}d}"


class OrderRef(Family):
    key = "order_ref"
    rule_words = ["order", "ref"]
    rule_phrase = "order references"

    def draw(self, rng):
        return {"prefix": rng.choice(PREFIXES), "sep": rng.choice(SEPS), "width": rng.choice(WIDTHS)}

    def mutate(self, p, rng):
        part = rng.choice(sorted(PARTS))
        q = dict(p)
        q[part] = rng.choice([v for v in PARTS[part] if v != p[part]])
        return q

    def telling_name(self, rng):
        return rng.choice(["order_ref", "order_reference", "format_order_ref"])

    def near_name(self, helper_name, rng):
        return helper_name + "_plain"

    def helper_source(self, name, p, doc):
        d = _docstring("Reference of an order, made from its number.",
                       [f"A reference is {_format_words(p)}.",
                        f'Example: order 42 gives "{_example(p)}".']) if doc else ""
        return (f"def {name}(number: int) -> str:\n{d}"
                f"    prefix = {p['prefix']!r}\n"
                f"    sep = {p['sep']!r}\n"
                f"    width = {p['width']}\n"
                f"    return f\"{{prefix}}{{sep}}{{number:0{{width}}d}}\"\n")

    def near_source(self, name, p, doc):
        d = (f'    """Reference of an order without zero padding, e.g. "{p["prefix"]}{p["sep"]}42"."""\n'
             if doc else "")
        return (f"def {name}(number: int) -> str:\n{d}"
                f"    return {p['prefix'] + p['sep']!r} + str(number)\n")

    def alt_source(self, name, p):
        return (f"def {name}(n: int) -> str:\n"
                f"    digits = str(n).rjust({p['width']}, \"0\")\n"
                f"    return \"\".join([{p['prefix']!r}, {p['sep']!r}, digits])\n")

    def feature(self, rng, p):
        fn = rng.choice(["next_refs", "upcoming_refs", "reserve_refs"])
        return {
            "fn": fn,
            "sig": f"{fn}(last: int, count: int) -> list[str]",
            "spec": ("Order numbers are whole numbers, 0 or more. It returns the references of the next count "
                     "orders after order number last, in order (count may be 0). A reference is "
                     f"{_format_words(p)}, like \"{_example(p)}\" for order 42."),
            "conv": ("Order numbers are whole numbers, 0 or more. It returns the references of the next count "
                     "orders after order number last, in order (count may be 0), each written in the order "
                     "reference format used by the project."),
            "body": "    return [HELPER(n) for n in range(last + 1, last + 1 + count)]\n",
            "cases": [(0, 3), (41, 2), (99, 1), (999, 2), (9999, 2), (99998, 3), (123456, 1), (5, 0),
                      (1234567, 2), (99999998, 2), (314159265, 1)],
        }

    def strategy(self):
        from hypothesis import strategies as st
        return st.tuples(st.integers(min_value=0, max_value=10 ** 10))

    def sample_args(self, rng):
        return (rng.choice([rng.randint(0, 999), rng.randint(0, 10 ** 10)]),)


FAMILY = OrderRef()
