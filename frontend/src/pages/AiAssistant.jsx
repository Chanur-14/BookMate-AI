
import { useState } from "react";
import { createBooking, submitDecision } from "../services/api";

function AiAssistant() {
    const [form, setForm] = useState({
        passenger_name: "",
        email: "",
        transport_type: "bus",
        source: "",
        destination: "",
        travel_date: "",
        seats: 1,
    });

    const [conversationId, setConversationId] = useState(null);
    const [bookingResult, setBookingResult] = useState(null);
    const [message, setMessage] = useState("");
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    function handleChange(event) {
        const { name, value } = event.target;

        setForm((previous) => ({
            ...previous,
            [name]: name === "seats" ? Number(value) : value,
        }));
    }

    async function handleBooking(event) {
        event.preventDefault();
        setLoading(true);
        setError("");
        setBookingResult(null);

        try {
            const result = await createBooking(form);

            setMessage(result.reply);
            setConversationId(result.conversation_id);

            if (result.requires_approval) {
                setBookingResult({
                    ...result,
                    requires_approval: true,
                });
            } else {
                setBookingResult(result);
            }
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }

    async function handleDecision(decision) {
        if (!conversationId) return;

        setLoading(true);
        setError("");

        try {
            const result = await submitDecision(
                conversationId,
                decision
            );

            setMessage(result.reply);
            setBookingResult(result);
            setConversationId(null);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }

    return (
        <div className="assistant-page">
            <h1>BookMate AI Assistant</h1>
            <p>Your journey starts with a simple conversation.</p>

            <form onSubmit={handleBooking} className="booking-form">
                <input
                    name="passenger_name"
                    placeholder="Passenger Name"
                    value={form.passenger_name}
                    onChange={handleChange}
                    required
                />

                <input
                    name="email"
                    type="email"
                    placeholder="Email Address"
                    value={form.email}
                    onChange={handleChange}
                    required
                />

                <select
                    name="transport_type"
                    value={form.transport_type}
                    onChange={handleChange}
                >
                    <option value="bus">Bus</option>
                    <option value="train">Train</option>
                    <option value="flight">Flight</option>
                </select>

                <input
                    name="source"
                    placeholder="From"
                    value={form.source}
                    onChange={handleChange}
                    required
                />

                <input
                    name="destination"
                    placeholder="To"
                    value={form.destination}
                    onChange={handleChange}
                    required
                />

                <input
                    name="travel_date"
                    type="date"
                    value={form.travel_date}
                    onChange={handleChange}
                    required
                />

                <input
                    name="seats"
                    type="number"
                    min="1"
                    max="6"
                    value={form.seats}
                    onChange={handleChange}
                    required
                />

                <button type="submit" disabled={loading}>
                    {loading ? "Processing..." : "Find My Journey"}
                </button>
            </form>

            {message && (
                <div className="assistant-response">
                    <h3>BookMate AI Response</h3>
                    <p>{message}</p>
                </div>
            )}

            {bookingResult?.requires_approval && conversationId && (
                <div className="approval-section">
                    <h3>Booking Approval</h3>
                    <p>Estimated Fare: ₹{bookingResult.fare}</p>

                    <button
                        onClick={() => handleDecision("yes")}
                        disabled={loading}
                    >
                        Approve Booking
                    </button>

                    <button
                        onClick={() => handleDecision("no")}
                        disabled={loading}
                    >
                        Reject Booking
                    </button>
                </div>
            )}

            {bookingResult?.approved && (
                <div className="booking-success">
                    <h3>Booking Confirmed!</h3>
                    <p>Booking ID: {bookingResult.booking_id}</p>
                    <p>Fare: ₹{bookingResult.fare}</p>
                    <p>{bookingResult.email_status || "Confirmation processed."}</p>
                </div>
            )}

            {error && <p className="error-message">{error}</p>}
        </div>
    );
}

export default AiAssistant;
