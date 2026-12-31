
from datetime import date, time
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class BookingDetails(BaseModel):
    candidate_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    interview_date: date
    interview_time: time
    timezone: str = "Asia/Kathmandu"


class BookingConfirmationRequest(BaseModel):
    conversation_id: str = Field(min_length=1, max_length=100)
    confirmed: bool


class BookingResponse(BaseModel):
    id: UUID
    candidate_name: str
    email: EmailStr
    interview_date: date
    interview_time: time
    timezone: str
    status: str

    model_config = {"from_attributes": True}

class BookingExtraction(BaseModel):
    candidate_name: str | None = None
    email: EmailStr | None = None
    interview_date: date | None = None
    interview_time: time | None = None
    timezone: str | None = None
