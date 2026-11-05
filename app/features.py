from app.sections import split_sections
from app.skills import extract_skills_by_section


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
    }


if __name__ == "__main__":
    from app.extract import extract_text

    print(extract_features(extract_text("data/samples/Sample RESUME for project.pdf")))