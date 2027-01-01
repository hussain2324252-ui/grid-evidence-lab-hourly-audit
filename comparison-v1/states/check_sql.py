"""Cross-check every pair directly from raw CSV values in a temporary SQLite database."""
import csv
import hashlib
import sqlite3

from study import HERE, YEARS, compare, load

EXPECTED = "3f822c0ae27c2ff10a1fe57067f03dc24eb68bac4e3f82819e042e105c3c348d"
if hashlib.sha256((HERE / "reliability.csv").read_bytes()).hexdigest() != EXPECTED:
    raise ValueError("Archived source checksum changed")

db = sqlite3.connect(":memory:")
db.execute("""CREATE TABLE raw(
    state TEXT, year INTEGER, treatment TEXT, saidi REAL, saifi REAL, caidi REAL,
    coverage REAL, method TEXT, customers REAL, PRIMARY KEY(state, year, treatment)
)""")
with (HERE / "reliability.csv").open(newline="", encoding="utf-8") as f:
    source = csv.reader(f)
    next(source)
    db.executemany("INSERT INTO raw VALUES(?,?,?,?,?,?,?,?,?)",
                   ([field or None for field in row] for row in source))
db.execute("""
CREATE VIEW ieee AS SELECT a.state, a.year, a.coverage,
         a.saidi AS ma, b.saidi AS mn, a.saifi AS fa, b.saifi AS fn
    FROM raw AS a JOIN raw AS b USING (state, year)
    WHERE a.treatment='with_med' AND b.treatment='without_med'
      AND a.method='IEEE' AND b.method='IEEE' AND a.state != 'DC'
""")
query = """
SELECT a.state, b.state,
   CASE WHEN (a.ma-b.ma)*(a.mn-b.mn) IS NULL THEN 'missing'
        WHEN (a.ma-b.ma)*(a.mn-b.mn)<0 THEN 'flip'
        WHEN (a.ma-b.ma)*(a.mn-b.mn)=0 THEN 'tie' ELSE 'same' END,
   CASE WHEN (a.fa-b.fa)*(a.fn-b.fn) IS NULL THEN 'missing'
        WHEN (a.fa-b.fa)*(a.fn-b.fn)<0 THEN 'flip'
        WHEN (a.fa-b.fa)*(a.fn-b.fn)=0 THEN 'tie' ELSE 'same' END
FROM ieee AS a JOIN ieee AS b ON a.year=b.year AND a.state<b.state
WHERE a.year=:year AND (:floor IS NULL OR
      (a.coverage BETWEEN :floor AND 100 AND b.coverage BETWEEN :floor AND 100))
"""
data = load()
for year in YEARS:
    for floor in (None, 50, 75, 90):
        result = db.execute(query, {"year": year, "floor": floor})
        sql = {(a, b): (duration, count) for a, b, duration, count in result}
        if sql != compare(data, year, floor) or (floor is None and len(sql) != 1225):
            raise ValueError(f"Mismatch in {year} at floor {floor}")
        print(f"{year} minimum {floor} percent, {len(sql)} pairs match Python")
db.close()
