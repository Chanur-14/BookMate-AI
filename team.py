
import re
from typing import TypedDict


class BookingState(TypedDict, total=False):
    message: str
    reply: str
    booking: dict
    approved: bool
    cancel_approved: bool
    booking_id: str
    invoice: str
    post: str
    done: list[str]
    next: str
    fare: float
    booking_error: str
    telegram_user_id: str


def supervisor(state: BookingState):
    message = state.get("message", "").lower().strip()
    done = state.get("done", [])

    # 1. Stop if an earlier booking step failed
    if state.get("booking_error"):
        next_agent = "decline"

    # 2. Finish after cancellation is completed
    elif "cancellation" in done:
        next_agent = "end"

    # 3. Handle the cancellation approval result
    elif "cancel_approval" in done:
        if state.get("cancel_approved", False):
            next_agent = "cancellation"
        else:
            next_agent = "end"

    # 4. Recognize cancellation requests and Booking IDs
    elif (
        re.search(r"\bbm-[a-f0-9]{8}\b", message)
        or re.search(r"\b(cancel|cancellation)\b", message)
    ):
        next_agent = "cancellation_approval"

    # 5. Finish normal booking or marketing workflows
    elif "operations" in done or "marketing" in done:
        next_agent = "end"

    # 6. Handle booking approval
    elif "approval" in done:
        if state.get("approved", False):
            next_agent = "operations"
        else:
            next_agent = "decline"

    # 7. After collecting booking details
    elif "sales" in done:
        next_agent = "approval"

    # 8. Marketing requests
    elif any(word in message for word in [
        "promotional", "advertisement", "marketing", "offer post"
    ]):
        next_agent = "marketing"

    # 9. FAQ and travel-related questions
    elif any(word in message for word in [
        "travel", "document", "id", "baggage",
        "luggage", "refund", "pnr", "fare",
        "price", "cost", "rate", "rupees",
        "per km", "distance", "how far", "km"
    ]):
        next_agent = "faq"

    # 10. New booking requests
    elif any(word in message for word in [
        "bus", "train", "flight", "ticket", "booking"
    ]):
        next_agent = "sales"

    # 11. Greetings and thanks
    elif any(word in message for word in [
        "hello", "hi", "hey", "good morning",
        "good afternoon", "good evening",
        "thank you", "thanks"
    ]):
        next_agent = "faq"

    # 12. Unknown requests
    else:
        next_agent = "decline"

    return {"next": next_agent}
