
import json

import redis

from app.core.config import settings


class RedisService:
    def __init__(self):
        self.client = redis.Redis.from_url(
            settings.REDIS_URL,
            decode_responses=True,
        )

    def get_history(self, conversation_id: str) -> list[dict]:
        key = f"conversation:{conversation_id}"
        messages = self.client.lrange(key, 0, -1)

        return [json.loads(message) for message in messages]

    def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
    ) -> None:
        key = f"conversation:{conversation_id}"

        message = json.dumps({
            "role": role,
            "content": content,
        })

        self.client.rpush(key, message)
        self.client.expire(key, 86400)

    def clear_history(self, conversation_id: str) -> None:
        key = f"conversation:{conversation_id}"
        self.client.delete(key)

    def get_booking_state(self, conversation_id: str) -> dict | None:
        key = f"booking:{conversation_id}"
        data = self.client.get(key)

        if data is None:
            return None

        return json.loads(data)


    def save_booking_state(
        self,
        conversation_id: str,
        state: dict,
    ) -> None:
        key = f"booking:{conversation_id}"

        self.client.set(
            key,
            json.dumps(state),
            ex=86400,
        )


    def clear_booking_state(self, conversation_id: str) -> None:
        key = f"booking:{conversation_id}"
        self.client.delete(key)


redis_service = RedisService()
