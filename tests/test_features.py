from app.features import extract_features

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