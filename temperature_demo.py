"""Local-time sampling and degree hours on two NOAA station pairs."""
from decimal import Decimal
from datetime import datetime, timezone
from weather import replay

LABELS = {"CISO": "SFO + LAX", "ERCO": "AUS + DFW"}


def calculate(base=18):
    """Compare applying the temperature threshold before vs after spatial averaging."""
    base = Decimal(str(base))
    rows, _, _ = replay.source_points()
    report = []
    for area in replay.PANEL:
        group = [r for r in rows if r["ba"] == area]
        if len(group) != 25 or len({r["interval_start_utc"] for r in group}) != 25:
            raise ValueError(f"{area} needs 25 distinct UTC hours")
        repeated = [r for r in group if r["fold"] == 1]
        if len(repeated) != 1:
            raise ValueError("Check local clock transition")
        for measure, sign in [("Heating", -1), ("Cooling", 1)]:
            def degrees(temp):
                return max(Decimal(0), sign * (temp - base))

            pooled = sum(degrees(r["panel_temperature_c"]) for r in group)
            station_mean = sum((degrees(r["station_1_temperature_c"]) +
                                degrees(r["station_2_temperature_c"])) / 2 for r in group)
            lost = degrees(repeated[0]["panel_temperature_c"])
            if station_mean < pooled:
                raise ValueError("Threshold aggregation check failed")
            report.append((area, measure, pooled, pooled - lost, lost, station_mean))
    return rows, report


def run(base=18):
    print("Station temperature replay |", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    rows, report = calculate(base)
    print("2024-11-03 | 4 NOAA stations |", len(rows), "paired regional hours")
    print("Degree hours (C h) relative to", str(base), "deg C")
    print("Station pair   Measure     All 25   Drop 2nd 01   Lost   Mean of stations")
    for area, name, full, trimmed, lost, station_mean in report:
        print(f"{LABELS[area]:14} {name:8} {full:9.2f} {trimmed:13.2f} {lost:6.2f} {station_mean:14.2f}")
    print("Local 01:00 starts and equal-weight mean temperatures")
    for r in rows:
        if r["local_start"][11:13] == "01":
            print(r["ba"], r["local_start"], r["panel_temperature_c"], "deg C")
    print("Station pairs are point samples. These are not area-wide temperatures.")
    return rows, report


if __name__ == "__main__":
    run()
