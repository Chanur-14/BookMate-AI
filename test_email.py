
from email_service import send_booking_email

sample_booking = {
    "booking_id": "BM-TEST001",
    "passenger_name": "Test Passenger",
    "email": "patanchanurbaba@gmail.com",
    "transport_type": "bus",
    "source": "Rajahmundry",
    "destination": "Hyderabad",
    "travel_date": "2026-12-25",
    "seats": 2,
    "fare": 2400,
    "status": "Confirmed"
}

try:

    result = send_booking_email(
        sample_booking["email"],
        sample_booking
    )

    print("SUCCESS:", result)

except Exception as error:

    print("ERROR:", error)
