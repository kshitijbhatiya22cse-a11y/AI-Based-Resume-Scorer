from app.sections import split_sections
from app.skills import extract_skills_by_section
import re

CGPA_PATTERN = re.compile(
    r"\b(?:cgpa|cgpi|gpa|cpi)\b[ \t]*[:=\-]?[ \t]*(\d{1,2}(?:\.\d{1,3})?)(?:[ \t]*/[ \t]*(\d{1,2}(?:\.\d+)?))?",
    re.IGNORECASE,
)


def extract_cgpa(text):
    """Return the CGPA as a number out of 10, or None if not found."""
    for match in CGPA_PATTERN.finditer(text):
        value = float(match.group(1))
        scale = float(match.group(2)) if match.group(2) else 10.0
        if 0 < value <= scale:
            return round(value / scale * 10, 2)
    return None

def extract_features(text):
    sections = split_sections(text)
    skills = extract_skills_by_section(sections)
    lowered = text.lower()

    return {
        "num_skills": len(skills["all"]),
        "num_listed_skills": len(skills["listed"]),
        "num_used_skills": len(skills["used"]),
        "has_github": int("github.com" in lowered),
        "has_linkedin": int("linkedin.com" in lowered),
        "has_projects": int(bool(sections.get("projects"))),
        "has_experience": int(bool(sections.get("experience"))),
        "has_achievements": int(bool(sections.get("achievements"))),
        "has_cgpa": int(extract_cgpa(text) is not None),
        "cgpa": extract_cgpa(text) or 0.0,
    }


if __name__ == "__main__":
    from app.extract import extract_text

    print(extract_features(extract_text("data/samples/Sample RESUME for project.pdf")))