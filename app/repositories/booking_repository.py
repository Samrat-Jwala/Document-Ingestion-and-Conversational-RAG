
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Booking


class BookingRepository:

    def create(self, db: Session, booking: Booking) -> Booking:
        db.add(booking)
        db.flush()
        return booking

    def get_by_id(
        self,
        db: Session,
        booking_id: uuid.UUID,
    ) -> Booking | None:
        statement = select(Booking).where(Booking.id == booking_id)
        return db.scalars(statement).first()

    def get_by_conversation_id(
        self,
        db: Session,
        conversation_id: str,
    ) -> list[Booking]:
        statement = (
            select(Booking)
            .where(Booking.conversation_id == conversation_id)
            .order_by(Booking.created_at.desc())
        )
        return list(db.scalars(statement).all())


booking_repository = BookingRepository()
