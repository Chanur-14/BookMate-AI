import os
import json
import csv
import re
from uuid import uuid4
from datetime import datetime
from email_service import send_booking_email
from google_sheets import save_booking_to_sheet
from langgraph.types import interrupt
from storage_adapter import save_booking
from team import BookingState
from logging_config import logger
from tools import (
    calculate_fare,
    check_availability,
    get_road_distance,
)
from knowledge import search_faq


# ==========================================
# 1. SALES AGENT
# ==========================================

def sales_agent(state: BookingState):
    booking = state.get("booking", {})

    try:
        # Check seat availability
        availability = check_availability.invoke({
            "transport_type": booking["transport_type"],
            "seats": booking["seats"],
        })

        if not availability.startswith("Available"):
            return {
                "reply": f"Sales Agent: {availability}",
                "booking_error": availability,
                "done": state.get("done", []) + ["sales"],
            }

        # Calculate ticket fare
        fare = calculate_fare.invoke({
            "transport_type": booking["transport_type"],
            "seats": booking["seats"],
            "source": booking["source"],
            "destination": booking["destination"],
        })

        logger.info("Fare calculated: %s", fare)

        return {
            "fare": fare,
            "reply": (
                "Sales Agent: Seats are available.\n"
                f"Estimated fare: ₹{fare}"
            ),
            "done": state.get("done", []) + ["sales"],
        }

    except Exception as error:
        logger.exception("Sales agent failed")
        return {
            "booking_error": str(error),
            "reply": f"Unable to process booking: {error}",
            "done": state.get("done", []) + ["sales"],
        }


# ==========================================
# 2. MARKETING AGENT
# ==========================================

def marketing_agent(state: BookingState):
    post = (
        "BOOKMATE AI - YOUR TRAVEL PARTNER!\n\n"
        "Book your bus, train and flight tickets easily.\n"
        "Enjoy a simple and convenient booking experience "
        "with BookMate AI.\n\n"
        "Plan your journey with us today!"
    )

    logger.info("Marketing post generated")

    return {
        "post": post,
        "reply": post,
        "done": state.get("done", []) + ["marketing"],
    }


# ==========================================
# 3. APPROVAL AGENT
# ==========================================

def approval_agent(state: BookingState):
    decision = interrupt("Do you approve this booking? (yes/no)")
    approved = str(decision).strip().lower() in ["yes", "y"]

    logger.info("Booking approval decision: %s", approved)

    return {
        "approved": approved,
        "reply": (
            "Booking approved. Processing your booking..."
            if approved
            else "Booking rejected by user."
        ),
        "done": state.get("done", []) + ["approval"],
    }


# ==========================================
# 4. OPERATIONS AGENT
# ==========================================


