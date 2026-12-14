
import os
import json
import csv
from csv_storage import save_booking_to_csv


def save_booking(booking):

    try:
        # First attempt: Save in JSON
        os.makedirs("data", exist_ok=True)

        file_path = "data/bookings.json"

        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as file:
                bookings = json.load(file)
        else:
            bookings = []

        if not isinstance(bookings, list):
            raise ValueError("Invalid bookings.json format.")

            # Prevent duplicate booking IDs
        existing_ids = [
    item.get("booking_id")
    for item in bookings
]

        if booking.get("booking_id") in existing_ids:
            return "Booking ID already exists. Duplicate not saved."
        # Check CSV too, to prevent cross-storage duplicates
        csv_path = "data/bookings.csv"

        if os.path.exists(csv_path):
            with open(csv_path, "r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)

                for row in reader:
                    if row.get("booking_id") == booking.get("booking_id"):
                        return "Booking ID already exists in CSV. Duplicate not saved."
        bookings.append(booking)

        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(bookings, file, indent=4)

        return "Booking saved successfully in JSON"

    except (OSError, json.JSONDecodeError, ValueError):

        # Second attempt: Save in CSV
        try:
            csv_result = save_booking_to_csv(booking)

            if csv_result != "Booking saved successfully in CSV":
                return csv_result

            return "JSON failed. Booking saved successfully in CSV"

        except Exception as csv_error:
            raise RuntimeError(
                f"Both JSON and CSV storage failed: {csv_error}"
            )
