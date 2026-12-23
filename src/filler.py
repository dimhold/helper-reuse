"""Filler code for the generated repositories.

Plain business code over records (find, filter, group, count, paginate...).
No template touches the rules of the helper families: no formatting of
numbers, money, durations, dates, names or text. Everything is drawn from
the random generator passed in, so the same seed gives the same files.
"""
import random

ENTITIES = ["customer", "invoice", "shipment", "ticket", "order", "account", "vendor", "product",
            "booking", "device", "task", "member", "payment", "course", "parcel", "contract",
            "supplier", "warehouse", "visit", "claim", "lease", "batch", "route", "station"]
FIELDS = ["qty", "weight", "count", "score", "level", "units", "slots", "seats", "items", "stock"]
STATUSES = ["open", "closed", "pending", "active", "archived", "draft"]


def _plural(e):
    return e[:-1] + "ies" if e.endswith("y") and e[-2] not in "aeiou" else e + "s"


def _doc(rng, text):
    return f'    """{text}"""\n' if rng.random() < 0.5 else ""


def _t_find(rng, e):
    return (f"def find_{e}(items: list[dict], {e}_id: int) -> dict | None:\n"
            + _doc(rng, f"Return the {e} with the given id, or None.") +
            f"    for item in items:\n        if item.get(\"id\") == {e}_id:\n            return item\n"
            f"    return None\n")


def _t_active(rng, e):
    p = _plural(e)
    return (f"def active_{p}(items: list[dict]) -> list[dict]:\n"
            + _doc(rng, f"Return only the {p} marked active.") +
            f"    return [i for i in items if i.get(\"active\")]\n")


def _t_total(rng, e):
    f = rng.choice(FIELDS)
    return (f"def total_{e}_{f}(items: list[dict]) -> int:\n"
            + _doc(rng, f"Sum the {f} field over all {_plural(e)}.") +
            f"    return sum(int(i.get(\"{f}\", 0)) for i in items)\n")


def _t_group(rng, e):
    k = rng.choice(["status", "owner", "region", "kind", "group"])
    return (f"def group_{_plural(e)}_by_{k}(items: list[dict]) -> dict:\n"
            + _doc(rng, f"Group {_plural(e)} by their {k}.") +
            f"    out: dict = {{}}\n    for i in items:\n"
            f"        out.setdefault(i.get(\"{k}\"), []).append(i)\n    return out\n")


def _t_count_status(rng, e):
    return (f"def count_{_plural(e)}_by_status(items: list[dict]) -> dict:\n"
            + _doc(rng, f"Count {_plural(e)} for each status.") +
            f"    counts: dict = {{}}\n    for i in items:\n"
            f"        s = i.get(\"status\", \"{rng.choice(STATUSES)}\")\n"
            f"        counts[s] = counts.get(s, 0) + 1\n    return counts\n")


def _t_sort(rng, e):
    f = rng.choice(FIELDS)
    return (f"def sort_{_plural(e)}_by_{f}(items: list[dict], reverse: bool = False) -> list[dict]:\n"
            + _doc(rng, f"Sort {_plural(e)} by {f}.") +
            f"    return sorted(items, key=lambda i: i.get(\"{f}\", 0), reverse=reverse)\n")


def _t_missing(rng, e):
    return (f"def missing_{e}_fields(record: dict, required: list[str]) -> list[str]:\n"
            + _doc(rng, f"List required fields that are absent from a {e} record.") +
            f"    return [k for k in required if k not in record or record[k] is None]\n")


def _t_merge(rng, e):
    return (f"def merge_{e}(base: dict, update: dict) -> dict:\n"
            + _doc(rng, f"Return a copy of a {e} record with fields from update.") +
            f"    out = dict(base)\n    out.update({{k: v for k, v in update.items() if v is not None}})\n"
            f"    return out\n")


def _t_index(rng, e):
    return (f"def index_{_plural(e)}(items: list[dict], key: str = \"id\") -> dict:\n"
            + _doc(rng, f"Map each {e} by the given key.") +
            f"    return {{i[key]: i for i in items if key in i}}\n")


def _t_latest(rng, e):
    return (f"def latest_{e}(items: list[dict]) -> dict | None:\n"
            + _doc(rng, f"Return the {e} with the highest sequence number.") +
            f"    if not items:\n        return None\n"
            f"    return max(items, key=lambda i: i.get(\"seq\", 0))\n")


def _t_page(rng, e):
    return (f"def page_of_{_plural(e)}(items: list, page: int, size: int = {rng.choice([10, 20, 25, 50])}) -> list:\n"
            + _doc(rng, f"Return one page of {_plural(e)}, counting pages from 1.") +
            f"    start = (page - 1) * size\n    return items[start:start + size]\n")


def _t_diff(rng, e):
    return (f"def new_{e}_ids(old: list[dict], new: list[dict]) -> set:\n"
            + _doc(rng, f"Ids of {_plural(e)} present in new but not in old.") +
            f"    return {{i[\"id\"] for i in new}} - {{i[\"id\"] for i in old}}\n")


def _t_rename(rng, e):
    return (f"def rename_{e}_keys(record: dict, mapping: dict) -> dict:\n"
            + _doc(rng, f"Rename keys of a {e} record by a mapping.") +
            f"    return {{mapping.get(k, k): v for k, v in record.items()}}\n")


def _t_chunk(rng, e):
    return (f"def chunk_{_plural(e)}(items: list, n: int) -> list:\n"
            + _doc(rng, f"Split {_plural(e)} into lists of at most n.") +
            f"    return [items[i:i + n] for i in range(0, len(items), n)]\n")


def _t_owner(rng, e):
    return (f"def {_plural(e)}_of(items: list[dict], owner: str) -> list[dict]:\n"
            + _doc(rng, f"Return the {_plural(e)} that belong to an owner.") +
            f"    return [i for i in items if i.get(\"owner\") == owner]\n")


TEMPLATES = [_t_find, _t_active, _t_total, _t_group, _t_count_status, _t_sort, _t_missing,
             _t_merge, _t_index, _t_latest, _t_page, _t_diff, _t_rename, _t_chunk, _t_owner]


def functions(rng: random.Random, n: int) -> list[str]:
    """n filler functions with distinct names."""
    out, names = [], set()
    while len(out) < n:
        src = rng.choice(TEMPLATES)(rng, rng.choice(ENTITIES))
        name = src.split("(", 1)[0][4:]
        if name in names:
            continue
        names.add(name)
        out.append(src)
    return out


def module(rng: random.Random, n_min: int = 2, n_max: int = 5) -> str:
    return "\n\n".join(functions(rng, rng.randint(n_min, n_max)))
