
import os
import requests
from dotenv import load_dotenv

load_dotenv()

GOOGLE_SHEETS_URL = os.getenv("GOOGLE_SHEETS_WEBHOOK_URL")
GOOGLE_SHEETS_SECRET = os.getenv("GOOGLE_SHEETS_SECRET")


def save_booking_to_sheet(booking):
    """Send a confirmed booking to Google Sheets."""

    if not GOOGLE_SHEETS_URL or not GOOGLE_SHEETS_SECRET:
        raise ValueError("Google Sheets credentials are missing from .env")

    payload = {
        "token": GOOGLE_SHEETS_SECRET,
        "booking_id": booking.get("booking_id", ""),
        "passenger_name": booking.get("passenger_name", ""),
        "transport": booking.get("transport_type", booking.get("transport", "")),
        "source": booking.get("source", ""),
        "destination": booking.get("destination", ""),
        "travel_date": str(booking.get("travel_date", "")),
        "seats": booking.get("seats", 0),
        "fare": booking.get("fare", 0),
        "status": booking.get("status", "Confirmed")
    }

    response = requests.post(
        GOOGLE_SHEETS_URL,
        json=payload,
        timeout=30
    )

    response.raise_for_status()
    result = response.json()

    if not result.get("success"):
        raise ValueError(result.get("message", "Google Sheets save failed"))

    return result["message"]
