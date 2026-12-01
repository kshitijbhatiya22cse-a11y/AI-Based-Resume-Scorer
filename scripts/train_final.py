"""Train the final XGBoost model on ALL the data and save it to models/score_model.joblib.

Run from the project root (after build_dataset.py):
    python scripts/train_final.py
"""
from pathlib import Path

import joblib
import pandas as pd
from xgboost import XGBRegressor

ROOT = Path(__file__).resolve().parent.parent
MODEL_FILE = ROOT / "models" / "score_model.joblib"


def main():
    table = pd.read_csv(ROOT / "data" / "dataset.csv")
    X = table.drop(columns=["resume_id", "score"])
    y = table["score"]

    # Same settings that did well in train_models.py
    model = XGBRegressor(n_estimators=200, max_depth=3, learning_rate=0.05,
                         subsample=0.8, random_state=42)
    model.fit(X, y)

    MODEL_FILE.parent.mkdir(exist_ok=True)
    # Save the feature names too, so the app always feeds columns in the same order
    joblib.dump({"model": model, "features": list(X.columns)}, MODEL_FILE)
    print(f"Trained on {len(table)} resumes and saved the model to {MODEL_FILE}")


if __name__ == "__main__":
    main()