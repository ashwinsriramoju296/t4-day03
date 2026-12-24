import contextlib
import csv
import io
import json
import os
import tempfile
import unittest

from t4d3 import mroledger, cli
from t4d3.store import DecisionStore

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CMAPSS = os.path.join(ROOT, "data", "cmapss_slice.csv")


def row_to_record(row):
    rec = {"unit": int(row["unit"]), "cycle": int(row["cycle"])}
    for s in mroledger.SENSORS:
        rec[s] = float(row[s])
    return rec


class MroLedgerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = mroledger.MroLedgerModel.from_csv(CMAPSS)
        with open(CMAPSS, newline="", encoding="utf-8") as handle:
            cls.rows = list(csv.DictReader(handle))

    def test_trains_on_real_slice(self):
        self.assertEqual(self.model.n_rows, 30)
        self.assertEqual(len(self.model.medians), 7)

    def test_early_and_late_decisions(self):
        early_rec = {"unit": 1, "cycle": 1, **{s: round(self.model.medians[s], 3) for s in mroledger.SENSORS}}
        early = self.model.decide(early_rec)
        late = self.model.decide(dict(early_rec, s2=665.0, s3=1650.0, s4=1520.0, s7=600.0, s11=57.0, s12=580.0, s14=8350.0))
        self.assertEqual(early["band"], "HEALTHY")
        self.assertEqual(early["decision"], "KEEP_FLYING_SCHEDULE")
        self.assertEqual(late["band"], "CRITICAL")
        self.assertEqual(late["decision"], "RESERVE_SHOP_SLOT_NOW")
        self.assertEqual(early["archetype_client"], "Kuwait aircraft MRO provider")
        self.assertIn("not a remaining-useful-life claim", late["note"])

    def test_invalid_input_is_rejected(self):
        good = row_to_record(self.rows[0])
        with self.assertRaises(ValueError):
            self.model.decide(dict(good, cycle=0))
        with self.assertRaises(ValueError):
            self.model.decide(dict(good, s14=10.0))
        missing = dict(good)
        missing.pop("s7")
        with self.assertRaises(ValueError):
            self.model.decide(missing)

    def test_roi_is_a_formula_on_assumptions(self):
        out = mroledger.compute_roi(
            {"inspection_planning_hours_saved_per_week": 5, "weeks_per_year": 48, "loaded_hourly_cost_kwd": 22}
        )
        self.assertEqual(out["annual_value_kwd"], 5280.0)
        self.assertEqual(out["currency"], "KWD")
        with self.assertRaises(ValueError):
            mroledger.compute_roi({"weeks_per_year": 48})

    def test_cli_writes_to_json_store(self):
        rec = row_to_record(self.rows[0])
        with tempfile.TemporaryDirectory() as tmp:
            store = os.path.join(tmp, "decisions.json")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = cli.main(["mroledger", "--data", CMAPSS, "--record", json.dumps(rec), "--store", store])
            self.assertEqual(code, 0)
            rows = DecisionStore(store).load()
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["record"]["deployment"], "MROLEDGER")


if __name__ == "__main__":
    unittest.main()
