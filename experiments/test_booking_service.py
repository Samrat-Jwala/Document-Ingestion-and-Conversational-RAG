
from app.services.booking_service import booking_service

conversation_id = "booking-test-001"

# First message: provide partial details.
result = booking_service.collect_details(
    conversation_id=conversation_id,
    message="My name is Alex Sharma.",
    history=[],
)

print("\nFIRST RESPONSE:")
print(result)

# Second message: provide remaining details.
result = booking_service.collect_details(
    conversation_id=conversation_id,
    message=(
        "My email is alex@example.com. "
        "I want January 15, 2027 at 2 PM."
    ),
    history=[
        {"role": "user", "content": "My name is Alex Sharma."}
    ],
)

print("\nSECOND RESPONSE:")
print(result)
