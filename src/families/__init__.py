"""Registry of helper families. Order is fixed: index + 1 is the family number in CRITERIA."""
import importlib

MODULES = [
    "f01_duration", "f02_cash_round", "f03_slug", "f04_phone", "f05_business_days",
    "f06_file_size", "f07_mask_email", "f08_version_cmp", "f09_truthy", "f10_check_digit",
    "f11_title_case", "f12_split_name", "f13_temperature", "f14_week_label", "f15_truncate",
    "f16_colour", "f17_tax", "f18_sphere_distance", "f19_grade", "f20_order_ref",
]


def load(names=None, missing_ok=False):
    out = []
    for m in names or MODULES:
        try:
            mod = importlib.import_module("families." + m)
        except ModuleNotFoundError as e:
            if missing_ok and e.name == "families." + m:
                continue
            raise
        out.append(mod.FAMILY)
    return out


def by_key(key):
    for f in load(missing_ok=True):
        if f.key == key:
            return f
    raise KeyError(key)
