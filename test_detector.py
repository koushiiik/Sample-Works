"""Quick test for skill detector accuracy."""
from utils.text_cleaner import clean_text
from utils.skill_detector import detect_skills
import sys

# A sample resume that has SOME backend skills but NOT all
sample = """
John Doe
john@email.com | 555-1234

SUMMARY
Experienced software developer with 3 years of experience.

SKILLS
Python, Java, HTML, CSS, React, REST API, Git, Docker

EXPERIENCE
Software Developer at XYZ Corp
- Built web applications using Flask and Django
- Designed and implemented REST APIs
- Worked with SQL databases

EDUCATION
B.S. Computer Science
"""

cleaned = clean_text(sample)

lines = []
lines.append("=" * 60)
lines.append("CLEANED TEXT:")
lines.append(cleaned[:300])
lines.append("=" * 60)

matched, missing, details = detect_skills(cleaned, "backend")

lines.append(f"\n--- BACKEND ROLE ANALYSIS ---")
lines.append(f"\nMATCHED ({len(matched)}):")
for s in matched:
    lines.append(f"  + {s:30s}  [{details[s]['method']:>7s}] score={details[s]['score']}")

lines.append(f"\nMISSING ({len(missing)}):")
for s in missing:
    lines.append(f"  - {s:30s}  [{details[s]['method']:>7s}] score={details[s]['score']}")

lines.append("\n--- EXPECTED ---")
lines.append("Should MATCH: python, java, flask, django, rest api, sql")
lines.append("Should MISS:  node.js, spring boot, authentication, jwt, server development, database design")

output = "\n".join(lines)

with open("test_result.txt", "w", encoding="utf-8") as f:
    f.write(output)

sys.exit(0)
