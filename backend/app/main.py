from fastapi import FastAPI, Query, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app import document_service
from app.vector_store import search_chunks, get_documents
from app.rag import generate_rag_response
from app.database import get_db
from app import conversation_service
from app.llm import generate_conversation_title
from app.schemas import (
    HealthResponse,
    DocumentResponse,
    ChatResponse,
    ChatRequest,
    DocumentInfo,
    DeleteDocumentResponse,
    SearchResponse
)


# Initialize FastAPI application
app = FastAPI(
    title="Document AI Assistant",
    description="Local RAG application for querying documents",
    version="0.1.0"
)

# Configure CORS middleware to allow requests from the frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Check endpoint
@app.get("/health", response_model=HealthResponse)
async def health_check():
    return {
        "status": "healthy",
        "application": "Document AI Assistant"
    }

# Upload document endpoint

@app.post("/documents/upload", response_model=DocumentResponse)
async def upload_document(file: UploadFile = File(...)):
    content = bytearray()

    while True:
        chunk = await file.read(1024 * 1024)

        if not chunk:
            break

        content.extend(chunk)

        if len(content) > document_service.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File size exceeds the 10 MB limit"
            )

    try:
        return document_service.save_document(
            content=bytes(content),
            filename=file.filename
        )

    except document_service.UnsupportedFileTypeError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    except document_service.FileTooLargeError as error:
        raise HTTPException(status_code=413, detail=str(error)) from error

    except document_service.InvalidDocumentError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

@app.get("/documents/search", response_model=SearchResponse)
async def search_documents(
    query: str,
    n_results: int = Query(default=3, ge=1, le=20)
):
    results = search_chunks(
        query=query,
        n_results=n_results
    )

    return {
        "query": query,
        "results": results
    }



@app.get("/documents", response_model=list[DocumentInfo])
async def list_documents():
    return get_documents()

@app.delete("/documents/{document_id}", response_model=DeleteDocumentResponse)
async def remove_document(document_id: str):
    try:
        return document_service.remove_document(document_id)

    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error

@app.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    try:
        if request.conversation_id is not None:
            conversation = conversation_service.get_conversation(
                db, request.conversation_id
            )

            if conversation is None:
                raise HTTPException(
                    status_code=404,
                    detail="Conversation not found"
                )

            history = conversation_service.get_messages(
                db, request.conversation_id
            )
        else:
            title = generate_conversation_title(request.query)

            conversation = conversation_service.create_conversation(
                db,
                title=title
            )
            history = []

        conversation_service.add_message(
            db,
            conversation_id=conversation.id,
            role="user",
            content=request.query
        )

        history_data = [
            {
                "role": message.role,
                "content": message.content
            }
            for message in history
        ]

        response = generate_rag_response(
            query=request.query,
            n_results=request.n_results,
            document_id=request.document_id,
            history = history_data
        )

        conversation_service.add_message(
            db,
            conversation_id=conversation.id,
            role="assistant",
            content=response["answer"]
        )

        return {
            **response,
            "conversation_id": conversation.id
        }

    except RuntimeError as e:
        raise HTTPException(
            status_code=503,
            detail="LLM service is unavailable"
        ) from e

@app.get("/conversations")
def list_conversations(db:Session = Depends(get_db)):
    return conversation_service.get_conversations(db)

@app.get("/conversations/{conversation_id}")
def get_conversations_details(
    conversation_id: int,
    db: Session = Depends(get_db)
):
    conversation = conversation_service.get_conversation(db, conversation_id)

    if conversation is None:
         raise HTTPException(status_code=404, detail="Conversation not found")

    messages = conversation_service.get_messages(db, conversation_id)

    return {
        "conversation": conversation,
        "messages": messages
    }

@app.delete("/conversations/{conversation_id}")
def remove_conversation(
    conversation_id: int,
    db: Session = Depends(get_db)
):
    deleted = conversation_service.delete_conversation(db, conversation_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return {"message": "Conversation deleted successfully"}