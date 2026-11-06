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
        "num_projects": count_projects(sections.get("projects", "")),   
    }


BULLETS = ("•", "●", "▪", "◦", "-", "–", "*")


def count_projects_by_bullets(projects_text):
    """Count short title-like lines that are followed by a bullet line."""
    lines = [line.strip() for line in projects_text.splitlines() if line.strip()]
    count = 0
    for i, line in enumerate(lines[:-1]):
        looks_like_title = (
            not line.startswith(BULLETS)
            and not line.endswith(".")
            and len(line.split()) <= 12
        )
        if looks_like_title and lines[i + 1].startswith(BULLETS):
            count += 1
    return count


def count_projects(projects_text):
    """Estimate the number of projects from title + bullet pairs."""
    by_bullets = count_projects_by_bullets(projects_text)
    if by_bullets:
        return by_bullets
    return 1 if projects_text.strip() else 0   # has text but no bullets: assume one project

if __name__ == "__main__":
    from app.extract import extract_text

    print(extract_features(extract_text("data/samples/Sample RESUME for project.pdf")))