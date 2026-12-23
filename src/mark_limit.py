"""One-off repair of out/<stage>/runs.jsonl (2026-12-20): sessions refused by the 5-hour limit were not
marked limit_hit because the CLI message ("You've hit your 5-hour limit") matched no marker. This reads
each session's result event and sets limit_hit (and limit_hit_repaired) where api_error_status is 429.
The old file is kept as runs.before-limit-repair.jsonl. Usage: python -I mark_limit.py --stage a"""
import argparse
import json
import shutil
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True)
    a = ap.parse_args()
    out = TOPIC / "out" / a.stage
    log = out / "runs.jsonl"
    shutil.copyfile(log, out / "runs.before-limit-repair.jsonl")
    rows, n = [], 0
    for ln in log.read_text(encoding="utf-8").splitlines():
        r = json.loads(ln)
        if r.get("is_error") and not r.get("limit_hit"):
            last = None
            for x in (out / "sessions" / r["id"] / "stream.jsonl").read_text(encoding="utf-8", errors="replace").splitlines():
                try:
                    ev = json.loads(x)
                except ValueError:
                    continue
                if ev.get("type") == "result":
                    last = ev
            if last and (last.get("api_error_status") == 429 or last.get("api_error") == "usage_limit_reached"):
                r["limit_hit"], r["limit_hit_repaired"], r["api_error"] = True, True, last.get("api_error")
                n += 1
        rows.append(r)
    log.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    print(f"{a.stage}: {n} records marked limit_hit of {len(rows)}")


if __name__ == "__main__":
    main()
