import re

SECTION_KEYWORDS = [
    "education", "experience", "skills",
    "projects", "summary", "objective"
]

MAX_FILE_SIZE_MB = 5
MIN_WORDS = 100


def is_resume(text, file_size_bytes):
    # File size check
    file_size_mb = file_size_bytes / (1024 * 1024)
    if file_size_mb > MAX_FILE_SIZE_MB:
        return False, "File too large"

    # Word count
    if len(text.split()) < MIN_WORDS:
        return False, "Too few words"

    # Section check
    text_lower = text.lower()
    section_found = any(keyword in text_lower for keyword in SECTION_KEYWORDS)
    if not section_found:
        return False, "No resume sections"

    # Contact info
    email = re.search(r'\S+@\S+', text)
    phone = re.search(r'\+?\d[\d\s\-]{8,}', text)

    if not (email or phone):
        return False, "No contact info"

    return True, "Valid resume"