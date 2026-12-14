
import re
import os
import asyncio
import csv
import json
from datetime import datetime

from dotenv import load_dotenv

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)

from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)

from langgraph.types import Command

from graph import graph
from schemas import Booking

# ==========================================
# DATE FORMAT CONVERTER
# ==========================================

def normalize_travel_date(value: str) -> str:

    # Remove ordinal suffixes: 5th -> 5, 1st -> 1
    cleaned = re.sub(
        r"(?i)(\d{1,2})(st|nd|rd|th)\b",
        r"\1",
        value.strip()
    )

    # Remove commas and normalize spaces
    cleaned = cleaned.replace(",", " ")
    cleaned = " ".join(cleaned.split())

    supported_formats = [
        "%Y-%m-%d",
        "%b %d %Y",
        "%B %d %Y",
        "%d %b %Y",
        "%d %B %Y",
        "%d-%m-%Y",
        "%d/%m/%Y"
    ]

    for fmt in supported_formats:

        try:
            parsed_date = datetime.strptime(cleaned, fmt)

            return parsed_date.strftime("%Y-%m-%d")

        except ValueError:
            continue

    raise ValueError("Unsupported date format")
# ==========================================
# 1. LOAD TELEGRAM TOKEN
# ==========================================

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")


# ==========================================
# 2. START COMMAND
# ==========================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "Welcome to BookMate AI! 🚌\n\n"
        "I can help you with:\n"
        "1. Bus, train and flight bookings\n"
        "2. Fare enquiries\n"
        "3. Distance enquiries\n"
        "4. Travel FAQs\n"
        "5. Booking cancellation\n\n"
        "Send me a message to get started!"
    )


# ==========================================
# 3. RESET COMMAND
# ==========================================

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):

    context.user_data.clear()

    await update.message.reply_text(
        "Your current conversation has been reset.\n"
        "Send a new message to start again."
    )


# ==========================================
# 4. EXTRACT BOOKING DETAILS
# ==========================================

def extract_booking_details(message: str):

    booking = {}
    text = message.strip()

    # Extract transport type
    transport_match = re.search(
        r"\b(bus|train|flight)\b",
        text,
        re.IGNORECASE
    )

    if transport_match:
        booking["transport_type"] = transport_match.group(1).lower()

    # Extract source and destination
    route_match = re.search(
        r"\bfrom\s+(.+?)\s+\bto\s+(.+?)"
        r"(?=\s+\bfor\s+\d+\s+(?:seats?|tickets?|passengers?)\b"
        r"|\s+\bon\s+"
        r"(?:\d{4}-\d{2}-\d{2}"
        r"|[A-Za-z]{3,9}\s+\d{1,2}(?:st|nd|rd|th)?[,]?\s+\d{4}"
        r"|\d{1,2}(?:st|nd|rd|th)?\s+[A-Za-z]{3,9}[,]?\s+\d{4}"
        r"|\d{1,2}[-/]\d{1,2}[-/]\d{4})"
        r"|[?.!,;]|$)",
        text,
        re.IGNORECASE
    )
    if route_match:
        source = route_match.group(1).strip()
        destination = route_match.group(2).strip()

        if source and destination:
            if source.lower() != destination.lower():
                booking["source"] = source
                booking["destination"] = destination

    # Extract number of seats
    seats_match = re.search(
        r"\b(\d+)\s*(?:seats?|tickets?|passengers?)\b",
        text,
        re.IGNORECASE
    )

    if seats_match:
        booking["seats"] = int(seats_match.group(1))

    # Extract travel date
    date_patterns = [
        r"\b\d{4}-\d{2}-\d{2}\b",
        r"\b[A-Za-z]{3,9}\s+\d{1,2}(?:st|nd|rd|th)?[,]?\s+\d{4}\b",
        r"\b\d{1,2}(?:st|nd|rd|th)?\s+[A-Za-z]{3,9}[,]?\s+\d{4}\b",
        r"\b\d{1,2}[-/]\d{1,2}[-/]\d{4}\b"
    ]

    for pattern in date_patterns:

        date_match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if date_match:

            try:
                booking["travel_date"] = normalize_travel_date(
                    date_match.group(0)
                )
                break

            except ValueError:
                continue
    return booking


# ==========================================
# 5. ASK FOR NEXT MISSING DETAIL
# ==========================================

