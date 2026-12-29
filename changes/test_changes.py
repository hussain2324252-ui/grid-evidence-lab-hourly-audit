"""Offline regression checks for the two-snapshot audit. Run as a script."""
from pathlib import Path
import sys
import unittest

from compare import archived, compare, parse, snapshot

T = "2026-12-26T09:00:00Z"
U = "2026-12-26T10:00:00Z"
HEADER = b"region,hour_ending_utc,actual_mw,forecast_mw\n"
KIT = None


def read(*lines):
    return snapshot(HEADER + ("\n".join(lines) + "\n").encode())


class Changes(unittest.TestCase):
    def test_equal_counts_different_hours(self):
        a = read(f"X,{T},10,12")
        b = read(f"X,{U},10,12")
        record = compare(a, b)["X"]
        self.assertIsNone(record["shared_change"])
        self.assertEqual(record["shared_hours"], 0)
        self.assertEqual(record["counts"]["added"], 1)
        self.assertEqual(record["counts"]["removed"], 1)

    def test_regions_do_not_cross(self):
        result = compare(read(f"A,{T},1,2"), read(f"B,{T},1,2"))
        self.assertIsNone(result["A"]["second"])
        self.assertIsNone(result["B"]["first"])
        self.assertIsNone(result["B"]["all_hour_change"])

    def test_common_and_new(self):
        a = read(f"A,{T},90,100")
        b = read(f"A,{U},150,100", f"A,{T},90,100")
        r = compare(a, b, True)["A"]
        self.assertEqual(r["shared_change"]["mae_mw"], "0.0000")
        self.assertEqual(r["all_hour_change"]["mae_mw"], "20.0000")
        self.assertEqual(r["utc_endings"]["added"], [U])
        self.assertEqual(r["counts"]["gap_sign_reversed"], 0)

    def test_both_columns_can_change(self):
        a = read(f"A,{T},90,100", f"A,{U},0,0")
        b = read(f"A,{T},95,85", f"A,{U},10,0")
        r = compare(a, b, True)["A"]
        self.assertEqual(r["utc_endings"]["gap_sign_reversed"], [T])
        self.assertEqual(r["counts"]["forecast_changed"], 1)
        self.assertEqual(r["counts"]["demand_changed"], 2)

    def test_delta_before_rounding(self):
        a = read(f"A,{T},1.00004,0")
        b = read(f"A,{T},1.00005,0")
        r = compare(a, b)["A"]
        self.assertEqual(r["second"]["mae_mw"], "1.0001")
        self.assertEqual(r["shared_change"]["mae_mw"], "0.0000")

    def test_no_implicit_time_conversion(self):
        for end in ("2026-11-01T01:00:00", "2026-11-01T01:00:00-05:00",
                    "2026-02-29T00:00:00Z", "2026-01-30T12:15:00Z"):
            with self.subTest(end=end), self.assertRaises(ValueError):
                read(f"A,{end},1,2")

    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):
            read(f"A,{T},10,8", f"A,{T},12,7")

    def test_invalid_load_or_structure(self):
        for value in ("", "None", "NaN", "inf", "2,3", "1e9"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                read(f"A,{T},{value},8")
        with self.assertRaises(ValueError):
            snapshot(HEADER)
        with self.assertRaises(ValueError):
            snapshot(b"unexpected\n")

    def test_timestamp_order_is_irrelevant(self):
        a = parse([("A", T, "10.1", "3"), ("A", U, "11.2", "7")])
        b = read(f"A,{U},11.2,7", f"A,{T},10.1,3")
        self.assertEqual(compare(a, b), compare(a, a))

    def test_changed_kit_rejected(self):
        with self.assertRaises(ValueError):
            archived(b"altered")

    def test_two_public_areas(self):
        if KIT is None:
            self.skipTest("Pass the original verification ZIP for the archived comparison")
        result = compare(*archived(KIT.read_bytes()), detail=True)
        ca, ny = result["CISO"], result["NYIS"]
        self.assertEqual(ca["shared_hours"], 5)
        self.assertEqual(ca["counts"]["added"], 9)
        self.assertEqual(ca["first_shared"], ca["second_shared"])
        self.assertEqual(ca["first"]["mean_gap_mw"], "-369.6640")
        self.assertEqual(ca["second"]["mean_gap_mw"], "3738.7307")
        self.assertEqual(ca["all_hour_change"]["mae_mw"], "3581.9539")
        self.assertEqual(ny["shared_hours"], 24)
        self.assertEqual(ny["counts"]["forecast_changed"], 24)
        self.assertEqual(ny["counts"]["demand_changed"], 0)
        self.assertEqual(ny["all_hour_change"], ny["shared_change"])
        self.assertEqual(ny["shared_change"]["mae_mw"], "57.3750")
        self.assertEqual(ny["utc_endings"]["gap_sign_reversed"],
                         ["2026-12-20T18:00:00Z", "2026-12-21T04:00:00Z"])


if __name__ == "__main__":
    if len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
        KIT = Path(sys.argv.pop(1))
    unittest.main()
