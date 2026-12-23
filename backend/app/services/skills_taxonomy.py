"""
A curated skills taxonomy for a CS/AI-ML student audience.
This is intentionally a plain Python set (not an ML model) because
keyword-based skill extraction is fast, explainable, and good enough
when combined with semantic similarity for the overall ATS score.

Extend this list over time — it's the single source of truth for
what counts as a "skill" across parsing, matching, and gap analysis.
"""

import re

SKILLS_TAXONOMY = {
    # Programming languages
    "python", "java", "c++", "c", "javascript", "typescript", "go", "rust",
    "sql", "r", "matlab", "scala", "kotlin", "swift",
    # Web / frontend
    "react", "angular", "vue", "next.js", "html", "css", "tailwind css",
    "redux", "bootstrap",
    # Backend
    "node.js", "express.js", "django", "flask", "fastapi", "spring boot",
    "rest api", "graphql", "microservices",
    # Data / ML / AI
    "machine learning", "deep learning", "nlp", "computer vision",
    "tensorflow", "pytorch", "keras", "scikit-learn", "pandas", "numpy",
    "opencv", "transformers", "llm", "generative ai", "hugging face",
    "spacy", "nltk", "data analysis", "data visualization", "power bi",
    "tableau", "statistics", "feature engineering",
    # Databases
    "mongodb", "mysql", "postgresql", "redis", "firebase", "oracle",
    "cassandra", "elasticsearch",
    # Cloud / DevOps
    "aws", "azure", "gcp", "docker", "kubernetes", "ci/cd", "jenkins",
    "git", "github", "linux", "terraform", "nginx",
    # CS fundamentals
    "data structures", "algorithms", "oop", "dbms", "operating systems",
    "computer networks", "system design",
    # Soft / general
    "excel", "software testing", "manual testing", "selenium", "playwright", "cypress", "postman", "communication", "leadership", "problem solving", "teamwork",
    "agile", "scrum", "project management",
}


def normalize(text: str) -> str:
    return text.lower().strip()


def extract_skills_from_text(text: str) -> list[str]:
    """Simple, fast keyword-based skill extraction against the taxonomy."""
    normalized_text = normalize(text)
    aliases = {r"\breact(?:\.js|js)\b":"react", r"\bnode(?:\.js|js)\b":"node.js", r"\bexpress(?:\.js|js)\b":"express.js", r"\brest(?:ful)?\s+apis?\b":"rest api", r"\b(?:natural language processing|nlp)\b":"nlp", r"\b(?:sklearn|scikit.learn)\b":"scikit-learn", r"\bgen[ -]?ai\b":"generative ai", r"\b(?:large language models?|llms?)\b":"llm"}
    for pattern, canonical in aliases.items():
        normalized_text = re.sub(pattern, canonical, normalized_text)
    found = set()
    for skill in SKILLS_TAXONOMY:
        if re.search(r"(?<![\w+#])" + re.escape(skill) + r"(?![\w+#])", normalized_text):
            found.add(skill)
    return sorted(found)
