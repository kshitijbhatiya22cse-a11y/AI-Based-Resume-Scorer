#Done by claude
# app/sections.py

# Each section we care about, and the different headings resumes use for it.
SECTION_HEADINGS = {
    "objective": ["objective", "career objective", "summary", "profile", "professional summary"],
    "education": ["education", "academic details", "academic qualifications", "educational qualifications"],
    "skills": ["skills", "technical skills", "computer skills", "key skills"],
    "projects": ["projects", "major projects", "other projects", "academic projects", "personal projects"],
    "experience": ["experience", "work experience", "professional experience", "internships", "internship"],
    "achievements": ["achievements", "scholastic achievements", "awards", "honors and awards"],
    "courses": ["courses", "relevant courses", "coursework"],
    "conferences": ["conferences/workshops attended", "conferences", "workshops"],
    "extracurricular": ["extra curricular activities", "extracurricular activities",
                        "position of responsibility", "positions of responsibility"],
    "references": ["references"],
}

# Flip the table so each heading text points straight to its section name:
# {"computer skills": "skills", "major projects": "projects", ...}
HEADING_TO_SECTION = {
    variant: name
    for name, variants in SECTION_HEADINGS.items()
    for variant in variants
}


def _normalize(line):
    """Make a line comparable: lowercase, single spaces, no trailing colon."""
    return " ".join(line.lower().split()).rstrip(":").strip()


def split_sections(text):
    """Split resume text into {section_name: section_text}."""
    sections = {"header": []}   # text before the first heading (name, contact info)
    current = "header"

    for line in text.splitlines():
        name = HEADING_TO_SECTION.get(_normalize(line))
        if name is not None:
            current = name                    # a heading: switch section
            sections.setdefault(current, [])  # create it if it's new, keep it if not
        else:
            sections[current].append(line)    # normal line: belongs to current section

    return {name: "\n".join(lines).strip() for name, lines in sections.items()}


if __name__ == "__main__":
    from app.extract import extract_text
    result = split_sections(extract_text("data/samples/Sample RESUME for project.pdf"))
    for name, content in result.items():
        print(f"--- {name} ({len(content)} characters)")