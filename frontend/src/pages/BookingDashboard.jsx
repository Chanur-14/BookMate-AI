
import { useState } from "react";

function BookingDashboard() {
    const [transport, setTransport] = useState("Bus");
    const [source, setSource] = useState("");
    const [destination, setDestination] = useState("");
    const [date, setDate] = useState("");
    const [seats, setSeats] = useState(1);

    function handleBooking(e) {
        e.preventDefault();

        if (!source || !destination || !date) {
            alert("Please complete all booking details.");
            return;
        }

        if (source.trim().toLowerCase() === destination.trim().toLowerCase()) {
            alert("Source and destination cannot be the same.");
            return;
        }

        alert(
            `Booking request:\n${transport}\n${source} → ${destination}\nDate: ${date}\nSeats: ${seats}`
        );
    }

    return (
        <main className="dashboard-page">
            <div className="dashboard-header">
                <div>
                    <p className="eyebrow dark-eyebrow">YOUR TRAVEL SPACE</p>
                    <h1>Booking Dashboard</h1>
                    <p>Plan your next journey with BookMate AI.</p>
                </div>

                <div className="dashboard-welcome">
                    <span>✦</span> Welcome, Traveller
                </div>
            </div>

            <section className="dashboard-banner">
                <div>
                    <p className="eyebrow">THE WORLD IS YOURS</p>
                    <h2>Every Journey Has A Story.</h2>
                    <p>Let's make yours unforgettable.</p>
                </div>
            </section>

            <section className="dashboard-booking">
                <div className="section-heading">
                    <p className="eyebrow dark-eyebrow">RESERVE YOUR JOURNEY</p>
                    <h2>Where Are You Going?</h2>
                </div>

                <form className="booking-card" onSubmit={handleBooking}>
                    <div className="transport-tabs">
                        {["Bus", "Train", "Flight"].map((item) => (
                            <button
                                key={item}
                                type="button"
                                onClick={() => setTransport(item)}
                                className={transport === item ? "tab active-tab" : "tab"}
                            >
                                {item}
                            </button>
                        ))}
                    </div>

                    <div className="dashboard-form-grid">
                        <label className="booking-field">
                            <span>FROM</span>
                            <input
                                placeholder="Departure city"
                                value={source}
                                onChange={(e) => setSource(e.target.value)}
                            />
                        </label>

                        <label className="booking-field">
                            <span>TO</span>
                            <input
                                placeholder="Destination city"
                                value={destination}
                                onChange={(e) => setDestination(e.target.value)}
                            />
                        </label>

                        <label className="booking-field">
                            <span>TRAVEL DATE</span>
                            <input
                                type="date"
                                value={date}
                                onChange={(e) => setDate(e.target.value)}
                            />
                        </label>

                        <label className="booking-field">
                            <span>NUMBER OF SEATS</span>
                            <select
                                value={seats}
                                onChange={(e) => setSeats(Number(e.target.value))}
                            >
                                {[1, 2, 3, 4, 5, 6].map((number) => (
                                    <option key={number} value={number}>
                                        {number} Seat{number > 1 ? "s" : ""}
                                    </option>
                                ))}
                            </select>
                        </label>

                        <button className="search-button dashboard-search" type="submit">
                            Search Available Journeys →
                        </button>
                    </div>
                </form>
            </section>

            <section className="dashboard-features">
                <h2>Travel With Confidence</h2>

                <div className="service-grid">
                    <article className="service-card">
                        <div className="service-icon">✦</div>
                        <h3>AI Assistance</h3>
                        <p>Get intelligent travel guidance whenever you need it.</p>
                    </article>

                    <article className="service-card">
                        <div className="service-icon">✓</div>
                        <h3>Smart Booking</h3>
                        <p>Manage your travel details through one simple interface.</p>
                    </article>

                    <article className="service-card">
                        <div className="service-icon">▤</div>
                        <h3>Booking Records</h3>
                        <p>Keep your travel history organized in one place.</p>
                    </article>
                </div>
            </section>
        </main>
    );
}

export default BookingDashboard;