from interview_prep.analysis import compare_skills, evaluate_response, generate_questions


def test_compare_skills_finds_matches_and_gaps() -> None:
    result = compare_skills(
        "Built Python REST APIs with PostgreSQL and Docker.",
        "Seeking Python, AWS, Docker, Kubernetes, and PostgreSQL experience.",
    )
    assert result["matched_skills"] == ["Docker", "PostgreSQL", "Python"]
    assert result["skill_gaps"] == ["AWS", "Kubernetes"]
    assert result["coverage_percent"] == 60


def test_generate_questions_respects_count_and_focus() -> None:
    questions = generate_questions("Python", "Python AWS", ["AWS"], 3)
    assert len(questions) == 3
    assert all("AWS" in item["question"] for item in questions)


def test_answer_with_star_and_metric_scores_better() -> None:
    weak = evaluate_response("Tell me about improving an API", "I helped with an API.")
    strong = evaluate_response(
        "Tell me about improving an API",
        "The situation was a slow API. My goal was reliability. I implemented caching and load "
        "tests, then documented the rollout with my team. The result reduced latency by 42 percent "
        "and improved the API experience for customers across three services. I monitored it, "
        "shared the outcome, and used the findings to guide the next iteration.",
    )
    assert strong["score"] > weak["score"]
    assert strong["rubric"]["quantified_impact"] is True

