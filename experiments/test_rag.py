
from app.services.rag_service import rag_service

query = "What is artificial intelligence?"

try:
    result = rag_service.answer_question(
        query=query,
        top_k=5,
    )

    print("\nQUESTION:")
    print(result["question"])

    print("\nANSWER:")
    print(result["answer"])

    print("\nSOURCES:")
    for source in result["sources"]:
        print(f"Score: {source['score']:.4f}")
        print(source["text"][:200])
        print()

except Exception as error:
    print("RAG failed:", type(error).__name__, str(error))
