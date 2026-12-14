
import json
import csv
import shutil
from datetime import datetime
from pathlib import Path

test_ids = {
    "BM-TEST1234",
    "BM-SYNC2026",
    "BM-PARTIAL26",
}

json_path = Path("data/bookings.json")
csv_path = Path("data/bookings.csv")

# Create unique backups
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

for path in [json_path, csv_path]:
    if path.exists():
        backup = path.with_name(
            f"{path.stem}_before_test_cleanup_{timestamp}{path.suffix}"
        )
        if backup.exists():
            raise FileExistsError(backup)
        shutil.copy2(path, backup)
        print(f"Backup created: {backup}")

# Clean JSON
if json_path.exists():
    with open(json_path, "r", encoding="utf-8") as file:
        bookings = json.load(file)

    bookings = [
        booking for booking in bookings
        if booking.get("booking_id") not in test_ids
    ]

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(bookings, file, indent=4)

# Clean CSV
if csv_path.exists():
    with open(csv_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        fields = reader.fieldnames
        bookings = list(reader)

    bookings = [
        booking for booking in bookings
        if booking.get("booking_id") not in test_ids
    ]

    with open(csv_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(bookings)

print("Temporary test bookings cleaned successfully.")
