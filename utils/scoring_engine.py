"""
SCORING ENGINE
──────────────
Combine outputs from the Skill Detection Engine and
AI Role Similarity Engine into final metrics.

Outputs:
  • Skill Coverage %
  • Role Match Score
  • Confidence Score
  • Grade & Verdict
"""


def compute_scores(matched_skills, all_skills, role_similarity_pct, match_details):
    """
    Compute comprehensive scores from the pipeline outputs.

    Args:
        matched_skills:      list of matched skill names
        all_skills:          full list of role skills
        role_similarity_pct: float 0-100 from similarity engine
        match_details:       dict from skill detector

    Returns:
        dict with all score fields
    """
    total = len(all_skills)

    # ── Skill Coverage % ─────────────────────────────────────
    skill_coverage = round((len(matched_skills) / total) * 100, 2) if total else 0

    # ── Role Match Score (from AI Similarity Engine) ─────────
    role_match_score = round(role_similarity_pct, 2)

    # ── Confidence Score ─────────────────────────────────────
    #  Weighted:  60 % skill coverage  +  40 % role similarity
    confidence_score = round(
        0.6 * skill_coverage + 0.4 * role_match_score, 2
    )

    # ── Grade & Verdict ──────────────────────────────────────
    if confidence_score >= 85:
        grade, verdict = "A+", "Excellent match"
    elif confidence_score >= 70:
        grade, verdict = "A", "Strong match"
    elif confidence_score >= 55:
        grade, verdict = "B", "Good match"
    elif confidence_score >= 40:
        grade, verdict = "C", "Fair match"
    else:
        grade, verdict = "D", "Needs improvement"

    return {
        "skill_coverage": skill_coverage,
        "role_match_score": role_match_score,
        "confidence_score": confidence_score,
        "grade": grade,
        "verdict": verdict,
        "matched_count": len(matched_skills),
        "total_count": total,
    }
