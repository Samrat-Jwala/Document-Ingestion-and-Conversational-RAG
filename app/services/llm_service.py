from groq import Groq
from app.core.config import settings
import json
from datetime import datetime
from zoneinfo import ZoneInfo
from pydantic import ValidationError
from app.schemas.booking import BookingExtraction

class LLMService:
    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY)

    
    def generate_response(
        self,
        query: str,
        context: str,
        history: list[dict] | None = None,
    ) -> str:

        messages = [
            {
                "role": "system",
                "content": (
                    "You are a helpful document assistant. "
                    "Answer using the provided context and conversation history. "
                    "Use conversation history to understand follow-up questions. "
                    "Prioritize the retrieved context for factual answers. "
                    "If the context does not contain the answer, "
                    "clearly say you don't have enough information. "
                    "Do not invent facts."
                ),
            }
        ]

        if history:
            messages.extend(history)

        messages.append({
            "role": "user",
            "content": (
                f"Retrieved context:\n{context}\n\n"
                f"Current question:\n{query}"
            ),
        })

        response = self.client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=messages,
            temperature=0.2,
        )

        return response.choices[0].message.content or ""

    
    def rewrite_query(
        self,
        query: str,
        history: list[dict],
    ) -> str:

        if not history:
            return query

        messages = [
            {
                "role": "system",
                "content": (
                    "Rewrite the user's latest question into a standalone "
                    "search query using the conversation history. "
                    "Resolve pronouns and references using previous messages. "
                    "Preserve the original meaning. "
                    "Return only the rewritten query, without explanations. "
                    "If the question is already standalone, return it unchanged."
                ),
            },
            *history[-6:],
            {
                "role": "user",
                "content": f"Latest question: {query}",
            },
        ]

        response = self.client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=messages,
            temperature=0,
        )

        return response.choices[0].message.content.strip()



    def extract_booking_details(
        self,
        message: str,
        history: list[dict],
        existing_details: dict,
    ) -> BookingExtraction:

        messages = [
            {
                "role": "system",
                "content": """
    You extract interview booking information from conversations.

    Extract:
    - candidate_name
    - email
    - interview_date
    - interview_time
    - timezone

    Rules:
    1. Use conversation history to resolve missing context.
    2. Preserve previously supplied details unless corrected.
    3. Never invent missing information.
    4. Return dates as YYYY-MM-DD.
    5. Return times as HH:MM:SS.
    6. Return missing fields as null.
    7. Return only valid JSON with the five requested fields.
    """
            },
            {
                "role": "user",
                "content": (
                    f"Existing booking details: "
                    f"{json.dumps(existing_details)}\n\n"
                    f"Conversation history: {json.dumps(history[-8:])}\n\n"
                    f"Latest message: {message}"
                ),
            },
        ]

        today = datetime.now(ZoneInfo("Asia/Kathmandu")).date()
        messages[0]["content"] += (
            f"\nToday is {today}. Return timezone as an IANA name, "
            "such as Asia/Kathmandu."
        )

        response = self.client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=messages,
            temperature=0,
            response_format={"type": "json_object"},
        )

        try:
            content = response.choices[0].message.content or ""
            return BookingExtraction.model_validate(json.loads(content))
        except (json.JSONDecodeError, ValidationError):
            # Keep the saved details; the user will be asked for what's missing
            return BookingExtraction.model_validate(dict.fromkeys(
                ["candidate_name", "email", "interview_date",
                 "interview_time", "timezone"]
            ))
    
    def detect_booking_intent(
        self,
        message: str,
        history: list[dict],
    ) -> bool:

        messages = [
            {
                "role": "system",
                "content": """
    Determine whether the user wants to schedule, arrange,
    or book an interview.

    Return only BOOKING or OTHER.

    Do not classify general questions about interviews
    or job applications as booking intent.
    """
            },
            *history[-6:],
            {"role": "user", "content": message},
        ]

        response = self.client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=messages,
            temperature=0,
        )

        result = response.choices[0].message.content or ""

        return result.strip().upper() == "BOOKING"
    
    def classify_booking_message(self, message: str, history: list[dict]) -> str:
        response = self.client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "An interview booking is in progress. Classify the latest "
                        "message. Return only one word:\n"
                        "BOOKING - gives or corrects name, email, date, time or timezone, "
                        "or asks about this booking\n"
                        "CANCEL - wants to stop or cancel the booking\n"
                        "QUESTION - asks about something else"
                    ),
                },
                *history[-6:],
                {"role": "user", "content": message},
            ],
            temperature=0,
        )
        result = (response.choices[0].message.content or "").strip().upper()
        return result if result in {"BOOKING", "CANCEL", "QUESTION"} else "BOOKING"



llm_service = LLMService()
