import Navbar from "../components/Navbar";
import { useState } from "react";

function LandingPage() {
    const [transport, setTransport] = useState("Bus");
    const [source, setSource] = useState("");
    const [destination, setDestination] = useState("");
    const [travelDate, setTravelDate] = useState("");

    function handleSearch(event) {
        event.preventDefault();

        if (!source || !destination || !travelDate) {
            alert("Please fill in all booking details.");
            return;
        }

        alert(
            `Searching for ${transport} from ${source} to ${destination} on ${travelDate}`
        );
    }

    return (
        <div className="website">

            {/* NAVIGATION */}


            {/* HERO SECTION */}
            <section className="hero" id="home">
                <div className="hero-overlay"></div>

                <div className="hero-content">
                    <p className="eyebrow">
                        ✦ THE ART OF TRAVEL ✦
                    </p>

                    <h1>
                        YOUR JOURNEY.
                        <br />
                        <span>YOUR LEGACY.</span>
                    </h1>

                    <p className="hero-description">
                        Discover extraordinary destinations and experience
                        effortless travel with your intelligent travel companion.
                    </p>

                    <div className="hero-actions">
                        <a href="#booking" className="primary-button">
                            Begin Your Journey <span>→</span>
                        </a>

                        <a href="#journeys" className="secondary-button">
                            Explore Destinations
                        </a>
                    </div>

                    <div className="hero-note">
                        <span className="gold-line"></span>
                        TRAVEL BEYOND THE ORDINARY
                    </div>
                </div>

                <div className="hero-side-text">
                    EST. FOR EXPLORERS
                </div>

                <div className="hero-bottom">
                    <span>01 — DISCOVER</span>
                    <span>02 — EXPERIENCE</span>
                    <span>03 — REMEMBER</span>
                </div>
            </section>

            {/* BOOKING SECTION */}
            <section className="booking-section" id="booking">
                <div className="section-heading">
                    <p className="eyebrow dark-eyebrow">YOUR NEXT ADVENTURE</p>
                    <h2>Where Shall We Take You?</h2>
                    <p>Every great story begins with a destination.</p>
                </div>

                <form className="booking-card" onSubmit={handleSearch}>
                    <div className="transport-tabs">
                        {["Bus", "Train", "Flight"].map((item) => (
                            <button
                                type="button"
                                key={item}
                                className={transport === item ? "tab active-tab" : "tab"}
                                onClick={() => setTransport(item)}
                            >
                                {item === "Bus" ? "▰" : item === "Train" ? "▤" : "✈"}
                                {" "}{item}
                            </button>
                        ))}
                    </div>

                    <div className="booking-fields">
                        <label className="booking-field">
                            <span>FROM</span>
                            <input
                                type="text"
                                placeholder="Departure city"
                                value={source}
                                onChange={(e) => setSource(e.target.value)}
                            />
                        </label>

                        <div className="route-arrow">⇄</div>

                        <label className="booking-field">
                            <span>TO</span>
                            <input
                                type="text"
                                placeholder="Destination city"
                                value={destination}
                                onChange={(e) => setDestination(e.target.value)}
                            />
                        </label>

                        <label className="booking-field date-field">
                            <span>TRAVEL DATE</span>
                            <input
                                type="date"
                                value={travelDate}
                                onChange={(e) => setTravelDate(e.target.value)}
                            />
                        </label>

                        <button type="submit" className="search-button">
                            Search Journey →
                        </button>
                    </div>
                </form>
            </section>

            {/* SERVICES SECTION */}
            <section className="services-section" id="services">
                <div className="section-heading">
                    <p className="eyebrow dark-eyebrow">TRAVEL WITHOUT LIMITS</p>
                    <h2>Choose Your Way</h2>
                    <p>One companion. Every destination.</p>
                </div>

                <div className="service-grid">
                    <article className="service-card">
                        <div className="service-icon">▰</div>
                        <h3>Bus Journeys</h3>
                        <p>
                            Discover comfortable road journeys and explore
                            destinations along the way.
                        </p>
                        <a href="#booking" onClick={() => setTransport("Bus")}>
                            Explore Bus Travel ↗
                        </a>
                    </article>

                    <article className="service-card featured-service">
                        <div className="service-icon">▤</div>
                        <h3>Train Journeys</h3>
                        <p>
                            Experience scenic routes and make every railway
                            journey a memorable one.
                        </p>
                        <a href="#booking" onClick={() => setTransport("Train")}>
                            Explore Train Travel ↗
                        </a>
                    </article>

                    <article className="service-card">
                        <div className="service-icon">✈</div>
                        <h3>Air Journeys</h3>
                        <p>
                            Reach further, travel smarter and discover
                            the world from above.
                        </p>
                        <a href="#booking" onClick={() => setTransport("Flight")}>
                            Explore Flight Travel ↗
                        </a>
                    </article>
                </div>
            </section>

            {/* DESTINATIONS SECTION */}
            <section className="destinations-section" id="journeys">
                <div className="destination-heading">
                    <div>
                        <p className="eyebrow">THE WORLD AWAITS</p>
                        <h2>Journeys Worth Remembering.</h2>
                    </div>

                    <p>
                        Find inspiration for your next escape.
                        Your next chapter is waiting.
                    </p>
                </div>

                <div className="destination-grid">
                    <article className="destination-card destination-one">
                        <div className="destination-info">
                            <span>THE CITY OF DREAMS</span>
                            <h3>Hyderabad</h3>
                            <p>History meets modern elegance.</p>
                        </div>
                    </article>

                    <article className="destination-card destination-two">
                        <div className="destination-info">
                            <span>THE ROYAL HERITAGE</span>
                            <h3>Jaipur</h3>
                            <p>Discover timeless royal beauty.</p>
                        </div>
                    </article>

                    <article className="destination-card destination-three">
                        <div className="destination-info">
                            <span>THE COASTAL ESCAPE</span>
                            <h3>Goa</h3>
                            <p>Let the horizon become your home.</p>
                        </div>
                    </article>
                </div>
            </section>

            {/* AI ASSISTANT SECTION */}
            <section className="assistant-section" id="about">
                <div className="assistant-decoration">✦</div>

                <p className="eyebrow">MEET YOUR TRAVEL COMPANION</p>

                <h2>
                    More Than A Booking.
                    <br />
                    <span>A Smarter Way To Travel.</span>
                </h2>

                <p className="assistant-description">
                    Meet BookMate AI — your intelligent travel assistant.
                    Get booking guidance, discover travel options and
                    make your journey simpler.
                </p>

                <a href="#booking" className="primary-button">
                    Start Exploring <span>→</span>
                </a>
            </section>

            {/* FOOTER */}
            <footer className="footer">
                <div className="footer-brand">
                    <a href="#home" className="brand">
                        <span className="brand-symbol">B</span>
                        <span>BOOKMATE <small>AI</small></span>
                    </a>

                    <p>Your Journey. Your Legacy.</p>
                </div>

                <div className="footer-bottom">
                    <span>© 2026 BOOKMATE AI. ALL RIGHTS RESERVED.</span>
                    <span>CRAFTED FOR THE LOVE OF TRAVEL.</span>
                </div>
            </footer>

        </div>
    );
}

export default LandingPage;