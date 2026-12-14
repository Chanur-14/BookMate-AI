
import csv
import os

CSV_FILE = "data/bookings.csv"

FIELDNAMES = [
    "booking_id",
    "passenger_name",
    "email",
    "transport_type",
    "source",
    "destination",
    "travel_date",
    "seats",
    "fare",
    "status",
    "telegram_user_id",
]


def save_booking_to_csv(booking):

    os.makedirs("data", exist_ok=True)

    # Check whether the booking ID already exists
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row in reader:
                if row.get("booking_id") == booking.get("booking_id"):
                    return "Booking ID already exists in CSV."

    # Save new booking
    file_exists = os.path.exists(CSV_FILE)

    with open(CSV_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=FIELDNAMES,
            extrasaction="raise"
        )

        if not file_exists or os.path.getsize(CSV_FILE) == 0:
            writer.writeheader()

        writer.writerow(booking)

    return "Booking saved successfully in CSV"
