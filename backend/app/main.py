"""
MediScan AI — FastAPI Application Entry Point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
import logging

from app.database import create_db_and_tables
from app.routers import reports
from app.config import OLLAMA_MODEL, OLLAMA_HOST

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="MediScan AI",
    description="🏥 Intelligent Medical Report Analyser — powered by local Ollama LLM (no API limits)",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(reports.router)


@app.on_event("startup")
def on_startup():
    logger.info("Creating database tables...")
    create_db_and_tables()
    logger.info(f"MediScan AI v2.0 started 🚀 — Model: {OLLAMA_MODEL} @ {OLLAMA_HOST}")


@app.get("/api/health")
async def health_check():
    from app.services.gemini_service import check_ollama_health
    ollama = await check_ollama_health()
    return {
        "status": "ok",
        "service": "MediScan AI",
        "version": "2.0.0",
        "ai_backend": "Ollama (local — no API limits)",
        "model": OLLAMA_MODEL,
        "ollama": ollama,
    }


@app.get("/api/models")
async def list_models():
    """List available local Ollama models."""
    from app.services.gemini_service import check_ollama_health
    return await check_ollama_health()


# Serve React frontend static files
frontend_path = Path(__file__).parent.parent.parent / "frontend-react" / "dist"
if frontend_path.exists():
    app.mount("/assets", StaticFiles(directory=str(frontend_path / "assets")), name="assets")

    @app.get("/", include_in_schema=False)
    def serve_frontend():
        return FileResponse(str(frontend_path / "index.html"))

    @app.get("/{full_path:path}", include_in_schema=False)
    def catch_all(full_path: str):
        file_path = frontend_path / full_path
        if file_path.exists() and file_path.is_file():
            return FileResponse(str(file_path))
        return FileResponse(str(frontend_path / "index.html"))
