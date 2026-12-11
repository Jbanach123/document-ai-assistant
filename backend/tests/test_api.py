import pytest

from app import document_service
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


@pytest.fixture
def isolated_uploads(monkeypatch, tmp_path):
    monkeypatch.setattr(document_service, "UPLOAD_DIR", tmp_path)
    monkeypatch.setattr(document_service, "add_chunks", lambda **kwargs: None)
    return tmp_path

def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "application": "Mini Local AI Assistant"
    }


def test_upload_txt(isolated_uploads):
    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "test.txt",
                b"Python is a programming language.",
                "text/plain"
            )
        }
    )

    assert response.status_code == 200
    data = response.json()

    assert data["filename"] == "test.txt"
    assert data["size_bytes"] > 0
    assert data["chunks_count"] > 0
    assert "document_id" in data

    saved_files = list(isolated_uploads.iterdir())
    assert len(saved_files) == 1


def test_upload_unsupported_format():
    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "test.docx",
                b"Some content",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Only PDF and TXT files are supported"



def test_upload_empty_txt():
    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "empty.txt",
                b"",
                "text/plain"
            )
        }
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Document contains no extractable text"


def test_list_documents(monkeypatch):
    expected_documents = [
        {
            "document_id": "doc_001",
            "filename": "python.txt",
            "chunks_count": 3
        },
        {
            "document_id": "doc_002",
            "filename": "france.txt",
            "chunks_count": 2
        }
    ]

    monkeypatch.setattr(
        "app.main.get_documents",
        lambda: expected_documents
    )

    response = client.get("/documents")

    assert response.status_code == 200
    assert response.json() == expected_documents



def test_search_documents(monkeypatch):
    expected_results = [
        {
            "text": "Python is used in machine learning.",
            "metadata": {
                "document_id": "doc_001",
                "filename": "python.txt",
                "chunk_index": 0
            },
            "distance": 0.15
        }
    ]

    def fake_search(query, n_results):
        assert query == "Python"
        assert n_results == 3
        return expected_results

    monkeypatch.setattr(
        "app.main.search_chunks",
        fake_search
    )

    response = client.get(
        "/documents/search",
        params={
            "query": "Python",
            "n_results": 3
        }
    )

    assert response.status_code == 200
    assert response.json() == {
        "query": "Python",
        "results": expected_results
    }



def test_chat(monkeypatch):
    expected_response = {
        "query": "W jakich dziedzinach wykorzystuje się Python?",
        "answer": "Python jest wykorzystywany w machine learning.",
        "sources": [
            {
                "filename": "python.txt",
                "document_id": "doc_001",
                "chunk_index": 0,
                "text": "Python is used in machine learning.",
                "distance": 0.15
            }
        ]
    }

    def fake_rag(query, n_results=3, document_id=None, history=None):
        assert query == "W jakich dziedzinach wykorzystuje się Python?"
        assert n_results == 3
        assert document_id is None

        return expected_response

    monkeypatch.setattr(
        "app.main.generate_rag_response",
        fake_rag
    )

    response = client.post(
        "/chat",
        json={
            "query": "W jakich dziedzinach wykorzystuje się Python?"
        }
    )

    assert response.status_code == 200
    data = response.json()

    assert data["query"] == expected_response["query"]
    assert data["answer"] == expected_response["answer"]
    assert data["sources"] == expected_response["sources"]
    assert isinstance(data["conversation_id"], int)



def test_chat_with_document_filter(monkeypatch):
    def fake_rag(query, n_results=3, document_id=None, history=None):
        assert document_id == "doc_001"

        return {
            "query": query,
            "answer": "Answer from selected document.",
            "sources": []
        }

    monkeypatch.setattr(
        "app.main.generate_rag_response",
        fake_rag
    )

    response = client.post(
        "/chat",
        json={
            "query": "What is Python?",
            "document_id": "doc_001"
        }
    )

    assert response.status_code == 200
    assert response.json()["answer"] == "Answer from selected document."



def test_delete_document(monkeypatch):
    deleted_id = "doc_001"

    monkeypatch.setattr(document_service,
        "UPLOAD_DIR",
        __import__("pathlib").Path("uploads")
    )

    monkeypatch.setattr(document_service,
        "delete_document",
        lambda document_id: 3
    )

    response = client.delete(f"/documents/{deleted_id}")

    assert response.status_code == 200

    data = response.json()

    assert data["document_id"] == deleted_id
    assert data["deleted_chunks"] == 3
    assert data["deleted_files"] == 0
    assert data["message"] == "Document deleted successfully"



def test_delete_nonexistent_document(monkeypatch, tmp_path):
    monkeypatch.setattr(document_service,
        "UPLOAD_DIR",
        tmp_path
    )

    monkeypatch.setattr(
        document_service,
        "delete_document",
        lambda document_id: 0
    )

    response = client.delete("/documents/nonexistent")

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found"


def test_chat_llm_unavailable(monkeypatch):
    def fake_rag_response(**kwargs):
        raise RuntimeError("Could not connect to Ollama")

    monkeypatch.setattr(
        "app.main.generate_rag_response",
        fake_rag_response
    )

    response = client.post(
        "/chat",
        json={"query": "What is Python?"}
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "LLM service is unavailable"


def test_upload_file_too_large(monkeypatch):

    monkeypatch.setattr(document_service, "MAX_FILE_SIZE", 10)

    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "large.txt",
                b"A" * 11,
                "text/plain"
            )
        }
    )

    assert response.status_code == 413
    assert response.json()["detail"] == (
        "File size exceeds the 10 MB limit"
    )


def test_upload_cleanup_on_internal_error(
    monkeypatch,
    isolated_uploads
):
    deleted_ids = []

    def fake_add_chunks(**kwargs):
        raise RuntimeError("Database error")

    def fake_delete_document(document_id):
        deleted_ids.append(document_id)
        return 1

    monkeypatch.setattr(document_service,   
        "add_chunks",
        fake_add_chunks
    )

    monkeypatch.setattr(document_service,
        "delete_document",
        fake_delete_document
    )

    with pytest.raises(RuntimeError, match="Database error"):
        client.post(
            "/documents/upload",
            files={
                "file": (
                    "test.txt",
                    b"Python is a programming language.",
                    "text/plain"
                )
            }
        )

    assert list(isolated_uploads.iterdir()) == []
    assert len(deleted_ids) == 1


def test_chat_empty_query():
    response = client.post("/chat", json={"query": ""})
    assert response.status_code == 422


def test_chat_query_too_long():
    response = client.post("/chat", json={"query": "A" * 2001})
    assert response.status_code == 422


def test_chat_invalid_n_results():
    response = client.post("/chat", json={"query": "Hello", "n_results": 0})
    assert response.status_code == 422


def test_chat_too_many_results():
    response = client.post("/chat", json={"query": "Hello", "n_results": 21})
    assert response.status_code == 422