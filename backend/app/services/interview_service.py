"""
Generates interview questions using an external LLM API (Groq free tier
by default). We call an external API instead of running a local LLM
because free-tier hosting (Render free plan) doesn't have the RAM/CPU
to serve a generative model at usable latency.

If LLM_API_KEY is not set, falls back to a static question bank so the
feature still works out of the box for local dev / demos.
"""
import json
import httpx
from app.core.config import settings

STATIC_FALLBACK_QUESTIONS = [
    {
        "category": "Technical",
        "question": "Explain the difference between a list and a tuple in Python.",
        "difficulty": "Easy",
        "model_answer": "Lists are mutable and defined with [], tuples are immutable and defined with (). A tuple can be used as a dictionary key if all its elements are hashable.",
        "follow_up": ["When would you prefer a tuple over a list?"],
    },
    {
        "category": "HR",
        "question": "Tell me about yourself.",
        "difficulty": "Easy",
        "model_answer": "Structure: current status (education/role) -> key skills/projects relevant to the role -> why you're a fit for this company.",
        "follow_up": ["What's your biggest strength relevant to this role?"],
    },
]


async def _call_groq(prompt: str) -> str:
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {settings.LLM_API_KEY}"},
            json={
                "model": settings.LLM_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.7,
            },
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]


def _build_prompt(
    matched_skills: list[str],
    missing_skills: list[str],
    target_company: str | None,
    categories: list[str],
) -> str:
    company_line = f"Target company: {target_company}." if target_company else ""
    return f"""You are a technical interview coach for a B.Tech AI/ML student.
Candidate's matched skills: {', '.join(matched_skills[:15]) or 'general CS fundamentals'}.
Candidate's missing/weak skills: {', '.join(missing_skills[:10]) or 'none'}.
{company_line}

Generate 8 interview questions covering these categories: {', '.join(categories)}.
For EACH question return: category, question, difficulty (Easy/Medium/Hard), model_answer (2-4 sentences), follow_up (1-2 short follow-up questions as a list).

Respond ONLY with a valid JSON array, no markdown, no preamble. Format:
[{{"category": "...", "question": "...", "difficulty": "...", "model_answer": "...", "follow_up": ["..."]}}]
"""


async def generate_interview_questions(
    matched_skills: list[str],
    missing_skills: list[str],
    target_company: str | None = None,
    categories: list[str] | None = None,
) -> tuple[list[dict], str]:
    categories = categories or ["Technical", "HR", "DSA", "DBMS"]

    fallback = tailored_fallback(matched_skills, missing_skills, target_company, categories)
    if not settings.LLM_API_KEY:
        return fallback, "practice_templates"

    prompt = _build_prompt(matched_skills, missing_skills, target_company, categories)
    try:
        raw_content = await _call_groq(prompt)
        cleaned = raw_content.replace("```json", "").replace("```", "").strip()
        questions = json.loads(cleaned)
        if not isinstance(questions, list) or not questions or not all(isinstance(q, dict) and all(isinstance(q.get(k), str) for k in ("category", "question", "difficulty", "model_answer")) and isinstance(q.get("follow_up"), list) and all(isinstance(f, str) for f in q["follow_up"]) for q in questions):
            raise ValueError("Invalid question response")
        return questions[:8], "groq"
    except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError):
        return fallback, "practice_templates"


def tailored_fallback(matched, missing, company, categories):
    strongest = matched[0] if matched else "your strongest technical skill"
    gap = missing[0] if missing else "a new technology"
    company_name = company or "the target company"
    rows = [
        ("Technical", f"How have you applied {strongest} in a project?", "Medium", "Explain the problem, your specific contribution, the approach and an actual result. Give an example you can defend.", "What trade-offs did you consider?"),
        ("Technical", f"How would you learn and apply {gap}?", "Medium", "Identify the fundamentals, build a small exercise, test it against requirements and explain what you learned.", "What resource or exercise would you start with?"),
        ("HR", f"Why do you want to join {company_name}?", "Easy", "Connect the company's work and the role to your interests and actual skills. Avoid generic praise.", "What would you contribute?"),
        ("HR", "Tell me about a challenge in a team project.", "Easy", "Use STAR: situation, task, action and result. Focus on your own genuine contribution.", "What would you do differently?"),
        ("DSA", "How would you find duplicates in an array?", "Easy", "Scan the array while tracking values in a hash set. A repeated value is a duplicate. Expected time O(n), space O(n).", "How would you reduce extra space?"),
        ("DBMS", "What is the difference between an index and a primary key?", "Medium", "A primary key uniquely identifies each row. An index is a data structure that speeds lookups; it need not be unique.", "What is the write-performance trade-off?"),
        ("Technical", "How would you debug a failing REST API?", "Medium", "Reproduce the request, inspect the status and logs, isolate input validation, authentication and database issues, then test the fix.", "How do you avoid exposing secrets in logs?"),
        ("HR", "Tell me about a project you are proud of.", "Easy", "Explain the problem, architecture, your role, and what was actually tested. Be clear about AI-assisted development.", "How would you improve it?")
    ]
    selected = [r for r in rows if r[0] in categories] or rows
    return [{"category": c, "question": q, "difficulty": d, "model_answer": a, "follow_up": [f]} for c,q,d,a,f in selected]
