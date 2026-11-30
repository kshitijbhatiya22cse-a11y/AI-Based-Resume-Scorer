"""Build one table (data/dataset.csv): the features of every synthetic resume plus its score.

Run from the project root:
    python scripts/build_dataset.py
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))      # lets this script import from app/
from app.features import extract_features

SYNTHETIC = ROOT / "data" / "synthetic"


def main():
    labels = pd.read_csv(SYNTHETIC / "labels.csv")

    rows = []
    for resume_id in labels["resume_id"]:
        text = (SYNTHETIC / f"{resume_id}.txt").read_text(encoding="utf-8")
        features = extract_features(text)      # a dict of numbers for this one resume
        features["resume_id"] = resume_id
        rows.append(features)

    table = pd.DataFrame(rows)                        # a list of dicts becomes a table
    table = table.merge(labels, on="resume_id")       # attach each resume's score
    table.to_csv(ROOT / "data" / "dataset.csv", index=False)

    print("Table size (rows, columns):", table.shape)
    print(table.head())


if __name__ == "__main__":
    main()