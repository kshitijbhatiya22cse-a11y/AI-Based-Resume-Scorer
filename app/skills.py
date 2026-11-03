import json
from pathlib import Path

import spacy
from spacy.matcher import PhraseMatcher

# Build the path from this file's location, so it works wherever you run Python from
SKILLS_FILE = Path(__file__).parent / "skills.json"

# A blank English pipeline: just the tokenizer, no models to download
nlp = spacy.blank("en")

# attr="LOWER" makes matching ignore capitalisation
matcher = PhraseMatcher(nlp.vocab, attr="LOWER")

with open(SKILLS_FILE, encoding="utf-8") as f:
    SKILLS = json.load(f)

# Register every skill once, when this file is first imported
for skill_name, spellings in SKILLS.items():
    patterns = [nlp.make_doc(s) for s in spellings]
    matcher.add(skill_name, patterns)


def extract_skills(text):
    """Return a sorted list of skills found in the text."""
    doc = nlp(text)
    found = set()
    for match_id, start, end in matcher(doc):
        name = nlp.vocab.strings[match_id]   # the matcher returns a number; this turns it back into the skill name
        found.add(name)                      # a set, so repeated mentions count once
    return sorted(found)


def extract_skills_by_section(sections):
    """Take the dict from split_sections and return skills grouped by where they appear."""
    listed = set(extract_skills(sections.get("skills", "")))
    used_text = sections.get("projects", "") + "\n" + sections.get("experience", "")
    used = set(extract_skills(used_text))
    return {
        "listed": sorted(listed),        # named in the skills section
        "used": sorted(used),            # mentioned in projects or experience
        "all": sorted(listed | used),    # either place (| is set union)
    }
    
if __name__ == "__main__":
    print(extract_skills("I know Python, JavaScript and Docker. Also c++ and SQL."))