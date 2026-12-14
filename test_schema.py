
from schemas import Booking

booking = Booking(
    passenger_name="Rahul",
    transport_type="bus",
    source="Rajahmundry",
    destination="Hyderabad",
    travel_date="2026-12-10",
    seats=2
)

print(booking)
print(booking.model_dump())
print(booking.model_dump_json(indent=4))

from datetime import date, timedelta

# Test 1: Future date
future_date = date.today() + timedelta(days=7)

# Test 2: Past date
past_date = date.today() - timedelta(days=1)

print("\nTesting future date:")
try:
    booking = Booking(
        passenger_name="Rahul",
        transport_type="bus",
        source="Rajahmundry",
        destination="Hyderabad",
        travel_date=future_date,
        seats=2
    )
    print("Future date accepted:", booking.travel_date)

except Exception as error:
    print("Error:", error)


print("\nTesting past date:")
try:
    booking = Booking(
        passenger_name="Rahul",
        transport_type="bus",
        source="Rajahmundry",
        destination="Hyderabad",
        travel_date=past_date,
        seats=2
    )
    print("Past date accepted:", booking.travel_date)

except Exception as error:
    print("Past date rejected:", error)

print("\nTesting same source and destination:")

try:
    booking = Booking(
        passenger_name="Rahul",
        transport_type="bus",
        source="Hyderabad",
        destination=" Hyderabad ",
        travel_date=date.today() + timedelta(days=7),
        seats=2
    )

    print("Booking accepted:", booking)

except Exception as error:
    print("Booking rejected:", error)

print("\nTesting passenger names:")

test_names = ["Rahul Kumar", "", "12345", "   "]

for name in test_names:
    try:
        booking = Booking(
            passenger_name=name,
            transport_type="bus",
            source="Rajahmundry",
            destination="Hyderabad",
            travel_date=date.today() + timedelta(days=7),
            seats=2
        )

        print(f"{name!r}: Accepted")

    except Exception as error:
        print(f"{name!r}: Rejected")