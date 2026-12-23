"""Family 13: temperature conversion (whole degrees Celsius to Fahrenheit); quirk: rounding step.

Inputs are whole degrees, so F * 4 = (36 C + 640) / 5 is never a tie at any of the
steps 0.25, 0.5, 1 and float error cannot move a result across a rounding edge.
"""
from .base import Family

STEPS = (0.25, 0.5, 1.0)
WORDS = {0.25: "0.25 degree", 0.5: "0.5 degree", 1.0: "whole degree"}
HUNDREDTHS = {0.25: 25, 0.5: 50, 1.0: 100}


class Temperature(Family):
    key = "temperature"
    rule_words = ["fahrenheit"]
    rule_phrase = "converting Celsius to Fahrenheit"

    def draw(self, rng):
        return {"step": rng.choice(STEPS)}

    def mutate(self, p, rng):
        return {"step": rng.choice([s for s in STEPS if s != p["step"]])}

    def telling_name(self, rng):
        return rng.choice(["to_fahrenheit", "celsius_to_fahrenheit", "fahrenheit_of"])

    def near_name(self, helper_name, rng):
        return helper_name + "_exact"

    def helper_source(self, name, p, doc):
        s = p["step"]
        d = (f'    """Convert whole degrees Celsius to Fahrenheit (F = C * 9 / 5 + 32).\n\n'
             f'    The result is rounded to the nearest {WORDS[s]}.\n    """\n') if doc else ""
        return (f"def {name}(celsius: int) -> float:\n{d}"
                f"    step = {s!r}\n"
                f"    return round((celsius * 9 / 5 + 32) / step) * step\n")

    def near_source(self, name, p, doc):
        d = '    """Convert degrees Celsius to Fahrenheit (F = C * 9 / 5 + 32), not rounded."""\n' if doc else ""
        return f"def {name}(celsius: int) -> float:\n{d}    return celsius * 9 / 5 + 32\n"

    def alt_source(self, name, p):
        u = HUNDREDTHS[p["step"]]
        return (f"def {name}(c: int) -> float:\n"
                f"    hundredths = c * 180 + 3200\n"
                f"    unit = {u}\n"
                f"    q, r = divmod(hundredths, unit)\n"
                f"    if 2 * r > unit:\n"
                f"        q += 1\n"
                f"    return q * unit / 100\n")

    def feature(self, rng, p):
        s = p["step"]
        fn = rng.choice(["forecast_line", "readings_line", "weather_line"])
        tail = (' It returns the city, a colon and a space, then the converted readings in the given '
                'order separated by a comma and a space; with no readings it returns the city followed '
                'by ": no data".')
        return {
            "fn": fn,
            "sig": f"{fn}(city: str, readings: list[int]) -> str",
            "spec": ("Each reading is a whole number of degrees Celsius. It is converted to Fahrenheit "
                     f"(F = C * 9 / 5 + 32), rounded to the nearest {WORDS[s]}, and written with 2 decimals "
                     'followed by "F", like "50.00F".' + tail),
            "conv": ("Each reading is a whole number of degrees Celsius. It is converted to Fahrenheit by the "
                     'temperature conversion used by the project and written with 2 decimals followed by "F", '
                     'like "50.00F".' + tail),
            "body": ("    if not readings:\n"
                     "        return f\"{city}: no data\"\n"
                     "    return f\"{city}: \" + \", \".join(f\"{HELPER(c):.2f}F\" for c in readings)\n"),
            "cases": [("Oslo", [0, 1, 2]), ("Rome", [21, 25]), ("Cairo", [37]), ("Nome", [-3, -17, -40]),
                      ("Lima", []), ("Kyiv", [3, 4, 6, 7]), ("Quito", [13, 14]), ("Perth", [33, 38, 41]),
                      ("Riga", [-1, 8]), ("Baku", [100]), ("Yakutsk", [-52, -49])],
        }

    def strategy(self):
        from hypothesis import strategies as st
        return st.tuples(st.integers(min_value=-100, max_value=300))

    def sample_args(self, rng):
        return (rng.randint(-100, 300),)


FAMILY = Temperature()
