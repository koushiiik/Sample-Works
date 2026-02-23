"""
SKILL DETECTION ENGINE
─────────────────────
Load role skills from JSON, detect matched skills,
identify missing skills.

Technique: Keyword (regex word-boundary) + Fuzzy Matching (per-line)
"""

import json
import os
import re
from rapidfuzz import fuzz


# ── Load role skills database ────────────────────────────────
SKILLS_PATH = os.path.join(os.path.dirname(__file__), "role_skills.json")

with open(SKILLS_PATH, encoding="utf-8") as f:
    ROLE_DATA = json.load(f)


# ── Aliases: common ways the same skill appears on resumes ───
SKILL_ALIASES = {
    "c++":                  [r"c\+\+", r"cpp"],
    "c#":                   [r"c\#", r"c\s*sharp", r"csharp"],
    "node.js":              [r"node\.?js", r"nodejs"],
    "react":                [r"react\.?js", r"reactjs", r"react"],
    "vue":                  [r"vue\.?js", r"vuejs", r"vue"],
    "angular":              [r"angular\.?js", r"angularjs", r"angular"],
    "next.js":              [r"next\.?js", r"nextjs"],
    "ci/cd":                [r"ci\s*/\s*cd", r"cicd", r"ci cd"],
    "rest api":             [r"rest\s*api", r"restful\s*api", r"rest"],
    "rest api integration": [r"rest\s*api\s*integration", r"api\s*integration"],
    "ui development":       [r"ui\s*development", r"ui\s*dev", r"user\s*interface\s*development"],
    "object oriented programming": [r"object\s*oriented\s*programming", r"oop", r"object\s*oriented"],
    "software development lifecycle": [r"software\s*development\s*lifecycle", r"sdlc"],
    "infrastructure as code": [r"infrastructure\s*as\s*code", r"iac", r"terraform", r"ansible"],
    "natural language processing": [r"natural\s*language\s*processing", r"nlp"],
    "computer vision":      [r"computer\s*vision", r"cv", r"image\s*recognition"],
    "mvvm architecture":    [r"mvvm", r"model\s*view\s*viewmodel"],
    "jwt":                  [r"jwt", r"json\s*web\s*token"],
    "xml layouts":          [r"xml\s*layout", r"xml"],
    "etl pipelines":        [r"etl\s*pipeline", r"etl"],
    "data preprocessing":   [r"data\s*preprocessing", r"data\s*pre\-?processing"],
    "model training":       [r"model\s*training", r"training\s*model", r"train\s*model"],
    "model evaluation":     [r"model\s*evaluation", r"model\s*eval"],
    "feature engineering":  [r"feature\s*engineering", r"feature\s*extraction"],
    "hypothesis testing":   [r"hypothesis\s*testing", r"statistical\s*testing"],
    "data visualization":   [r"data\s*visualization", r"data\s*viz"],
    "responsive design":    [r"responsive\s*design", r"responsive\s*web", r"media\s*queries"],
    "api integration":      [r"api\s*integration", r"api\s*consumption"],
    "browser debugging":    [r"browser\s*debugging", r"chrome\s*devtools", r"dev\s*tools"],
    "database design":      [r"database\s*design", r"db\s*design", r"schema\s*design"],
    "database integration": [r"database\s*integration", r"db\s*integration"],
    "data modeling":        [r"data\s*model", r"data\s*modeling"],
    "data cleaning":        [r"data\s*cleaning", r"data\s*cleansing", r"data\s*wrangling"],
    "mobile ui development":[r"mobile\s*ui", r"mobile\s*interface", r"mobile\s*ui\s*development"],
    "mobile architecture":  [r"mobile\s*architecture", r"app\s*architecture"],
    "web development":      [r"web\s*development", r"web\s*dev"],
    "server development":   [r"server\s*development", r"server\s*side\s*development"],
    "ai deployment":        [r"ai\s*deployment", r"model\s*deployment", r"ml\s*deployment", r"mlops"],
    "model optimization":   [r"model\s*optimization", r"model\s*tuning", r"hyperparameter\s*tuning"],
    "security auditing":    [r"security\s*audit", r"security\s*auditing"],
    "incident response":    [r"incident\s*response", r"ir\b"],
    "vulnerability assessment": [r"vulnerability\s*assessment", r"vuln\s*assessment"],
    "penetration testing":  [r"penetration\s*testing", r"pen\s*test", r"pentest"],
    "ethical hacking":      [r"ethical\s*hacking", r"white\s*hat"],
    "cloud data platforms": [r"cloud\s*data\s*platform", r"bigquery", r"redshift", r"snowflake"],
    "big data":             [r"big\s*data"],
    "data warehousing":     [r"data\s*warehouse", r"data\s*warehousing"],
    "network security":     [r"network\s*security"],
    "system design":        [r"system\s*design", r"systems\s*design"],
}


