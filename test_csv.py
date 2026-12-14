
from csv_storage import save_booking_to_csv

sample_booking = {
    "booking_id": "BM-CSV001",
    "passenger_name": "Test Passenger",
    "email": "test@gmail.com",
    "transport_type": "bus",
    "source": "Rajahmundry",
    "destination": "Hyderabad",
    "travel_date": "2026-12-25",
    "seats": 2,
    "fare": 2400,
    "status": "Confirmed"
}

try:
    result = save_booking_to_csv(sample_booking)
    print("SUCCESS:", result)

except Exception as error:
    print("ERROR:", error)
