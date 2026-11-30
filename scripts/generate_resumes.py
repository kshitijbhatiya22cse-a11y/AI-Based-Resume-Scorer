"""Generate synthetic CS-student resumes, each with a rubric score.

Run from the project root:
    python scripts/generate_resumes.py --n 500 --seed 42 --out data/synthetic

Writes into the output folder:
    resume_0001.txt, resume_0002.txt, ...   one resume per file (plain text)
    labels.csv   resume_id, score           <- what the model will learn from
    truth.csv    what was really put in each resume
                 (only for CHECKING your parser; never train on it)

Everything is made up: names, colleges, companies, links and emails.
Using the same --seed always produces the same data.
"""
import argparse
import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_FILE = ROOT / "app" / "skills.json"

# ----------------------------------------------------------------------------
# Word lists (all made up)
# ----------------------------------------------------------------------------
FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Arjun", "Rohan", "Karan", "Ishaan", "Kabir",
    "Ananya", "Diya", "Isha", "Meera", "Priya", "Riya", "Saanvi", "Tara",
    "Neha", "Pooja", "Rahul", "Sneha", "Varun", "Nikhil", "Kavya", "Aisha",
]
LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Iyer", "Nair", "Reddy", "Patel", "Mehta",
    "Singh", "Kulkarni", "Joshi", "Das", "Bose", "Menon", "Shah", "Rao",
    "Khan", "Chopra", "Malhotra", "Bhat",
]
CITIES = ["Pune", "Bengaluru", "Hyderabad", "Chennai", "Indore", "Jaipur",
          "Nagpur", "Lucknow", "Kolkata", "Ahmedabad"]
COLLEGES = [
    "Greenfield Institute of Technology", "Lakeview College of Engineering",
    "Riverstone University", "Hillcrest Institute of Engineering",
    "Northgate College of Technology", "Sunrise Engineering College",
    "Maple Ridge Institute of Technology", "Silverline University",
]
COMPANIES = [
    "BrightLabs Pvt Ltd", "NexaSoft Solutions", "CloudNest Technologies",
    "PixelForge Studio", "DataLeaf Analytics", "Orbit Systems",
    "QuantumByte Labs", "GreenRoot Infotech",
]

# Skill names here must exist as keys in app/skills.json (missing ones are skipped).
SKILL_GROUPS = {
    "Programming Languages": ["Python", "Java", "C++", "JavaScript", "TypeScript",
                              "C#", "Kotlin", "PHP"],
    "Web Technologies": ["HTML", "CSS", "React", "Node.js", "Express.js", "Django",
                         "Flask", "FastAPI", "Bootstrap", "Angular", "Spring Boot",
                         "REST APIs"],
    "Databases": ["SQL", "MySQL", "PostgreSQL", "MongoDB", "SQLite", "Firebase"],
    "Data Science & ML": ["Machine Learning", "Deep Learning", "NLP", "Computer Vision",
                          "scikit-learn", "TensorFlow", "PyTorch", "Keras", "Pandas",
                          "NumPy", "Matplotlib", "OpenCV", "Data Analysis"],
    "Tools & Cloud": ["Git", "GitHub", "Docker", "Linux", "AWS", "Postman", "Jupyter",
                      "Kubernetes", "CI/CD"],
    "CS Fundamentals": ["Data Structures", "Algorithms", "OOP", "Operating Systems",
                        "DBMS", "Computer Networks"],
}
# Skills that make sense to mention inside a project or internship description
USABLE_GROUPS = ("Programming Languages", "Web Technologies", "Databases",
                 "Data Science & ML")

# Which skill groups a student leans towards, depending on their "track"
TRACK_GROUPS = {
    "web": ["Web Technologies", "Databases", "Programming Languages", "Tools & Cloud"],
    "ml": ["Data Science & ML", "Programming Languages", "Tools & Cloud", "Databases"],
    "backend": ["Programming Languages", "Databases", "Tools & Cloud", "Web Technologies"],
    "general": list(SKILL_GROUPS),
}
TRACK_FOCUS = {"web": "web development", "ml": "machine learning",
               "backend": "backend development", "general": "software development"}

