import contextlib
import io
import json
import os
import tempfile
import unittest

from t4d3 import boutiqueflow, cli
from t4d3.store import DecisionStore

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURE = os.path.join(ROOT, "tests", "fixtures", "boutiqueflow_synthetic.json")


def load_fixture(**over):
    with open(FIXTURE, encoding="utf-8") as handle:
        rec = json.load(handle)
    rec.update(over)
    return rec


class BoutiqueFlowTests(unittest.TestCase):
    def test_fixture_is_marked_synthetic(self):
        rec = load_fixture()
        self.assertIs(rec["synthetic"], True)
        self.assertEqual(rec["_note"], "synthetic test fixture; not real client data")

    def test_fast_sku_short_cover_is_red(self):
        out = boutiqueflow.decide(load_fixture())
        self.assertEqual(out["exception_level"], "RED")
        self.assertEqual(out["action"], "REORDER_NOW_AND_EXPEDITE")
        self.assertEqual(out["archetype_client"], "Monaco retail group")

    def test_slow_sku_high_cover_is_markdown_review(self):
        out = boutiqueflow.decide(
            load_fixture(sell_through="slow", days_of_cover=120, tourist_season="low", supplier_lead_days=20)
        )
        self.assertEqual(out["exception_level"], "AMBER")
        self.assertEqual(out["action"], "PLAN_MARKDOWN_REVIEW")

    def test_peak_season_safety_stock(self):
        out = boutiqueflow.decide(
            load_fixture(sell_through="normal", days_of_cover=25, tourist_season="peak", supplier_lead_days=20)
        )
        self.assertEqual(out["exception_level"], "AMBER")
        self.assertEqual(out["action"], "RAISE_SAFETY_STOCK")

    def test_standard_sku_is_green(self):
        out = boutiqueflow.decide(
            load_fixture(sell_through="normal", days_of_cover=60, tourist_season="shoulder", supplier_lead_days=20)
        )
        self.assertEqual(out["exception_level"], "GREEN")
        self.assertEqual(out["action"], "HOLD_CURRENT_PLAN")

    def test_synthetic_flag_is_required(self):
        rec = load_fixture()
        rec["synthetic"] = False
        with self.assertRaises(ValueError):
            boutiqueflow.decide(rec)

    def test_invalid_input_is_rejected(self):
        with self.assertRaises(ValueError):
            boutiqueflow.decide(load_fixture(sku_class="spaceship"))
        with self.assertRaises(ValueError):
            boutiqueflow.decide(load_fixture(supplier_lead_days=0))
        with self.assertRaises(ValueError):
            boutiqueflow.decide(load_fixture(days_of_cover=999))
        with self.assertRaises(ValueError):
            boutiqueflow.decide(load_fixture(record_ref=""))

    def test_roi_is_a_formula_on_assumptions(self):
        out = boutiqueflow.compute_roi(
            {"stock_review_hours_saved_per_week": 2, "weeks_per_year": 40, "loaded_hourly_cost_eur": 30}
        )
        self.assertEqual(out["annual_value_eur"], 2400.0)
        with self.assertRaises(ValueError):
            boutiqueflow.compute_roi({"stock_review_hours_saved_per_week": 2})

    def test_cli_writes_to_json_store(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = os.path.join(tmp, "decisions.json")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = cli.main(["boutiqueflow", "--record", FIXTURE, "--store", store])
            self.assertEqual(code, 0)
            rows = DecisionStore(store).load()
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["record"]["deployment"], "BOUTIQUEFLOW")


if __name__ == "__main__":
    unittest.main()
