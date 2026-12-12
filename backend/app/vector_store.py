import chromadb
import os

from app.embeddings import generate_embeddings
from pathlib import Path


DATA_DIR = Path(
    os.getenv(
        "DATA_DIR",
        str(Path(__file__).resolve().parent.parent)
    )
)

UPLOAD_DIR = DATA_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

CHROMA_DIR = DATA_DIR / "chroma_db"
CHROMA_DIR.mkdir(parents=True, exist_ok=True)

# Create a persistent database
client = chromadb.PersistentClient(path=str(CHROMA_DIR))

# Create or load a collection
collection = client.get_or_create_collection(
    name="documents",
    metadata={"hnsw:space": "cosine"}
)


def add_chunks(
    chunks: list[str],
    document_id: str,
    filename: str
) -> None:
    """
    Generate embeddings and store chunks in ChromaDB.
    """
    if not chunks:
        return

    embeddings = generate_embeddings(chunks)

    ids = [
        f"{document_id}_{i}"
        for i in range(len(chunks))
    ]

    metadatas = [
    {
        "document_id": document_id,
        "filename": filename,
        "chunk_index": i
    }
    for i in range(len(chunks))
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

def search_chunks(
    query: str,
    n_results: int = 3,
    document_id: str | None = None,
    max_distance: float = 0.7
) -> list[dict]:

    query_embedding = generate_embeddings([query])[0]

    where_filter = (
        {"document_id": document_id}
        if document_id is not None
        else None
    )

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results * 3,
        where=where_filter
    )

    matches = []

    for i in range(len(results["documents"][0])):
        distance = results["distances"][0][i]

        if distance <= max_distance:
            matches.append({
                "text": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": distance,
                "adjusted_distance": distance
            })

    matches.sort(key=lambda match: match["adjusted_distance"])

    return matches[:n_results]

def get_documents() -> list[dict]:
    """
    Return all documents stored in ChromaDB.
    """
    results = collection.get(
        include=["metadatas"]
    )

    documents = {}

    for metadata in results["metadatas"]:
        document_id = metadata["document_id"]

        if document_id not in documents:
            documents[document_id] = {
                "document_id": document_id,
                "filename": metadata.get("filename", "Unknown"),
                "chunks_count": 0
            }

        documents[document_id]["chunks_count"] += 1

    return list(documents.values())

def delete_document(document_id: str) -> int:
    """
    Delete all chunks belonging to a document.
    Returns the number of deleted chunks.
    """
    results = collection.get(
        where={"document_id": document_id},
        include=[]
    )

    chunks_count = len(results["ids"])

    collection.delete(
        where={"document_id": document_id}
    )

    return chunks_count



def check_storage_consistency() -> dict:
    """
    Compare files stored on disk with documents registered in ChromaDB.
    Does not delete or modify anything.
    """

    # Get document IDs from ChromaDB
    db_results = collection.get(
        include=["metadatas"]
    )

    db_document_ids = {
        metadata["document_id"]
        for metadata in db_results["metadatas"]
    }

    # Get document IDs from uploaded files
    file_document_ids = {
        file_path.stem
        for file_path in UPLOAD_DIR.iterdir()
        if file_path.is_file()
        and file_path.suffix.lower() in [".pdf", ".txt"]
    }

    # Compare both sets
    files_without_database_entry = file_document_ids - db_document_ids
    database_entries_without_file = db_document_ids - file_document_ids

    return {
        "files_without_database_entry": sorted(files_without_database_entry),
        "database_entries_without_file": sorted(database_entries_without_file),
        "is_consistent": (
            file_document_ids == db_document_ids
        )
    }
