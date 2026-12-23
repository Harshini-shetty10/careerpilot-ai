"""
Parses raw resume text into structured fields.

Design note: full "AI resume parsing" is a research problem. For a
production-quality MVP we use a hybrid approach:
  - Regex for high-precision fields (email, phone, links)
  - spaCy NER for names
  - Section-header heuristics for education/experience/projects/etc.
  - Shared skills taxonomy for skill extraction

This is explainable, fast, and doesn't need GPU — ideal for free-tier hosting.
"""
import re
from app.core.config import settings
from app.services.skills_taxonomy import extract_skills_from_text

_nlp = None


def get_nlp():
    global _nlp
    if _nlp is None:
        import spacy
        _nlp = spacy.load("en_core_web_sm")
    return _nlp


EMAIL_REGEX = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_REGEX = re.compile(r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{3,5}\)?[-.\s]?\d{3}[-.\s]?\d{3,4}")
LINK_REGEX = re.compile(r"(https?://[^\s]+|linkedin\.com/[^\s]+|github\.com/[^\s]+)")

SECTION_HEADERS = {
    "education": ["education", "academic background", "qualification"],
    "experience": ["experience", "work experience", "employment", "internship"],
    "projects": ["projects", "academic projects", "personal projects"],
    "certifications": ["certifications", "certificates", "licenses"],
    "languages": ["languages"],
}


def _split_into_sections(text: str) -> dict[str, str]:
    """Splits resume text into sections based on common header keywords."""
    lines = text.split("\n")
    sections: dict[str, list[str]] = {key: [] for key in SECTION_HEADERS}
    current_section = None

    for line in lines:
        stripped = line.strip().lower()
        matched_section = None
        for section, headers in SECTION_HEADERS.items():
            if any(stripped == h or stripped.startswith(h) for h in headers):
                matched_section = section
                break
        if matched_section:
            current_section = matched_section
            continue
        if current_section and line.strip():
            sections[current_section].append(line.strip())

    return {k: v for k, v in sections.items()}


def _extract_name(text: str) -> str | None:
    """Uses spaCy NER on the first ~5 lines (names are almost always at the top)."""
    first_lines = "\n".join(text.split("\n")[:5])
    if not settings.ENABLE_SPACY:
        return None
    doc = get_nlp()(first_lines)
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            return ent.text.strip()
    return None


def parse_resume(raw_text: str) -> dict:
    sections = _split_into_sections(raw_text)

    email_match = EMAIL_REGEX.search(raw_text)
    phone_match = PHONE_REGEX.search(raw_text)
    links = list(set(LINK_REGEX.findall(raw_text)))

    return {
        "name": _extract_name(raw_text),
        "email": email_match.group(0) if email_match else None,
        "phone": phone_match.group(0) if phone_match else None,
        "education": sections.get("education", []),
        "skills": extract_skills_from_text(raw_text),
        "experience": sections.get("experience", []),
        "projects": sections.get("projects", []),
        "certifications": sections.get("certifications", []),
        "languages": sections.get("languages", []),
        "links": links,
        "raw_text": raw_text,
    }
