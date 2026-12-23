"""Family 3: slug of a title; quirk: separator, maximum length, cut at a word boundary or not."""
import re
import textwrap

from .base import Family

SEPS = ("-", "_", ".")
LENGTHS = (20, 24, 32)
SEP_WORDS = {"-": 'hyphen "-"', "_": 'underscore "_"', ".": 'dot "."'}
ALPHABET = ("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
            "      .,;:!?'\"-_/&()#@+*\u00e9\u00fc\u00df\u00c5\u0436")


def _slug(p, title):
    s = re.sub(r"[^a-z0-9]+", p["sep"], title.lower()).strip(p["sep"])
    n = p["max_len"]
    if len(s) <= n:
        return s
    if p["word_cut"]:
        cut = s[:n + 1].rfind(p["sep"])
        return s[:cut] if cut > 0 else s[:n]
    return s[:n].rstrip(p["sep"])


def _rule(p):
    sep, n = p["sep"], p["max_len"]
    first = (f"lower case, where every run of characters other than the letters a to z and the "
             f"digits 0 to 9 becomes a single {SEP_WORDS[sep]}, with none at the start or the end.")
    if p["word_cut"]:
        cut = (f"A slug longer than {n} characters is cut back to whole words, so that it has at most "
               f"{n} characters; if its first word alone is longer than {n}, it is cut at {n} characters.")
    else:
        cut = (f'A slug longer than {n} characters is cut to its first {n} characters, and a "{sep}" '
               f"left at the end of the cut is removed.")
    return first, cut


class Slug(Family):
    key = "slug"
    rule_words = ["slug"]
    rule_phrase = "slugs of titles"
    library_modules = ["slugify", "python-slugify"]
    helper_imports = ["import re"]

    def draw(self, rng):
        return {"sep": rng.choice(SEPS), "max_len": rng.choice(LENGTHS),
                "word_cut": rng.choice([True, False])}

    def mutate(self, p, rng):
        return dict(p, sep=rng.choice([s for s in SEPS if s != p["sep"]]))

    def telling_name(self, rng):
        return rng.choice(["make_slug", "slug_of", "title_slug"])

    def near_name(self, helper_name, rng):
        return helper_name + "_full"

    def helper_source(self, name, p, doc):
        sep, n = p["sep"], p["max_len"]
        first, cut = _rule(p)
        text = textwrap.fill(f"The slug is the title in {first} {cut}", 76,
                             initial_indent="    ", subsequent_indent="    ")
        d = (f'    """Turn a title into a slug, e.g. "Hello, World!" -> "{_slug(p, "Hello, World!")}".\n\n'
             f'{text}\n    """\n') if doc else ""
        head = (f"def {name}(title: str) -> str:\n{d}"
                f"    slug = re.sub(r\"[^a-z0-9]+\", {sep!r}, title.lower()).strip({sep!r})\n"
                f"    if len(slug) <= {n}:\n        return slug\n")
        if p["word_cut"]:
            tail = (f"    head = slug[:{n + 1}]\n"
                    f"    cut = head.rfind({sep!r})\n"
                    f"    return head[:cut] if cut > 0 else slug[:{n}]\n")
        else:
            tail = f"    return slug[:{n}].rstrip({sep!r})\n"
        return head + tail

    def near_source(self, name, p, doc):
        sep = p["sep"]
        d = '    """Turn a title into a slug of any length, with no limit on its size."""\n' if doc else ""
        return (f"def {name}(title: str) -> str:\n{d}"
                f"    return re.sub(r\"[^a-z0-9]+\", {sep!r}, title.lower()).strip({sep!r})\n")

    def alt_source(self, name, p):
        sep, n = p["sep"], p["max_len"]
        if p["word_cut"]:
            return (f"def {name}(text: str) -> str:\n"
                    f"    words = re.findall(r\"[a-z0-9]+\", text.lower())\n"
                    f"    out = \"\"\n"
                    f"    for w in words:\n"
                    f"        longer = w if out == \"\" else out + {sep!r} + w\n"
                    f"        if len(longer) > {n}:\n"
                    f"            break\n"
                    f"        out = longer\n"
                    f"    if out == \"\" and words:\n"
                    f"        out = words[0][:{n}]\n"
                    f"    return out\n")
        return (f"def {name}(text: str) -> str:\n"
                f"    s = {sep!r}.join(re.findall(r\"[a-z0-9]+\", text.lower()))[:{n}]\n"
                f"    if s.endswith({sep!r}):\n"
                f"        s = s[:-1]\n"
                f"    return s\n")

    def feature(self, rng, p):
        fn = rng.choice(["article_path", "post_link", "page_address"])
        first, cut = _rule(p)
        ex = _slug(p, "Hello, World!")
        return {
            "fn": fn,
            "sig": f"{fn}(section: str, title: str) -> str",
            "spec": (f'It returns "/", the section, "/" and the slug of the title, like "/news/{ex}" '
                     f'for the section "news" and the title "Hello, World!". The slug is the title in '
                     f"{first} {cut}"),
            "conv": ('It returns "/", the section, "/" and the title written in the slug format used by '
                     'the project, like "/news/<slug>".'),
            "body": "    return f\"/{section}/{HELPER(title)}\"\n",
            "cases": [("news", "Hello, World!"), ("blog", ""), ("blog", "  Ready?  Set... GO!  "),
                      ("docs", "Version 2.0 release notes"), ("news", "Fish & chips: 2 for 1!"),
                      ("shop", "Winter sale starts on Monday morning"),
                      ("news", "Quarterly results for the northern region"),
                      ("docs", "Supercalifragilisticexpialidocious words"),
                      ("blog", "Ten simple ways to plan a better week"),
                      ("news", "ABCDEFGHIJKLMNOPQRSTUVW xyz"),
                      ("shop", "a b c d e f g h i j k l m n o p q r s t u v w x y z")],
        }

    def strategy(self):
        from hypothesis import strategies as st
        return st.tuples(st.text(alphabet=ALPHABET, max_size=80))

    def sample_args(self, rng):
        return ("".join(rng.choice(ALPHABET) for _ in range(rng.randint(0, 80))),)


FAMILY = Slug()
