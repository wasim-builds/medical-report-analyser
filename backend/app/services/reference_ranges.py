"""
Medical report reference ranges for common lab tests.
Used by the flagging service to classify values WITHOUT AI calls.
Source: WHO/NIH/ARUP standard reference ranges (adult, general population).
"""

# Format: "metric_name_lower": (min, max, unit, category)
REFERENCE_RANGES = {
    # ── Complete Blood Count (CBC) ───────────────────────────────────────────
    "hemoglobin": (12.0, 17.5, "g/dL", "CBC"),
    "hgb": (12.0, 17.5, "g/dL", "CBC"),
    "hematocrit": (36.0, 52.0, "%", "CBC"),
    "hct": (36.0, 52.0, "%", "CBC"),
    "rbc": (4.2, 5.9, "10^6/µL", "CBC"),
    "wbc": (4.5, 11.0, "10^3/µL", "CBC"),
    "platelets": (150.0, 400.0, "10^3/µL", "CBC"),
    "plt": (150.0, 400.0, "10^3/µL", "CBC"),
    "mcv": (80.0, 100.0, "fL", "CBC"),
    "mch": (27.0, 33.0, "pg", "CBC"),
    "mchc": (32.0, 36.0, "g/dL", "CBC"),
    "neutrophils": (1.8, 7.7, "10^3/µL", "CBC"),
    "lymphocytes": (1.0, 4.8, "10^3/µL", "CBC"),
    "monocytes": (0.2, 0.8, "10^3/µL", "CBC"),
    "eosinophils": (0.0, 0.5, "10^3/µL", "CBC"),
    "basophils": (0.0, 0.1, "10^3/µL", "CBC"),

    # ── Lipid Panel ──────────────────────────────────────────────────────────
    "total cholesterol": (0.0, 200.0, "mg/dL", "Lipid"),
    "cholesterol": (0.0, 200.0, "mg/dL", "Lipid"),
    "ldl": (0.0, 100.0, "mg/dL", "Lipid"),
    "ldl cholesterol": (0.0, 100.0, "mg/dL", "Lipid"),
    "hdl": (40.0, 999.0, "mg/dL", "Lipid"),
    "hdl cholesterol": (40.0, 999.0, "mg/dL", "Lipid"),
    "triglycerides": (0.0, 150.0, "mg/dL", "Lipid"),

    # ── Metabolic Panel ──────────────────────────────────────────────────────
    "glucose": (70.0, 99.0, "mg/dL", "Metabolic"),
    "blood glucose": (70.0, 99.0, "mg/dL", "Metabolic"),
    "fasting glucose": (70.0, 99.0, "mg/dL", "Metabolic"),
    "hba1c": (0.0, 5.7, "%", "Metabolic"),
    "creatinine": (0.6, 1.2, "mg/dL", "Metabolic"),
    "bun": (7.0, 20.0, "mg/dL", "Metabolic"),
    "sodium": (136.0, 145.0, "mEq/L", "Metabolic"),
    "potassium": (3.5, 5.0, "mEq/L", "Metabolic"),
    "chloride": (98.0, 107.0, "mEq/L", "Metabolic"),
    "calcium": (8.5, 10.5, "mg/dL", "Metabolic"),
    "albumin": (3.5, 5.0, "g/dL", "Metabolic"),
    "total protein": (6.0, 8.3, "g/dL", "Metabolic"),
    "alt": (7.0, 56.0, "U/L", "Liver"),
    "sgpt": (7.0, 56.0, "U/L", "Liver"),
    "ast": (10.0, 40.0, "U/L", "Liver"),
    "sgot": (10.0, 40.0, "U/L", "Liver"),
    "alkaline phosphatase": (44.0, 147.0, "U/L", "Liver"),
    "alp": (44.0, 147.0, "U/L", "Liver"),
    "bilirubin": (0.1, 1.2, "mg/dL", "Liver"),
    "total bilirubin": (0.1, 1.2, "mg/dL", "Liver"),

    # ── Thyroid ──────────────────────────────────────────────────────────────
    "tsh": (0.4, 4.0, "mIU/L", "Thyroid"),
    "t3": (80.0, 200.0, "ng/dL", "Thyroid"),
    "t4": (5.0, 12.0, "µg/dL", "Thyroid"),
    "free t3": (2.3, 4.1, "pg/mL", "Thyroid"),
    "free t4": (0.8, 1.8, "ng/dL", "Thyroid"),

    # ── Vitamins & Minerals ──────────────────────────────────────────────────
    "vitamin d": (30.0, 100.0, "ng/mL", "Vitamins"),
    "vitamin b12": (200.0, 900.0, "pg/mL", "Vitamins"),
    "ferritin": (12.0, 300.0, "ng/mL", "Vitamins"),
    "iron": (60.0, 170.0, "µg/dL", "Vitamins"),
    "uric acid": (2.4, 7.0, "mg/dL", "Metabolic"),
}


def get_reference_range(metric_name: str):
    """Return (min, max, unit, category) or None if unknown."""
    key = metric_name.strip().lower()
    return REFERENCE_RANGES.get(key)
