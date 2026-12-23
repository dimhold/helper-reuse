"""Family 1: duration text like `2d 3h 15m`; quirk: hours in a work day (6 to 9)."""
from .base import Family


class Duration(Family):
    key = "duration"
    rule_words = ["duration"]
    rule_phrase = "durations"

    def draw(self, rng):
        return {"day_hours": rng.choice([6, 7, 8, 9])}

    def mutate(self, p, rng):
        return {"day_hours": rng.choice([h for h in (6, 7, 8, 9) if h != p["day_hours"]])}

    def telling_name(self, rng):
        return rng.choice(["format_duration", "duration_text", "render_duration"])

    def near_name(self, helper_name, rng):
        return helper_name + "_clock"

    def helper_source(self, name, p, doc):
        h = p["day_hours"]
        d = (f'    """Write a number of minutes as days, hours and minutes, e.g. "1d 2h 5m".\n\n'
             f'    A day counts as {h} working hours. Parts that are zero are left out;\n'
             f'    zero minutes gives "0m".\n    """\n') if doc else ""
        return (f"def {name}(minutes: int) -> str:\n{d}"
                f"    day = {h} * 60\n"
                f"    days, rest = divmod(minutes, day)\n"
                f"    hours, mins = divmod(rest, 60)\n"
                f"    parts = []\n"
                f"    if days:\n        parts.append(f\"{{days}}d\")\n"
                f"    if hours:\n        parts.append(f\"{{hours}}h\")\n"
                f"    if mins or not parts:\n        parts.append(f\"{{mins}}m\")\n"
                f"    return \" \".join(parts)\n")

    def near_source(self, name, p, doc):
        d = '    """Write a number of minutes as hours and minutes on a clock, e.g. "26:05"."""\n' if doc else ""
        return (f"def {name}(minutes: int) -> str:\n{d}"
                f"    hours, mins = divmod(minutes, 60)\n"
                f"    return f\"{{hours}}:{{mins:02d}}\"\n")

    def alt_source(self, name, p):
        h = p["day_hours"]
        return (f"def {name}(total: int) -> str:\n"
                f"    out = \"\"\n"
                f"    for size, mark in (({h} * 60, \"d\"), (60, \"h\")):\n"
                f"        n = total // size\n"
                f"        total -= n * size\n"
                f"        if n > 0:\n"
                f"            out += str(n) + mark + \" \"\n"
                f"    if total > 0 or out == \"\":\n"
                f"        out += str(total) + \"m\"\n"
                f"    return out.strip()\n")

    def feature(self, rng, p):
        h = p["day_hours"]
        fn = rng.choice(["shift_line", "worklog_line", "timesheet_entry"])
        return {
            "fn": fn,
            "sig": f"{fn}(worker: str, minutes: int) -> str",
            "spec": (f'It returns the worker name, a colon and a space, then the time worked written as '
                     f'days, hours and minutes, like "Ann: 1d 2h 5m". A day counts as {h} working hours. '
                     f'Parts that are zero are left out, and zero minutes is written "0m".'),
            "conv": ('It returns the worker name, a colon and a space, then the time worked written in the '
                     'duration format used by the project, like "Ann: <duration>".'),
            "body": "    return f\"{worker}: {HELPER(minutes)}\"\n",
            "cases": [("Ann", 0), ("Bo", 45), ("Cy", 60), ("Di", 125), ("Ed", h * 60),
                      ("Flo", h * 60 + 5), ("Gus", 3 * h * 60 + 2 * 60 + 7), ("Hal", 600), ("Ivy", 2000)],
        }

    def strategy(self):
        from hypothesis import strategies as st
        return st.tuples(st.integers(min_value=0, max_value=20000))

    def sample_args(self, rng):
        return (rng.randint(0, 20000),)


FAMILY = Duration()