# (title, track, what it does)
PROJECT_IDEAS = [
    ("Student Management System", "backend", "a system to manage student records and attendance"),
    ("Online Bookstore", "web", "a bookstore website with a cart and order tracking"),
    ("Weather Dashboard", "web", "a dashboard that shows live weather for any city"),
    ("Movie Recommender", "ml", "a recommender that suggests movies from user ratings"),
    ("Spam Email Classifier", "ml", "a classifier that filters spam messages"),
    ("House Price Predictor", "ml", "a model that predicts house prices from listing data"),
    ("Chat Application", "web", "a real-time chat app with user rooms"),
    ("Expense Tracker", "web", "an expense tracker with monthly reports"),
    ("Library Management System", "backend", "a library system for issuing and returning books"),
    ("Face Attendance System", "ml", "an attendance system that uses face recognition"),
    ("Task Manager API", "backend", "a service for managing tasks and users"),
    ("Portfolio Website", "web", "a responsive personal portfolio website"),
    ("Sentiment Analyzer", "ml", "a tool that classifies the sentiment of reviews"),
    ("Hospital Appointment Portal", "web", "a portal for booking doctor appointments"),
    ("URL Shortener", "backend", "a URL shortening service with click analytics"),
    ("Sales Data Dashboard", "ml", "a dashboard that summarises store sales"),
    ("Quiz Application", "web", "a quiz app with timed questions and a leaderboard"),
    ("Inventory Tracker", "backend", "a stock tracker for a small shop"),
    ("Handwritten Digit Recognizer", "ml", "a model that recognises handwritten digits"),
    ("Food Ordering App", "web", "a food ordering app with live order status"),
    ("Parking Slot Manager", "backend", "a tool that allocates and tracks parking slots"),
    ("Fake News Detector", "ml", "a classifier that flags misleading headlines"),
]
EXTRA_BULLETS = [
    "Implemented user authentication and secure data handling.",
    "Added input validation and error handling across the application.",
    "Designed a clean, responsive interface for everyday use.",
    "Wrote unit tests to keep the code reliable.",
    "Organised the code into reusable modules.",
    "Deployed the application and documented the setup steps.",
]
# (needs ml project?, text template)
METRIC_BULLETS = [
    (True, "Reached {n}% accuracy on held-out test data."),
    (False, "Reduced average page load time by {n}%."),
    (False, "Tested with {n}+ sample records."),
    (False, "Supported {n}+ users in a classroom trial."),
]
INTERN_TITLES = {
    "web": ["Web Development Intern", "Frontend Intern"],
    "ml": ["Machine Learning Intern", "Data Science Intern"],
    "backend": ["Backend Development Intern", "Python Developer Intern"],
    "general": ["Software Development Intern", "Software Engineering Intern"],
}
PERIODS = ["May 2024 - Jul 2024", "Jun 2024 - Aug 2024",
           "Jan 2025 - Mar 2025", "May 2025 - Jul 2025"]
INTERN_TASKS = ["internal dashboards", "API endpoints", "data cleaning scripts",
                "bug fixes and new features", "a customer feedback tool"]
ACHIEVEMENTS = [
    "Winner, inter-college hackathon",
    "Finalist, national-level coding contest",
    "Solved {n}+ problems on online coding platforms",
    "Completed an online certification in {skill}",
    "Selected for the core team of the college tech club",
    "Awarded a merit scholarship for academic performance",
    "Presented a research poster at a student conference",
]
OBJECTIVES = [
    "Computer science student looking for an entry-level role in {focus}.",
    "Motivated engineering student keen to apply my skills in {focus} to real products.",
    "Final-year student seeking an opportunity in {focus} to learn and contribute.",
]

# Only headings that app/sections.py already knows
HEADINGS = {
    "objective": ["Objective", "Career Objective", "Summary"],
    "education": ["Education", "Academic Details"],
    "skills": ["Skills", "Technical Skills", "Key Skills"],
    "projects": ["Projects", "Academic Projects", "Personal Projects", "Major Projects"],
    "experience": ["Experience", "Work Experience", "Internships"],
    "achievements": ["Achievements", "Awards", "Scholastic Achievements"],
}
ORDERS = [
    ["education", "skills", "projects", "experience", "achievements"],
    ["skills", "education", "projects", "experience", "achievements"],
    ["education", "projects", "skills", "experience", "achievements"],
    ["education", "skills", "experience", "projects", "achievements"],
]