def _keyword_match(skill_lower, text_lower):
    """
    Check if a skill appears in the text using word-boundary regex.
    Returns True if found.
    """
    # Check aliases first (if any)
    aliases = SKILL_ALIASES.get(skill_lower, [])
    for pattern in aliases:
        if re.search(r"(?<!\w)" + pattern + r"(?!\w)", text_lower):
            return True

    # Default: escape the skill and match on word boundaries
    escaped = re.escape(skill_lower)
    if re.search(r"(?<!\w)" + escaped + r"(?!\w)", text_lower):
        return True

    return False


def _fuzzy_match_lines(skill_lower, lines, threshold):
    """
    Run fuzzy matching against individual lines / chunks.
    Only for MULTI-WORD skills (single-word / short skills
    should rely on keyword matching alone).

    Returns (best_score, matched_bool)
    """
    skill_word_count = len(skill_lower.split())
    best_score = 0

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # Slide an n-gram window across the line's words
        words = line.split()
        for i in range(max(1, len(words) - skill_word_count + 1)):
            chunk = " ".join(words[i : i + skill_word_count])
            score = fuzz.ratio(skill_lower, chunk)
            best_score = max(best_score, score)

            if best_score >= threshold:
                return best_score, True  # early exit

    return best_score, False


def detect_skills(cleaned_text, selected_role, fuzzy_threshold=82):
    """
    Detect matched and missing skills using keyword + fuzzy matching.

    Strategy:
      1. Keyword match using regex word boundaries + aliases
      2. Fuzzy match (only for multi-word skills, per-line,
         with a higher threshold to avoid false positives)

    Args:
        cleaned_text:     Lowercased, cleaned resume text
        selected_role:    Role key (e.g. "frontend", "ml")
        fuzzy_threshold:  Minimum fuzzy score to count as a match (0-100)

    Returns:
        matched  – list of matched skill names
        missing  – list of missing skill names
        details  – dict  {skill: {"method": str, "score": int}}
    """
    role_info = ROLE_DATA.get(selected_role, {})
    skills = role_info.get("skills", [])

    matched = []
    missing = []
    details = {}

    text_lower = cleaned_text.lower()
    lines = re.split(r"[.\n]", text_lower)  # split into individual lines/sentences

    for skill in skills:
        skill_lower = skill.lower()

        # ── 1. Keyword match (regex word-boundary) ───────────
        if _keyword_match(skill_lower, text_lower):
            matched.append(skill)
            details[skill] = {"method": "keyword", "score": 100}
            continue

        # ── 2. Fuzzy match (multi-word skills only) ──────────
        # Short / single-word skills (e.g. "python", "git", "sql")
        # must match exactly via keyword — fuzzy is too unreliable
        # for them and leads to false positives.
        skill_word_count = len(skill_lower.split())

        if skill_word_count >= 2:
            best_score, is_match = _fuzzy_match_lines(
                skill_lower, lines, fuzzy_threshold
            )
            if is_match:
                matched.append(skill)
                details[skill] = {"method": "fuzzy", "score": best_score}
                continue
            else:
                missing.append(skill)
                details[skill] = {"method": "none", "score": best_score}
                continue

        # Single-word skill not found via keyword → missing
        missing.append(skill)
        details[skill] = {"method": "none", "score": 0}

    return matched, missing, details
