
from graph import graph
from langgraph.types import Command
from schemas import Booking
from datetime import date
import logging
import uuid


# Configure logging
logging.basicConfig(
    filename="team.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


print("\n===== BOOKMATE AI =====")

message = input("What can I help you with? ").strip()


# FAQ keywords
faq_words = [
    "travel", "document", "id", "baggage",
    "luggage", "refund", "cancellation",
    "cancel", "pnr"
]

is_faq = any(word in message.lower() for word in faq_words)


# Initial LangGraph state
initial_state = {
    "message": message,
    "reply": "",
    "approved": False,
    "done": []
}


# Collect booking details only for booking requests
booking_keywords = [
    "bus", "train", "flight", "ticket", "booking"
]

marketing_keywords = [
    "promotional", "advertisement",
    "marketing", "offer post"
]

is_booking = (
    not is_faq
    and any(word in message.lower() for word in booking_keywords)
    and not any(word in message.lower() for word in marketing_keywords)
)


if is_booking:

    try:

        # STEP 1: Validate passenger name
        while True:

            passenger_name = input("Passenger name: ").strip()

            if not passenger_name:
                print("Passenger name cannot be empty. Try again.")

            elif not any(char.isalpha() for char in passenger_name):
                print("Passenger name must contain letters. Try again.")

            else:
                break


        # STEP 2: Validate transport type
        while True:

            transport_type = input(
                "Transport (bus/train/flight): "
            ).strip().lower()

            if transport_type in ["bus", "train", "flight"]:
                break

            else:
                print(
                    "Invalid transport! "
                    "Please choose bus, train, or flight."
                )


        # STEP 3: Collect source and destination
        source = input("From: ").strip()
        destination = input("To: ").strip()


        # STEP 4: Validate travel date
        while True:

            try:

                travel_date = input(
                    "Travel date (YYYY-MM-DD): "
                ).strip()

                entered_date = date.fromisoformat(travel_date)

                if entered_date < date.today():

                    print("Travel date cannot be in the past. Try again.")
                    continue

                break

            except ValueError:

                print("Invalid date! Use YYYY-MM-DD format.")


        # STEP 5: Validate number of seats
        while True:

            try:

                seats = int(input("Number of seats: "))

                if 1 <= seats <= 6:
                    break

                else:
                    print("Please enter between 1 and 6 seats.")

            except ValueError:

                print("Invalid input! Please enter a number.")


        # STEP 6: Create validated booking
        booking = Booking(
            passenger_name=passenger_name,
            transport_type=transport_type,
            source=source,
            destination=destination,
            travel_date=travel_date,
            seats=seats
        )

        initial_state["booking"] = booking.model_dump(mode="json")


    except Exception as e:

        print("\nInvalid booking details:")
        print(e)

        raise SystemExit


# STEP 7: Configure LangGraph
config = {
    "configurable": {
        "thread_id": "bookmate_" + str(uuid.uuid4())
    },
    "recursion_limit": 10
}


# STEP 8: Execute LangGraph
result = graph.invoke(initial_state, config=config)


# STEP 9: Handle human approval
if result.get("__interrupt__"):

    print("\nBookMate AI needs your approval!")

    decision = input(
        "Approve this booking? (yes/no): "
    ).strip().lower()

    result = graph.invoke(
        Command(resume=decision),
        config=config
    )


# STEP 10: Display final result
print("\n========== BOOKMATE AI ==========")

print("Response:", result.get("reply"))

if result.get("booking_error"):
    print("Booking Error:", result["booking_error"])

print("Approval:", result.get("approved", "Not required"))

print("Booking:", result.get("booking", "Not applicable"))

print("Completed agents:", result.get("done", []))

print("Invoice:", result.get("invoice", "Not generated"))

if result.get("fare") is not None:
    print("Estimated Fare: ₹", result["fare"])

print("=================================")