async def ask_next_missing_detail(update, context):

    booking = context.user_data.get("booking_data", {})

    questions = {
        "passenger_name": "Please enter your passenger name:",

        "email": (
            "Please enter your email address.\n"
            "We will send your booking confirmation and invoice here."
        ),

        "transport_type": (
            "Which transport do you prefer?\n"
            "Enter: bus, train or flight"
        ),

        "source": "Enter your starting city:",

        "destination": "Enter your destination city:",
        "travel_date": (
            "Enter your travel date.\n\n"
            "You can use formats like:\n"
            "• Dec 5th 2026\n"
            "• December 5, 2026\n"
            "• 5 December 2026\n"
            "• 05-12-2026\n"
            "• 2026-12-05"
        ),
        "seats": (
            "How many seats do you need?\n"
            "Enter a number between 1 and 6."
        )
    }

    for field, question in questions.items():

        if booking.get(field) is None or booking.get(field) == "":

            context.user_data["booking_step"] = field

            await update.effective_message.reply_text(question)
            return

    # All details are available
    await submit_booking(update, context)


# ==========================================
# 6. START BOOKING COLLECTION
# ==========================================

async def ask_booking_details(update, context):

    # Preserve details extracted from the first message
    if "booking_data" not in context.user_data:
        context.user_data["booking_data"] = {}

    await update.effective_message.reply_text(
        "Let's book your ticket! 🎫"
    )

    await ask_next_missing_detail(update, context)


# ==========================================
# 7. COLLECT BOOKING DETAILS
# ==========================================

async def collect_booking_details(update, context):

    message = update.message.text.strip()

    step = context.user_data.get("booking_step")

    booking = context.user_data.get("booking_data", {})

    # Passenger name
    if step == "passenger_name":

        if len(message) < 2:
            await update.message.reply_text(
                "Please enter a valid passenger name."
            )
            return

        booking["passenger_name"] = message

    # Email
    elif step == "email":

        email_pattern = (
            r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
        )

        if not re.fullmatch(email_pattern, message):

            await update.message.reply_text(
                "Invalid email address.\n"
                "Please enter a valid email, such as example@gmail.com."
            )
            return

        booking["email"] = message

    # Transport
    elif step == "transport_type":

        transport = message.lower()

        if transport not in ["bus", "train", "flight"]:

            await update.message.reply_text(
                "Invalid transport type.\n"
                "Please enter bus, train or flight."
            )
            return

        booking["transport_type"] = transport

    # Source
    elif step == "source":

        booking["source"] = message

    # Destination
    elif step == "destination":

        if message.lower() == booking.get("source", "").lower():

            await update.message.reply_text(
                "Source and destination cannot be the same.\n"
                "Please enter another destination."
            )
            return

        booking["destination"] = message

    # Travel date
        # Travel date
    elif step == "travel_date":

        try:
            normalized_date = normalize_travel_date(message)

        except ValueError:

            await update.message.reply_text(
                "Invalid date.\n"
                "Example: Dec 5th 2026\n"
                "Please enter a valid date."
            )
            return

        booking["travel_date"] = normalized_date

    # Seats
    elif step == "seats":

        if not message.isdigit():

            await update.message.reply_text(
                "Please enter a valid number of seats."
            )
            return

        seats = int(message)

        if seats < 1 or seats > 6:

            await update.message.reply_text(
                "Seats must be between 1 and 6."
            )
            return

        booking["seats"] = seats

    context.user_data["booking_data"] = booking

    # Ask for the next missing field
    await ask_next_missing_detail(update, context)


# ==========================================
# 8. VALIDATE AND SUBMIT BOOKING
# ==========================================

async def submit_booking(update, context):

    booking = context.user_data.get("booking_data", {})

    try:

        validated_booking = Booking(**booking)

        booking_data = validated_booking.model_dump(
            mode="json"
        )

        # Link this booking to the Telegram user
        booking_data["telegram_user_id"] = str(
            update.effective_user.id
        )

    except Exception as error:

        context.user_data.pop("booking_step", None)
        context.user_data.pop("booking_data", None)

        await update.effective_message.reply_text(
            f"Booking validation failed:\n{error}\n\n"
            "Please start again using /book."
        )
        return

    # Clear collection state
    context.user_data.pop("booking_step", None)
    context.user_data.pop("booking_data", None)

    await update.effective_message.reply_text(
        "Your booking details are ready!\n\n"
        f"Passenger: {booking_data['passenger_name']}\n"
        f"Email: {booking_data['email']}\n"
        f"Transport: {booking_data['transport_type']}\n"
        f"From: {booking_data['source']}\n"
        f"To: {booking_data['destination']}\n"
        f"Date: {datetime.strptime(booking_data['travel_date'], '%Y-%m-%d').strftime('%d %B %Y')}\n"
        f"Seats: {booking_data['seats']}\n\n"
        "Checking availability and fare..."
    )

    initial_state = {
        "message": "I want to book a ticket",
        "booking": booking_data,
        "telegram_user_id": booking_data.get("telegram_user_id", ""),
        "reply": "",
        "approved": False,
        "done": []
    }

    await run_graph(update, context, initial_state)


