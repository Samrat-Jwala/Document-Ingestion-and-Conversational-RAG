from fastapi import FastAPI

from app.api.routes import document_routes, chat_routes

app = FastAPI(
    title="Document Ingestion and Conversational RAG",
    description="Document ingestion and conversational RAG API",
    version="1.0.0",
)

app.include_router(
    document_routes.router,
    prefix="/api/v1",
)

app.include_router(
    chat_routes.router,
    prefix="/api/v1",
)


@app.get("/health")
def health_check():
    return {"status": "healthy"}