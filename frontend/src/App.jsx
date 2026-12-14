
import { BrowserRouter, Routes, Route } from "react-router-dom";

import LandingPage from "./pages/LandingPage";
import BookingDashboard from "./pages/BookingDashboard";
import AiAssistant from "./pages/AiAssistant";
import MyBookings from "./pages/MyBookings";

import Navbar from "./components/Navbar";

function App() {
  return (
    <BrowserRouter>
      <Navbar />

      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/dashboard" element={<BookingDashboard />} />
        <Route path="/assistant" element={<AiAssistant />} />
        <Route path="/bookings" element={<MyBookings />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;