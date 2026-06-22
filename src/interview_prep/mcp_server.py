from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

from .analysis import compare_skills, evaluate_response, generate_questions
from .documents import read_job_description, read_resume

mcp = FastMCP("Interview Prep", instructions="Tools for resume-grounded interview preparation.")


@mcp.tool()
def get_resume() -> str:
    """Read the candidate's uploaded resume. Call before personalizing advice."""
    return read_resume()


@mcp.tool()
def get_job_description() -> str:
    """Read the target job description. Call before analyzing fit or generating questions."""
    return read_job_description()


@mcp.tool()
def analyze_skill_gaps() -> str:
    """Compare the uploaded resume and job description and return evidence-based skill coverage."""
    return json.dumps(compare_skills(read_resume(), read_job_description()), indent=2)


@mcp.tool()
def generate_interview_questions(focus_areas: list[str], question_count: int = 5) -> str:
    """Generate 1–10 personalized technical, behavioral, and design interview questions."""
    questions = generate_questions(read_resume(), read_job_description(), focus_areas, question_count)
    return json.dumps(questions, indent=2)


@mcp.tool()
def evaluate_answer(question: str, answer: str) -> str:
    """Score an interview answer against relevance, STAR structure, specificity, and impact."""
    return json.dumps(evaluate_response(question, answer), indent=2)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()

