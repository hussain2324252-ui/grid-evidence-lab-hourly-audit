"""Reconstruct the archived PUDL slice from the frozen EIA pairs and change log.
Only Python's standard library is needed. Verify the digest from the full replay.
"""

import csv
import hashlib
import io
import json
from pathlib import Path

digests = json.loads(Path("results.json").read_text())["inputs"]


def load(name, sha):
    b = Path(name).read_bytes()
    if hashlib.sha256(b).hexdigest() != sha:
        raise ValueError(f"{name} has changed")
    return list(csv.reader(io.StringIO(b.decode("utf-8"))))[1:]


base = load("hourly.csv", digests["hourly.csv"])
changes = load(
    "delta.csv", json.loads(Path("results.json").read_text())["pudl"]["deltaSHA256"]
)
pairs = {(r, t): (a, f) for r, t, a, f in base}
if len(pairs) != 5784 or len(changes) != 65:
    raise ValueError("Unexpected count")


def verify(name):
    s = io.StringIO()
    w = csv.writer(s, lineterminator="\n")
    w.writerow(["region", "t", "actual", "forecast"])
    for k in sorted(pairs):
        w.writerow([*k, *pairs[k]])
    digest = hashlib.sha256(s.getvalue().encode()).hexdigest()
    if digest != digests[name]:
        raise ValueError("Reconstruction failed")
    print("Matched", name, digest)
    days = {}
    for (r, t), (actual, forecast) in pairs.items():
        days.setdefault((r, t[:10]), []).append((int(actual), int(forecast)))
    count = flips = 0
    for series in days.values():
        maxima = [
            [z for z in series if z[i] == max(row[i] for row in series)] for i in [0, 1]
        ]
        if any(len(x) > 1 for x in maxima):
            continue
        count += 1
        (a, b), (c, d) = [x[0] for x in maxima]
        flips += int((b - a) * (d - c) < 0)
    if (count, flips) != (240, 63):
        raise ValueError("Peak test failed")
    print("Reversals", flips, "of", count)


verify("pudl.csv")
for r, t, a, b, f, err_a, err_b in changes:
    if (
        pairs[r, t] != (b, f)
        or int(f) - int(a) != int(err_a)
        or int(f) - int(b) != int(err_b)
    ):
        raise ValueError("Invalid change log")
    pairs[r, t] = (a, f)
verify("pudl-old.csv")
