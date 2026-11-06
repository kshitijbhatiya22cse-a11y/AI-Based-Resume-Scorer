from app.features import extract_features,extract_cgpa,count_projects

TEXT = """Jane
github.com/jane
Skills
Python, SQL
Projects
Built a Docker app
"""


def test_basic_features():
    f = extract_features(TEXT)
    assert f["num_listed_skills"] == 2
    assert f["num_used_skills"] == 1
    assert f["num_skills"] == 3
    assert f["has_github"] == 1
    assert f["has_linkedin"] == 0
    assert f["has_projects"] == 1
    assert f["has_experience"] == 0

def test_cgpa_formats():
    assert extract_cgpa("CGPA: 8.5/10") == 8.5
    assert extract_cgpa("GPA 3.8/4.0") == 9.5
    assert extract_cgpa("CGPA 8.2") == 8.2


def test_cgpa_ignores_table_header():
    text = "Percentage/CGPA\n2007- BTech in CS CGPA = 9.938/10"
    assert extract_cgpa(text) == 9.94


def test_cgpa_missing_returns_none():
    assert extract_cgpa("no grades here") is None

def test_count_projects_without_dates_returns_one():
    assert count_projects("Built an app\nUsed Flask") == 1


def test_count_projects_empty_returns_zero():
    assert count_projects("") == 0


def test_count_projects_without_dates_uses_bullets():
    text = "Resume Scorer\n• Built with Flask\n• Added tests\nCaptcha Reader\n• Used KNN"
    assert count_projects(text) == 2