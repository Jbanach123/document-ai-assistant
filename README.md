# Document AI Assistant

A local AI-powered document assistant that allows users to upload PDF and TXT files, ask questions about their contents, and receive context-aware answers using Retrieval-Augmented Generation (RAG).

The application combines semantic search with a locally running Large Language Model to retrieve relevant document fragments and generate answers grounded in the uploaded content.

## Features

- **Document Upload** – Upload and process PDF and TXT files.
- **RAG-based Question Answering** – Ask questions and receive answers based on document content.
- **Semantic Search** – Retrieve relevant text chunks using vector embeddings.
- **Source References** – Inspect the document excerpts used to generate answers.
- **Conversation History** – Create, manage, and continue previous conversations.
- **Context-aware Responses** – Use conversation history to maintain context across follow-up questions.
- **Local LLM Inference** – Generate responses using a locally running model through Ollama.
- **Document Management** – Browse and remove uploaded documents.

## Tech Stack

| Component | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| Database | SQLite, SQLAlchemy |
| Vector Database | ChromaDB |
| Embeddings | Sentence Transformers |
| LLM Runtime | Ollama |
| Language Model | Qwen 2.5 3B |

## Architecture

The application follows a client-server architecture:

1. The user uploads a document through the React frontend.
2. The FastAPI backend extracts and splits the document into smaller chunks.
3. Sentence Transformers generates vector embeddings for each chunk.
4. ChromaDB stores the embeddings for semantic retrieval.
5. When a question is submitted, relevant chunks are retrieved from the vector database.
6. The retrieved context and conversation history are passed to the local LLM through Ollama.
7. The generated response and its source references are returned to the frontend.

## Project Structure

```text
document-ai-assistant/
├── backend/
│   ├── app/
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   └── package.json
├── .gitignore
└── README.md
```

## Current Status

The initial version of the application includes document processing, semantic retrieval, local LLM integration, conversation management, and a responsive chat interface.

Further development will focus on improving retrieval quality, evaluating different embedding models and LLMs, and extending document analysis capabilities.

## License

This project is currently developed as a personal project.