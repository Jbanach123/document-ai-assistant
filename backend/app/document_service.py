from pathlib import Path
from uuid import uuid4
import os

from app.document_processor import process_document
from app.vector_store import add_chunks, delete_document


MAX_FILE_SIZE = 10 * 1024 * 1024

DATA_DIR = Path(
    os.getenv(
        "DATA_DIR",
        str(Path(__file__).resolve().parent.parent)
    )
)

UPLOAD_DIR = DATA_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

class UnsupportedFileTypeError(ValueError):
    pass


class FileTooLargeError(ValueError):
    pass


class InvalidDocumentError(ValueError):
    pass

def save_document(content: bytes, filename: str) -> dict:
    file_extension = Path(filename).suffix.lower()

    if file_extension not in [".pdf", ".txt"]:
        raise UnsupportedFileTypeError(
            "Only PDF and TXT files are supported"
        )

    if len(content) > MAX_FILE_SIZE:
        raise FileTooLargeError("File size exceeds the 10 MB limit")

    if file_extension == ".pdf" and not content.startswith(b"%PDF-"):
        raise InvalidDocumentError("Invalid PDF file")

    if file_extension == ".txt":
        try:
            content.decode("utf-8")
        except UnicodeDecodeError as error:
            raise InvalidDocumentError(
                "TXT file must use UTF-8 encoding"
            ) from error

    file_id = str(uuid4())
    saved_filename = f"{file_id}{file_extension}"
    file_path = UPLOAD_DIR / saved_filename

    file_path.write_bytes(content)

    try:
        chunks = process_document(file_path)

        add_chunks(
            chunks=chunks,
            document_id=file_id,
            filename=filename
        )

    except Exception:
        file_path.unlink(missing_ok=True)

        try:
            delete_document(file_id)
        except Exception:
            pass

        raise

    return {
        "message": "File uploaded and processed successfully",
        "document_id": file_id,
        "filename": filename,
        "stored_filename": saved_filename,
        "size_bytes": len(content),
        "chunks_count": len(chunks)
    }


def remove_document(document_id: str) -> dict:
    matching_files = list(UPLOAD_DIR.glob(f"{document_id}.*"))

    deleted_chunks = delete_document(document_id)

    for file_path in matching_files:
        file_path.unlink(missing_ok=True)

    if deleted_chunks == 0 and not matching_files:
        raise FileNotFoundError("Document not found")

    return {
        "message": "Document deleted successfully",
        "document_id": document_id,
        "deleted_chunks": deleted_chunks,
        "deleted_files": len(matching_files)
    }