def operations_agent(state: BookingState):

    if not state.get("approved", False):
        return {
            "reply": "Booking was not approved.",
            "done": state.get("done", []) + ["operations"],
        }

    try:
        booking = state.get("booking", {}).copy()
        booking["telegram_user_id"] = state.get("telegram_user_id", "")
        booking["fare"] = state.get("fare", 0)
        booking["status"] = "Confirmed"

        # Generate unique booking ID
        booking_id = "BM-" + uuid4().hex[:8].upper()
        booking["booking_id"] = booking_id
        # Save booking using Storage Adapter
        storage_result = save_booking(booking)
        logger.info(
            "Booking saved locally: %s  | Booking ID: %s",
            storage_result,
            booking_id
)

        # Sync booking to Google Sheets
        try:
            sheet_result = save_booking_to_sheet(booking)
            logger.info(
                "Google Sheets sync successful: %s",
                sheet_result
            )
        except Exception:
            logger.exception(
                "Google Sheets sync failed for %s",
                booking_id
            )

        # Generate invoice
        invoice = (
            "========== BOOKMATE AI INVOICE ==========\n"
            f"Booking ID: {booking_id}\n"
            f"Passenger: {booking.get('passenger_name')}\n"
            f"Transport: {booking.get('transport_type')}\n"
            f"Journey: {booking.get('source')} to "
            f"{booking.get('destination')}\n"
            f"Travel Date: {datetime.strptime(str(booking.get('travel_date')), '%Y-%m-%d').strftime('%d %B %Y')}\n"
            f"Seats: {booking.get('seats')}\n"
            f"Total Fare: ₹{booking.get('fare')}\n"
            f"Status: {booking.get('status')}\n"
            "========================================"
        )

        # Send booking confirmation through Gmail
        email_status = "Email not sent: passenger email not provided."

        passenger_email = booking.get("email")

        if passenger_email:
            try:
                email_status = send_booking_email(
                    passenger_email,
                    booking
                )

                logger.info(
                    "Booking email sent successfully to %s",
                    passenger_email
                )

            except Exception:
                logger.exception(
                    "Booking email failed for %s",
                    booking_id
                )

                email_status = (
                    "Booking confirmed, but confirmation email "
                    "could not be sent."
                )

        # Return booking details and email status
        return {
            "invoice": invoice,
            "reply": (
                "Booking confirmed successfully!\n"
                f"Email status: {email_status}"
            ),
            "booking": booking,
            "email_status": email_status,
            "done": state.get("done", []) + ["operations"],
        }

    except (OSError, json.JSONDecodeError, ValueError) as error:

        logger.exception("Operations agent failed")

        return {
            "booking_error": str(error),
            "reply": f"Unable to save booking: {error}",
            "done": state.get("done", []) + ["operations"],
        }

# ==========================================
# 5. DECLINE AGENT
# ==========================================

def decline_agent(state: BookingState):
    logger.warning("Request declined")

    return {
        "reply": (
            "Sorry, your request could not be processed. "
            "Please check your details and try again."
        ),
        "done": state.get("done", []) + ["decline"],
    }


# ==========================================
# 6. DISTANCE QUESTION HANDLER
# ==========================================

def answer_distance_question(message: str):
    pattern = r"from\s+(.+?)\s+to\s+(.+?)(?:\?|$)"
    match = re.search(pattern, message, re.IGNORECASE)

    if not match:
        return None

    source = match.group(1).strip(" .,?!")
    # destination = match.group(2).strip(" .,?!")
    destination = match.group(2).strip(" .,?!")

    destination = re.sub(
        r"\s+in\s+(?:km|kilometers?|kilometres?)$",
        "",
        destination,
        flags=re.IGNORECASE
    )

    try:
        distance = get_road_distance(source, destination)
        # print("TELEGRAM DISTANCE DEBUG:", source, destination, distance)
        return (
            f"Estimated road distance from {source} "
            f"to {destination} is {distance} km."
        )

    except Exception:
        logger.exception("Distance calculation failed")
        return (
            f"Sorry, I could not calculate the distance "
            f"between {source} and {destination}. "
            "Please check the city names."
        )


# ==========================================
# 7. FARE QUESTION HANDLER
# ==========================================

def answer_fare_question(message: str):
    distance_match = re.search(
        r"(\d+(?:\.\d+)?)\s*(?:km|kilometers?|kilometres?)",
        message,
        re.IGNORECASE,
    )

    seats_match = re.search(
        r"(\d+)\s*(?:passengers?|people|seats?)",
        message,
        re.IGNORECASE,
    )

    if not distance_match:
        return None

    distance = float(distance_match.group(1))
    seats = int(seats_match.group(1)) if seats_match else 1

    if distance <= 0:
        return "Distance must be greater than zero."

    if seats < 1 or seats > 6:
        return "Passenger count must be between 1 and 6."

    # Keep FAQ fare consistent with the bus booking rate
    rate_per_km = 6
    fare = distance * rate_per_km * seats

    return (
        f"Estimated bus fare: ₹{fare:.2f}\n"
        f"Distance: {distance} km\n"
        f"Passengers: {seats}\n"
        f"Rate: ₹{rate_per_km} per km per passenger"
    )


