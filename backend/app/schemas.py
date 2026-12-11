from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    application: str


class DocumentResponse(BaseModel):
    message: str
    document_id: str
    filename: str
    stored_filename: str
    size_bytes: int
    chunks_count: int


class SourceResponse(BaseModel):
    filename: str
    document_id: str
    chunk_index: int
    text: str
    distance: float


class ChatResponse(BaseModel):
    query: str
    answer: str
    sources: list[SourceResponse]
    conversation_id: int

class ChatRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    n_results: int = Field(default=3, ge=1, le=20)
    document_id: str | None = None
    conversation_id: int | None = None

class DocumentInfo(BaseModel):
    document_id: str
    filename: str
    chunks_count: int


class DeleteDocumentResponse(BaseModel):
    message: str
    document_id: str
    deleted_chunks: int
    deleted_files: int


class SearchResult(BaseModel):
    text: str
    metadata: dict
    distance: float


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResult]
