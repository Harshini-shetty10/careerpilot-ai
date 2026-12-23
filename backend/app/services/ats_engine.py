"""
The ATS Matching Engine — compares a parsed resume against a job
description and produces a full scoring breakdown.

Scoring components:
  - skill_match_score:       overlap between resume skills and JD skills
  - keyword_match_score:     TF-IDF cosine similarity (classic ATS behavior)
  - semantic_similarity_score: sentence-transformer embedding similarity
                                 (catches paraphrased/synonymous matches
                                 that keyword matching misses)
  - education_match_score:   simple heuristic on degree-level keywords
  - overall_score:           weighted combination of the above
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from app.core.config import settings
from app.services.skills_taxonomy import extract_skills_from_text

_embedding_model = None

WEIGHTS = {
    "skill_match": 0.35,
    "keyword_match": 0.20,
    "semantic_similarity": 0.30,
    "education_match": 0.15,
}

DEGREE_KEYWORDS = [
    "b.tech", "btech", "bachelor", "b.e", "be ", "m.tech", "mtech",
    "master", "mca", "bca", "phd", "diploma",
]


def get_embedding_model():
    global _embedding_model
    if _embedding_model is None:
        # all-MiniLM-L6-v2: 80MB, runs fine on free-tier CPU instances.
        from sentence_transformers import SentenceTransformer
        _embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedding_model


def _keyword_match_score(resume_text: str, jd_text: str) -> float:
    vectorizer = TfidfVectorizer(stop_words="english")
    try:
        tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])
    except ValueError:
        return 0.0
    similarity = cosine_similarity(tfidf_matrix[0], tfidf_matrix[1])[0][0]
    return round(float(similarity) * 100, 2)


def _semantic_similarity_score(resume_text: str, jd_text: str) -> float:
    model = get_embedding_model()
    embeddings = model.encode([resume_text[:2000], jd_text[:2000]])
    similarity = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
    return round(max(0, min(1, float(similarity))) * 100, 2)


def _skill_match(resume_skills: list[str], jd_skills: list[str]) -> dict:
    resume_set = set(resume_skills)
    jd_set = set(jd_skills)

    matched = sorted(resume_set & jd_set)
    missing = sorted(jd_set - resume_set)

    score = (len(matched) / len(jd_set) * 100) if jd_set else 100.0
    return {
        "score": round(score, 2),
        "matched": matched,
        "missing": missing,
    }


def _education_match_score(resume_text: str, jd_text: str) -> float | None:
    resume_lower = resume_text.lower()
    jd_lower = jd_text.lower()

    jd_requires_degree = any(kw in jd_lower for kw in DEGREE_KEYWORDS)
    if not jd_requires_degree:
        return None  # No explicit degree requirement: omit component.

    resume_has_degree = any(kw in resume_lower for kw in DEGREE_KEYWORDS)
    return 100.0 if resume_has_degree else 40.0


def _generate_weaknesses_and_suggestions(
    resume_text: str, missing_skills: list[str], scores: dict
) -> tuple[list[str], list[str]]:
    weaknesses = []
    suggestions = []

    word_count = len(resume_text.split())
    if word_count < 150:
        weaknesses.append("Resume content is too short — may look incomplete to recruiters.")
        suggestions.append("Expand project and experience descriptions with specific outcomes and metrics.")

    if "summary" not in resume_text.lower() and "objective" not in resume_text.lower():
        weaknesses.append("Missing a professional summary/objective section.")
        suggestions.append("Add a 2-3 line summary at the top highlighting your target role and key strengths.")

    if not any(char.isdigit() for char in resume_text):
        weaknesses.append("No quantified achievements found (e.g., percentages, numbers, metrics).")
        suggestions.append("Add measurable outcomes only when you have evidence; do not invent numbers.")

    if missing_skills:
        top_missing = missing_skills[:5]
        suggestions.append(
            f"Add or highlight these in-demand skills if you have them: {', '.join(top_missing)}."
        )

    if scores["keyword_match"] < 40:
        weaknesses.append("Low keyword overlap with the job description — consider reviewing relevant job requirements.")
        suggestions.append("Mirror key phrases from the job description naturally within your experience/skills sections.")

    return weaknesses, suggestions


def analyze_resume_against_jd(resume_data: dict, jd_text: str) -> dict:
    resume_text = resume_data.get("raw_text", "")
    resume_skills = extract_skills_from_text(resume_text)
    jd_skills = extract_skills_from_text(jd_text)

    skill_result = _skill_match(resume_skills, jd_skills)
    keyword_score = _keyword_match_score(resume_text, jd_text)
    semantic_score = _semantic_similarity_score(resume_text, jd_text) if settings.ENABLE_SEMANTIC_MODEL else None
    education_score = _education_match_score(resume_text, jd_text)

    components = {"skill_match": skill_result["score"] if jd_skills else None,
                  "keyword_match": keyword_score, "semantic_similarity": semantic_score,
                  "education_match": education_score}
    available = {k: v for k, v in components.items() if v is not None}
    overall_score = round(sum(v * WEIGHTS[k] for k, v in available.items()) / sum(WEIGHTS[k] for k in available), 2)

    scores_for_suggestions = {
        "keyword_match": keyword_score,
        "semantic_similarity": semantic_score,
    }
    weaknesses, suggestions = _generate_weaknesses_and_suggestions(
        resume_text, skill_result["missing"], scores_for_suggestions
    )

    # Priority skills = missing skills that appear frequently/early in JD (simple heuristic: first 10 missing)
    priority_skills = sorted(skill_result["missing"], key=lambda skill: (-jd_text.lower().count(skill), jd_text.lower().find(skill), skill))[:10]

    return {
        "overall_score": overall_score,
        "skill_match_score": components["skill_match"],
        "keyword_match_score": keyword_score,
        "semantic_similarity_score": semantic_score,
        "education_match_score": education_score,
        "matched_skills": skill_result["matched"],
        "missing_skills": skill_result["missing"],
        "priority_skills": priority_skills,
        "weaknesses": weaknesses,
        "suggestions": suggestions,
    }
