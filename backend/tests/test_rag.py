import chromadb
import pytest

from app import rag, vector_store


@pytest.fixture
def isolated_rag_collection(tmp_path, monkeypatch):
    client = chromadb.PersistentClient(
        path=str(tmp_path / "chroma_db")
    )

    collection = client.get_or_create_collection(
        name="test_rag",
        metadata={"hnsw:space": "cosine"}
    )

    monkeypatch.setattr(
        vector_store,
        "collection",
        collection
    )

    return collection

@pytest.fixture
def mock_search_chunks(monkeypatch):
    def fake_search(query, n_results=3, document_id=None, history=None):
        return [
            {
                "text": "Python is used in machine learning.",
                "metadata": {
                    "filename": "python.txt",
                    "document_id": "doc_001",
                    "chunk_index": 0
                },
                "distance": 0.15
            }
        ]

    monkeypatch.setattr(rag, "search_chunks", fake_search)


@pytest.fixture
def mock_generate_response(monkeypatch):
    def fake_generate(prompt):
        return "Python jest wykorzystywany w machine learning."

    monkeypatch.setattr(rag, "generate_response", fake_generate)



def test_generate_rag_response(
    mock_search_chunks,
    mock_generate_response
):
    result = rag.generate_rag_response(
        query="W jakich dziedzinach wykorzystywany jest Python?"
    )

    assert result["query"] == "W jakich dziedzinach wykorzystywany jest Python?"
    assert result["answer"] == "Python jest wykorzystywany w machine learning."
    assert len(result["sources"]) == 1
    assert result["sources"][0]["filename"] == "python.txt"
    assert result["sources"][0]["document_id"] == "doc_001"



def test_generate_rag_response_without_results(monkeypatch):
    monkeypatch.setattr(
        rag,
        "search_chunks",
        lambda query, n_results=3, document_id=None: []
    )

    def fake_generate(prompt):
        return "Nie mam wystarczających informacji."

    monkeypatch.setattr(rag, "generate_response", fake_generate)

    result = rag.generate_rag_response(
        query="Czy Python jest wykorzystywany w medycynie?"
    )

    assert result["answer"] == "Nie mam wystarczających informacji."
    assert result["sources"] == []

def test_full_rag_pipeline(isolated_rag_collection):
    chunks = [
        "The capital of France is Paris.",
        "Python is a popular programming language.",
        "Dogs are domestic animals."
    ]

    vector_store.add_chunks(
        chunks=chunks,
        document_id="test_doc",
        filename="knowledge.txt"
    )

    result = rag.generate_rag_response(
        query="What is the capital of France?",
        n_results=3,
        document_id="test_doc"
    )

    assert result["query"] == "What is the capital of France?"
    assert len(result["sources"]) > 0
    assert "Paris" in result["answer"]


def test_rag_without_relevant_context(isolated_rag_collection):
    chunks = [
        "Python is a popular programming language.",
        "Python supports object-oriented programming.",
        "Python is commonly used in data science."
    ]

    vector_store.add_chunks(
        chunks=chunks,
        document_id="python_doc",
        filename="python.txt"
    )

    result = rag.generate_rag_response(
        query="Who won the football World Cup?",
        n_results=3,
        document_id="python_doc"
    )

    print("Answer:", result["answer"])
    print("Sources:", result["sources"])

    assert result["answer"].strip() != ""
    assert result["sources"] == []
    assert result["query"] == "Who won the football World Cup?"


def test_rag_with_related_but_insufficient_context(isolated_rag_collection):
    chunks = [
        "Python is a popular programming language.",
        "Python supports object-oriented programming.",
        "Python is commonly used in data science."
    ]

    vector_store.add_chunks(
        chunks=chunks,
        document_id="python_doc",
        filename="python.txt"
    )

    result = rag.generate_rag_response(
        query="Who created Python?",
        n_results=3,
        document_id="python_doc"
    )

    print("Answer:", result["answer"])
    print("Sources:", result["sources"])

    assert result["query"] == "Who created Python?"


def test_rag_with_related_but_insufficient_context(isolated_rag_collection):
    chunks = [
        "Python is a popular programming language.",
        "Python supports object-oriented programming.",
        "Python is commonly used in data science."
    ]

    vector_store.add_chunks(
        chunks=chunks,
        document_id="python_doc",
        filename="python.txt"
    )

    result = rag.generate_rag_response(
        query="Who created Python?",
        n_results=3,
        document_id="python_doc"
    )

    print("Answer:", result["answer"])
    print("Sources:", result["sources"])

    assert result["query"] == "Who created Python?"