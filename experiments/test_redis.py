
from app.services.conversation_service import conversation_service

conversation_id = "test-conversation-001"

try:
    conversation_service.clear_conversation(conversation_id)

    conversation_service.add_exchange(
        conversation_id,
        "What is artificial intelligence?",
        "AI is a field of computer science.",
    )

    conversation_service.add_exchange(
        conversation_id,
        "What are its applications?",
        "AI is used in healthcare, finance, education, and robotics.",
    )

    history = conversation_service.get_history(conversation_id)

    print("\nCONVERSATION HISTORY")

    for message in history:
        print(f"{message['role']}: {message['content']}")

    print("\nTotal messages:", len(history))

finally:
    conversation_service.clear_conversation(conversation_id)
