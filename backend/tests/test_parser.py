"""Tests for the parser service."""
import pytest
from app.services.parser import detect_report_type, get_file_type, compute_md5, parse_text


def test_detect_cbc():
    text = "Patient CBC Report: Hemoglobin 12.5 g/dL, WBC 6.5, RBC 4.5, Platelets 250"
    assert detect_report_type(text) == "CBC"


def test_detect_lipid():
    text = "Lipid Panel Results: Total Cholesterol 195, LDL 110, HDL 55, Triglycerides 140"
    assert detect_report_type(text) == "Lipid Panel"


def test_detect_thyroid():
    text = "Thyroid Function Test: TSH 2.5 mIU/L, T3 150 ng/dL, T4 8.0 µg/dL"
    assert detect_report_type(text) == "Thyroid Panel"


def test_detect_unknown():
    text = "Random text without any medical keywords here."
    result = detect_report_type(text)
    assert result == "General Medical Report"


def test_get_file_type_pdf():
    assert get_file_type("report.pdf") == "pdf"


def test_get_file_type_image():
    assert get_file_type("scan.jpg") == "image"
    assert get_file_type("scan.png") == "image"


def test_get_file_type_text():
    assert get_file_type("report.txt") == "text"


def test_compute_md5_consistent():
    data = b"test medical report content"
    assert compute_md5(data) == compute_md5(data)
    assert len(compute_md5(data)) == 32


def test_parse_text_utf8():
    content = b"Hemoglobin: 13.5 g/dL"
    result = parse_text(content)
    assert "Hemoglobin" in result
