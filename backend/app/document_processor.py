import pymupdf
from pathlib import Path

from app.chunking import split_text

def extract_text(file_path: Path) -> str:
    """
    Extract text from a PDF or TXT document.
    Returns the extracted text as a string.
    """

    extension = file_path.suffix.lower()

    if extension == ".pdf":
        text = ""

        with pymupdf.open(file_path) as pdf:
            for page in pdf:
                text += page.get_text("text") + "\n"

        return text

    elif extension == ".txt":
        return file_path.read_text(encoding="utf-8")

    else:
        raise ValueError(f"Unsupported file format: {extension}")



def process_document(
    file_path: Path,
    chunk_size: int = 500,
    chunk_overlap: int = 100
) -> list[str]:

    # Step 1: Extract text
    text = extract_text(file_path)

    # Step 2: Validate extracted content
    if not text.strip():
        raise ValueError("Document contains no extractable text")

    # Step 3: Split text into chunks
    chunks = split_text(
        text,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )

    return chunks

print