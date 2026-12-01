from pathlib import Path

import joblib
import pandas as pd

from app.extract import extract_text
from app.features import extract_features

MODEL_FILE = Path(__file__).resolve().parent.parent / "models" / "score_model.joblib"
_bundle = None          # the model is loaded once, the first time it is needed


def _load_model():
    global _bundle
    if _bundle is None:
        _bundle = joblib.load(MODEL_FILE)
    return _bundle


def score_text(text):
    """Score resume text. Returns {"score": 0-100, "features": {...}}."""
    bundle = _load_model()
    features = extract_features(text)
    row = pd.DataFrame([features])[bundle["features"]]     # same column order as training
    score = float(bundle["model"].predict(row)[0])
    return {"score": round(min(max(score, 0), 100), 1), "features": features}


def score_pdf(filepath):
    """Score a resume PDF."""
    return score_text(extract_text(filepath))