# ==========================================
# 9. LANGGRAPH THREAD CONFIGURATION
# ==========================================

def get_graph_config(update):

    chat_id = update.effective_chat.id
    user_id = update.effective_user.id

    return {
        "configurable": {
            "thread_id": f"telegram-{chat_id}-{user_id}"
        }
    }

# ==========================================
# 10. CHECK GRAPH INTERRUPT
# ==========================================

def get_interrupt_message(result):

    interrupts = result.get("__interrupt__", [])

    if not interrupts:
        return None

    interrupt_data = interrupts[0]

    return str(interrupt_data.value)


# ==========================================
# 11. PROCESS GRAPH RESULT
# ==========================================


async def process_graph_result(update, context, result):
    interrupt_message = get_interrupt_message(result)
    reply = result.get("reply", "")

    if interrupt_message:
        context.user_data["pending_graph"] = True

        if update.callback_query:
            send_message = update.callback_query.message.reply_text
        else:
            send_message = update.effective_message.reply_text

        if reply:
            await send_message(reply)

        keyboard = [
            [
                InlineKeyboardButton("✅ Approve", callback_data="approve_yes"),
                InlineKeyboardButton("❌ Reject", callback_data="approve_no")
            ]
        ]

        approval_message = await send_message(
            interrupt_message,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

        context.user_data["pending_approval"] = {
            "user_id": update.effective_user.id,
            "chat_id": approval_message.chat_id,
            "message_id": approval_message.message_id
        }
        return

    context.user_data.pop("pending_graph", None)
    context.user_data.pop("pending_approval", None)

    if reply:
        await update.effective_message.reply_text(reply)

    invoice = result.get("invoice")
    if invoice:
        await update.effective_message.reply_text(invoice)
# ==========================================
# 12. START LANGGRAPH WORKFLOW
# ==========================================

async def run_graph(update, context, initial_state):

    config = get_graph_config(update)

    try:

        result = await asyncio.to_thread(
            graph.invoke,
            initial_state,
            config=config
        )

        await process_graph_result(update, context, result)

    except Exception as error:

        print("RUN GRAPH ERROR:", repr(error))

        context.user_data.pop("pending_graph", None)
        context.user_data.pop("pending_approval", None)

        await update.effective_message.reply_text(
            "Sorry, something went wrong while "
            "processing your request.\n"
            "Please try again."
        )

        raise

# ==========================================
# 13. RESUME LANGGRAPH AFTER APPROVAL
# ==========================================



async def resume_graph(update, context, decision):

    print("RESUME GRAPH STARTED")
    print("Decision received:", decision)

    config = get_graph_config(update)

    try:

        result = await asyncio.to_thread(
            graph.invoke,
            Command(resume=decision),
            config=config
        )

        print("GRAPH RESUMED SUCCESSFULLY")
        print("Graph result:", result)

        await process_graph_result(update, context, result)

    except Exception as error:

        print("RESUME GRAPH ERROR:", repr(error))

        context.user_data.pop("pending_graph", None)
        context.user_data.pop("pending_approval", None)

        await update.effective_message.reply_text(
            "Unable to complete the request.\n"
            "Please try again."
        )

        raise

# ==========================================
# 14. TELEGRAM APPROVAL BUTTONS
# ==========================================



async def approval_callback(update, context):
    query = update.callback_query

    pending = context.user_data.get("pending_approval")

    if not context.user_data.get("pending_graph") or not pending:
        await query.answer(
            "There is no pending approval.",
            show_alert=True
        )
        return

    if query.from_user.id != pending["user_id"]:
        await query.answer(
            "Only the original requester can approve this action.",
            show_alert=True
        )
        return

    if query.message.chat_id != pending["chat_id"]:
        await query.answer(
            "This approval belongs to another chat.",
            show_alert=True
        )
        return

    if query.message.message_id != pending["message_id"]:
        await query.answer(
            "This approval button has expired.",
            show_alert=True
        )
        return

    if query.data not in ("approve_yes", "approve_no"):
        await query.answer("Invalid approval action.", show_alert=True)
        return

    await query.answer()

    context.user_data.pop("pending_graph", None)
    context.user_data.pop("pending_approval", None)

    await query.edit_message_reply_markup(reply_markup=None)

    decision = "yes" if query.data == "approve_yes" else "no"
    print("APPROVAL CALLBACK RECEIVED")
    print("Decision:", decision)
    print("Telegram User:", query.from_user.id)
    await resume_graph(update, context, decision)

# ==========================================
# 15. HANDLE NORMAL TEXT MESSAGES
# ==========================================


async def handle_message(update, context):

    user_message = update.message.text.strip()
    lower_message = user_message.lower()

    # Continue collecting booking details
    if context.user_data.get("booking_step"):
        await collect_booking_details(update, context)
        return

    # Continue pending graph approval
    if context.user_data.get("pending_graph"):

        pending = context.user_data.get("pending_approval")

        if not pending:
            await update.message.reply_text(
                "No valid pending approval was found. "
                "Please use the approval buttons."
            )
            return

        # Verify the original requester
        if update.effective_user.id != pending["user_id"]:
            await update.message.reply_text(
                "Only the original requester can approve this action."
            )
            return

        # Verify the original chat
        if update.effective_chat.id != pending["chat_id"]:
            await update.message.reply_text(
                "This approval belongs to another chat."
            )
            return

        if lower_message in ["yes", "y", "no", "n"]:

            decision = (
                "yes"
                if lower_message in ["yes", "y"]
                else "no"
            )

            # Clear pending approval before resuming
            context.user_data.pop("pending_graph", None)
            context.user_data.pop("pending_approval", None)

            await resume_graph(update, context, decision)

        else:
            await update.message.reply_text(
                "Please reply yes/no or use the Approve or Reject buttons."
            )

        return

    # Detect booking requests
    booking_keywords = [
        "book ticket",
        "book a ticket",
        "book bus",
        "book train",
        "book flight",
        "want to book",
        "make a booking"
    ]

    if any(keyword in lower_message for keyword in booking_keywords):

        extracted_data = extract_booking_details(user_message)

        context.user_data["booking_data"] = extracted_data

        await ask_booking_details(update, context)
        return

    # Handle FAQ, distance, fare and cancellation
    initial_state = {
        "message": user_message,
        "reply": "",
        "approved": False,
        "done": [],
        "telegram_user_id": str(update.effective_user.id)
    }

    await run_graph(update, context, initial_state)

def get_user_bookings(telegram_user_id):
    bookings = {}

    # Read JSON bookings
    try:
        with open("data/bookings.json", "r", encoding="utf-8") as file:
            json_bookings = json.load(file)

        for booking in json_bookings:
            if str(booking.get("telegram_user_id", "")) == str(telegram_user_id):
                bookings[booking["booking_id"]] = booking

    except (FileNotFoundError, json.JSONDecodeError):
        pass

    # Read CSV bookings
    try:
        with open("data/bookings.csv", "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for booking in reader:
                if str(booking.get("telegram_user_id", "")) == str(telegram_user_id):
                    booking_id = booking["booking_id"]

                    if booking_id in bookings:
                        # Keep cancellation status if either copy says Cancelled
                        if booking.get("status") == "Cancelled":
                            bookings[booking_id]["status"] = "Cancelled"
                    else:
                        bookings[booking_id] = booking

    except FileNotFoundError:
        pass

    return list(bookings.values())


async def my_bookings(update, context):
    telegram_user_id = update.effective_user.id

    bookings = get_user_bookings(telegram_user_id)

    if not bookings:
        await update.message.reply_text(
            "You don't have any bookings yet."
        )
        return

    message = "📋 Your Bookings:\n\n"

    for booking in bookings:
        message += (
            f"🎫 Booking ID: {booking.get('booking_id')}\n"
            f"🚌 Transport: {booking.get('transport_type')}\n"
            f"📍 Route: {booking.get('source')} → {booking.get('destination')}\n"
            f"📅 Date: {datetime.strptime(booking.get('travel_date'), '%Y-%m-%d').strftime('%d %B %Y')}\n"
            f"💺 Seats: {booking.get('seats')}\n"
            f"💰 Fare: ₹{booking.get('fare')}\n"
            f"📌 Status: {booking.get('status')}\n\n"
        )

    await update.message.reply_text(message)
# ==========================================
# 16. MAIN FUNCTION
# ==========================================

def main():

    if not TOKEN:
        raise ValueError(
            "Telegram bot token not found in .env"
        )

    app = (
        Application.builder()
        .token(TOKEN)
        .build()
    )

    app.add_handler(CommandHandler("start", start))

    app.add_handler(CommandHandler("reset", reset))

    app.add_handler(CommandHandler("book", ask_booking_details))
    app.add_handler(CommandHandler("mybookings", my_bookings))
    app.add_handler(
        CallbackQueryHandler(
            approval_callback,
            pattern="^approve_(yes|no)$"
        )
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    print("BookMate AI Telegram bot is running...")

    app.run_polling()


if __name__ == "__main__":
    main()
