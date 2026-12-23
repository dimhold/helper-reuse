"""Family 17: income tax by brackets; quirk: the bracket edges and rates (one of 4 schedules).

Income is in whole euros and rates are whole percents, so the tax in cents is
an exact integer (income part x percent) and no floating point is involved.
"""
import textwrap

from .base import Family

# Each schedule: list of (upper edge in euros or None for the top bracket, rate in percent).
SCHEDULES = [
    [(10000, 0), (30000, 20), (None, 40)],
    [(12000, 0), (40000, 25), (None, 45)],
    [(8000, 10), (25000, 22), (None, 35)],
    [(15000, 0), (50000, 18), (90000, 30), (None, 42)],
]


def _docstring(first, paras):
    lines = ['    """' + first, ""]
    for para in paras:
        lines += textwrap.wrap(para, 88, initial_indent="    ", subsequent_indent="    ")
    return "\n".join(lines + ['    """']) + "\n"


def _schedule_words(br):
    parts, lo = [], 0
    for upper, rate in br:
        if upper is None:
            parts.append(f"the part above {lo} at {rate}%")
        elif lo == 0:
            parts.append(f"the part up to {upper} at {rate}%")
        else:
            parts.append(f"the part from {lo} to {upper} at {rate}%")
        lo = upper
    return ", ".join(parts[:-1]) + ", and " + parts[-1]


def _tax_cents(br, income):
    tax, lo = 0, 0
    for upper, rate in br:
        if upper is None or income <= upper:
            return tax + (income - lo) * rate
        tax += (upper - lo) * rate
        lo = upper
    return tax


def _money(cents):
    return f"{cents // 100}.{cents % 100:02d}"


def _edges(br):
    return [u for u, _ in br if u is not None]


class Tax(Family):
    key = "tax"
    rule_words = ["income", "tax"]
    rule_phrase = "income tax by brackets"

    def draw(self, rng):
        return {"schedule": rng.randrange(len(SCHEDULES))}

    def mutate(self, p, rng):
        return {"schedule": rng.choice([i for i in range(len(SCHEDULES)) if i != p["schedule"]])}

    def telling_name(self, rng):
        return rng.choice(["income_tax", "bracket_tax", "tax_for_income"])

    def near_name(self, helper_name, rng):
        return helper_name + "_flat"

    def helper_source(self, name, p, doc):
        br = SCHEDULES[p["schedule"]]
        d = _docstring("Income tax in cents for a yearly income in whole euros, charged by brackets.",
                       ["Each rate applies only to the part of the income inside its bracket: "
                        f"{_schedule_words(br)}."]) if doc else ""
        return (f"def {name}(income: int) -> int:\n{d}"
                f"    brackets = {br!r}\n"
                f"    tax = 0\n"
                f"    lower = 0\n"
                f"    for upper, rate in brackets:\n"
                f"        if upper is None or income <= upper:\n"
                f"            return tax + (income - lower) * rate\n"
                f"        tax += (upper - lower) * rate\n"
                f"        lower = upper\n"
                f"    return tax\n")

    def near_source(self, name, p, doc):
        br = SCHEDULES[p["schedule"]]
        levels = ", ".join(f"up to {u}: {r}%" if u is not None else f"above: {r}%" for u, r in br)
        d = _docstring("Tax in cents: the whole income is taxed at the rate of the bracket it falls in.",
                       [f"Rates by income: {levels}."]) if doc else ""
        return (f"def {name}(income: int) -> int:\n{d}"
                f"    for upper, rate in {br!r}:\n"
                f"        if upper is None or income <= upper:\n"
                f"            return income * rate\n"
                f"    return 0\n")

    def alt_source(self, name, p):
        br = SCHEDULES[p["schedule"]]
        steps, lo, prev = [], 0, 0
        for upper, rate in br:
            steps.append((lo, rate - prev))
            prev = rate
            lo = upper
        return (f"def {name}(amount: int) -> int:\n"
                f"    total = 0\n"
                f"    for start, extra in reversed({steps!r}):\n"
                f"        if amount > start:\n"
                f"            total += (amount - start) * extra\n"
                f"    return total\n")

    def feature(self, rng, p):
        br = SCHEDULES[p["schedule"]]
        fn = rng.choice(["tax_summary", "payroll_line", "salary_summary"])
        incomes = [0, 5000, 12345, 31999, 75000, 120000, 250000]
        for e in _edges(br):
            incomes += [e, e + 1234]
        incomes = sorted(set(incomes))
        ex = _tax_cents(br, 20000)
        names = ["Ann", "Bo", "Cy", "Di", "Ed", "Flo", "Gus", "Hal", "Ivy", "Jo", "Kim", "Lu", "Max", "Ned"]
        return {
            "fn": fn,
            "sig": f"{fn}(name: str, income: int) -> str",
            "spec": ("The income is a whole number of euros for one year. It returns the name, a colon and a "
                     "space, then \"tax \" and the income tax, a comma and a space, then \"net \" and the "
                     "income minus the tax, both in euros with 2 decimals, like "
                     f"\"Ann: tax {_money(ex)}, net {_money(2000000 - ex)}\" for an income of 20000. "
                     "The tax is charged by brackets, each rate applying "
                     f"only to the part of the income inside its bracket: {_schedule_words(br)}."),
            "conv": ("The income is a whole number of euros for one year. It returns the name, a colon and a "
                     "space, then \"tax \" and the income tax, a comma and a space, then \"net \" and the "
                     "income minus the tax, both in euros with 2 decimals, like "
                     "\"Ann: tax <tax>, net <net>\". The tax is computed by the income tax brackets "
                     "used by the project."),
            "body": ("    t = HELPER(income)\n"
                     "    n = income * 100 - t\n"
                     "    return f\"{name}: tax {t // 100}.{t % 100:02d}, net {n // 100}.{n % 100:02d}\"\n"),
            "cases": [(nm, inc) for nm, inc in zip(names, incomes)],
        }

    def strategy(self):
        from hypothesis import strategies as st
        return st.tuples(st.integers(min_value=0, max_value=10 ** 6))

    def sample_args(self, rng):
        return (rng.randint(0, 10 ** 6),)


FAMILY = Tax()
