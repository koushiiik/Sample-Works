"""
RESULT GENERATION
─────────────────
Compile all analysis results, generate improvement
suggestions, and format data for template rendering.
"""

import json
import os

# ── Load role data for titles ────────────────────────────────
SKILLS_PATH = os.path.join(os.path.dirname(__file__), "role_skills.json")

with open(SKILLS_PATH, encoding="utf-8") as f:
    ROLE_DATA = json.load(f)


def generate_suggestions(missing_skills, scores):
    """
    Generate actionable improvement suggestions based on
    missing skills and computed scores.
    """
    suggestions = []

    # ── Coverage-based suggestions ───────────────────────────
    cov = scores["skill_coverage"]
    if cov < 30:
        suggestions.append(
            "Your resume is missing most key skills for this role. "
            "Consider gaining hands-on experience or adding relevant "
            "coursework and projects."
        )
    elif cov < 60:
        suggestions.append(
            "Several important skills are absent from your resume. "
            "Highlight any related experience you may have overlooked."
        )

    # ── Similarity-based suggestions ─────────────────────────
    rms = scores["role_match_score"]
    if rms < 40:
        suggestions.append(
            "Your resume content doesn't strongly align with this role. "
            "Tailor your language, project descriptions, and summary "
            "to match the job domain."
        )

    # ── Skill-specific suggestions ───────────────────────────
    if missing_skills:
        top = missing_skills[:5]
        suggestions.append(
            f"Focus on adding these skills: {', '.join(top)}."
        )

    # ── Positive feedback ────────────────────────────────────
    if not suggestions:
        suggestions.append(
            "Great job! Your resume is well-tailored for this role. "
            "Keep it updated with your latest projects and achievements."
        )

    return suggestions


def generate_results(
    selected_role,
    matched,
    missing,
    match_details,
    scores,
    suggestions,
):
    """
    Build the final result dict that gets passed to the template.
    """
    role_info = ROLE_DATA.get(selected_role, {})
    role_title = role_info.get("title", selected_role.title())

    # Categorise matches by detection method
    keyword_matches = [
        s for s in matched
        if match_details.get(s, {}).get("method") == "keyword"
    ]
    fuzzy_matches = [
        s for s in matched
        if match_details.get(s, {}).get("method") == "fuzzy"
    ]

    return {
        "role_key": selected_role,
        "role_title": role_title,
        "matched": matched,
        "missing": missing,
        "keyword_matches": keyword_matches,
        "fuzzy_matches": fuzzy_matches,
        "match_details": match_details,
        "scores": scores,
        "suggestions": suggestions,
    }
