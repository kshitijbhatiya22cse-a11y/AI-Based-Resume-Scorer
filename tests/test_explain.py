import pytest

from app.explain import explain_text
from app.scorer import MODEL_FILE, score_text
from tests.test_scorer import STRONG, WEAK

needs_model = pytest.mark.skipif(not MODEL_FILE.exists(), reason="model not trained yet")


@needs_model
def test_explained_score_matches_scorer():
    assert explain_text(STRONG)["score"] == score_text(STRONG)["score"]


@needs_model
def test_weak_resume_gets_improvement_tips():
    names = [f["name"] for f in explain_text(WEAK)["improvements"]]
    assert "Skills" in names
    assert "GitHub link" in names


@needs_model
def test_strong_resume_has_strengths_and_no_github_tip():
    result = explain_text(STRONG)
    assert result["strengths"]
    assert "GitHub link" not in [f["name"] for f in result["improvements"]]