# ----------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------
def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def join_and(items):
    items = list(items)
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


# Which skill groups suit which kind of project
FIT_GROUPS = {
    "web": ("Web Technologies", "Databases", "Programming Languages"),
    "ml": ("Data Science & ML", "Programming Languages"),
    "backend": ("Programming Languages", "Databases", "Web Technologies"),
    "general": USABLE_GROUPS,
}


# Text shown for a group in the Skills section. "Data Science & ML" is renamed because
# the label itself would be matched as the skills "Data Science" and "Machine Learning".
LABELS = {"Data Science & ML": "Analytics and AI Tools"}

# A job title already names a skill, and a parser counts it, so the truth file counts it too.
TITLE_SKILL = {"Machine Learning Intern": "Machine Learning",
               "Data Science Intern": "Data Science",
               "Python Developer Intern": "Python"}


def skills_that_fit(usable, kind, group_of):
    """Prefer skills that make sense for this kind of work; fall back to any usable skill."""
    fit = [x for x in usable if group_of[x] in FIT_GROUPS[kind]]
    return fit if len(fit) >= 2 else usable


def render_skill(rng, name, skills):
    """Usually the standard name, sometimes another spelling people use (e.g. sklearn)."""
    if rng.random() < 0.85:
        return name
    alias = rng.choice(skills[name])
    return name if alias == name.lower() else alias


def pick_skills(rng, k, track, groups):
    """Choose k distinct skills, leaning towards the student's track."""
    langs = groups["Programming Languages"]
    chosen = rng.sample(langs, min(len(langs), rng.choice([1, 2])))
    focus = [g for g in TRACK_GROUPS[track] if groups[g]]
    everything = [g for g in groups if groups[g]]
    for _ in range(300):
        if len(chosen) >= k:
            break
        group = rng.choice(focus) if rng.random() < 0.65 else rng.choice(everything)
        name = rng.choice(groups[group])
        if name not in chosen:
            chosen.append(name)
    return chosen


def render_skills_section(rng, chosen, skills, group_of):
    style = rng.choice(["grouped", "grouped_bullets", "flat"])
    shown = {n: render_skill(rng, n, skills) for n in chosen}
    if style == "flat":
        return [", ".join(shown[n] for n in chosen)]
    prefix = "• " if style == "grouped_bullets" else ""
    lines = []
    for group in SKILL_GROUPS:
        items = [shown[n] for n in chosen if group_of[n] == group]
        if items:
            lines.append(f"{prefix}{LABELS.get(group, group)}: {', '.join(items)}")
    return lines


def make_projects(rng, n, strength, chosen, track, username, has_github, skills, group_of):
    usable = [s for s in chosen if group_of[s] in USABLE_GROUPS] or chosen
    same_track = [p for p in PROJECT_IDEAS if p[1] == track or track == "general"]
    other = [p for p in PROJECT_IDEAS if p not in same_track]
    used_titles, projects = set(), []
    for _ in range(n):
        pool = same_track if (rng.random() < 0.6 and same_track) else other or same_track
        pool = [p for p in pool if p[0] not in used_titles] or \
               [p for p in PROJECT_IDEAS if p[0] not in used_titles]
        title, p_track, what = rng.choice(pool)
        used_titles.add(title)
        q = clamp(strength + rng.gauss(0, 0.2), 0, 1)        # quality of this project
        fit = skills_that_fit(usable, p_track, group_of)
        picks = rng.sample(fit, min(len(fit), rng.choice([2, 3, 3, 4])))
        bullets = [f"Built {what} using "
                   f"{join_and(render_skill(rng, s, skills) for s in picks)}."]
        bullets += rng.sample(EXTRA_BULLETS, int(q * 2.4))
        if q > 0.5 and rng.random() < 0.7:
            options = [t for needs_ml, t in METRIC_BULLETS if p_track == "ml" or not needs_ml]
            text = rng.choice(options)
            if "accuracy" in text:
                n_val = rng.randint(78, 96)
            elif "records" in text:
                n_val = rng.choice([200, 500, 1000, 2000, 5000])
            elif "users" in text:
                n_val = rng.choice([20, 50, 100, 150])
            else:
                n_val = rng.randint(15, 60)
            bullets.append(text.format(n=n_val))
        if has_github and q > 0.5 and rng.random() < 0.6:
            slug = title.lower().replace(" ", "-")
            bullets.append(f"Source code: github.com/{username}/{slug}")
        projects.append({"title": title, "bullets": bullets, "q": q, "skills": picks})
    return projects


