
from google_sheets import save_booking_to_sheet

# Sample booking for testing
sample_booking = {
    "booking_id": "BM-TEST001",
    "passenger_name": "Test Passenger",
    "transport_type": "bus",
    "source": "Rajahmundry",
    "destination": "Hyderabad",
    "travel_date": "2026-12-10",
    "seats": 2,
    "fare": 2400,
    "status": "Confirmed"
}

try:
    result = save_booking_to_sheet(sample_booking)
    print("SUCCESS:", result)

except Exception as error:
    print("ERROR:", error)
