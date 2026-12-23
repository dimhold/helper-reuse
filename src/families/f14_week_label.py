"""Family 14: week label of a date (datetime.date); quirk: week start day and label format."""
import datetime

from .base import Family

STARTS = (0, 6, 5)
DAY_NAMES = {0: "Monday", 6: "Sunday", 5: "Saturday"}
FORMATS = ("of", "range", "dotted")
LO = datetime.date(1900, 1, 8).toordinal()
HI = datetime.date(2100, 12, 24).toordinal()
D = datetime.date


def _start(day, s):
    return day - datetime.timedelta(days=(day.weekday() - s) % 7)


def _label(day, p):
    st = _start(day, p["start"])
    if p["fmt"] == "of":
        return "Week of " + st.isoformat()
    if p["fmt"] == "range":
        return st.isoformat() + " to " + (st + datetime.timedelta(days=6)).isoformat()
    return f"Week {st:%d.%m.%Y}"


def _fmt_words(p):
    ex = _label(D(2026, 3, 4), p)
    if p["fmt"] == "of":
        return f'"Week of " followed by the first day of the week as YYYY-MM-DD, like "{ex}"'
    if p["fmt"] == "range":
        return (f'the first and the last day of the week, each as YYYY-MM-DD, joined by " to ", '
                f'like "{ex}"')
    return f'"Week " followed by the first day of the week as DD.MM.YYYY, like "{ex}"'


class WeekLabel(Family):
    key = "week_label"
    rule_words = ["week", "label"]
    rule_phrase = "week labels of dates"
    helper_imports = ["import datetime"]

    def draw(self, rng):
        return {"start": rng.choice(STARTS), "fmt": rng.choice(FORMATS)}

    def mutate(self, p, rng):
        if rng.random() < 0.5:
            return {"start": rng.choice([s for s in STARTS if s != p["start"]]), "fmt": p["fmt"]}
        return {"start": p["start"], "fmt": rng.choice([f for f in FORMATS if f != p["fmt"]])}

    def telling_name(self, rng):
        return rng.choice(["week_label", "label_week", "week_label_of"])

    def near_name(self, helper_name, rng):
        return helper_name + "_iso"

    def helper_source(self, name, p, doc):
        s, f = p["start"], p["fmt"]
        d = (f'    """Label of the week that contains a date.\n\n'
             f'    Weeks start on {DAY_NAMES[s]}. The label is {_fmt_words(p)}.\n    """\n') if doc else ""
        ret = {"of": "    return \"Week of \" + start.isoformat()\n",
               "range": ("    end = start + datetime.timedelta(days=6)\n"
                         "    return start.isoformat() + \" to \" + end.isoformat()\n"),
               "dotted": "    return f\"Week {start:%d.%m.%Y}\"\n"}[f]
        return (f"def {name}(day: datetime.date) -> str:\n{d}"
                f"    start = day - datetime.timedelta(days=(day.weekday() - {s}) % 7)\n"
                f"{ret}")

    def near_source(self, name, p, doc):
        d = '    """ISO week of a date, like "2026-W10"."""\n' if doc else ""
        return (f"def {name}(day: datetime.date) -> str:\n{d}"
                f"    year, week, _ = day.isocalendar()\n"
                f"    return f\"{{year}}-W{{week:02d}}\"\n")

    def alt_source(self, name, p):
        s, f = p["start"], p["fmt"]
        iso = "{0.year:04d}-{0.month:02d}-{0.day:02d}"
        ret = {"of": f"    return \"Week of \" + \"{iso}\".format(first)\n",
               "range": ("    last = datetime.date.fromordinal(first.toordinal() + 6)\n"
                         f"    return \"{iso}\".format(first) + \" to \" + \"{iso}\".format(last)\n"),
               "dotted": "    return \"Week {0.day:02d}.{0.month:02d}.{0.year:04d}\".format(first)\n"}[f]
        return (f"def {name}(d: datetime.date) -> str:\n"
                f"    n = d.toordinal()\n"
                f"    first = datetime.date.fromordinal(n - (n + {6 - s}) % 7)\n"
                f"{ret}")

    def feature(self, rng, p):
        fn = rng.choice(["visits_per_week", "bookings_per_week", "orders_per_week"])
        head = ("It counts the dates in each week and returns a dict that maps the label of each week that "
                "has at least one date to the number of dates in that week.")
        return {
            "fn": fn,
            "sig": f"{fn}(days: list[datetime.date]) -> dict[str, int]",
            "spec": head + f" Weeks start on {DAY_NAMES[p['start']]}. The label of a week is {_fmt_words(p)}.",
            "conv": head + " Weeks and their labels follow the week label format used by the project.",
            "body": ("    out: dict[str, int] = {}\n"
                     "    for d in days:\n"
                     "        k = HELPER(d)\n"
                     "        out[k] = out.get(k, 0) + 1\n"
                     "    return out\n"),
            "cases": [([],), ([D(2026, 3, 4)],), ([D(2026, 3, 1), D(2026, 3, 2)],),
                      ([D(2026, 3, 7), D(2026, 3, 8), D(2026, 3, 9)],),
                      ([D(2025, 12, 31), D(2026, 1, 1), D(2026, 1, 4), D(2026, 1, 5)],),
                      ([D(2026, 2, 28), D(2026, 2, 28), D(2026, 3, 1)],), ([D(2024, 2, 29)],),
                      ([D(2026, 6, 13), D(2026, 6, 14), D(2026, 6, 15), D(2026, 6, 20), D(2026, 6, 21)],),
                      ([D(2027, 1, 2), D(2027, 1, 3)],), ([D(2026, 11, 1)],)],
        }

    def strategy(self):
        from hypothesis import strategies as st
        return st.tuples(st.dates(min_value=D.fromordinal(LO), max_value=D.fromordinal(HI)))

    def sample_args(self, rng):
        return (D.fromordinal(rng.randint(LO, HI)),)


FAMILY = WeekLabel()
