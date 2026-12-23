"""Family 8: version comparison; quirk: how a pre-release tag orders against a release."""
import textwrap

from .base import Family

MODES = ("before", "after", "ignored")
TAG_CHARS = "abcdefghijklmnopqrstuvwxyz0123456789"
COMMON_TAGS = ("alpha1", "beta1", "beta2", "rc1", "rc2", "rc10", "dev")


def _tag_rule(p):
    if p["mode"] == "ignored":
        return 'The tag after "-" is ignored when comparing, so "1.2.3-rc1" and "1.2.3" are equal.'
    rel = "comes before" if p["mode"] == "before" else "comes after"
    return (f'When the numbers are equal, a version with a tag {rel} the same version without one '
            f'(so "1.2.3-rc1" {rel} "1.2.3"), and 2 tags are compared as plain text, character by '
            f'character, so "beta2" comes before "rc1".')


def _version(nums, tag):
    return ".".join(str(n) for n in nums) + ("-" + tag if tag else "")


def _pair(na, ta, nb, tb, same, pad):
    if same:
        nb = list(na) + [0] * pad
    return (_version(na, ta), _version(nb, tb))


class VersionCmp(Family):
    key = "version_cmp"
    rule_words = ["version", "compare"]
    rule_phrase = "comparing version numbers"

    def draw(self, rng):
        return {"mode": rng.choice(MODES)}

    def mutate(self, p, rng):
        return {"mode": rng.choice([m for m in MODES if m != p["mode"]])}

    def telling_name(self, rng):
        return rng.choice(["compare_versions", "version_cmp", "cmp_version"])

    def near_name(self, helper_name, rng):
        return helper_name + "_text"

    def helper_source(self, name, p, doc):
        mode = p["mode"]
        text = textwrap.fill("Versions look like \"1.2.3\" or \"1.2.3-rc1\". Numbers are compared one by one "
                             "as integers; a missing number counts as 0. " + _tag_rule(p), 76,
                             initial_indent="    ", subsequent_indent="    ")
        d = (f'    """Compare versions a and b: -1 if a is older, 0 if equal, 1 if newer.\n\n'
             f'{text}\n    """\n') if doc else ""
        head = (f"def {name}(a: str, b: str) -> int:\n{d}"
                f"    core_a, _, tag_a = a.partition(\"-\")\n"
                f"    core_b, _, tag_b = b.partition(\"-\")\n"
                f"    nums_a = [int(x) for x in core_a.split(\".\")]\n"
                f"    nums_b = [int(x) for x in core_b.split(\".\")]\n"
                f"    size = max(len(nums_a), len(nums_b))\n"
                f"    nums_a += [0] * (size - len(nums_a))\n"
                f"    nums_b += [0] * (size - len(nums_b))\n"
                f"    if nums_a != nums_b:\n"
                f"        return -1 if nums_a < nums_b else 1\n")
        if mode == "ignored":
            return head + "    return 0\n"
        no_a, no_b = ("1", "-1") if mode == "before" else ("-1", "1")
        return head + (f"    if tag_a == tag_b:\n        return 0\n"
                       f"    if not tag_a:\n        return {no_a}\n"
                       f"    if not tag_b:\n        return {no_b}\n"
                       f"    return -1 if tag_a < tag_b else 1\n")

    def near_source(self, name, p, doc):
        d = '    """Compare 2 version strings as plain text: -1, 0 or 1."""\n' if doc else ""
        return (f"def {name}(a: str, b: str) -> int:\n{d}"
                f"    return (a > b) - (a < b)\n")

    def alt_source(self, name, p):
        mode = p["mode"]
        if mode == "ignored":
            tag_key = "()"
        elif mode == "before":
            tag_key = "(0, tag) if tag else (1, \"\")"
        else:
            tag_key = "(1, tag) if tag else (0, \"\")"
        return (f"def {name}(left: str, right: str) -> int:\n"
                f"    keys = []\n"
                f"    for v in (left, right):\n"
                f"        tag = v.split(\"-\", 1)[1] if \"-\" in v else \"\"\n"
                f"        parts = [int(x) for x in v.split(\"-\", 1)[0].split(\".\")]\n"
                f"        while parts and parts[-1] == 0:\n"
                f"            parts.pop()\n"
                f"        keys.append((tuple(parts), {tag_key}))\n"
                f"    if keys[0] == keys[1]:\n"
                f"        return 0\n"
                f"    return 1 if keys[0] > keys[1] else -1\n")

    def feature(self, rng, p):
        fn = rng.choice(["upgrade_status", "release_check", "update_notice"])
        return {
            "fn": fn,
            "sig": f"{fn}(installed: str, latest: str) -> str",
            "spec": ('It compares the installed version with the latest one and returns "upgrade to " and '
                     'the latest version if the installed one is older, "ahead of " and the latest version '
                     'if it is newer, and "up to date" if they are equal. Versions are numbers separated '
                     'by dots, like "1.2.3", maybe followed by "-" and a pre-release tag, like "1.2.3-rc1". '
                     "The numbers are compared one by one as integers, and a missing number counts as 0, "
                     f'so "2.0" equals "2.0.0". {_tag_rule(p)}'),
            "conv": ('It compares the installed version with the latest one, by the version order used by '
                     'the project, and returns "upgrade to " and the latest version if the installed one is '
                     'older, "ahead of " and the latest version if it is newer, and "up to date" if they '
                     'are equal. Versions look like "1.2.3" or "1.2.3-rc1".'),
            "body": ("    c = HELPER(installed, latest)\n"
                     "    if c < 0:\n"
                     "        return f\"upgrade to {latest}\"\n"
                     "    if c > 0:\n"
                     "        return f\"ahead of {latest}\"\n"
                     "    return \"up to date\"\n"),
            "cases": [("1.2.3", "1.2.4"), ("1.10.0", "1.9.9"), ("2.0", "2.0.0"), ("1.2.3-rc1", "1.2.3"),
                      ("1.2.3", "1.2.3-rc1"), ("1.2.3-beta2", "1.2.3-rc1"), ("1.2.3-rc2", "1.2.3-rc1"),
                      ("1.2.3-rc1", "1.2.3-rc1"), ("1.2.4-rc1", "1.2.3"), ("3.0.0", "3.0"),
                      ("0.9", "0.10"), ("2.1-alpha1", "2.1.0")],
        }

    def strategy(self):
        from hypothesis import strategies as st
        nums = st.lists(st.integers(min_value=0, max_value=12), min_size=1, max_size=4)
        tag = st.one_of(st.just(""), st.sampled_from(COMMON_TAGS),
                        st.text(alphabet=TAG_CHARS, min_size=1, max_size=5))
        return st.builds(_pair, nums, tag, nums, tag, st.booleans(), st.integers(min_value=0, max_value=2))

    def sample_args(self, rng):
        def nums():
            return [rng.randint(0, 12) for _ in range(rng.randint(1, 4))]

        def tag():
            r = rng.random()
            if r < 0.4:
                return ""
            if r < 0.7:
                return rng.choice(COMMON_TAGS)
            return "".join(rng.choice(TAG_CHARS) for _ in range(rng.randint(1, 5)))

        return _pair(nums(), tag(), nums(), tag(), rng.random() < 0.5, rng.randint(0, 2))


FAMILY = VersionCmp()
