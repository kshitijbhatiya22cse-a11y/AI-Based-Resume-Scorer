from app.skills import extract_skills


def test_finds_listed_skills():
    result = extract_skills("I know Python and SQL")
    assert "Python" in result
    assert "SQL" in result


def test_ignores_capitalisation():
    assert "Python" in extract_skills("PYTHON and python")


def test_java_is_not_found_inside_javascript():
    result = extract_skills("I know JavaScript")
    assert "JavaScript" in result
    assert "Java" not in result


def test_alternate_spelling_maps_to_standard_name():
    assert "scikit-learn" in extract_skills("I used sklearn for models")


def test_repeated_skill_is_returned_once():
    assert extract_skills("Python Python python").count("Python") == 1


def test_no_skills_returns_empty_list():
    assert extract_skills("I enjoy hiking and cooking") == []

from app.sections import split_sections
from app.skills import extract_skills, extract_skills_by_section

TEXT = """Jane
Objective
I like React and agile teams.
Skills
Python, SQL
Projects
Built a Docker app with Flask
"""


def test_skills_grouped_by_section():
    result = extract_skills_by_section(split_sections(TEXT))
    assert result["listed"] == ["Python", "SQL"]
    assert result["used"] == ["Docker", "Flask"]
    assert "React" not in result["all"]   # only in the objective, so ignored