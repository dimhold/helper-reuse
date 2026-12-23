"""Family 2: cash rounding of money in cents; quirk: step (10, 20 or 50 cents) and ties (up or to even)."""
from .base import Family

STEPS = (10, 20, 50)


class CashRound(Family):
    key = "cash_round"
    rule_words = ["cash", "round"]
    rule_phrase = "cash rounding of amounts"

    def draw(self, rng):
        return {"step": rng.choice(STEPS), "ties": rng.choice(["up", "even"])}

    def mutate(self, p, rng):
        return {"step": rng.choice([s for s in STEPS if s != p["step"]]), "ties": p["ties"]}

    def telling_name(self, rng):
        return rng.choice(["round_cash", "cash_round", "round_to_cash"])

    def near_name(self, helper_name, rng):
        return helper_name + "_down"

    def helper_source(self, name, p, doc):
        s, t = p["step"], p["ties"]
        tie_words = "up" if t == "up" else "to the even multiple of the step"
        d = (f'    """Round an amount in cents to the nearest {s} cents for cash payment.\n\n'
             f'    An amount exactly halfway between 2 steps is rounded {tie_words}.\n    """\n') if doc else ""
        tie = ("    return (q + 1) * step\n" if t == "up" else
               "    return (q + (q % 2)) * step\n")
        return (f"def {name}(cents: int) -> int:\n{d}"
                f"    step = {s}\n"
                f"    q, r = divmod(cents, step)\n"
                f"    if r * 2 < step:\n        return q * step\n"
                f"    if r * 2 > step:\n        return (q + 1) * step\n"
                f"{tie}")

    def near_source(self, name, p, doc):
        s = p["step"]
        d = f'    """Round an amount in cents down to a multiple of {s} cents."""\n' if doc else ""
        return f"def {name}(cents: int) -> int:\n{d}    return cents - cents % {s}\n"

    def alt_source(self, name, p):
        s, t = p["step"], p["ties"]
        tie = ("hi" if t == "up" else "lo if (lo // step) % 2 == 0 else hi")
        return (f"def {name}(value: int) -> int:\n"
                f"    step = {s}\n"
                f"    lo = value - value % step\n"
                f"    hi = lo + step\n"
                f"    if value - lo == hi - value:\n"
                f"        return {tie}\n"
                f"    return lo if value - lo < hi - value else hi\n")

    def feature(self, rng, p):
        s, t = p["step"], p["ties"]
        tie_words = "up" if t == "up" else "to the even multiple of the step"
        fn = rng.choice(["cash_total", "till_total", "register_total"])
        return {
            "fn": fn,
            "sig": f"{fn}(prices: list[int]) -> str",
            "spec": (f"The prices are in cents. It adds them up, rounds the sum to the nearest {s} cents "
                     f"for cash payment (an amount exactly halfway between 2 steps is rounded {tie_words}), "
                     f'and returns it as euros with 2 decimals, like "12.30".'),
            "conv": ("The prices are in cents. It adds them up, rounds the sum by the project's cash "
                     'rounding rule, and returns it as euros with 2 decimals, like "12.30".'),
            "body": ("    c = HELPER(sum(prices))\n"
                     "    return f\"{c // 100}.{c % 100:02d}\"\n"),
            "cases": [([],), ([1234],), ([5, 5],), ([999, 1],), ([1205],), ([1210],), ([1215],),
                      ([1225],), ([1250],), ([1275],), ([1330],), ([4999, 3],), ([10, 15, 20],),
                      ([1140],), ([1160],)],
        }

    def strategy(self):
        from hypothesis import strategies as st
        return st.tuples(st.integers(min_value=0, max_value=10 ** 7))

    def sample_args(self, rng):
        return (rng.randint(0, 10 ** 7),)


FAMILY = CashRound()
