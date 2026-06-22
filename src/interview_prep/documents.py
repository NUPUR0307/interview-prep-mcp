from __future__ import annotations

from io import BytesIO
from pathlib import Path

from docx import Document
from pypdf import PdfReader

from .config import JOB_DESCRIPTION_PATH, RESUME_PATH, ensure_data_dir


class UnsupportedDocumentError(ValueError):
    """Raised when an uploaded document format is not supported."""


def extract_text(filename: str, content: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix in {".txt", ".md"}:
        text = content.decode("utf-8", errors="replace")
    elif suffix == ".pdf":
        reader = PdfReader(BytesIO(content))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    elif suffix == ".docx":
        document = Document(BytesIO(content))
        text = "\n".join(paragraph.text for paragraph in document.paragraphs)
    else:
        raise UnsupportedDocumentError("Use a PDF, DOCX, TXT, or Markdown file.")

    cleaned = "\n".join(line.rstrip() for line in text.splitlines()).strip()
    if not cleaned:
        raise ValueError("No readable text was found in the document.")
    return cleaned


def save_documents(resume_text: str, job_description_text: str) -> None:
    ensure_data_dir()
    RESUME_PATH.write_text(resume_text.strip(), encoding="utf-8")
    JOB_DESCRIPTION_PATH.write_text(job_description_text.strip(), encoding="utf-8")


def read_resume() -> str:
    if not RESUME_PATH.exists():
        raise FileNotFoundError("No resume has been uploaded yet.")
    return RESUME_PATH.read_text(encoding="utf-8")


def read_job_description() -> str:
    if not JOB_DESCRIPTION_PATH.exists():
        raise FileNotFoundError("No job description has been uploaded yet.")
    return JOB_DESCRIPTION_PATH.read_text(encoding="utf-8")


def documents_ready() -> bool:
    return RESUME_PATH.exists() and JOB_DESCRIPTION_PATH.exists()

