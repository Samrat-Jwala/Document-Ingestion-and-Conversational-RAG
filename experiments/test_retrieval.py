from app.services.retrieval_service import retrieval_service

query = "What is artificial intelligence?"

try:
    results = retrieval_service.retrieve(
        query=query,
        top_k=5,
        document_id="41c3969c-6f43-495a-be76-759f16b35ee4"
    )

    print(f"\nQuery: {query}")
    print(f"Retrieved {len(results)} chunks\n")

    for index, chunk in enumerate(results, start=1):
        print(f"--- Result {index} ---")
        print(f"Score: {chunk['score']:.4f}")
        print(f"Text: {chunk['text'][:300]}")
        print()

except Exception as error:
    print("Retrieval failed:", error)
