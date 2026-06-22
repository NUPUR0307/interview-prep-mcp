from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("INTERVIEW_PREP_DATA_DIR", PROJECT_ROOT / ".interview_prep"))
RESUME_PATH = DATA_DIR / "resume.txt"
JOB_DESCRIPTION_PATH = DATA_DIR / "job_description.txt"
MODEL = os.getenv("OPENAI_MODEL", "gpt-5.4-mini")


def ensure_data_dir() -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    return DATA_DIR

