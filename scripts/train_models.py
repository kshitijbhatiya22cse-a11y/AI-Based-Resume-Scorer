"""Compare models that predict the resume score from its features.

Run from the project root (after build_dataset.py):
    python scripts/train_models.py
"""
from pathlib import Path

import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_validate
from xgboost import XGBRegressor

ROOT = Path(__file__).resolve().parent.parent


def main():
    table = pd.read_csv(ROOT / "data" / "dataset.csv")
    X = table.drop(columns=["resume_id", "score"])    # the features (inputs)
    y = table["score"]                                # the score (what we predict)

    folds = KFold(n_splits=5, shuffle=True, random_state=42)

    models = {
        "Always guess the average": DummyRegressor(strategy="mean"),
        "Linear regression": LinearRegression(),
        "XGBoost": XGBRegressor(
            n_estimators=200,      # how many small decision trees to build, one after another
            max_depth=3,           # how deep each tree may go (small = harder to memorise)
            learning_rate=0.05,    # how much each new tree is allowed to correct
            subsample=0.8,         # each tree sees a random 80% of the resumes
            random_state=42,
        ),
    }
    print(f"{len(table)} resumes, {X.shape[1]} features\n")
    for name, model in models.items():
        result = cross_validate(model, X, y, cv=folds,
                                scoring=("neg_mean_absolute_error", "r2"),
                                return_train_score=True)
        mae = -result["test_neg_mean_absolute_error"].mean()
        r2 = result["test_r2"].mean()
        train_r2 = result["train_r2"].mean()
        print(f"{name:26s} off by {mae:5.1f} points | R2 on unseen data = {r2:.2f}"
              f" | R2 on its own training data = {train_r2:.2f}")


if __name__ == "__main__":
    main()