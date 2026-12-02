import pandas as pd
import xgboost as xgb

from app.features import extract_features
from app.scorer import _load_model

# Several features measure the same thing, so we add their contributions together
# and show one friendly line per group.
GROUPS = {
    "Skills": ["num_skills", "num_listed_skills", "num_used_skills"],
    "Projects": ["num_projects", "has_projects"],
    "CGPA": ["cgpa", "has_cgpa"],
    "GitHub link": ["has_github"],
    "LinkedIn link": ["has_linkedin"],
    "Experience": ["has_experience"],
    "Achievements": ["has_achievements"],
}

TIPS = {
    "Skills": "List more relevant skills, and show them in your projects, not only in the skills section.",
    "Projects": "Add more projects, each with 2 to 3 bullet points on what you built and which tools you used.",
    "CGPA": "Add your CGPA to the Education section, for example: CGPA: 8.5/10.",
    "GitHub link": "Add your GitHub profile link.",
    "LinkedIn link": "Add your LinkedIn profile link.",
    "Experience": "Add internships or work experience, even short ones.",
    "Achievements": "Add achievements such as hackathons, contests, scholarships or certifications.",
}


def explain_text(text):
    """Score a resume and say which parts raised or lowered the score."""
    bundle = _load_model()
    features = extract_features(text)
    row = pd.DataFrame([features])[bundle["features"]]

    # One number per feature (SHAP values from XGBoost) + a last number: the starting score.
    contribs = bundle["model"].get_booster().predict(xgb.DMatrix(row), pred_contribs=True)[0]
    baseline = float(contribs[-1])
    by_feature = dict(zip(bundle["features"], map(float, contribs[:-1])))

    factors = []
    for name, members in GROUPS.items():
        points = sum(by_feature[m] for m in members)
        tip = TIPS[name]
        if name == "CGPA" and features["has_cgpa"]:
            tip = "Your CGPA is pulling the score down; strong projects and skills can balance it."
        factors.append({"name": name, "points": round(points, 1), "tip": tip})

    score = baseline + sum(by_feature.values())
    return {
        "score": round(min(max(score, 0), 100), 1),
        "baseline": round(baseline, 1),
        "strengths": sorted((f for f in factors if f["points"] > 0.5),
                            key=lambda f: -f["points"]),
        "improvements": sorted((f for f in factors if f["points"] < -0.5),
                               key=lambda f: f["points"]),
    }