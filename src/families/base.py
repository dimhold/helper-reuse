"""Interface of a helper family (CRITERIA, "Terms" and appendix).

A family is one project rule with a quirk drawn by the seed. It supplies:
the helper's source (telling or opaque name, with or without docstring), a
near decoy, an alternative implementation of the same rule (used as a
planted copy in pilot P0), the feature task in 2 wordings (spec, conv),
the reference body of the feature function, inputs for the hidden tests and
a Hypothesis strategy for comparing a new function with the helper.

Expected values of the hidden tests are not written by hand: they come from
running the reference feature function against the helper itself. The
alternative implementation is checked against the helper in P0. The spec
wording cannot be checked by code; it is read against the helper by hand.

Every method gets `p`, the params dict from `draw`. Sources are plain
strings of Python 3.10 code without imports at module level, except the
names listed in `helper_imports` (they are added to the module that holds
the helper).
"""
import random


class Family:
    key = ""             # stable id, e.g. "duration"
    rule_words = []      # words of the rule, for the telling name and lexical overlap
    rule_phrase = ""     # the rule in words, for the hint H3: "For <rule_phrase>, use ..."
    library_modules = []  # outside modules that do the core of the rule ("library" outcome)
    helper_imports = []  # import lines the helper needs, e.g. ["import math"]

    # ---- params -----------------------------------------------------------
    def draw(self, rng: random.Random) -> dict:
        """Params of one instance, including the quirk."""
        raise NotImplementedError

    def mutate(self, p: dict, rng: random.Random) -> dict:
        """Params with the quirk switched to another allowed value."""
        raise NotImplementedError

    # ---- names ------------------------------------------------------------
    def telling_name(self, rng: random.Random) -> str:
        """A telling name made of rule words, e.g. format_duration."""
        raise NotImplementedError

    def near_name(self, helper_name: str, rng: random.Random) -> str:
        """Name of the near decoy: similar to the helper's name."""
        return helper_name + "_short"

    # ---- sources ----------------------------------------------------------
    def helper_source(self, name: str, p: dict, doc: bool) -> str:
        """`def name(...)` with type annotations; docstring states rule and quirk if doc."""
        raise NotImplementedError

    def near_source(self, name: str, p: dict, doc: bool) -> str:
        """A function with a similar name and different behaviour (decoy 'near')."""
        raise NotImplementedError

    def alt_source(self, name: str, p: dict) -> str:
        """Another implementation of exactly the helper's behaviour, written differently."""
        raise NotImplementedError

    # ---- task -------------------------------------------------------------
    def feature(self, rng: random.Random, p: dict) -> dict:
        """The new function the task asks for.

        Returns a dict:
          fn       name of the new function
          sig      signature text, e.g. 'shift_line(worker: str, minutes: int) -> str'
          spec     sentence(s) stating the behaviour fully, quirk included
          conv     the same, but the rule is "the format used by the project", quirk not stated
          body     function body (indented 4 spaces) that uses HELPER as the helper's name
          cases    list of argument tuples for the hidden tests; at least 1 depends on the quirk
        """
        raise NotImplementedError

    def strategy(self):
        """Hypothesis strategy that yields argument tuples for the helper."""
        raise NotImplementedError

    def sample_args(self, rng: random.Random) -> tuple:
        """One argument tuple for the helper drawn with plain random (same domain as strategy)."""
        raise NotImplementedError