def make_experience(rng, n, strength, chosen, track, skills, group_of):
    usable = [s for s in chosen if group_of[s] in USABLE_GROUPS] or chosen
    periods = rng.sample(PERIODS, n)
    companies = rng.sample(COMPANIES, n)
    entries = []
    for period, company in zip(periods, companies):
        q = clamp(strength + rng.gauss(0, 0.2), 0, 1)
        skill = rng.choice(skills_that_fit(usable, track, group_of))
        bullets = [f"Worked on {rng.choice(INTERN_TASKS)} using {render_skill(rng, skill, skills)}.",
                   f"Collaborated with a team of {rng.randint(3, 8)} engineers in weekly sprints."]
        if q > 0.6:
            bullets.append(f"Cut report generation time by {rng.randint(20, 60)}%.")
        title = rng.choice(INTERN_TITLES[track])
        implied = TITLE_SKILL.get(title)
        entries.append({"head": f"{title}, {company} ({period})",
                        "bullets": bullets, "q": q,
                        "skills": [skill] + ([implied] if implied in skills else [])})
    return entries


# ----------------------------------------------------------------------------
# The rubric (the same table we agreed on: 25 / 25 / 15 / 15 / 10 / 10)
# ----------------------------------------------------------------------------
def rubric_score(n_listed, n_used, project_qualities, cgpa, exp_qualities,
                 has_github, has_linkedin, n_ach):
    skills_pts = 15 * min(n_listed / 12, 1) + 10 * min(n_used / 8, 1)          # 25
    project_pts = sum(3.5 + 2.75 * q for q in project_qualities[:4])            # 25
    cgpa_pts = 15 * clamp((cgpa - 5) / 4.5, 0, 1) if cgpa is not None else 5    # 15
    exp_pts = min(15, sum(7 + 3 * q for q in exp_qualities))                    # 15
    link_pts = 6 * has_github + 4 * has_linkedin                                # 10
    ach_pts = min(10, 3.5 * n_ach)                                              # 10
    return skills_pts + project_pts + cgpa_pts + exp_pts + link_pts + ach_pts


