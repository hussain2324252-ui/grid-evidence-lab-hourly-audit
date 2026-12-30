"""Reproduce the two historical reporting checks with Python 3.9+ offline."""
import csv
import hashlib
import io
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
AREAS = ("CISO", "PJM", "AECI")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def table(path, digest):
    # A Git checkout may use CRLF on Windows.
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    require(hashlib.sha256(raw).hexdigest() == digest, f"Unexpected input in {path.name}")
    rows = csv.reader(io.StringIO(raw.decode("utf-8")))
    next(rows)
    return list(rows)


def labels(first, count):
    start = datetime.fromisoformat(first)
    return [(start + timedelta(hours=i)).isoformat() + "Z" for i in range(count)]


def california():
    rows = table(HERE / "california.csv",
                 "1737457232ad497135f009c793d61dffddd557e28ae63189fa84a981643b86f4")
    bounds = labels("2026-12-27T08:00:00", 73)
    require([(r[0], r[1]) for r in rows] == list(zip(bounds, bounds[1:])), "Bad intervals")
    a, b = {}, {}
    for start, end, forecast, left, right in rows:
        for readings, value in ((a, left), (b, right)):
            if value:
                readings[start] = (Decimal(forecast), Decimal(value))
    common = a.keys() & b.keys()
    added, lost = b.keys() - a.keys(), a.keys() - b.keys()
    changed = sum(a[t] != b[t] for t in common)
    require((len(common), len(added), len(lost), changed) == (41, 22, 0, 0),
            "Recheck the common, added, lost and changed hours")

    def mae(data, times):
        return sum(abs(data[t][0] - data[t][1]) for t in times) / len(times)

    print("California ISO / mean absolute error in MW")
    for title, data, times in (("A available", a, a), ("B available", b, b),
                               ("A common", a, common), ("B common", b, common),
                               ("Added in B", b, added)):
        print(f"{title:15} {len(times):2} hours   {mae(data, times):,.2f}")
    print(f"Change across available hours   {mae(b, b) - mae(a, a):+,.2f} MW")
    print(f"Change across matched hours     {mae(b, common) - mae(a, common):,.2f} MW")
    print(f"Lost hours {len(lost)}   Revised common pairs {changed}   Missing in B {len(rows)-len(b)}")


def margins():
    rows = table(HERE.parent / "study-v1.0" / "energy.csv",
                 "3e2607fc4f82d62f3dc4fd8b83572020218d4aeca21b1b4c73c5bdf3fbd78d3a")
    gaps = {area: {} for area in AREAS}
    for area, end, demand, forecast in rows:
        require(area in gaps and end not in gaps[area], "Unknown area or repeated hour")
        gaps[area][end] = max(0, int(demand) - int(forecast))
    aug = labels("2025-08-01T00:00:00", 744)
    sep = labels("2025-09-01T00:00:00", 720)
    require(all(set(v) == set(aug + sep) for v in gaps.values()), "Missing or extra hours")
    expected = {90: ([654, 678, 617], 535), 95: ([697, 712, 679], 654)}
    for p, reference in expected.items():
        rank = (p * len(aug) + 99) // 100
        print(f"\nP{p} / August rank {rank} / September coverage")
        covered = []
        for area, g in gaps.items():
            margin = sorted(g[t] for t in aug)[rank - 1]
            covered.append({t for t in sep if g[t] <= margin})
            count = len(covered[-1])
            print(f"{area:4}  {margin:5,} MW   {count}/720   {count/720:.2%}")
        counts = [len(s) for s in covered]
        pooled, together = sum(counts), len(set.intersection(*covered))
        require((counts, together) == reference, "Recheck coverage results")
        print(f"Pooled area-hours   {pooled:,}/2,160   {pooled/2160:.2%}")
        print(f"All three areas     {together}/720     {together/720:.2%}")


if __name__ == "__main__":
    california()
    margins()
