"""
Reports router — all /api/reports endpoints.
"""
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks, Depends
from sqlmodel import Session, select

from app.config import MAX_FILE_SIZE_MB, ALLOWED_EXTENSIONS, REPORT_EXPIRY_HOURS
from app.database import get_session
from app.models.db import Report, Analysis, Metric, ReportStatus, MetricStatus, RiskLevel
from app.schemas.schemas import ReportResponse, ReportListItem, AnalysisResponse, MetricResponse
from app.services.parser import compute_md5, parse_pdf, parse_text, detect_report_type, get_file_type
from app.services.gemini_service import analyse_report
from app.services.flagging import flag_metrics, compute_overall_risk

router = APIRouter(prefix="/api/reports", tags=["reports"])


# ─── Background Analysis Task ────────────────────────────────────────────────

async def run_analysis(report_id: str, file_bytes: bytes, filename: str, file_type: str, language: str = "English"):
    """Background task: parse → AI analyse → flag → store results."""
    from app.database import engine
    with Session(engine) as session:
        report = session.get(Report, report_id)
        if not report:
            return

        try:
            report.status = ReportStatus.processing
            session.add(report)
            session.commit()

            # 1. Parse document
            text_content = None
            image_bytes = None

            if file_type == "pdf":
                text_content = parse_pdf(file_bytes)
            elif file_type == "text":
                text_content = parse_text(file_bytes)
            else:
                image_bytes = file_bytes  # Vision mode

            # 2. Call Gemini (one API call total)
            gemini_result = await analyse_report(
                text_content=text_content,
                image_bytes=image_bytes,
                filename=filename,
                language=language,
            )

            # 3. Enrich metrics with local flagging (pure Python)
            raw_metrics = [m.model_dump() for m in gemini_result.metrics]
            enriched_metrics = flag_metrics(raw_metrics)

            # 4. Override risk level with computed value (more reliable)
            computed_risk = compute_overall_risk(enriched_metrics)
            final_risk = computed_risk if computed_risk == "urgent" else gemini_result.risk_level

            # 5. Update report metadata
            report.patient_name = gemini_result.patient_name
            report.report_date = gemini_result.report_date

            # 6. Store Analysis
            analysis = Analysis(
                report_id=report_id,
                summary=gemini_result.summary,
                report_type=gemini_result.report_type,
                risk_level=RiskLevel(final_risk),
                recommendations=json.dumps(gemini_result.recommendations),
                medicines=json.dumps(gemini_result.medicines) if gemini_result.medicines else None,
                disclaimer=gemini_result.disclaimer,
            )
            session.add(analysis)
            session.flush()

            # 7. Store Metrics
            for m in enriched_metrics:
                metric = Metric(
                    analysis_id=analysis.id,
                    name=m.get("name", ""),
                    value=float(m.get("value", 0)),
                    unit=m.get("unit", ""),
                    reference_min=m.get("reference_min"),
                    reference_max=m.get("reference_max"),
                    status=MetricStatus(m.get("status", "normal")),
                    category=m.get("category", "Other"),
                )
                session.add(metric)

            # 8. Mark done
            report.status = ReportStatus.done
            report.expires_at = datetime.utcnow() + timedelta(hours=REPORT_EXPIRY_HOURS)
            session.add(report)
            session.commit()

        except Exception as e:
            report.status = ReportStatus.error
            report.error_message = str(e)[:500]
            session.add(report)
            session.commit()


# ─── Endpoints ────────────────────────────────────────────────────────────────

