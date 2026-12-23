"""Family 19: grade letter from a score of 0 to 100; quirk: the cut points of A, B, C and D."""
from .base import Family

CUT_SETS = [(90, 80, 70, 60), (93, 85, 77, 70), (85, 70, 55, 40), (88, 76, 64, 50)]
LETTERS = "ABCD"


def _cuts_words(cuts):
    a, b, c, d = cuts
    return (f"{a} or more is A, {b} to {a - 1} is B, {c} to {b - 1} is C, {d} to {c - 1} is D, "
            f"and below {d} is F")


def _letter(cuts, score):
    for letter, cut in zip(LETTERS, cuts):
        if score >= cut:
            return letter
    return "F"


class Grade(Family):
    key = "grade"
    rule_words = ["grade", "letter"]
    rule_phrase = "grade letters of scores"

    def draw(self, rng):
        return {"cuts": rng.choice(CUT_SETS)}

    def mutate(self, p, rng):
        return {"cuts": rng.choice([c for c in CUT_SETS if c != p["cuts"]])}

    def telling_name(self, rng):
        return rng.choice(["grade_letter", "letter_grade", "score_to_grade"])

    def near_name(self, helper_name, rng):
        return helper_name + "_strict"

    def helper_source(self, name, p, doc):
        cuts = p["cuts"]
        d = (f'    """Grade letter for a whole score from 0 to 100.\n\n'
             f"    Cut points: {_cuts_words(cuts)}.\n"
             f'    """\n') if doc else ""
        lines = [f"def {name}(score: int) -> str:\n{d}"]
        for letter, cut in zip(LETTERS, cuts):
            lines.append(f"    if score >= {cut}:\n        return \"{letter}\"\n")
        lines.append("    return \"F\"\n")
        return "".join(lines)

    def near_source(self, name, p, doc):
        cuts = p["cuts"]
        d = ('    """Grade letter for a score; a score must be above a cut point to reach its letter."""\n'
             if doc else "")
        lines = [f"def {name}(score: int) -> str:\n{d}"]
        for letter, cut in zip(LETTERS, cuts):
            lines.append(f"    if score > {cut}:\n        return \"{letter}\"\n")
        lines.append("    return \"F\"\n")
        return "".join(lines)

    def alt_source(self, name, p):
        cuts = sorted(p["cuts"])
        return (f"def {name}(points: int) -> str:\n"
                f"    passed = 0\n"
                f"    for edge in {tuple(cuts)!r}:\n"
                f"        if points >= edge:\n"
                f"            passed += 1\n"
                f"    return \"FDCBA\"[passed]\n")

    def feature(self, rng, p):
        cuts = p["cuts"]
        fn = rng.choice(["class_report", "grade_sheet", "results_list"])
        edge = {}
        for i, c in enumerate(cuts):
            edge[f"S{i}a"] = c
            edge[f"S{i}b"] = c - 1
        return {
            "fn": fn,
            "sig": f"{fn}(scores: dict[str, int]) -> list[str]",
            "spec": ("Scores are whole numbers from 0 to 100, keyed by student name. It returns one line per "
                     "student, sorted by name, each written as the name, a colon and a space, the score, "
                     f"a space and the grade letter in brackets, like \"Ann: 87 ({_letter(cuts, 87)})\". "
                     "The grade letter of a "
                     f"score is: {_cuts_words(cuts)}."),
            "conv": ("Scores are whole numbers from 0 to 100, keyed by student name. It returns one line per "
                     "student, sorted by name, each written as the name, a colon and a space, the score, "
                     "a space and the grade letter in brackets, like \"Ann: 87 (<letter>)\", with the letter "
                     "given by the grading scale used by the project."),
            "body": ("    return [f\"{name}: {score} ({HELPER(score)})\" "
                     "for name, score in sorted(scores.items())]\n"),
            "cases": [({},), ({"Ann": 100},), ({"Bo": 0, "Cy": 39},), ({"Di": 95, "Ed": 87, "Flo": 72},),
                      ({"Gus": 64, "Hal": 58, "Ivy": 50},), ({"Jo": 91, "Kim": 79, "Lu": 69},),
                      ({"Max": 84, "Ned": 76, "Ola": 45},), (edge,),
                      ({"Pia": cuts[0], "Quin": cuts[3] - 1},), ({"Rae": cuts[1], "Sol": cuts[2]},)],
        }

    def strategy(self):
        from hypothesis import strategies as st
        return st.tuples(st.integers(min_value=0, max_value=100))

    def sample_args(self, rng):
        return (rng.randint(0, 100),)


FAMILY = Grade()
