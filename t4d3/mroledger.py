"""MROLEDGER: engine shop-slot triage for a Kuwait aircraft MRO provider.

Archetype: Kuwait aircraft MRO provider (simulated). Industry: Aircraft MRO.
Dataset: NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set,
NASA Ames PCoE, Saxena & Goebel 2008 (train_FD001.txt mirror).
Method: sensor deviation from a reference median/MAD. Not an RUL claim.
"""

from __future__ import annotations

import csv
import math
import statistics
from dataclasses import dataclass, field

DEPLOYMENT = "MROLEDGER"
ARCHETYPE_CLIENT = "Kuwait aircraft MRO provider"
INDUSTRY = "Aircraft MRO"
COUNTRY = "Kuwait"
CURRENCY = "KWD"
DATASET = "NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set, NASA Ames PCoE, Saxena & Goebel 2008"

ROI_FORMULA = (
    "annual_value_kwd = inspection_planning_hours_saved_per_week * weeks_per_year * loaded_hourly_cost_kwd"
)
ROI_KEYS = ("inspection_planning_hours_saved_per_week", "weeks_per_year", "loaded_hourly_cost_kwd")
ROI_NOTE = "Assumptions are inputs, not claims about any client. No client figure is asserted."

SENSORS = ("s2", "s3", "s4", "s7", "s11", "s12", "s14")
SENSOR_RANGES = {
    "s2": (550.0, 750.0),
    "s3": (1300.0, 1750.0),
    "s4": (1100.0, 1600.0),
    "s7": (400.0, 700.0),
    "s11": (35.0, 60.0),
    "s12": (400.0, 650.0),
    "s14": (7600.0, 8500.0),
}
WATCH_BAND = 2.5
CRITICAL_BAND = 5.0


def validate_record(record: dict) -> dict:
    if not isinstance(record, dict):
        raise ValueError("record must be a JSON object")
    required = ["unit", "cycle"] + list(SENSORS)
    missing = [k for k in required if k not in record]
    if missing:
        raise ValueError("missing required field(s): " + ", ".join(sorted(missing)))
    clean = {}
    for name, low, high in (("unit", 1, 1000), ("cycle", 1, 1000)):
        value = record[name]
        if isinstance(value, bool) or not isinstance(value, int) or value < low or value > high:
            raise ValueError(f"{name} must be an integer between {low} and {high}")
        clean[name] = value
    for name, (low, high) in SENSOR_RANGES.items():
        value = record[name]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value != value:
            raise ValueError(f"{name} must be a number")
        if value < low or value > high:
            raise ValueError(f"{name} must be between {low} and {high}")
        clean[name] = float(value)
    return clean


@dataclass
class MroLedgerModel:
    n_rows: int = 0
    medians: dict = field(default_factory=dict)
    mads: dict = field(default_factory=dict)

    def train(self, rows: list[dict]) -> "MroLedgerModel":
        if not rows:
            raise ValueError("cannot train on zero rows")
        missing = [c for c in ["unit", "cycle"] + list(SENSORS) if c not in rows[0]]
        if missing:
            raise ValueError("dataset missing column(s): " + ", ".join(missing))
        values = {s: [float(r[s]) for r in rows] for s in SENSORS}
        self.medians = {s: statistics.median(values[s]) for s in SENSORS}
        self.mads = {s: statistics.median([abs(v - self.medians[s]) for v in values[s]]) for s in SENSORS}
        self.n_rows = len(rows)
        return self

    @classmethod
    def from_csv(cls, path: str, limit: int | None = None) -> "MroLedgerModel":
        with open(path, newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        if limit is not None:
            rows = rows[:limit]
        return cls().train(rows)

    def decide(self, record: dict) -> dict:
        if self.n_rows == 0:
            raise ValueError("model is not trained")
        clean = validate_record(record)
        deviations = []
        for sensor in SENSORS:
            scale = max(self.mads[sensor], 0.1)
            z = abs(clean[sensor] - self.medians[sensor]) / scale
            deviations.append({"sensor": sensor, "value": clean[sensor], "deviation_score": round(z, 3)})
        deviations.sort(key=lambda d: d["deviation_score"], reverse=True)
        health_score = round(sum(d["deviation_score"] for d in deviations[:2]) / 2, 3)
        if health_score >= CRITICAL_BAND:
            band, decision = "CRITICAL", "RESERVE_SHOP_SLOT_NOW"
        elif health_score >= WATCH_BAND:
            band, decision = "WATCH", "ADD_TO_NEXT_INSPECTION_WAVE"
        else:
            band, decision = "HEALTHY", "KEEP_FLYING_SCHEDULE"
        return {
            "deployment": DEPLOYMENT,
            "simulated": True,
            "archetype_client": ARCHETYPE_CLIENT,
            "unit": clean["unit"],
            "cycle": clean["cycle"],
            "health_score": health_score,
            "band": band,
            "decision": decision,
            "top_deviating_sensors": deviations[:3],
            "dataset": DATASET,
            "rows_used": self.n_rows,
            "note": "Condition index from sensor deviation only; not a remaining-useful-life claim.",
        }


def compute_roi(assumptions: dict) -> dict:
    if not isinstance(assumptions, dict):
        raise ValueError("assumptions must be a JSON object")
    missing = [k for k in ROI_KEYS if k not in assumptions]
    if missing:
        raise ValueError("missing assumption(s): " + ", ".join(missing))
    values = {}
    for k in ROI_KEYS:
        v = assumptions[k]
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0:
            raise ValueError(f"assumption {k} must be a non-negative number")
        values[k] = float(v)
    value = (
        values["inspection_planning_hours_saved_per_week"]
        * values["weeks_per_year"]
        * values["loaded_hourly_cost_kwd"]
    )
    return {
        "deployment": DEPLOYMENT,
        "currency": CURRENCY,
        "formula": ROI_FORMULA,
        "assumptions": values,
        "annual_value_kwd": round(value, 2),
        "note": ROI_NOTE,
    }