# ==========================================
# 8. FAQ AGENT
# ==========================================


def faq_agent(state: BookingState):
    message = state.get("message", "").lower().strip()

    done = state.get("done", [])

    # Handle greetings
    greetings = [
        "hello", "hi", "hey",
        "good morning", "good afternoon",
        "good evening"
    ]

    if message in greetings:
        return {
            "reply": (
                "Hello! Welcome to BookMate AI! 👋\n\n"
                "I can help you with:\n"
                "🚌 Bus, train and flight bookings\n"
                "💰 Fare enquiries\n"
                "📍 Distance enquiries\n"
                "❓ Travel FAQs\n"
                "❌ Booking cancellation\n\n"
                "How can I help you today?"
            ),
            "done": done + ["faq"],
        }

    # Check distance questions
    distance_answer = answer_distance_question(message)

    if distance_answer:
        return {
            "reply": distance_answer,
            "done": done + ["faq"],
        }

    # Check fare questions
    fare_answer = answer_fare_question(message)

    if fare_answer:
        return {
            "reply": fare_answer,
            "done": done + ["faq"],
        }

    # Search FAQ knowledge base
    try:
        answer = search_faq(message)

        return {
            "reply": str(answer),
            "done": done + ["faq"],
        }

    except Exception:
        logger.exception("FAQ agent failed")

        return {
            "reply": (
                "Sorry, I could not find an answer "
                "to your question."
            ),
            "done": done + ["faq"],
        }


