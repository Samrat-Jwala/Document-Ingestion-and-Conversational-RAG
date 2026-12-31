
from app.services.llm_service import llm_service

message = """
My name is Alex Sharma.
My email is alex@example.com.
I want an interview on January 15, 2027, at 2 PM.
"""

result = llm_service.extract_booking_details(
    message=message,
    history=[],
    existing_details={},
)

print(result.model_dump())
