"""Family 6: file size text; quirk: unit scheme (base 1000 or 1024 and unit spelling); decimals drawn too."""
from .base import Family

SCHEMES = {
    "si": (1000, ["kB", "MB", "GB", "TB"]),
    "si_upper": (1000, ["KB", "MB", "GB", "TB"]),
    "iec": (1024, ["KiB", "MiB", "GiB", "TiB"]),
    "jedec": (1024, ["KB", "MB", "GB", "TB"]),
}


def _size(p, n):
    base, units = SCHEMES[p["scheme"]]
    k = 0
    while k < 4 and n >= base ** (k + 1):
        k += 1
    if k == 0:
        return f"{n} B"
    div, scale = base ** k, 10 ** p["decimals"]
    q, r = divmod(n * scale, div)
    if 2 * r > div or (2 * r == div and q % 2 == 1):
        q += 1
    if p["decimals"] == 0:
        return f"{q} {units[k - 1]}"
    whole, frac = divmod(q, scale)
    return f"{whole}.{frac:0{p['decimals']}d} {units[k - 1]}"


def _rule(p):
    base, units = SCHEMES[p["scheme"]]
    d = p["decimals"]
    places = ("as a whole number, rounded so that exact halves go to the even number" if d == 0 else
              f"with {d} decimal place{'s' if d > 1 else ''}, rounded so that exact halves go to the even digit")
    return (f'Sizes under {base} bytes are written as a whole number and " B", like "999 B". Larger sizes '
            f"use the largest of the units {units[0]} ({base} bytes), {units[1]} ({base}*{base} bytes), "
            f"{units[2]} and {units[3]} that is not larger than the size ({units[3]} for anything bigger), "
            f"and the size in that unit is written {places}; the number and the unit are separated by a space.")


def _example(p):
    base = SCHEMES[p["scheme"]][0]
    return 3 * base ** 2 // 2


class FileSize(Family):
    key = "file_size"
    rule_words = ["file", "size"]
    rule_phrase = "file sizes"

    def draw(self, rng):
        return {"scheme": rng.choice(sorted(SCHEMES)), "decimals": rng.choice([0, 1, 2])}

    def mutate(self, p, rng):
        return {"scheme": rng.choice([s for s in sorted(SCHEMES) if s != p["scheme"]]),
                "decimals": p["decimals"]}

    def telling_name(self, rng):
        return rng.choice(["format_file_size", "file_size_text", "human_file_size"])

    def near_name(self, helper_name, rng):
        return helper_name + "_bytes"

    def helper_source(self, name, p, doc):
        base, units = SCHEMES[p["scheme"]]
        dec = p["decimals"]
        scale = 10 ** dec
        places = "as a whole number" if dec == 0 else f"with {dec} decimal place{'s' if dec > 1 else ''}"
        d = (f'    """Write a size in bytes for people, e.g. "{_size(p, _example(p))}".\n\n'
             f"    Units step by {base}: {', '.join(units)}. Under {base} bytes the size is a\n"
             f'    whole number of "B". Otherwise the largest unit not above the size is used\n'
             f"    ({units[3]} at most), {places}; exact halves go to the even {'number' if dec == 0 else 'digit'}.\n"
             f'    """\n') if doc else ""
        if dec == 0:
            out = "    return f\"{q} {units[power]}\"\n"
        else:
            out = (f"    whole, frac = divmod(q, {scale})\n"
                   f"    return f\"{{whole}}.{{frac:0{dec}d}} {{units[power]}}\"\n")
        return (f"def {name}(size: int) -> str:\n{d}"
                f"    units = {['B'] + units!r}\n"
                f"    power = 0\n"
                f"    while power < 4 and size >= {base} ** (power + 1):\n"
                f"        power += 1\n"
                f"    if power == 0:\n"
                f"        return f\"{{size}} B\"\n"
                f"    div = {base} ** power\n"
                f"    q, r = divmod({'size' if scale == 1 else f'size * {scale}'}, div)\n"
                f"    if 2 * r > div or (2 * r == div and q % 2 == 1):\n"
                f"        q += 1\n"
                f"{out}")

    def near_source(self, name, p, doc):
        d = '    """Write a size as a whole number of bytes with thousands separators, e.g. "1,536 B"."""\n' if doc else ""
        return f"def {name}(size: int) -> str:\n{d}    return f\"{{size:,}} B\"\n"

    def alt_source(self, name, p):
        base, units = SCHEMES[p["scheme"]]
        dec = p["decimals"]
        if dec == 0:
            out = "    return str(scaled) + \" \" + names[i]\n"
        else:
            out = (f"    text = str(scaled).rjust({dec + 1}, \"0\")\n"
                   f"    return text[:-{dec}] + \".\" + text[-{dec}:] + \" \" + names[i]\n")
        return (f"def {name}(n: int) -> str:\n"
                f"    from fractions import Fraction\n"
                f"    names = {tuple(units)!r}\n"
                f"    if n < {base}:\n"
                f"        return str(n) + \" B\"\n"
                f"    unit = {base}\n"
                f"    i = 0\n"
                f"    while i < 3 and n >= unit * {base}:\n"
                f"        unit *= {base}\n"
                f"        i += 1\n"
                f"    scaled = round(Fraction(n, unit){'' if dec == 0 else f' * {10 ** dec}'})\n"
                f"{out}")

    def feature(self, rng, p):
        fn = rng.choice(["attachment_label", "download_caption", "upload_line"])
        return {
            "fn": fn,
            "sig": f"{fn}(filename: str, size: int) -> str",
            "spec": (f'The size is in bytes. It returns the file name, a space and the size in brackets, '
                     f'like "photo.jpg ({_size(p, _example(p))})" for {_example(p)} bytes. {_rule(p)}'),
            "conv": ('The size is in bytes. It returns the file name, a space and the size in brackets, '
                     'written in the file size format used by the project, like "photo.jpg (<size>)".'),
            "body": "    return f\"{filename} ({HELPER(size)})\"\n",
            "cases": [("a.txt", 0), ("b.txt", 999), ("c.bin", 1000), ("d.bin", 1023), ("e.bin", 1024),
                      ("f.png", 1125), ("g.png", 1152), ("h.png", 1250), ("i.zip", 2560),
                      ("j.zip", 1_500_000), ("k.iso", 1_048_575), ("l.iso", 5 * 10 ** 9),
                      ("m.tar", 3 * 2 ** 40), ("n.tar", 10 ** 16)],
        }

    def strategy(self):
        from hypothesis import strategies as st
        return st.integers(min_value=0, max_value=16).flatmap(
            lambda e: st.tuples(st.integers(min_value=0, max_value=10 ** e)))

    def sample_args(self, rng):
        return (rng.randint(0, 10 ** rng.randint(0, 16)),)


FAMILY = FileSize()
