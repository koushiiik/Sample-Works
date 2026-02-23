"""
zCV — AI Resume Analyser
========================
Flask application wiring the full analysis pipeline:

  User Uploads
       ↓
  Resume Validation Layer    (heuristic checks)
       ↓
  Text Extraction            (pdfplumber / python-docx)
       ↓
  Text Cleaning              (regex normalization)
       ↓
  Skill Detection Engine     (keyword + fuzzy matching)
       ↓
  AI Role Similarity Engine  (sentence transformer)
       ↓
  Scoring Engine             (metric calculation)
       ↓
  Result Generation          (report formatting)
       ↓
  Result Page
"""

from flask import Flask, render_template, request
import os

# ── Pipeline imports ─────────────────────────────────────────
from utils.resume_parser import extract_text
from utils.text_cleaner import clean_text
from utils.resume_validator import is_resume
from utils.skill_detector import detect_skills
from utils.similarity_engine import compute_role_similarity
from utils.scoring_engine import compute_scores
from utils.result_generator import generate_suggestions, generate_results

# ── Role data (need skill list for scoring) ──────────────────
import json

SKILLS_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "utils", "role_skills.json"
)
with open(SKILLS_PATH, encoding="utf-8") as f:
    ROLE_DATA = json.load(f)


app = Flask(__name__)

UPLOAD_FOLDER = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "uploads"
)
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".docx"}


def allowed_file(filename):
    return os.path.splitext(filename)[1].lower() in ALLOWED_EXTENSIONS


# ─────────────────────────────────────────────────────────────
#  Routes
# ─────────────────────────────────────────────────────────────
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload_file():
    # ── 0. Receive file & role ───────────────────────────────
    file = request.files.get("resume")
    selected_role = request.form.get("role")

    if not file or file.filename == "":
        return render_template("index.html", message="No file selected.")

    if not selected_role:
        return render_template("index.html", message="Please select a role.")

    if not allowed_file(file.filename):
        return render_template(
            "index.html", message="Unsupported file type. Use PDF or DOCX."
        )

    # ── 1. Save file ────────────────────────────────────────
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(file_path)

    try:
        # ── 2. Text Extraction ──────────────────────────────
        raw_text = extract_text(file_path)

        # ── 3. Resume Validation Layer ──────────────────────
        file_size = os.path.getsize(file_path)
        valid, message = is_resume(raw_text, file_size)

        if not valid:
            return render_template("index.html", message=f"❌ {message}")

        # ── 4. Text Cleaning ────────────────────────────────
        cleaned = clean_text(raw_text)

        # ── 5. Skill Detection Engine ───────────────────────
        matched, missing, match_details = detect_skills(
            cleaned, selected_role
        )

        # ── 6. AI Role Similarity Engine ────────────────────
        role_similarity_pct, sim_details = compute_role_similarity(
            raw_text, selected_role
        )

        # ── 7. Scoring Engine ───────────────────────────────
        all_skills = ROLE_DATA.get(selected_role, {}).get("skills", [])
        scores = compute_scores(
            matched, all_skills, role_similarity_pct, match_details
        )

        # ── 8. Result Generation ────────────────────────────
        suggestions = generate_suggestions(missing, scores)
        results = generate_results(
            selected_role,
            matched,
            missing,
            match_details,
            scores,
            suggestions,
        )

        return render_template("result.html", **results)

    finally:
        # ── Cleanup uploaded file ───────────────────────────
        if os.path.exists(file_path):
            os.remove(file_path)


if __name__ == "__main__":
    app.run(debug=True)
