
import { Link } from "react-router-dom";

function Navbar() {
    return (
        <nav className="navbar">
            <Link to="/" className="brand">
                <span className="brand-symbol">B</span>
                <span>BOOKMATE <small>AI</small></span>
            </Link>

            <div className="nav-links">
                <Link to="/">Home</Link>
                <Link to="/dashboard">Dashboard</Link>
                <Link to="/assistant">AI Assistant</Link>
                <Link to="/bookings">My Bookings</Link>
            </div>

            <Link to="/dashboard" className="nav-button">
                Book Your Journey ↗
            </Link>
        </nav>
    );
}

export default Navbar;