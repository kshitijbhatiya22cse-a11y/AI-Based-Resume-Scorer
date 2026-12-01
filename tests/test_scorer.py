import pytest

from app.scorer import MODEL_FILE, score_text

WEAK = """Jane Doe
jane@example.com

Skills
Python
"""

STRONG = """Aarav Sharma
aarav@example.com
GitHub: github.com/aarav-demo
LinkedIn: linkedin.com/in/aarav-demo

Education
B.Tech in Computer Science and Engineering
CGPA: 9.1/10

Skills
Programming Languages: Python, Java, SQL, JavaScript
Web Technologies: React, Flask, REST APIs
Tools & Cloud: Git, Docker, AWS

Projects
Online Bookstore
• Built a bookstore website using React, Flask and SQL.
• Added input validation and error handling across the application.
• Supported 100+ users in a classroom trial.
Movie Recommender
• Built a recommender using Python and scikit-learn.
• Reached 91% accuracy on held-out test data.
Chat Application
• Built a real-time chat app using JavaScript and Flask.

Internships
Software Development Intern, NexaSoft Solutions (Jun 2024 - Aug 2024)
• Worked on API endpoints using Python.
• Cut report generation time by 40%.

Achievements
• Winner, inter-college hackathon
• Solved 300+ problems on online coding platforms
"""

needs_model = pytest.mark.skipif(not MODEL_FILE.exists(), reason="model not trained yet")


@needs_model
def test_score_is_between_0_and_100():
    result = score_text(STRONG)
    assert 0 <= result["score"] <= 100
    assert result["features"]["has_github"] == 1


@needs_model
def test_stronger_resume_scores_higher():
    assert score_text(STRONG)["score"] > score_text(WEAK)["score"] + 20