# ----------------------------------------------------------------------------
# One resume
# ----------------------------------------------------------------------------
def make_resume(rng, skills, groups, group_of):
    s = rng.betavariate(3, 3)             # hidden "strength": mostly average, few weak/strong
    track = rng.choice(["web", "ml", "backend", "general"])

    first, last = rng.choice(FIRST_NAMES), rng.choice(LAST_NAMES)
    username = f"{first}{last}-demo".lower()
    email = f"{first}.{last}{rng.randint(1, 99)}@example.com".lower()
    has_github = rng.random() < 0.15 + 0.7 * s
    has_linkedin = rng.random() < 0.20 + 0.5 * s

    k = int(clamp(round(4 + 16 * s + rng.gauss(0, 2.5)), 2, 28))
    n_proj = int(clamp(round(0.6 + 4.8 * s + rng.gauss(0, 1.0)), 0, 6))
    n_exp = int(clamp(round(2.0 * s - 0.2 + rng.gauss(0, 0.5)), 0, 2))
    n_ach = int(clamp(round(3.0 * s + rng.gauss(0, 0.8)), 0, 4))
    cgpa = None
    if rng.random() < 0.92:
        cgpa = round(clamp(5.6 + 4.0 * s + rng.gauss(0, 0.55), 5.0, 9.9), 2)

    chosen = pick_skills(rng, k, track, groups)
    projects = make_projects(rng, n_proj, s, chosen, track, username, has_github, skills, group_of)
    experience = make_experience(rng, n_exp, s, chosen, track, skills, group_of)

    used = set()
    for item in projects + experience:
        used.update(item["skills"])

    # ---- sections ----
    body = {}
    edu = ["B.Tech in Computer Science and Engineering",
           f"{rng.choice(COLLEGES)}, {rng.choice(CITIES)}", "2022 - 2026"]
    if cgpa is not None:
        edu.append(rng.choice([f"CGPA: {cgpa}/10", f"CGPA = {cgpa} / 10", f"CGPA {cgpa}",
                               f"GPA: {round(cgpa * 0.4, 1)}/4.0"]))
    edu.append(f"Class XII: {round(clamp(60 + 38 * s + rng.gauss(0, 5), 55, 99), 1)}%")
    edu.append(f"Class X: {round(clamp(62 + 36 * s + rng.gauss(0, 5), 55, 99), 1)}%")
    body["education"] = edu
    body["skills"] = render_skills_section(rng, chosen, skills, group_of)
    if projects:
        lines = []
        for p in projects:
            lines.append(p["title"])
            lines += [f"• {b}" for b in p["bullets"]]
        body["projects"] = lines
    if experience:
        lines = []
        for e in experience:
            lines.append(e["head"])
            lines += [f"• {b}" for b in e["bullets"]]
        body["experience"] = lines
    if n_ach:
        usable = [x for x in chosen if group_of[x] in USABLE_GROUPS] or chosen
        items = rng.sample(ACHIEVEMENTS, n_ach)
        body["achievements"] = [
            "• " + t.format(n=rng.choice([100, 150, 200, 300, 500]),
                            skill=render_skill(rng, rng.choice(usable), skills))
            for t in items]

    parts = [f"{first} {last}", email, rng.choice(CITIES) + ", India"]
    if has_github:
        parts.append(f"GitHub: github.com/{username}")
    if has_linkedin:
        parts.append(f"LinkedIn: linkedin.com/in/{username}")
    blocks = ["\n".join(parts)]
    if rng.random() < 0.55:
        obj = rng.choice(OBJECTIVES).format(focus=TRACK_FOCUS[track])
        blocks.append(rng.choice(HEADINGS["objective"]) + "\n" + obj)
    for key in rng.choice(ORDERS):
        if key in body:
            blocks.append(rng.choice(HEADINGS[key]) + "\n" + "\n".join(body[key]))
    text = "\n\n".join(blocks) + "\n"

    raw = rubric_score(len(chosen), len(used), [p["q"] for p in projects], cgpa,
                       [e["q"] for e in experience], has_github, has_linkedin, n_ach)
    score = round(clamp(raw + rng.gauss(0, 3), 0, 100), 1)

    truth = {"n_listed_skills": len(chosen), "n_used_skills": len(used),
             "n_projects": len(projects), "n_experience": len(experience),
             "n_achievements": n_ach, "cgpa": "" if cgpa is None else cgpa,
             "has_github": int(has_github), "has_linkedin": int(has_linkedin)}
    return text, score, truth


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic CS-student resumes.")
    parser.add_argument("--n", type=int, default=500, help="how many resumes (default 500)")
    parser.add_argument("--seed", type=int, default=42, help="random seed (default 42)")
    parser.add_argument("--out", default="data/synthetic", help="output folder, relative to project root")
    args = parser.parse_args()

    with open(SKILLS_FILE, encoding="utf-8") as f:
        skills = json.load(f)                       # {"Python": ["python"], ...}
    groups = {g: [n for n in names if n in skills] for g, names in SKILL_GROUPS.items()}
    group_of = {n: g for g, names in groups.items() for n in names}

    out = ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("resume_*.txt"):            # start clean if you re-run with another --n
        old.unlink()

    rng = random.Random(args.seed)
    labels, truths = [], []
    for i in range(1, args.n + 1):
        rid = f"resume_{i:04d}"
        text, score, truth = make_resume(rng, skills, groups, group_of)
        (out / f"{rid}.txt").write_text(text, encoding="utf-8")
        labels.append({"resume_id": rid, "score": score})
        truths.append({"resume_id": rid, **truth})

    for name, rows in (("labels.csv", labels), ("truth.csv", truths)):
        with open(out / name, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

    scores = [r["score"] for r in labels]
    print(f"Wrote {args.n} resumes to {out}")
    print(f"Score: min {min(scores)}, mean {sum(scores) / len(scores):.1f}, max {max(scores)}")


if __name__ == "__main__":
    main()