"""
AI ROLE SIMILARITY ENGINE
─────────────────────────
Generate resume embedding, compare with role
description embedding, compute cosine similarity.

Technique: Sentence Transformer (all-MiniLM-L6-v2)
"""

import json
import os
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


# ── Load role data ───────────────────────────────────────────
SKILLS_PATH = os.path.join(os.path.dirname(__file__), "role_skills.json")

with open(SKILLS_PATH, encoding="utf-8") as f:
    ROLE_DATA = json.load(f)

# ── Lazy-loaded model ────────────────────────────────────────
_model = None


def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def compute_role_similarity(resume_text, selected_role):
    """
    Compute semantic similarity between the full resume and
    a target role description.

    Args:
        resume_text:    Raw (or cleaned) resume text
        selected_role:  Role key (e.g. "backend", "ai")

    Returns:
        similarity_pct  – float 0-100
        details         – dict with raw score & role description used
    """
    model = _get_model()

    role_info = ROLE_DATA.get(selected_role, {})
    role_description = role_info.get("description", "")
    role_skills = role_info.get("skills", [])

    # Build a rich role text for embedding
    role_text = (
        f"{role_description} "
        f"Required skills include: {', '.join(role_skills)}."
    )

    # ── Encode both texts ────────────────────────────────────
    resume_embedding = model.encode([resume_text])
    role_embedding = model.encode([role_text])

    # ── Cosine similarity ────────────────────────────────────
    raw_similarity = float(
        cosine_similarity(resume_embedding, role_embedding)[0][0]
    )

    similarity_pct = round(raw_similarity * 100, 2)

    return similarity_pct, {
        "raw_similarity": raw_similarity,
        "role_description": role_description,
    }
