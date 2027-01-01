"""Reproduce the signed differences for 21 selected ISO-NE and PJM days."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from api import check_reference_hours as checker

DATA = Path(__file__).resolve().parent / "api"


def run():
    print("Peak Check 1.1 |", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    checker.main([])
    html = (DATA / "Peak_Check_Reference_Hours.html").read_text(encoding="utf-8")
    cases, _ = json.JSONDecoder().raw_decode(html.split("const cases=", 1)[1])
    selected = {}
    changed = []
    different = 0
    for case in cases:
        key = case["area"], case["day"]
        ref, actual, forecast = checker.expected(case)
        selected[key] = (ref, actual, forecast)
        if actual[0] != forecast[0]:
            different += 1
        if actual[1] * forecast[1] < 0:
            changed.append((*key, *actual, *forecast))
    print("Paired hourly records:", sum(len(case["rows"]) for case in cases))
    print("Different peak hours:", different)
    print("Opposite signs at the two peaks:", len(changed))
    print("Grid  Local date   Actual HE   Gap MW   Forecast HE   Gap MW")
    for area, day, ah, ag, fh, fg in changed:
        print(f"{area:5} {day} {ah:>10} {ag:>+8,} {fh:>13} {fg:>+8,}")
    print("Gap = demand minus forecast in the same local hour.")
    print("Selected examples only. This run measures no institutional uptake.")
    payload = json.dumps(sorted(selected.items()), separators=(",", ":")).encode()
    print("Result SHA-256:", hashlib.sha256(payload).hexdigest())
    return selected


if __name__ == "__main__":
    run()
