from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.models.db import FileType, ReportStatus, RiskLevel, MetricStatus


# ─── Metric Schemas ───────────────────────────────────────────────────────────

class MetricResponse(BaseModel):
    id: str
    name: str
    value: float
    unit: str
    reference_min: Optional[float]
    reference_max: Optional[float]
    status: MetricStatus
    category: str


# ─── Analysis Schemas ─────────────────────────────────────────────────────────

class AnalysisResponse(BaseModel):
    id: str
    report_type: str
    summary: str
    risk_level: RiskLevel
    recommendations: List[str]
    medicines: Optional[List[dict]] = None
    disclaimer: str
    metrics: List[MetricResponse]
    created_at: datetime


# ─── Report Schemas ───────────────────────────────────────────────────────────

class ReportResponse(BaseModel):
    id: str
    filename: str
    file_type: FileType
    status: ReportStatus
    patient_name: Optional[str]
    report_date: Optional[str]
    created_at: datetime
    error_message: Optional[str]
    analysis: Optional[AnalysisResponse] = None


class ReportListItem(BaseModel):
    id: str
    filename: str
    file_type: FileType
    status: ReportStatus
    patient_name: Optional[str]
    risk_level: Optional[RiskLevel] = None
    created_at: datetime


# ─── Gemini AI Output Schema (enforced via function calling) ──────────────────

class GeminiMetric(BaseModel):
    name: str
    value: float
    unit: str
    reference_min: Optional[float] = None
    reference_max: Optional[float] = None
    status: str  # normal | low | high | critical
    category: str


class GeminiAnalysisOutput(BaseModel):
    report_type: str
    patient_name: Optional[str] = None
    report_date: Optional[str] = None
    summary: str
    risk_level: str  # normal | monitor | urgent
    metrics: List[GeminiMetric]
    recommendations: List[str]
    medicines: Optional[List[dict]] = None
    disclaimer: str
