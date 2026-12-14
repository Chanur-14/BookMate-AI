
const API_BASE_URL = "http://127.0.0.1:8000";

export async function createBooking(booking) {
    const response = await fetch(`${API_BASE_URL}/api/booking`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(booking),
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || "Booking request failed");
    }

    return data;
}

export async function submitDecision(conversationId, decision) {
    const response = await fetch(`${API_BASE_URL}/api/decision`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({
            conversation_id: conversationId,
            decision,
        }),
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || "Approval failed");
    }

    return data;
}

export async function getBookings() {
    const response = await fetch(`${API_BASE_URL}/api/bookings`);

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || "Could not load bookings");
    }

    return data.bookings || [];
}