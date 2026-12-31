from app.services.rag_service import rag_service
from app.services.conversation_service import conversation_service

conversation_id = "rag-memory-debug-001"

conversation_service.clear_conversation(conversation_id)

try:
    first = rag_service.answer_question(
        query="What is artificial intelligence?",
        conversation_id=conversation_id,
        top_k=5,
    )

    print("\nFIRST ANSWER:")
    print(first["answer"])

    history = conversation_service.get_history(conversation_id)
    print("\nHISTORY AFTER FIRST QUESTION:", len(history))
    print(history)

    second = rag_service.answer_question(
        query="What are its applications?",
        conversation_id=conversation_id,
        top_k=5,
    )

    print("\nSECOND ANSWER:")
    print(second["answer"])

    history = conversation_service.get_history(conversation_id)
    print("\nHISTORY AFTER SECOND QUESTION:", len(history))
    print(history)
    print("\nREWRITTEN QUERY:")
    print(second["search_query"])

finally:
    conversation_service.clear_conversation(conversation_id)