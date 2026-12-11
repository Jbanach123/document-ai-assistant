import pytest
import chromadb

from app import vector_store


@pytest.fixture
def test_collection(tmp_path, monkeypatch):
    # Create a temporary ChromaDB database
    client = chromadb.PersistentClient(
        path=str(tmp_path / "chroma_db")
    )

    collection = client.get_or_create_collection(
        name="test_documents",
        metadata={"hnsw:space": "cosine"}
    )

    # Replace the application's collection with the test collection
    monkeypatch.setattr(vector_store, "collection", collection)

    return collection


def test_add_chunks(test_collection, monkeypatch):
    chunks = [
        "Python is a programming language.",
        "Python is used in machine learning."
    ]

    # Mock embeddings to avoid loading the real model
    def fake_embeddings(texts):
        return [[1.0, 0.0, 0.0] for _ in texts]

    monkeypatch.setattr(
        vector_store,
        "generate_embeddings",
        fake_embeddings
    )

    vector_store.add_chunks(
        chunks=chunks,
        document_id="doc_001",
        filename="python.txt"
    )

    results = test_collection.get(
        include=["documents", "metadatas"]
    )

    assert len(results["ids"]) == 2
    assert results["documents"] == chunks
    assert results["metadatas"][0]["filename"] == "python.txt"


def test_search_chunks(test_collection, monkeypatch):
    chunks = [
        "Python is a programming language.",
        "Paris is the capital of France."
    ]

    embeddings = [
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0]
    ]

    test_collection.add(
        ids=["doc_001_0", "doc_001_1"],
        documents=chunks,
        embeddings=embeddings,
        metadatas=[
            {"document_id": "doc_001", "filename": "python.txt", "chunk_index": 0},
            {"document_id": "doc_001", "filename": "python.txt", "chunk_index": 1}
        ]
    )

    # Return embedding similar to the first chunk
    monkeypatch.setattr(
        vector_store,
        "generate_embeddings",
        lambda texts: [[1.0, 0.0, 0.0]]
    )

    results = vector_store.search_chunks(
        query="What is Python?",
        n_results=2
    )

    assert len(results) > 0
    assert results[0]["text"] == "Python is a programming language."
    assert results[0]["distance"] < 0.1



def test_search_chunks_with_document_filter(test_collection, monkeypatch):
    test_collection.add(
        ids=["doc_001_0", "doc_002_0"],
        documents=[
            "Python is a programming language.",
            "Paris is the capital of France."
        ],
        embeddings=[
            [1.0, 0.0, 0.0],
            [0.9, 0.1, 0.0]
        ],
        metadatas=[
            {"document_id": "doc_001", "filename": "python.txt", "chunk_index": 0},
            {"document_id": "doc_002", "filename": "france.txt", "chunk_index": 0}
        ]
    )

    monkeypatch.setattr(
        vector_store,
        "generate_embeddings",
        lambda texts: [[1.0, 0.0, 0.0]]
    )

    results = vector_store.search_chunks(
        query="What is Python?",
        n_results=2,
        document_id="doc_002"
    )

    assert len(results) == 1
    assert results[0]["metadata"]["document_id"] == "doc_002"
    assert results[0]["text"] == "Paris is the capital of France."



def test_search_chunks_max_distance(test_collection, monkeypatch):
    test_collection.add(
        ids=["doc_001_0"],
        documents=["Python is a programming language."],
        embeddings=[[0.0, 1.0, 0.0]],
        metadatas=[
            {"document_id": "doc_001", "filename": "python.txt", "chunk_index": 0}
        ]
    )

    monkeypatch.setattr(
        vector_store,
        "generate_embeddings",
        lambda texts: [[1.0, 0.0, 0.0]]
    )

    results = vector_store.search_chunks(
        query="What is Python?",
        n_results=3,
        max_distance=0.7
    )

    assert results == []


def test_get_documents(test_collection):
    test_collection.add(
        ids=["doc_001_0", "doc_001_1", "doc_002_0"],
        documents=[
            "Python is a programming language.",
            "Python supports object-oriented programming.",
            "Paris is the capital of France."
        ],
        embeddings=[
            [1.0, 0.0, 0.0],
            [0.9, 0.1, 0.0],
            [0.0, 1.0, 0.0]
        ],
        metadatas=[
            {"document_id": "doc_001", "filename": "python.txt", "chunk_index": 0},
            {"document_id": "doc_001", "filename": "python.txt", "chunk_index": 1},
            {"document_id": "doc_002", "filename": "france.txt", "chunk_index": 0}
        ]
    )

    documents = vector_store.get_documents()

    assert len(documents) == 2

    python_doc = next(
        doc for doc in documents
        if doc["document_id"] == "doc_001"
    )

    assert python_doc["filename"] == "python.txt"
    assert python_doc["chunks_count"] == 2



def test_delete_document(test_collection):
    test_collection.add(
        ids=["doc_001_0", "doc_001_1", "doc_002_0"],
        documents=[
            "Python is a programming language.",
            "Python supports object-oriented programming.",
            "Paris is the capital of France."
        ],
        embeddings=[
            [1.0, 0.0, 0.0],
            [0.9, 0.1, 0.0],
            [0.0, 1.0, 0.0]
        ],
        metadatas=[
            {"document_id": "doc_001", "filename": "python.txt", "chunk_index": 0},
            {"document_id": "doc_001", "filename": "python.txt", "chunk_index": 1},
            {"document_id": "doc_002", "filename": "france.txt", "chunk_index": 0}
        ]
    )

    deleted_count = vector_store.delete_document("doc_001")

    assert deleted_count == 2

    remaining = test_collection.get(include=["metadatas"])

    assert len(remaining["ids"]) == 1
    assert remaining["metadatas"][0]["document_id"] == "doc_002"


def test_semantic_search_with_real_embeddings(test_collection):
    chunks = [
        "The capital of France is Paris.",
        "Python is a popular programming language.",
        "Dogs are domestic animals."
    ]

    vector_store.add_chunks(
        chunks=chunks,
        document_id="doc_001",
        filename="knowledge.txt"
    )

    results = vector_store.search_chunks(
        query="What city is the capital of France?",
        n_results=3
    )

    assert len(results) > 0
    assert results[0]["text"] == "The capital of France is Paris."