import pytest

from interview_prep.documents import UnsupportedDocumentError, extract_text


def test_extract_plain_text() -> None:
    assert extract_text("resume.txt", b"Python developer\n") == "Python developer"


def test_reject_unsupported_file() -> None:
    with pytest.raises(UnsupportedDocumentError):
        extract_text("resume.pages", b"content")