def cancellation_approval_agent(state: BookingState):
    message = state.get("message", "")
    match = re.search(r"BM-[A-Fa-f0-9]{8}", message)

    if not match:
        return {
            "reply": "Please provide a valid booking ID, such as BM-D785E6AA.",
            "cancel_approved": False,
            "done": state.get("done", []) + ["cancel_approval"],
        }

    booking_id = match.group(0).upper()
    booking = None

    # First search JSON
    json_path = "data/bookings.json"

    if os.path.isfile(json_path):
        try:
            with open(json_path, "r", encoding="utf-8") as file:
                bookings = json.load(file)

            if not isinstance(bookings, list):
                raise ValueError("Invalid bookings.json format.")

            booking = next(
                (b for b in bookings if b.get("booking_id") == booking_id),
                None,
            )

        except (OSError, json.JSONDecodeError, ValueError):
            logger.exception("Could not search JSON bookings")

    # If not found, search CSV
    csv_path = "data/bookings.csv"

    if booking is None and os.path.isfile(csv_path):
        try:
            with open(csv_path, "r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)

                booking = next(
                    (row for row in reader
                     if row.get("booking_id") == booking_id),
                    None,
                )

        except (OSError, csv.Error):
            logger.exception("Could not search CSV bookings")

    if booking is None:
        return {
            "reply": f"Booking {booking_id} was not found.",
            "cancel_approved": False,
            "done": state.get("done", []) + ["cancel_approval"],
        }

    if booking.get("status", "Confirmed").lower() == "cancelled":
        return {
            "reply": f"Booking {booking_id} is already cancelled.",
            "cancel_approved": False,
            "done": state.get("done", []) + ["cancel_approval"],
        }

    decision = interrupt(
        "Cancellation request:\n"
        f"Booking ID: {booking_id}\n"
        f"Passenger: {booking.get('passenger_name', 'Unknown')}\n"
        f"Journey: {booking.get('source', 'Unknown')} to "
        f"{booking.get('destination', 'Unknown')}\n\n"
        "Are you sure you want to cancel this booking? (yes/no)"
    )

    approved = str(decision).strip().lower() in ["yes", "y"]

    logger.info(
        "Cancellation approval for %s: %s",
        booking_id,
        approved,
    )

    return {
        "booking_id": booking_id,
        "cancel_approved": approved,
        "reply": (
            "Cancellation approved. Processing your request..."
            if approved
            else "Cancellation rejected. Your booking remains unchanged."
        ),
        "done": state.get("done", []) + ["cancel_approval"],
    }





def cancellation_agent(state: BookingState):

    booking_id = state.get("booking_id")

    if not state.get("cancel_approved", False):
        return {
            "reply": "Cancellation was not approved.",
            "done": state.get("done", []) + ["cancellation"],
        }

    booking_details = None
    found_stores = []
    successful_stores = []
    errors = []

    # --------------------------------
    # 1. Update JSON
    # --------------------------------

    json_path = "data/bookings.json"

    if os.path.isfile(json_path):
        try:
            with open(json_path, "r", encoding="utf-8") as file:
                bookings = json.load(file)

            if not isinstance(bookings, list):
                raise ValueError("Invalid bookings.json format.")

            matching = [
                booking for booking in bookings
                if booking.get("booking_id") == booking_id
            ]

            if matching:
                found_stores.append("JSON")

                if booking_details is None:
                    booking_details = matching[0].copy()

                changed = False

                for booking in matching:
                    if booking.get("status", "Confirmed").lower() != "cancelled":
                        booking["status"] = "Cancelled"
                        changed = True

                if changed:
                    with open(json_path, "w", encoding="utf-8") as file:
                        json.dump(bookings, file, indent=4)

                successful_stores.append("JSON")

        except (OSError, json.JSONDecodeError, ValueError) as error:
            logger.exception("JSON cancellation update failed")
            errors.append(f"JSON: {error}")

    # --------------------------------
    # 2. Update CSV
    # --------------------------------

    csv_path = "data/bookings.csv"

    if os.path.isfile(csv_path):
        try:
            with open(csv_path, "r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                fieldnames = reader.fieldnames
                csv_bookings = list(reader)

            matching = [
                booking for booking in csv_bookings
                if booking.get("booking_id") == booking_id
            ]

            if matching:
                found_stores.append("CSV")

                if booking_details is None:
                    booking_details = matching[0].copy()

                changed = False

                for booking in matching:
                    if booking.get("status", "Confirmed").lower() != "cancelled":
                        booking["status"] = "Cancelled"
                        changed = True

                if changed:
                    if not fieldnames:
                        raise ValueError("CSV header is missing.")

                    with open(csv_path, "w", newline="", encoding="utf-8") as file:
                        writer = csv.DictWriter(
                            file,
                            fieldnames=fieldnames
                        )
                        writer.writeheader()
                        writer.writerows(csv_bookings)

                successful_stores.append("CSV")

        except (OSError, csv.Error, ValueError) as error:
            logger.exception("CSV cancellation update failed")
            errors.append(f"CSV: {error}")

    # --------------------------------
    # 3. Determine final result
    # --------------------------------

    if not found_stores and not errors:

        reply = f"Booking {booking_id} was not found."

    elif errors and successful_stores:

        reply = (
            "Partial cancellation failure!\n"
            f"Booking ID: {booking_id}\n"
            f"Updated successfully: {', '.join(successful_stores)}\n"
            f"Errors: {'; '.join(errors)}\n"
            "Please check the storage files."
        )

    elif errors:

        reply = (
            "Cancellation failed or could not be verified.\n"
            f"Booking ID: {booking_id}\n"
            f"Errors: {'; '.join(errors)}"
        )

    else:

        logger.info(
            "Booking %s cancelled or already cancelled in: %s",
            booking_id,
            ", ".join(successful_stores)
        )

        reply = (
            "Cancellation successful!\n"
            f"Booking ID: {booking_id}\n"
            f"Passenger: {booking_details.get('passenger_name', 'Unknown')}\n"
            "Status: Cancelled"
        )

    return {
        "reply": reply,
        "done": state.get("done", []) + ["cancellation"],
    }
