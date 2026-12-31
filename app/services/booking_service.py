from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from datetime import date
from sqlalchemy.orm import Session

from app.db.models import Booking
from app.repositories.booking_repository import booking_repository
from app.schemas.booking import BookingDetails
from app.services.llm_service import llm_service
from app.services.redis_service import redis_service


class BookingService:

    DEFAULT_TIMEZONE = "Asia/Kathmandu"

    REQUIRED_FIELDS = {
        "candidate_name": "your full name",
        "email": "your email address",
        "interview_date": "your preferred interview date",
        "interview_time": "your preferred interview time",
    }

    def collect_details(
        self,
        conversation_id: str,
        message: str,
        history: list[dict],
    ) -> dict:

        existing = redis_service.get_booking_state(conversation_id) or {}

        extracted = llm_service.extract_booking_details(
            message=message,
            history=history,
            existing_details=existing,
        )

        # Update only fields the LLM actually extracted.
        updated = extracted.model_dump(mode="json", exclude_none=True)
        existing.update(updated)

        redis_service.save_booking_state(conversation_id, existing)

        missing = [
            label
            for field, label in self.REQUIRED_FIELDS.items()
            if not existing.get(field)
        ]

        if missing:
            existing["_status"] = "collecting_details"
            redis_service.save_booking_state(conversation_id, existing)
            return {
                "status": "collecting_details",
                "message": "I still need " + ", ".join(missing) + ".",
                "booking_details": existing,
            }

        # Apply the default timezone if the candidate didn't provide one.
        existing.setdefault("timezone", self.DEFAULT_TIMEZONE)

        details = BookingDetails.model_validate(existing)
        
        existing["_status"] = "awaiting_confirmation"
        redis_service.save_booking_state(conversation_id, existing)
        return {
            "status": "awaiting_confirmation",
            "message": (
                f"Please confirm your interview booking:\n"
                f"Name: {details.candidate_name}\n"
                f"Email: {details.email}\n"
                f"Date: {details.interview_date}\n"
                f"Time: {details.interview_time}\n"
                f"Timezone: {details.timezone}\n\n"
                f"Would you like me to confirm this booking?"
            ),
            "booking_details": details.model_dump(mode="json"),
        }

    def confirm_booking(
        self,
        db: Session,
        conversation_id: str,
        confirmed: bool,
    ) -> dict:

        state = redis_service.get_booking_state(conversation_id)

        if not state:
            raise ValueError("No pending booking was found.")

        if not confirmed:
            redis_service.clear_booking_state(conversation_id)

            return {
                "status": "cancelled",
                "message": "Your booking request has been cancelled.",
            }

        missing = [
            field
            for field in self.REQUIRED_FIELDS
            if not state.get(field)
        ]

        if missing:
            raise ValueError("Booking details are incomplete.")

        state.setdefault("timezone", self.DEFAULT_TIMEZONE)
        details = BookingDetails.model_validate(state)

        problem = self.check_schedule(details)
        if problem:
            field, text = problem
            existing.pop(field, None)
            existing["_status"] = "collecting_details"
            redis_service.save_booking_state(conversation_id, existing)
            return {
                "status": "collecting_details",
                "message": text,
                "booking_details": existing,
            }

        problem = self.check_schedule(details)
        if problem:
            raise ValueError(problem[1])

        booking = Booking(
            candidate_name=details.candidate_name,
            email=str(details.email),
            interview_date=details.interview_date,
            interview_time=details.interview_time,
            timezone=details.timezone,
            status="confirmed",
            conversation_id=conversation_id,
        )

        try:
            booking_repository.create(db, booking)
            db.commit()
            db.refresh(booking)
        except Exception:
            db.rollback()
            raise

        redis_service.clear_booking_state(conversation_id)

        return {
            "status": "confirmed",
            "message": "Your interview booking has been confirmed!",
            "booking": {
                "id": str(booking.id),
                "candidate_name": booking.candidate_name,
                "email": booking.email,
                "interview_date": str(booking.interview_date),
                "interview_time": str(booking.interview_time),
                "timezone": booking.timezone,
                "status": booking.status,
            },
        }
        
    def check_schedule(self, details: BookingDetails) -> tuple[str, str] | None:
        try:
            tz = ZoneInfo(details.timezone)
        except (ZoneInfoNotFoundError, ValueError):
            return "timezone", "Please give a timezone such as Asia/Kathmandu."

        now = datetime.now(tz)
        if details.interview_date < now.date():
            return "interview_date", "That date is in the past. Which future date works?"

        start = datetime.combine(details.interview_date, details.interview_time, tzinfo=tz)
        if start <= now:
            return "interview_time", "That time has passed. Which later time works?"

        return None


booking_service = BookingService()
