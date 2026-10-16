from app.sections import split_sections

TEXT = """Jane Doe
jane@example.com
Objective
To work in machine learning.
Computer Skills
Python, Java
Major Projects
Resume Scorer
Other Projects
Captcha Reader
"""


def test_finds_sections():
    result = split_sections(TEXT)
    assert "Python" in result["skills"]
    assert "machine learning" in result["objective"]


def test_text_before_first_heading_goes_to_header():
    assert "Jane Doe" in split_sections(TEXT)["header"]


def test_repeated_headings_merge_into_one_section():
    projects = split_sections(TEXT)["projects"]
    assert "Resume Scorer" in projects
    assert "Captcha Reader" in projects


def test_no_headings_means_everything_is_header():
    assert split_sections("just some text")["header"] == "just some text"