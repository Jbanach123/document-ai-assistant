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

## Screenshots

### Main Interface

![Document AI Assistant main interface](docs/screenshots/main-interface.png)

### Document Upload

![Document upload and management](docs/screenshots/document-upload.png)

### RAG Question Answering

![RAG-generated response with source references](docs/screenshots/rag-response.png)

## Tech Stack

| Component | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| API Gateway / Web Server | Nginx |
| Database | SQLite, SQLAlchemy |
| Vector Database | ChromaDB |
| Embeddings | Sentence Transformers |
| LLM Runtime | Ollama |
| Language Model | Qwen 2.5 3B |
| Containerization | Docker, Docker Compose |

## Architecture

The application follows a client-server architecture with a Retrieval-Augmented Generation (RAG) pipeline.

### System Architecture

```mermaid
flowchart TB
    User([User])

    subgraph Docker["Docker Compose"]
        Nginx["Nginx - Frontend + Reverse Proxy"]
        API["FastAPI Backend"]
        SQLite[(SQLite)]
        Chroma[(ChromaDB)]
    end

    React["React + TypeScript"]
    Embeddings["Sentence Transformers"]
    Ollama["Ollama"]
    LLM["Qwen 2.5 3B"]

    User --> Nginx
    Nginx --> React
    Nginx -->|"/api/*"| API

    API <--> SQLite
    API <--> Chroma
    API <--> Embeddings
    API <--> Ollama
    Ollama <--> LLM
```

### Document Processing

1. The user uploads a PDF or TXT document through the frontend.
2. The backend extracts text from the uploaded document.
3. The extracted text is split into smaller chunks.
4. Sentence Transformers converts each chunk into a vector embedding.
5. The embeddings and associated metadata are stored in ChromaDB.

### Question Answering (RAG)

1. The user submits a question through the chat interface.
2. The backend converts the question into an embedding.
3. ChromaDB retrieves the most relevant document chunks using semantic similarity search.
4. The retrieved context and conversation history are included in the prompt.
5. Ollama passes the prompt to the Qwen 2.5 3B model.
6. The generated response and source references are returned to the frontend.

This approach allows the application to generate answers grounded in the content of uploaded documents without requiring the language model to be fine-tuned on them.

## Project Structure

```text
document-ai-assistant/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── document_service.py
│   │   ├── vector_store.py
│   │   └── llm.py
│   ├── tests/
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .dockerignore
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   └── App.tsx
│   ├── package.json
│   ├── Dockerfile
│   ├── nginx.conf
│   └── .dockerignore
│
├── docs/
│   └── screenshots/
│       ├── main-interface.png
│       ├── document-upload.png
│       └── rag-response.png
│
├── docker-compose.yml
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

Before running the application, make sure you have installed:

- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- [Ollama](https://ollama.com/)
- Git

The application uses **Qwen 2.5 3B** as its default language model.

### Installation

Clone the repository:

```bash
git clone https://github.com/Jbanach123/document-ai-assistant.git
cd document-ai-assistant
```

Download the language model:

```bash
ollama pull qwen2.5:3b
```

Make sure Ollama is running on the host machine before starting the application. If it is not already running as a background service, start it using:

```bash
ollama serve
```

Build and start the application:

```bash
docker compose up -d --build
```

Once the containers are running, open the application:

**http://localhost**

### Stopping the application

To stop the application:

```bash
docker compose stop
```

To start it again:

```bash
docker compose start
```

To stop and remove the containers:

```bash
docker compose down
```

Application data is stored in a Docker named volume and persists when containers are stopped or recreated.

## Current Status

The application currently supports:

- PDF and TXT document upload and processing.
- Text extraction and chunk-based document splitting.
- Semantic search using Sentence Transformers and ChromaDB.
- Context-aware question answering using Retrieval-Augmented Generation (RAG).
- Local LLM inference through Ollama (Qwen 2.5 3B).
- Source references with expandable document excerpts.
- Conversation history and conversation management.
- Persistent storage for documents, conversations, and vector embeddings.
- Docker-based deployment using Docker Compose.

The application runs locally, with document processing, retrieval, and LLM inference handled by the local environment.