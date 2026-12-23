"""Run only the jscpd calibration of P0 (positives: planted copies; negatives: filler functions)."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import families  # noqa: E402
import p0  # noqa: E402

if __name__ == "__main__":
    out = Path(sys.argv[1])
    with ProcessPoolExecutor(4) as ex:
        rows = list(ex.map(p0.calib, *zip(*[(m, s) for m in families.MODULES for s in range(1, 6)])))
    cal = p0.threshold_from(rows)
    out.write_text(json.dumps({"rule": p0.threshold_from.__doc__, **cal, "rows": rows}, indent=1), encoding="utf-8")
    print({k: cal[k] for k in ("threshold", "neg_max", "recall")})
    for r in rows:
        low = {k: v for k, v in r["pos"].items() if v < (cal["threshold"] or 1) and k != "copy_alt"}
        if low:
            print(r["family"], r["seed"], low)
    print("top negatives:", sorted((r["neg_max"], r["family"], r["neg_top"][0][1]) for r in rows)[-5:])
