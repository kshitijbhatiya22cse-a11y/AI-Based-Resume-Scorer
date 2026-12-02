from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.scorer import MODEL_FILE

client = TestClient(app)
needs_model = pytest.mark.skipif(not MODEL_FILE.exists(), reason="model not trained yet")


def test_home_page_loads():
    response = client.get("/")
    assert response.status_code == 200
    assert "Resume Scorer" in response.text


def test_rejects_non_pdf():
    response = client.post("/api/score", files={"file": ("notes.txt", b"hello", "text/plain")})
    assert response.status_code == 400


def test_rejects_unreadable_pdf():
    response = client.post("/api/score", files={"file": ("resume.pdf", b"this is not a pdf", "application/pdf")})
    assert response.status_code == 400


SAMPLE = Path(__file__).resolve().parent.parent / "data" / "samples" / "Sample RESUME for project.pdf"


@needs_model
@pytest.mark.skipif(not SAMPLE.exists(), reason="sample resume not available")
def test_scores_a_real_pdf():
    response = client.post("/api/score", files={"file": (SAMPLE.name, SAMPLE.read_bytes(), "application/pdf")})
    assert response.status_code == 200
    assert 0 <= response.json()["score"] <= 100