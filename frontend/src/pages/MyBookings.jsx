import { useEffect, useState } from "react";
import { getBookings } from "../services/api";

function MyBookings() {
    const [bookings, setBookings] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {
        async function loadBookings() {
            try {
                const data = await getBookings();
                setBookings(data);
            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        }

        loadBookings();
    }, []);

    if (loading) return <p>Loading bookings...</p>;

    return (
        <div className="bookings-page">
            <h1>My Bookings</h1>

            {error && <p>{error}</p>}

            {bookings.length === 0 && (
                <p>No bookings found yet.</p>
            )}

            {bookings.map((booking) => (
                <div className="booking-card" key={booking.booking_id}>
                    <h3>{booking.source} → {booking.destination}</h3>

                    <p>Booking ID: {booking.booking_id}</p>
                    <p>Passenger: {booking.passenger_name}</p>
                    <p>Transport: {booking.transport_type}</p>
                    <p>Date: {booking.travel_date}</p>
                    <p>Seats: {booking.seats}</p>
                    <p>Fare: ₹{booking.fare}</p>
                    <p>Status: {booking.status}</p>
                </div>
            ))}
        </div>
    );
}

export default MyBookings;
