"""
TEXT CLEANING
─────────────
Normalises extracted resume text while PRESERVING
characters that matter for skill detection
(e.g. C++, C#, Node.js, CI/CD).
"""

import re


def clean_text(text):
    """
    Light cleaning suitable for skill detection.
    - Lowercase
    - Keep letters, digits, and skill-relevant symbols: + # . / -
    - Collapse whitespace
    """
    # convert to lowercase
    text = text.lower()

    # remove special characters BUT keep + # . / - (needed for skills)
    text = re.sub(r"[^a-z0-9\s\+\#\.\-\/]", " ", text)

    # collapse extra whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()
