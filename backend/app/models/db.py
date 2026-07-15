import uuid
from datetime import datetime, date
from typing import Optional, List
from enum import Enum
from sqlmodel import SQLModel, Field, Relationship


class FileType(str, Enum):
    pdf = "pdf"
    image = "image"
    text = "text"


class ReportStatus(str, Enum):
    pending = "pending"
    processing = "processing"
    done = "done"
    error = "error"


class RiskLevel(str, Enum):
    normal = "normal"
    monitor = "monitor"
    urgent = "urgent"


class MetricStatus(str, Enum):
    normal = "normal"
    low = "low"
    high = "high"
    critical = "critical"


# ─── Report ──────────────────────────────────────────────────────────────────

class Report(SQLModel, table=True):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    filename: str
    file_type: FileType
    file_hash: str = Field(index=True)  # MD5 for caching
    status: ReportStatus = Field(default=ReportStatus.pending)
    error_message: Optional[str] = None
    patient_name: Optional[str] = None
    report_date: Optional[str] = None  # stored as ISO date string
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None

    analyses: List["Analysis"] = Relationship(back_populates="report")


# ─── Analysis ─────────────────────────────────────────────────────────────────

class Analysis(SQLModel, table=True):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    report_id: str = Field(foreign_key="report.id")
    summary: str
    report_type: str  # e.g. "CBC", "Lipid Panel", "Comprehensive Metabolic"
    risk_level: RiskLevel = Field(default=RiskLevel.normal)
    recommendations: str  # JSON list stored as string
    medicines: Optional[str] = None # JSON list of medicines stored as string
    disclaimer: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    report: Optional[Report] = Relationship(back_populates="analyses")
    metrics: List["Metric"] = Relationship(back_populates="analysis")


# ─── Metric ───────────────────────────────────────────────────────────────────

class Metric(SQLModel, table=True):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    analysis_id: str = Field(foreign_key="analysis.id")
    name: str
    value: float
    unit: str
    reference_min: Optional[float] = None
    reference_max: Optional[float] = None
    status: MetricStatus = Field(default=MetricStatus.normal)
    category: str  # e.g. "CBC", "Lipid", "Metabolic"

    analysis: Optional[Analysis] = Relationship(back_populates="metrics")
