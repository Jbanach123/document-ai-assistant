import pytest

from app import document_service


def test_save_document_unsupported_format():
    with pytest.raises(ValueError, match="Only PDF and TXT files are supported"):
        document_service.save_document(
            content=b"some content",
            filename="document.jpg"
        )


def test_save_document_too_large(monkeypatch):
    monkeypatch.setattr(
        document_service,
        "MAX_FILE_SIZE",
        10
    )

    with pytest.raises(ValueError, match="File size exceeds the 10 MB limit"):
        document_service.save_document(
            content=b"A" * 11,
            filename="document.txt"
        )


def test_save_document_invalid_pdf():
    with pytest.raises(ValueError, match="Invalid PDF file"):
        document_service.save_document(
            content=b"This is not a PDF",
            filename="document.pdf"
        )


def test_save_document_success(monkeypatch, tmp_path):
    monkeypatch.setattr(document_service, "UPLOAD_DIR", tmp_path)
    monkeypatch.setattr(
        document_service,
        "process_document",
        lambda file_path: ["First chunk", "Second chunk"]
    )

    added_chunks = {}

    def fake_add_chunks(**kwargs):
        added_chunks.update(kwargs)

    monkeypatch.setattr(document_service, "add_chunks", fake_add_chunks)

    result = document_service.save_document(
        content=b"Example document",
        filename="document.txt"
    )

    assert result["filename"] == "document.txt"
    assert result["chunks_count"] == 2
    assert result["size_bytes"] == len(b"Example document")

    saved_file = tmp_path / result["stored_filename"]
    assert saved_file.exists()

    assert added_chunks["chunks"] == ["First chunk", "Second chunk"]
    assert added_chunks["filename"] == "document.txt"
    assert added_chunks["document_id"] == result["document_id"]


def test_save_document_cleanup_on_error(monkeypatch, tmp_path):
    monkeypatch.setattr(document_service, "UPLOAD_DIR", tmp_path)
    monkeypatch.setattr(
        document_service,
        "process_document",
        lambda file_path: ["First chunk"]
    )

    def failing_add_chunks(**kwargs):
        raise RuntimeError("Database error")

    monkeypatch.setattr(document_service, "add_chunks", failing_add_chunks)
    monkeypatch.setattr(document_service, "delete_document", lambda document_id: None)

    with pytest.raises(RuntimeError, match="Database error"):
        document_service.save_document(
            content=b"Example document",
            filename="document.txt"
        )

    assert list(tmp_path.iterdir()) == []


def test_remove_document_success(monkeypatch, tmp_path):
    monkeypatch.setattr(document_service, "UPLOAD_DIR", tmp_path)

    document_id = "test-document"
    file_path = tmp_path / f"{document_id}.txt"
    file_path.write_text("Example document")

    monkeypatch.setattr(
        document_service,
        "delete_document",
        lambda document_id: 3
    )

    result = document_service.remove_document(document_id)

    assert result["deleted_chunks"] == 3
    assert result["deleted_files"] == 1
    assert not file_path.exists()


def test_remove_nonexistent_document(monkeypatch, tmp_path):
    monkeypatch.setattr(document_service, "UPLOAD_DIR", tmp_path)
    monkeypatch.setattr(
        document_service,
        "delete_document",
        lambda document_id: 0
    )

    with pytest.raises(FileNotFoundError, match="Document not found"):
        document_service.remove_document("unknown-id")