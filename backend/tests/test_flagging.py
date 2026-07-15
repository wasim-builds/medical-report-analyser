"""Tests for the flagging service."""
import pytest
from app.services.flagging import classify_metric, flag_metrics, compute_overall_risk


def test_classify_normal_hemoglobin():
    result = classify_metric("hemoglobin", 14.0)
    assert result["status"] == "normal"
    assert result["reference_min"] == 12.0
    assert result["reference_max"] == 17.5
    assert result["category"] == "CBC"


def test_classify_low_hemoglobin():
    result = classify_metric("hemoglobin", 9.0)
    assert result["status"] == "low"


def test_classify_critical_hemoglobin():
    result = classify_metric("hemoglobin", 5.0)
    assert result["status"] == "critical"


def test_classify_high_cholesterol():
    result = classify_metric("total cholesterol", 220.0)
    assert result["status"] == "high"


def test_classify_high_glucose():
    result = classify_metric("glucose", 130.0)
    assert result["status"] == "high"


def test_classify_critical_glucose():
    result = classify_metric("glucose", 40.0)
    assert result["status"] == "critical"


def test_classify_unknown_metric():
    result = classify_metric("unknown_metric_xyz", 5.0)
    assert result["status"] == "normal"
    assert result["category"] == "Other"


def test_flag_metrics_list():
    metrics = [
        {"name": "Hemoglobin", "value": 7.5, "unit": "g/dL", "category": "CBC"},
        {"name": "WBC", "value": 6.0, "unit": "10^3/µL", "category": "CBC"},
    ]
    flagged = flag_metrics(metrics)
    # 7.5 is below ref min (12.0) but above critical threshold (7.0) → low
    assert flagged[0]["status"] == "low"
    assert flagged[1]["status"] == "normal"


def test_flag_metrics_critical_hemoglobin_low():
    metrics = [{"name": "Hemoglobin", "value": 5.0, "unit": "g/dL", "category": "CBC"}]
    flagged = flag_metrics(metrics)
    # 5.0 is below critical threshold (7.0) → critical
    assert flagged[0]["status"] == "critical"


def test_compute_overall_risk_urgent():
    metrics = [{"status": "critical"}, {"status": "normal"}]
    assert compute_overall_risk(metrics) == "urgent"


def test_compute_overall_risk_monitor():
    metrics = [{"status": "high"}, {"status": "normal"}]
    assert compute_overall_risk(metrics) == "monitor"


def test_compute_overall_risk_normal():
    metrics = [{"status": "normal"}, {"status": "normal"}]
    assert compute_overall_risk(metrics) == "normal"
