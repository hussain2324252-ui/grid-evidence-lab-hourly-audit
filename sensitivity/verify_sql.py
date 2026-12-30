"""Run check.sql with Python's SQLite module, entirely in memory."""
import csv
import hashlib
import io
from pathlib import Path
import sqlite3

HERE = Path(__file__).resolve().parent
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE energy (region TEXT, hour_ending_utc TEXT, actual_mw INTEGER, "
           "forecast_mw INTEGER, PRIMARY KEY (region, hour_ending_utc))")
with (HERE.parent / "study-v1.0" / "energy.csv").open("rb") as stream:
    data = stream.read(163624)
if hashlib.sha256(data).hexdigest() != "3e2607fc4f82d62f3dc4fd8b83572020218d4aeca21b1b4c73c5bdf3fbd78d3a":
    raise ValueError("Restore the original archived energy.csv before running this verification")
with io.StringIO(data.decode("utf-8"), newline="") as source:
    rows = csv.reader(source)
    if next(rows) != ["region", "hour_ending_utc", "actual_mw", "forecast_mw"]:
        raise ValueError("Unexpected header")
    db.executemany("INSERT INTO energy VALUES (?, ?, ?, ?)", rows)
if db.execute("SELECT COUNT(*) FROM energy").fetchone()[0] != 4392:
    raise ValueError("Unexpected number of observations")
cursor = db.execute((HERE / "check.sql").read_text(encoding="utf-8"))
values = cursor.fetchone()
for column, value in zip(cursor.description, values):
    print(column[0], value)
if values != (3, 4248, 1943.6653, 1531.904, 4.5017, 3.548, 4.1326, 4.9821, 1907, 5, 2336):
    raise SystemExit("Results differ from the published comparison")
print("SQL matches the full-window result.")
db.close()
