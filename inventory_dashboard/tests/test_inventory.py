import csv
import io
import unittest

from streamlit.testing.v1 import AppTest

from reconcile import COUNT_FIELDS, ERP_FIELDS, ROOT, InputError, metrics, parse_csv, reconcile, to_csv


def csv_bytes(fields, *rows):
    return ("\n".join([",".join(fields), *rows]) + "\n").encode()


class ReconciliationTests(unittest.TestCase):
    def test_demo_totals(self):
        rows = reconcile(*(ROOT.joinpath("demo_data", f"{f}.csv").read_bytes() for f in ("erp", "counts")))
        self.assertEqual(metrics(rows), {"locations": 13, "exact_matches": 7, "compared": 11, "units_short": 17, "review_rows": 8})
        self.assertEqual([(r["revision"], r["status"]) for r in rows if r["part_number"] == "P-1200"], [("A", "Shortage"), ("B", "Matched")])

    def test_missing_count_is_not_a_zero(self):
        [r] = reconcile(csv_bytes(ERP_FIELDS, "X,A,B,9,1"), csv_bytes(COUNT_FIELDS))
        self.assertEqual((r["status"], r["variance"], r["counted_qty"]), ("Count missing", None, None))
        self.assertEqual(metrics([r])["units_short"], 0)

    def test_zero_count_is_a_confirmed_shortage(self):
        [r] = reconcile(csv_bytes(ERP_FIELDS, "X,A,B,9,1"), csv_bytes(COUNT_FIELDS, "X,A,B,0"))
        self.assertEqual((r["status"], r["variance"], r["below_minimum"]), ("Shortage", -9, True))

    def test_count_only_key_is_not_an_overage(self):
        [r] = reconcile(csv_bytes(ERP_FIELDS), csv_bytes(COUNT_FIELDS, "X,A,B,9"))
        self.assertEqual((r["status"], r["variance"], r["erp_qty"]), ("Unlisted stock", None, None))

    def test_same_part_different_revision_or_location(self):
        rows = reconcile(csv_bytes(ERP_FIELDS, "X,A,B,9,0", "X,A,C,4,0", "X,B,B,2,0"),
                         csv_bytes(COUNT_FIELDS, "X,A,B,7", "X,A,C,6", "X,B,B,2"))
        self.assertEqual({(r["revision"], r["location"]): r["variance"] for r in rows}, {("A", "B"): -2, ("A", "C"): 2, ("B", "B"): 0})
        self.assertEqual(metrics(rows)["units_short"], 2)

    def test_matching_count_can_still_be_low_stock(self):
        [r] = reconcile(csv_bytes(ERP_FIELDS, "X,A,B,2,3"), csv_bytes(COUNT_FIELDS, "X,A,B,2"))
        self.assertEqual((r["status"], r["variance"]), ("Low stock", 0))

    def test_duplicate_keys_fail_after_normalization(self):
        with self.assertRaisesRegex(InputError, "duplicate"):
            parse_csv(csv_bytes(COUNT_FIELDS, "X,A,B,9", "x ,a,b,7"), COUNT_FIELDS, "Counts")

    def test_input_errors_and_unsafe_id(self):
        for blob in [
            b"a,b,c,d\n", b"\xff",
            *[csv_bytes(COUNT_FIELDS, line) for line in ["X,A,B,-1", "X,A,B,1.5", "X,A,B", "=1,A,B,1"]],
        ]:
            with self.subTest(blob=blob), self.assertRaises(InputError):
                parse_csv(blob, COUNT_FIELDS, "Counts")

    def test_csv_output_retains_missing_quantity(self):
        rows = reconcile(csv_bytes(ERP_FIELDS, "X,A,B,9,1"), csv_bytes(COUNT_FIELDS))
        [r] = list(csv.DictReader(io.StringIO(to_csv(rows))))
        self.assertEqual((r["counted_qty"], r["variance"], r["status"]), ("", "", "Count missing"))

    def test_both_empty_rejected(self):
        with self.assertRaisesRegex(InputError, "header-only"):
            reconcile(csv_bytes(ERP_FIELDS), csv_bytes(COUNT_FIELDS))


class DashboardTests(unittest.TestCase):
    def test_demo_first_load_and_filters(self):
        app = AppTest.from_file(str(ROOT / "dashboard.py")).run(timeout=15)
        self.assertFalse(app.exception)
        self.assertEqual([m.value for m in app.metric], ["13", "7 / 11", "17", "8"])
        self.assertEqual(len(app.dataframe[0].value), 8)
        app.selectbox[0].select("MRB")
        app.selectbox[1].select("Shortage").run(timeout=15)
        self.assertFalse(app.exception)
        self.assertEqual(app.dataframe[0].value["part_number"].tolist(), ["P-1200"])

    def test_upload_requires_both_inputs(self):
        app = AppTest.from_file(str(ROOT / "dashboard.py")).run(timeout=15)
        app.radio[0].set_value("Upload two CSVs").run(timeout=15)
        self.assertFalse(app.exception)
        self.assertIn("Upload both files", app.info[0].value)


if __name__ == "__main__":
    unittest.main()
