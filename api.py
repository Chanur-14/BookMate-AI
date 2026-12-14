import json
from pathlib import Path
from uuid import uuid4
from threading import Lock
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from langgraph.types import Command

from graph import graph
from schemas import Booking


app = FastAPI(
    title="BookMate AI API",
    description="Website API for the BookMate AI travel booking system",
    version="1.0.0",
)

# Allow requests from your local React/Vite website.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Stores website conversation IDs and their LangGraph thread IDs.
# This is temporary and resets when the API server restarts.
sessions = {}

# Prevent simultaneous graph operations from interfering
# with the shared in-memory checkpointer during local development.
graph_lock = Lock()


class DecisionRequest(BaseModel):
    conversation_id: str
    decision: Literal["yes", "no"]


def get_interrupt_prompt(result):
    interrupts = result.get("__interrupt__", [])

    if not interrupts:
        return None

    first_interrupt = interrupts[0]
    return getattr(first_interrupt, "value", str(first_interrupt))


@app.get("/")
def home():
    return {
        "message": "Welcome to BookMate AI API!",
        "status": "running",
    }


@app.get("/api/health")
def health():
    return {"status": "healthy"}


@app.post("/api/booking")
def create_booking(booking: Booking):

    # Create an unpredictable website conversation ID.
    conversation_id = str(uuid4())

    # Keep the actual LangGraph thread ID on the server.
    thread_id = f"web-{uuid4()}"

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    # Convert the validated Pydantic model into a JSON-safe dictionary.
    booking_data = booking.model_dump(mode="json")

    initial_state = {
        "message": f"Please book a {booking.transport_type} ticket.",
        "booking": booking_data,
        "done": [],
    }

    try:
        with graph_lock:
            result = graph.invoke(
                initial_state,
                config=config,
            )

        prompt = get_interrupt_prompt(result)

        if prompt:
            sessions[conversation_id] = {
                "thread_id": thread_id,
                "pending_approval": True,
            }

            return {
                "conversation_id": conversation_id,
                "reply": result.get("reply", "Seats are available."),
                "fare": result.get("fare"),
                "requires_approval": True,
                "approval_prompt": prompt,
            }

        return {
            "conversation_id": None,
            "reply": result.get("reply", "Booking could not be processed."),
            "fare": result.get("fare"),
            "requires_approval": False,
            "booking_error": result.get("booking_error"),
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Booking processing failed: {str(error)}",
        )


@app.post("/api/decision")
def submit_decision(request: DecisionRequest):

    session = sessions.get(request.conversation_id)

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found. Please start a new booking.",
        )

    if not session["pending_approval"]:
        raise HTTPException(
            status_code=400,
            detail="This booking is no longer waiting for approval.",
        )

    config = {
        "configurable": {
            "thread_id": session["thread_id"]
        }
    }

    try:
        with graph_lock:
            result = graph.invoke(
                Command(resume=request.decision),
                config=config,
            )

        session["pending_approval"] = False

        booking_data = result.get("booking") or {}

        booking_id = booking_data.get("booking_id")

        email_status = result.get("email_status")

        if email_status is None:
            email_status = (
                "Booking confirmation email with PDF ticket sent successfully!"
                if "sent successfully" in (result.get("reply") or "").lower()
                else None
            )

        return {
    "conversation_id": request.conversation_id,
    "reply": result.get("reply"),
    "approved": result.get("approved", False),
    "booking_id": booking_id,
    "booking": booking_data,
    "fare": result.get("fare"),
    "invoice": result.get("invoice"),
    "email_status": email_status,
    "requires_approval": bool(get_interrupt_prompt(result)),
    "booking_error": result.get("booking_error"),
}
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Approval processing failed: {str(error)}",
        )
import json
from pathlib import Path


@app.get("/api/bookings")
def get_bookings():

    file_path = Path("data/bookings.json")

    if not file_path.exists():
        return {"bookings": []}

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        if isinstance(data, list):
            bookings = data
        else:
            bookings = data.get("bookings", [])

        return {"bookings": bookings}

    except (json.JSONDecodeError, OSError) as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not read booking history: {error}"
        )


@app.get("/api/bookings")
def get_bookings():

    file_path = Path(__file__).parent / "data" / "bookings.json"

    if not file_path.exists():
        return {"bookings": []}

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        # Support either a list or a dictionary.
        if isinstance(data, list):
            bookings = data
        elif isinstance(data, dict):
            bookings = data.get("bookings", [])
        else:
            bookings = []

        return {"bookings": bookings}

    except (json.JSONDecodeError, OSError) as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to load bookings: {error}"
        )
