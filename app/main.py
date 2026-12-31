from fastapi import FastAPI
from app.api.routes import document_routes

app = FastAPI(title="Document Ingestion and Conversational RAG")

app.include_router(
    document_routes.router,
    prefix="/api/v1",
)