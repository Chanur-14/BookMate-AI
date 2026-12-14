
import os
import json
import csv
import builtins

from agents import cancellation_agent

booking_id = "BM-PARTIAL26"

json_path = "data/bookings.json"
csv_path = "data/bookings.csv"

# 1. Create a temporary booking in JSON
with open(json_path, "r", encoding="utf-8") as file:
    bookings = json.load(file)

if any(b.get("booking_id") == booking_id for b in bookings):
    raise ValueError("Test booking already exists. Do not run this test twice.")

test_booking = {
    "booking_id": booking_id,
    "passenger_name": "Partial Test",
    "status": "Confirmed",
}

bookings.append(test_booking)

with open(json_path, "w", encoding="utf-8") as file:
    json.dump(bookings, file, indent=4)

# 2. Create the same booking in CSV
with open(csv_path, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    fieldnames = reader.fieldnames
    csv_bookings = list(reader)

if not fieldnames:
    raise ValueError("CSV headers are missing.")

csv_booking = {field: "" for field in fieldnames}
csv_booking.update(test_booking)
csv_bookings.append(csv_booking)

with open(csv_path, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(csv_bookings)

print("Temporary booking created in both files.")

# 3. Simulate a CSV write failure
original_open = builtins.open

def controlled_open(file, mode="r", *args, **kwargs):
    if os.fspath(file) == csv_path and "w" in mode:
        raise PermissionError("Simulated CSV write failure")

    return original_open(file, mode, *args, **kwargs)

builtins.open = controlled_open

try:
    result = cancellation_agent({
        "booking_id": booking_id,
        "cancel_approved": True,
        "done": [],
    })
    print("\nCancellation result:")
    print(result["reply"])

finally:
    builtins.open = original_open

# 4. Verify both files
with original_open(json_path, "r", encoding="utf-8") as file:
    json_data = json.load(file)

with original_open(csv_path, "r", newline="", encoding="utf-8") as file:
    csv_data = list(csv.DictReader(file))

print("\nJSON status:", [
    b["status"] for b in json_data
    if b["booking_id"] == booking_id
])

print("CSV status:", [
    b["status"] for b in csv_data
    if b["booking_id"] == booking_id
])
