# ✈️ BookMate AI – Intelligent Travel Booking Assistant

**Your Journey. Your Legacy.**

BookMate AI is an AI-powered travel booking assistant designed to simplify travel planning and booking through an intelligent conversational interface.

It uses multiple AI agents to handle booking requests, validate passenger details, calculate fares, manage approval workflows, and generate booking confirmations.

## 🌟 Features

- **AI Travel Assistant:** Understands travel-related queries using AI agents.
- **Multi-Transport Booking:** Supports bus, train, and flight booking workflows.
- **Fare Calculation:** Calculates estimated fares based on transport type and route.
- **Human-in-the-Loop Approval:** Requires approval before confirming bookings.
- **Booking Management:** Stores booking information in JSON and CSV.
- **Email Confirmation:** Sends booking confirmation emails.
- **PDF E-Ticket:** Generates PDF tickets for confirmed bookings.
- **Telegram Integration:** Supports booking interactions through Telegram.
- **FAQ Assistant:** Uses ChromaDB for travel-related FAQ retrieval.
- **Google Sheets Integration:** Synchronizes booking records with Google Sheets.
- **React Web Interface:** Provides a user-friendly travel booking experience.

## 🛠️ Technology Stack

| Area | Technologies |
|---|---|
| Backend | Python, FastAPI |
| AI Framework | LangChain, LangGraph |
| LLM Integration | Groq |
| Frontend | React, Vite, JavaScript |
| Data Validation | Pydantic |
| Vector Database | ChromaDB |
| Routing | Nominatim, OSRM |
| Storage | JSON, CSV |
| Integrations | Telegram Bot, Gmail, Google Sheets |

## 🏗️ Project Structure

```text
BookMate-AI/
│
├── agents.py
├── api.py
├── app.py
├── bot.py
├── graph.py
├── schemas.py
├── tools.py
├── team.py
├── knowledge.py
├── email_service.py
├── google_sheets.py
├── storage_adapter.py
├── csv_storage.py
├── logging_config.py
│
├── integrations/
│
├── frontend/
│   ├── public/
│   └── src/
│       ├── components/
│       ├── pages/
│       ├── services/
│       ├── App.jsx
│       └── index.css
│
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/BookMate-AI.git
cd BookMate-AI
```

### 2. Create a Python virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install backend dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and configure the API keys and credentials required by your integrations.

Never upload your `.env` file to GitHub.

### 5. Start the backend

```bash
uvicorn api:app --reload
```

Backend API:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 6. Start the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend:

`http://localhost:5173`

## 🧠 AI Workflow

BookMate AI uses a multi-agent architecture powered by LangGraph.

1. User submits a travel request.
2. AI agents process the request.
3. Passenger information is validated.
4. Fare and seat availability are checked.
5. Human approval is requested.
6. Approved bookings are processed.
7. Booking records are saved.
8. Confirmation email and PDF ticket are generated.

## 🔐 Security

- Environment variables are used for sensitive credentials.
- Booking approval is handled through a human-in-the-loop workflow.
- Private booking data and environment files are excluded from Git tracking.

**Note:** Authentication and production-grade data protection are still required before public deployment.

## 🚀 Future Improvements

- Real-time bus, train, and flight provider integrations.
- Online payment gateway.
- User authentication and authorization.
- Persistent conversation storage.
- Live seat availability.
- Cloud deployment.
- Improved booking analytics.

## 👨‍💻 Project Status

**Development:** Core booking workflow and React website integration implemented and tested.

This project is being developed as a practical AI-powered travel booking platform.

---

**BookMate AI – Your Journey. Your Legacy.**
