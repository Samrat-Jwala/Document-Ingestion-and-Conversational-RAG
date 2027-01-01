# Document Ingestion and Conversational RAG System

A modular AI-powered backend application for document ingestion, semantic search, conversational question answering, and automated interview booking.

## Overview

This system allows users to upload PDF and TXT documents, process their contents into searchable vector embeddings, and interact with an LLM-powered assistant through natural language conversations.

It implements a custom Retrieval-Augmented Generation (RAG) pipeline without relying on pre-built RetrievalQA chains. It also includes an AI-assisted interview booking workflow that extracts candidate information, collects missing details, requests confirmation, and stores confirmed bookings.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python & FastAPI | Backend and REST API development |
| PostgreSQL | Document metadata and interview bookings |
| Qdrant | Vector storage and similarity search |
| Redis | Conversational memory and temporary booking state |
| SQLAlchemy & Alembic | Database operations and migrations |
| Sentence Transformers | Text embedding generation |
| Groq | LLM inference and structured information extraction |
| PyMuPDF | PDF text extraction |
| LangChain Text Splitters | Document chunking |
| Docker Compose | Infrastructure management |

## System Architecture

The application follows a modular architecture consisting of API, service, repository, schema, and database layers.

- **Document Ingestion:** Uploaded documents are validated, extracted, cleaned, and divided into chunks using recursive or paragraph-based chunking strategies.
- **Embedding and Storage:** Sentence Transformers generates vector embeddings, which are stored in Qdrant alongside searchable payloads. Document and chunk metadata are maintained in PostgreSQL.
- **Conversational RAG:** User questions are rewritten when necessary, converted into embeddings, and used to retrieve relevant document chunks. Retrieved context and conversation history are passed to the Groq LLM to generate context-aware responses.
- **Conversation Memory:** Redis maintains conversation history and temporary booking information.
- **Interview Booking:** The LLM detects booking intent, extracts candidate details, collects missing information, and requests explicit confirmation before saving bookings in PostgreSQL.

## Project Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Palmmind-hiring
```

### 2. Create and Activate a Virtual Environment

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file using `.env.example` and provide the required database configuration and Groq API key.

### 5. Start Infrastructure Services

```bash
docker compose up -d
```

### 6. Apply Database Migrations

```bash
alembic upgrade head
```

### 7. Run the Application

```bash
uvicorn app.main:app --reload
```

Access the API documentation at:

`http://127.0.0.1:8000/docs`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Application health check |
| POST | `/api/v1/documents/upload` | Upload and process documents |
| POST | `/api/v1/chat/` | Conversational RAG and interview booking |

## Key Design Decisions

- Custom RAG pipeline for greater control over retrieval and response generation.
- Separate databases for structured data, vector search, and temporary conversational state.
- Modular service and repository layers for maintainability.
- Configurable document chunking strategies.
- Explicit candidate confirmation before booking persistence.

## Future Improvements

- Interview-slot availability and conflict checking.
- Automated unit and integration testing.
- Hybrid retrieval and reranking.
- Asynchronous document processing.
- Authentication and production deployment enhancements.

---

**Built with Python, FastAPI, PostgreSQL, Qdrant, Redis, Sentence Transformers, Groq, and Docker.**
