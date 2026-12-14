
import os
from storage_adapter import save_booking

json_path = "data/bookings.json"
backup_path = "data/bookings_fallback_backup.json"

if os.path.exists(backup_path):
    raise FileExistsError("Backup file already exists. Stop the test.")

# Temporarily protect the original JSON file
os.replace(json_path, backup_path)

try:
    # Create a directory with the JSON filename.
    # This forces JSON reading to fail safely.
    os.mkdir(json_path)

    booking = {
        "booking_id": "BM-FB202612",
        "passenger_name": "Fallback Test",
        "email": "test@example.com",
        "transport_type": "bus",
        "source": "Rajahmundry",
        "destination": "Kakinada",
        "travel_date": "2026-12-27",
        "seats": 2,
        "fare": 725.4,
        "status": "Confirmed"
    }

    result = save_booking(booking)
    print("Fallback result:", result)

finally:
    # Restore the original JSON file
    if os.path.isdir(json_path):
        os.rmdir(json_path)

    os.replace(backup_path, json_path)

    print("Original JSON file restored.")
