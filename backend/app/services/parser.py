"""
Document Parser Service — extracts text from PDF, image, or plain text files.
Uses PyMuPDF for PDFs (fast, no external binary deps beyond the wheel).
Images are passed to Gemini Vision directly (no Tesseract needed).
"""
import hashlib
import io
from pathlib import Path
from typing import Tuple

try:
    import fitz  # PyMuPDF
    HAS_PYMUPDF = True
except ImportError:
    HAS_PYMUPDF = False


REPORT_TYPE_KEYWORDS = {
    "CBC": ["hemoglobin", "hematocrit", "rbc", "wbc", "platelets", "complete blood count", "cbc"],
    "Lipid Panel": ["cholesterol", "ldl", "hdl", "triglycerides", "lipid"],
    "Metabolic Panel": ["glucose", "creatinine", "bun", "sodium", "potassium", "metabolic"],
    "Liver Function": ["alt", "ast", "bilirubin", "alkaline phosphatase", "sgot", "sgpt", "liver"],
    "Thyroid Panel": ["tsh", "t3", "t4", "thyroid"],
    "Diabetes": ["hba1c", "glycated", "fasting glucose", "diabetes"],
    "Vitamin Panel": ["vitamin d", "vitamin b12", "ferritin", "folate"],
    "Urine Analysis": ["urine", "creatinine", "protein", "specific gravity"],
}


def compute_md5(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def parse_pdf(file_bytes: bytes) -> str:
    """Extract all text from a PDF file. Returns concatenated page text."""
    if not HAS_PYMUPDF:
        raise RuntimeError("PyMuPDF not installed. Install with: pip install PyMuPDF")
    
    text_parts = []
    with fitz.open(stream=file_bytes, filetype="pdf") as doc:
        for page in doc:
            text_parts.append(page.get_text())
    return "\n".join(text_parts)


def parse_text(file_bytes: bytes) -> str:
    """Decode a plain text file."""
    for encoding in ("utf-8", "latin-1", "ascii"):
        try:
            return file_bytes.decode(encoding)
        except UnicodeDecodeError:
            continue
    return file_bytes.decode("utf-8", errors="replace")


def detect_report_type(text: str) -> str:
    """
    Guess the report type from text keywords.
    Pure Python — no AI call needed.
    """
    text_lower = text.lower()
    scores = {}
    for report_type, keywords in REPORT_TYPE_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        if score > 0:
            scores[report_type] = score

    if not scores:
        return "General Medical Report"
    return max(scores, key=scores.get)


def get_file_type(filename: str) -> str:
    ext = Path(filename).suffix.lower()
    if ext == ".pdf":
        return "pdf"
    elif ext in (".png", ".jpg", ".jpeg"):
        return "image"
    elif ext == ".txt":
        return "text"
    return "text"
