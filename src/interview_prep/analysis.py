from __future__ import annotations

import re
from collections.abc import Iterable

SKILLS = {
    "Languages": ["Python", "Java", "JavaScript", "TypeScript", "SQL", "C++", "Go", "Ruby"],
    "Backend": ["Spring Boot", "Spring", "FastAPI", "Django", "Flask", "Node.js", "REST", "GraphQL", "Microservices"],
    "AI & Data": ["OpenAI", "LLM", "MCP", "Machine Learning", "NLP", "PyTorch", "TensorFlow", "Pandas", "NumPy", "RAG"],
    "Cloud & DevOps": ["AWS", "Azure", "GCP", "Docker", "Kubernetes", "Terraform", "Jenkins", "GitHub Actions", "CI/CD"],
    "Databases": ["PostgreSQL", "MySQL", "MongoDB", "Redis", "DynamoDB", "Elasticsearch"],
    "Practices": ["Agile", "Scrum", "TDD", "Unit Testing", "System Design", "Distributed Systems", "Git"],
}


def _has_term(text: str, term: str) -> bool:
    normalized = text.casefold()
    pattern = rf"(?<!\w){re.escape(term.casefold())}(?!\w)"
    return bool(re.search(pattern, normalized))


def extract_skills(text: str) -> list[str]:
    return [skill for skills in SKILLS.values() for skill in skills if _has_term(text, skill)]


def compare_skills(resume: str, job_description: str) -> dict[str, object]:
    resume_skills = set(extract_skills(resume))
    required_skills = set(extract_skills(job_description))
    matched = sorted(resume_skills & required_skills)
    gaps = sorted(required_skills - resume_skills)
    coverage = round(100 * len(matched) / len(required_skills)) if required_skills else 0
    return {
        "matched_skills": matched,
        "skill_gaps": gaps,
        "resume_only_skills": sorted(resume_skills - required_skills),
        "coverage_percent": coverage,
        "note": "Keyword evidence only; the coach should interpret transferable experience.",
    }


def generate_questions(
    resume: str,
    job_description: str,
    focus_areas: Iterable[str],
    question_count: int,
) -> list[dict[str, str]]:
    gaps = compare_skills(resume, job_description)["skill_gaps"]
    areas = [area.strip() for area in focus_areas if area.strip()] or list(gaps) or ["backend engineering"]
    templates = [
        ("technical", "Explain how you have used {area} in a production or project setting."),
        ("behavioral", "Tell me about a time you had to learn {area} quickly. Use the STAR format."),
        ("design", "How would you design a reliable service involving {area}? Discuss trade-offs."),
        ("depth", "What failure modes would you expect with {area}, and how would you test for them?"),
        ("reflection", "Which part of your background best prepares you to work with {area}, and why?"),
    ]
    result: list[dict[str, str]] = []
    for index in range(max(1, min(question_count, 10))):
        category, template = templates[index % len(templates)]
        area = areas[index % len(areas)]
        result.append({"id": str(index + 1), "category": category, "question": template.format(area=area)})
    return result


def evaluate_response(question: str, answer: str) -> dict[str, object]:
    answer_words = re.findall(r"\b\w+\b", answer)
    lower = answer.casefold()
    star_markers = {
        "situation": any(word in lower for word in ("situation", "context", "when i")),
        "task": any(word in lower for word in ("task", "goal", "responsible")),
        "action": any(word in lower for word in ("action", "i built", "i implemented", "i decided")),
        "result": any(word in lower for word in ("result", "outcome", "improved", "reduced", "increased")),
    }
    has_metric = bool(re.search(r"\b\d+(?:\.\d+)?%?\b", answer))
    relevance_terms = [word for word in re.findall(r"\b[a-zA-Z]{4,}\b", question.casefold()) if word not in {"what", "when", "with", "would", "your", "about", "have"}]
    relevant = any(term in lower for term in relevance_terms)
    length_score = 3 if len(answer_words) >= 90 else 2 if len(answer_words) >= 45 else 1
    score = min(10, length_score + sum(star_markers.values()) + int(has_metric) + int(relevant))
    strengths = [name.title() for name, present in star_markers.items() if present]
    if has_metric:
        strengths.append("Quantified impact")
    improvements = [f"Make the {name} explicit" for name, present in star_markers.items() if not present]
    if not has_metric:
        improvements.append("Add a measurable outcome or scale indicator")
    if len(answer_words) < 45:
        improvements.append("Add enough concrete detail for a 60–90 second response")
    return {
        "score": score,
        "score_out_of": 10,
        "word_count": len(answer_words),
        "strengths": strengths or ["Direct attempt at the question"],
        "improvements": improvements[:4],
        "rubric": {"star": star_markers, "quantified_impact": has_metric, "question_relevance": relevant},
    }

