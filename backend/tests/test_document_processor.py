import pytest

from app.document_processor import extract_text, process_document


def test_extract_text_from_txt(tmp_path):
    file_path = tmp_path / "example.txt"

    expected_text = "Python is a programming language."

    file_path.write_text(expected_text, encoding="utf-8")

    result = extract_text(file_path)

    assert result == expected_text

def test_extract_empty_txt(tmp_path):
    file_path = tmp_path / "empty.txt"
    file_path.write_text("", encoding="utf-8")

    result = extract_text(file_path)

    assert result == ""

def test_unsupported_format(tmp_path):
    file_path = tmp_path / "example.docx"
    file_path.write_text("Some content", encoding="utf-8")

    with pytest.raises(ValueError):
        extract_text(file_path)

def test_process_empty_document(tmp_path):
    file_path = tmp_path / "empty.txt"
    file_path.write_text("", encoding="utf-8")

    with pytest.raises(ValueError, match="Document contains no extractable text"):
        process_document(file_path)