@router.post("/upload", response_model=ReportResponse, status_code=202)
async def upload_report(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    language: str = "English",
    session: Session = Depends(get_session),
):
    """Upload a medical report (PDF, image, or text). Analysis runs in the background."""
    # Validate extension
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"Unsupported file type: {ext}. Allowed: {ALLOWED_EXTENSIONS}")

    # Read & validate size
    file_bytes = await file.read()
    size_mb = len(file_bytes) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise HTTPException(413, f"File too large ({size_mb:.1f} MB). Max {MAX_FILE_SIZE_MB} MB.")

    file_hash = compute_md5(file_bytes)
    file_type = get_file_type(file.filename or "file.txt")

    # Check cache — same file already analysed?
    existing = session.exec(
        select(Report).where(
            Report.file_hash == file_hash,
            Report.status == ReportStatus.done,
        )
    ).first()

    if existing:
        return _build_report_response(existing, session)

    # Create report record
    report = Report(
        filename=file.filename or "upload",
        file_type=file_type,
        file_hash=file_hash,
    )
    session.add(report)
    session.commit()
    session.refresh(report)

    # Queue background analysis
    background_tasks.add_task(run_analysis, report.id, file_bytes, file.filename or "", file_type, language)

    return _build_report_response(report, session)


@router.get("/", response_model=List[ReportListItem])
def list_reports(
    skip: int = 0,
    limit: int = 20,
    session: Session = Depends(get_session),
):
    """List all reports, newest first."""
    reports = session.exec(
        select(Report).order_by(Report.created_at.desc()).offset(skip).limit(limit)
    ).all()

    items = []
    for r in reports:
        analysis = session.exec(
            select(Analysis).where(Analysis.report_id == r.id)
        ).first()
        items.append(ReportListItem(
            id=r.id,
            filename=r.filename,
            file_type=r.file_type,
            status=r.status,
            patient_name=r.patient_name,
            risk_level=analysis.risk_level if analysis else None,
            created_at=r.created_at,
        ))
    return items


@router.get("/{report_id}", response_model=ReportResponse)
def get_report(report_id: str, session: Session = Depends(get_session)):
    """Get a single report with its full analysis."""
    report = session.get(Report, report_id)
    if not report:
        raise HTTPException(404, "Report not found")
    return _build_report_response(report, session)


@router.delete("/{report_id}", status_code=204)
def delete_report(report_id: str, session: Session = Depends(get_session)):
    """Delete a report and all associated data."""
    report = session.get(Report, report_id)
    if not report:
        raise HTTPException(404, "Report not found")

    # Cascade delete metrics and analyses
    analyses = session.exec(select(Analysis).where(Analysis.report_id == report_id)).all()
    for a in analyses:
        metrics = session.exec(select(Metric).where(Metric.analysis_id == a.id)).all()
        for m in metrics:
            session.delete(m)
        session.delete(a)
    session.delete(report)
    session.commit()


# ─── Helper ──────────────────────────────────────────────────────────────────

def _build_report_response(report: Report, session: Session) -> ReportResponse:
    analysis_obj = session.exec(
        select(Analysis).where(Analysis.report_id == report.id)
    ).first()

    analysis_response = None
    if analysis_obj:
        metrics_db = session.exec(
            select(Metric).where(Metric.analysis_id == analysis_obj.id)
        ).all()
        metrics_resp = [
            MetricResponse(
                id=m.id,
                name=m.name,
                value=m.value,
                unit=m.unit,
                reference_min=m.reference_min,
                reference_max=m.reference_max,
                status=m.status,
                category=m.category,
            )
            for m in metrics_db
        ]
        try:
            recs = json.loads(analysis_obj.recommendations)
        except Exception:
            recs = [analysis_obj.recommendations]
            
        meds = None
        if analysis_obj.medicines:
            try:
                meds = json.loads(analysis_obj.medicines)
            except Exception:
                pass

        analysis_response = AnalysisResponse(
            id=analysis_obj.id,
            report_type=analysis_obj.report_type,
            summary=analysis_obj.summary,
            risk_level=analysis_obj.risk_level,
            recommendations=recs,
            medicines=meds,
            disclaimer=analysis_obj.disclaimer,
            metrics=metrics_resp,
            created_at=analysis_obj.created_at,
        )

    return ReportResponse(
        id=report.id,
        filename=report.filename,
        file_type=report.file_type,
        status=report.status,
        patient_name=report.patient_name,
        report_date=report.report_date,
        created_at=report.created_at,
        error_message=report.error_message,
        analysis=analysis_response,
    )
