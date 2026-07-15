"""API integration tests using FastAPI test client."""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
import os

# Use in-memory SQLite for tests, point to local Ollama (mocked)
os.environ["DATABASE_URL"] = "sqlite:///./test_mediscan.db"
os.environ["OLLAMA_MODEL"] = "llama3.2:3b"
os.environ["OLLAMA_HOST"] = "http://localhost:11434"

from app.main import app
from app.database import create_db_and_tables

create_db_and_tables()
client = TestClient(app)


def test_health_check():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_list_reports_empty():
    response = client.get("/api/reports/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_nonexistent_report():
    response = client.get("/api/reports/nonexistent-id")
    assert response.status_code == 404


@patch("app.routers.reports.run_analysis", new_callable=AsyncMock)
def test_upload_txt_report(mock_analysis):
    """Test uploading a text report — should return 202 and create a report record."""
    content = b"Patient CBC: Hemoglobin 12.5 g/dL, WBC 6.5 10^3/uL, Platelets 230"
    response = client.post(
        "/api/reports/upload",
        files={"file": ("test_report.txt", content, "text/plain")},
    )
    assert response.status_code == 202
    data = response.json()
    assert data["filename"] == "test_report.txt"
    assert data["status"] in ("pending", "processing")
    assert "id" in data


def test_upload_invalid_extension():
    content = b"some content"
    response = client.post(
        "/api/reports/upload",
        files={"file": ("report.docx", content, "application/octet-stream")},
    )
    assert response.status_code == 400


def test_upload_too_large():
    # 11 MB file
    content = b"x" * (11 * 1024 * 1024)
    response = client.post(
        "/api/reports/upload",
        files={"file": ("big.txt", content, "text/plain")},
    )
    assert response.status_code == 413


@patch("app.routers.reports.run_analysis", new_callable=AsyncMock)
def test_delete_report(mock_analysis):
    # Create a report first
    content = b"TSH: 2.5 mIU/L"
    response = client.post(
        "/api/reports/upload",
        files={"file": ("thyroid.txt", content, "text/plain")},
    )
    assert response.status_code == 202
    report_id = response.json()["id"]

    # Delete it
    del_response = client.delete(f"/api/reports/{report_id}")
    assert del_response.status_code == 204

    # Verify it's gone
    get_response = client.get(f"/api/reports/{report_id}")
    assert get_response.status_code == 404
