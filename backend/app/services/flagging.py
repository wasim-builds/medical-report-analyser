"""
Flagging Service — classifies metric values as normal/low/high/critical.
Pure Python logic: zero AI calls, instant results.
"""
from typing import List, Dict, Any
from app.services.reference_ranges import get_reference_range


CRITICAL_THRESHOLDS = {
    # metric_name_lower: (critical_low, critical_high)
    "glucose": (50.0, 400.0),
    "blood glucose": (50.0, 400.0),
    "potassium": (2.5, 6.5),
    "sodium": (120.0, 160.0),
    "hemoglobin": (7.0, 20.0),
    "hgb": (7.0, 20.0),
    "platelets": (50.0, 1000.0),
    "wbc": (2.0, 30.0),
    "calcium": (7.0, 12.0),
}


def classify_metric(name: str, value: float) -> Dict[str, Any]:
    """
    Given a metric name and numeric value, return a dict with:
    - status: normal | low | high | critical
    - reference_min, reference_max, unit, category (from lookup table)
    """
    key = name.strip().lower()
    ref = get_reference_range(key)

    if ref is None:
        return {
            "status": "normal",
            "reference_min": None,
            "reference_max": None,
            "unit": "",
            "category": "Other",
        }

    ref_min, ref_max, unit, category = ref
    status = "normal"

    # Check critical thresholds first
    crit = CRITICAL_THRESHOLDS.get(key)
    if crit:
        crit_low, crit_high = crit
        if value < crit_low or value > crit_high:
            status = "critical"
        elif value < ref_min:
            status = "low"
        elif value > ref_max:
            status = "high"
    else:
        if value < ref_min:
            status = "low"
        elif value > ref_max:
            status = "high"

    return {
        "status": status,
        "reference_min": ref_min,
        "reference_max": ref_max,
        "unit": unit,
        "category": category,
    }


def flag_metrics(metrics: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Enrich a list of metric dicts with status and reference ranges.
    Each metric must have: {name, value}
    """
    flagged = []
    for m in metrics:
        info = classify_metric(m.get("name", ""), m.get("value", 0.0))
        flagged.append({
            **m,
            "status": m.get("status") or info["status"],
            "reference_min": m.get("reference_min") or info["reference_min"],
            "reference_max": m.get("reference_max") or info["reference_max"],
            "unit": m.get("unit") or info["unit"],
            "category": m.get("category") or info["category"],
        })
    return flagged


def compute_overall_risk(metrics: List[Dict[str, Any]]) -> str:
    """Determine overall risk: urgent > monitor > normal."""
    statuses = [m.get("status", "normal") for m in metrics]
    if "critical" in statuses:
        return "urgent"
    if "high" in statuses or "low" in statuses:
        return "monitor"
    return "normal"
