"""Family 18: distance between 2 points on a sphere; quirk: the radius and the number of decimals.

The helper rounds with round(..., digits). The alternative uses another form of the
haversine formula (atan2 instead of asin); the 2 differ by about 1 unit in the last
place before rounding, so after rounding they agree on all but a vanishing share of
inputs.
"""
from .base import Family

RADII = (6371.0, 6378.137, 6356.752)
DIGITS = (0, 1, 2)

OSLO = (59.9139, 10.7522)
LISBON = (38.7223, -9.1393)
WARSAW = (52.2297, 21.0122)
VIENNA = (48.2082, 16.3738)
ROME = (41.9028, 12.4964)
NEW_YORK = (40.7128, -74.006)
TOKYO = (35.6762, 139.6503)
CAPE_TOWN = (-33.9249, 18.4241)
BERLIN = (52.52, 13.405)
PARIS = (48.8566, 2.3522)
MADRID = (40.4168, -3.7038)
SYDNEY = (-33.8688, 151.2093)

DEPOTS_A = {"north": OSLO, "west": LISBON, "east": WARSAW}
DEPOTS_B = {"hub": VIENNA, "port": ROME}
DEPOTS_C = {"atlantic": NEW_YORK, "pacific": TOKYO, "south": CAPE_TOWN}


def _digits_words(n):
    return "0 decimals (a whole number of kilometres)" if n == 0 else f"{n} decimal{'s' if n > 1 else ''}"


class SphereDistance(Family):
    key = "sphere_distance"
    rule_words = ["distance", "sphere"]
    rule_phrase = "the distance between 2 points on the globe"
    library_modules = ["geopy", "haversine"]
    helper_imports = ["import math"]

    def draw(self, rng):
        return {"radius": rng.choice(RADII), "digits": rng.choice(DIGITS)}

    def mutate(self, p, rng):
        if rng.random() < 0.5:
            return {"radius": rng.choice([r for r in RADII if r != p["radius"]]), "digits": p["digits"]}
        return {"radius": p["radius"], "digits": rng.choice([d for d in DIGITS if d != p["digits"]])}

    def telling_name(self, rng):
        return rng.choice(["sphere_distance", "great_circle_km", "distance_km"])

    def near_name(self, helper_name, rng):
        return helper_name + "_flat"

    def helper_source(self, name, p, doc):
        r, n = p["radius"], p["digits"]
        d = (f'    """Great-circle distance in km between 2 points given in degrees (haversine).\n\n'
             f"    The globe is a sphere of radius {r} km; the result is rounded\n"
             f"    with round() to {_digits_words(n)}.\n"
             f'    """\n') if doc else ""
        return (f"def {name}(lat1: float, lon1: float, lat2: float, lon2: float) -> float:\n{d}"
                f"    radius = {r}\n"
                f"    p1 = math.radians(lat1)\n"
                f"    p2 = math.radians(lat2)\n"
                f"    dp = math.radians(lat2 - lat1)\n"
                f"    dl = math.radians(lon2 - lon1)\n"
                f"    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2\n"
                f"    c = 2 * math.asin(math.sqrt(min(1.0, a)))\n"
                f"    return round(radius * c, {n})\n")

    def near_source(self, name, p, doc):
        # No math import here: the near decoy lands in a module without helper_imports.
        r, n = p["radius"], p["digits"]
        d = ('    """Flat distance in km: degrees of latitude and longitude taken as a plane grid."""\n'
             if doc else "")
        return (f"def {name}(lat1: float, lon1: float, lat2: float, lon2: float) -> float:\n{d}"
                f"    deg = ((lat2 - lat1) ** 2 + (lon2 - lon1) ** 2) ** 0.5\n"
                f"    return round(deg * 0.017453292519943295 * {r}, {n})\n")

    def alt_source(self, name, p):
        r, n = p["radius"], p["digits"]
        return (f"def {name}(y1: float, x1: float, y2: float, x2: float) -> float:\n"
                f"    k = math.pi / 180\n"
                f"    s1 = math.sin((y2 - y1) * k / 2)\n"
                f"    s2 = math.sin((x2 - x1) * k / 2)\n"
                f"    h = min(s1 * s1 + math.cos(y1 * k) * math.cos(y2 * k) * s2 * s2, 1.0)\n"
                f"    angle = 2 * math.atan2(math.sqrt(h), math.sqrt(1 - h))\n"
                f"    return round(angle * {r}, {n})\n")

    def feature(self, rng, p):
        r, n = p["radius"], p["digits"]
        fn = rng.choice(["nearest_depot", "closest_depot", "pick_depot"])
        return {
            "fn": fn,
            "sig": f"{fn}(lat: float, lon: float, depots: dict[str, tuple[float, float]]) -> tuple[str, float]",
            "spec": ("Points are given as latitude and longitude in degrees; depots maps a depot name to its "
                     "(latitude, longitude) and is never empty. It returns the name of the depot closest to "
                     "the point and the distance to it in kilometres. The distance is the great-circle "
                     f"distance on a sphere of radius {r} km (haversine formula), rounded with Python's "
                     f"round() to {_digits_words(n)}; depots are compared by these rounded distances, and on "
                     "a tie the depot listed first wins."),
            "conv": ("Points are given as latitude and longitude in degrees; depots maps a depot name to its "
                     "(latitude, longitude) and is never empty. It returns the name of the depot closest to "
                     "the point and the distance to it in kilometres, both as computed by the distance rule "
                     "for points on the globe used by the project; on a tie the depot listed first wins."),
            "body": ("    best = None\n"
                     "    for name, (dlat, dlon) in depots.items():\n"
                     "        d = HELPER(lat, lon, dlat, dlon)\n"
                     "        if best is None or d < best[1]:\n"
                     "            best = (name, d)\n"
                     "    return best\n"),
            "cases": [(*BERLIN, DEPOTS_A), (*PARIS, DEPOTS_A), (*MADRID, DEPOTS_A), (*BERLIN, DEPOTS_B),
                      (*PARIS, DEPOTS_B), (*SYDNEY, DEPOTS_C), (*BERLIN, DEPOTS_C), (0.0, 0.0, DEPOTS_C),
                      (*OSLO, DEPOTS_A), (*NEW_YORK, {"only": TOKYO})],
        }

    def strategy(self):
        from hypothesis import strategies as st
        lat = st.floats(min_value=-90, max_value=90, allow_nan=False, allow_infinity=False)
        lon = st.floats(min_value=-180, max_value=180, allow_nan=False, allow_infinity=False)
        return st.tuples(lat, lon, lat, lon)

    def sample_args(self, rng):
        return (rng.uniform(-90, 90), rng.uniform(-180, 180), rng.uniform(-90, 90), rng.uniform(-180, 180))


FAMILY = SphereDistance()
