from app.services.redis_service import redis_service

class ConversationService:

    def get_history(self, conversation_id: str) -> list[dict]:
        return redis_service.get_history(conversation_id)

    def add_exchange(
        self,
        conversation_id: str,
        user_message: str,
        assistant_message: str,
    ) -> None:

        redis_service.add_message(
            conversation_id,
            "user",
            user_message,
        )

        redis_service.add_message(
            conversation_id,
            "assistant",
            assistant_message,
        )

    def clear_conversation(self, conversation_id: str) -> None:
        redis_service.clear_history(conversation_id)


conversation_service = ConversationService()
