"""Family 5: adding business days to a date; quirk: weekend days and 2 fixed holidays."""
import datetime

from .base import Family

WEEKENDS = ((5, 6), (4, 5), (6,), (5,))
DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December"]
HOLIDAY_POOL = ((1, 1), (1, 7), (3, 8), (5, 1), (5, 9), (6, 24), (7, 3), (8, 15), (10, 3),
                (11, 7), (12, 25), (12, 26))
LOW = datetime.date(2000, 1, 1)
HIGH = datetime.date(2099, 12, 31)


def _weekend_words(p):
    names = [DAY_NAMES[d] + "s" for d in p["weekend"]]
    return " and ".join(names)


def _holiday_words(p):
    return " and ".join(f"{d} {MONTHS[m - 1]}" for m, d in p["holidays"])


def _literals(p):
    weekend = "{" + ", ".join(str(d) for d in p["weekend"]) + "}"
    holidays = "{" + ", ".join(f"({m}, {d})" for m, d in p["holidays"]) + "}"
    return weekend, holidays


class BusinessDays(Family):
    key = "business_days"
    rule_words = ["business", "days"]
    rule_phrase = "adding business days to a date"
    helper_imports = ["import datetime"]

    def draw(self, rng):
        hol = sorted(rng.sample(HOLIDAY_POOL, 2))
        return {"weekend": list(rng.choice(WEEKENDS)), "holidays": [list(h) for h in hol]}

    def mutate(self, p, rng):
        other = [w for w in WEEKENDS if list(w) != list(p["weekend"])]
        return {"weekend": list(rng.choice(other)), "holidays": [list(h) for h in p["holidays"]]}

    def telling_name(self, rng):
        return rng.choice(["add_business_days", "business_days_after", "shift_business_days"])

    def near_name(self, helper_name, rng):
        return helper_name + "_calendar"

    def helper_source(self, name, p, doc):
        weekend, holidays = _literals(p)
        d = (f'    """Return the date that is a given number of business days after start.\n\n'
             f"    Business days are all days except {_weekend_words(p)} and except the\n"
             f"    holidays {_holiday_words(p)} of every year. Counting starts with the\n"
             f"    day after start; 0 days gives start itself.\n"
             f'    """\n') if doc else ""
        return (f"def {name}(start: datetime.date, days: int) -> datetime.date:\n{d}"
                f"    weekend = {weekend}\n"
                f"    holidays = {holidays}\n"
                f"    current = start\n"
                f"    left = days\n"
                f"    while left > 0:\n"
                f"        current += datetime.timedelta(days=1)\n"
                f"        if current.weekday() in weekend or (current.month, current.day) in holidays:\n"
                f"            continue\n"
                f"        left -= 1\n"
                f"    return current\n")

    def near_source(self, name, p, doc):
        weekend, holidays = _literals(p)
        d = ('    """Add calendar days to start, then move on to the next business day if needed."""\n'
             if doc else "")
        return (f"def {name}(start: datetime.date, days: int) -> datetime.date:\n{d}"
                f"    current = start + datetime.timedelta(days=days)\n"
                f"    while current.weekday() in {weekend} or (current.month, current.day) in {holidays}:\n"
                f"        current += datetime.timedelta(days=1)\n"
                f"    return current\n")

    def alt_source(self, name, p):
        iso_off = tuple(sorted(d + 1 for d in p["weekend"]))
        fixed = tuple((m, d) for m, d in p["holidays"])
        return (f"def {name}(day: datetime.date, n: int) -> datetime.date:\n"
                f"    off = {iso_off!r}\n"
                f"    fixed = {fixed!r}\n"
                f"    step = datetime.timedelta(1)\n"
                f"    done = 0\n"
                f"    while done < n:\n"
                f"        day = day + step\n"
                f"        if day.isoweekday() not in off and (day.month, day.day) not in fixed:\n"
                f"            done += 1\n"
                f"    return day\n")

    def feature(self, rng, p):
        fn = rng.choice(["due_date", "delivery_date", "payment_deadline"])
        cases = []
        for m, d in p["holidays"]:
            years = [y for y in range(2026, 2040) if datetime.date(y, m, d).weekday() not in p["weekend"]]
            for y, back, term in ((years[0], 1, 1), (years[1], 2, 3)):
                start = datetime.date(y, m, d) - datetime.timedelta(days=back)
                cases.append((start.isoformat(), term))
        cases += [("2026-03-06", 0), ("2026-03-06", 1), ("2026-03-07", 1), ("2026-03-02", 5),
                  ("2026-03-02", 10), ("2026-12-20", 15), ("2027-06-30", 30)]
        return {
            "fn": fn,
            "sig": f"{fn}(issued: str, term: int) -> str",
            "spec": ('The date issued is written as "YYYY-MM-DD". It returns, in the same form, the date '
                     f"that is term business days after issued. Business days are all days except "
                     f"{_weekend_words(p)} and except {_holiday_words(p)} of every year. Counting starts "
                     "with the day after issued, so a term of 1 gives the next business day, and a term "
                     "of 0 gives issued itself, even if it is not a business day."),
            "conv": ('The date issued is written as "YYYY-MM-DD". It returns, in the same form, the date '
                     "that is term business days after issued, with business days counted by the "
                     "business day calendar used by the project."),
            "body": ("    import datetime\n"
                     "    start = datetime.date.fromisoformat(issued)\n"
                     "    return HELPER(start, term).isoformat()\n"),
            "cases": cases,
        }

    def strategy(self):
        from hypothesis import strategies as st
        return st.tuples(st.dates(min_value=LOW, max_value=HIGH), st.integers(min_value=0, max_value=400))

    def sample_args(self, rng):
        day = datetime.date.fromordinal(rng.randint(LOW.toordinal(), HIGH.toordinal()))
        return (day, rng.randint(0, 400))


FAMILY = BusinessDays()
