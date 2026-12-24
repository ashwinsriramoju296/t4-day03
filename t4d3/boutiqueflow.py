"""BOUTIQUEFLOW: boutique stock-exception triage for a Monaco retail group.

Archetype: Monaco retail group (simulated). Industry: Retail.
No dataset. Deterministic rule service. Input records must be marked
synthetic: true so the module cannot be mistaken for live client data.
"""

from __future__ import annotations

import math

DEPLOYMENT = "BOUTIQUEFLOW"
ARCHETYPE_CLIENT = "Monaco retail group"
INDUSTRY = "Retail"
COUNTRY = "Monaco"
CURRENCY = "EUR"
DATASET = "none (deterministic rules; synthetic test fixture only)"

ROI_FORMULA = (
    "annual_value_eur = stock_review_hours_saved_per_week * weeks_per_year * loaded_hourly_cost_eur"
)
ROI_KEYS = ("stock_review_hours_saved_per_week", "weeks_per_year", "loaded_hourly_cost_eur")
ROI_NOTE = "Assumptions are inputs, not claims about any client. No client figure is asserted."

ALLOWED = {
    "sku_class": {"ready-to-wear", "leather-goods", "jewellery", "footwear"},
    "sell_through": {"slow", "normal", "fast"},
    "tourist_season": {"peak", "shoulder", "low"},
}


def validate_record(record: dict) -> dict:
    if not isinstance(record, dict):
        raise ValueError("record must be a JSON object")
    if record.get("synthetic") is not True:
        raise ValueError("rule-based deployment accepts only records marked synthetic: true")
    required = ["record_ref"] + list(ALLOWED) + ["days_of_cover", "supplier_lead_days"]
    missing = [k for k in required if k not in record]
    if missing:
        raise ValueError("missing required field(s): " + ", ".join(sorted(missing)))
    ref = record["record_ref"]
    if not isinstance(ref, str) or not ref.strip():
        raise ValueError("record_ref must be a non-empty string")
    clean = {"synthetic": True, "record_ref": ref.strip()}
    for name, allowed in ALLOWED.items():
        if record[name] not in allowed:
            raise ValueError(f"invalid {name}={record[name]!r}; allowed: {', '.join(sorted(allowed))}")
        clean[name] = record[name]
    for name, low, high in (("days_of_cover", 0, 180), ("supplier_lead_days", 1, 120)):
        value = record[name]
        if isinstance(value, bool) or not isinstance(value, int) or value < low or value > high:
            raise ValueError(f"{name} must be an integer between {low} and {high}")
        clean[name] = value
    return clean


def decide(record: dict) -> dict:
    clean = validate_record(record)
    if clean["days_of_cover"] <= clean["supplier_lead_days"] and clean["sell_through"] == "fast":
        level, action = "RED", "REORDER_NOW_AND_EXPEDITE"
    elif clean["days_of_cover"] > 90 and clean["sell_through"] == "slow":
        level, action = "AMBER", "PLAN_MARKDOWN_REVIEW"
    elif (
        clean["tourist_season"] == "peak"
        and clean["days_of_cover"] < 2 * clean["supplier_lead_days"]
        and clean["sell_through"] != "slow"
    ):
        level, action = "AMBER", "RAISE_SAFETY_STOCK"
    else:
        level, action = "GREEN", "HOLD_CURRENT_PLAN"
    return {
        "deployment": DEPLOYMENT,
        "record_ref": clean["record_ref"],
        "synthetic": True,
        "exception_level": level,
        "action": action,
        "simulated": True,
        "archetype_client": ARCHETYPE_CLIENT,
        "dataset": DATASET,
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
    value = values["stock_review_hours_saved_per_week"] * values["weeks_per_year"] * values["loaded_hourly_cost_eur"]
    return {
        "deployment": DEPLOYMENT,
        "currency": CURRENCY,
        "formula": ROI_FORMULA,
        "assumptions": values,
        "annual_value_eur": round(value, 2),
        "note": ROI_NOTE,
    }
