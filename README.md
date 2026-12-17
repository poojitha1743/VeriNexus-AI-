# VeriNexus AI — Multi-Agent Travel Planning System

**VeriNexus AI** is a full-stack, multi-agent AI travel planning platform built with **React**, **FastAPI**, **MongoDB**, and **Groq / Google Gemini**. Seven specialized AI agents collaborate through a central orchestrator using structured state and real-world APIs (weather forecasts, geocoding, landmark discovery, and road routing) to create, budget, and validate personalized day-wise travel itineraries—while preserving VeriNexus's original AI Fact Verification module.

---

## Key Features

- **7-Agent Collaborative Workflow**: Planner, Destination Research, Weather Intelligence, Transportation, Budget Optimization, Itinerary Generation, and Travel Validation agents communicate via structured Pydantic/dict state.
- **Real-Time Agent Activity Streaming (SSE)**: Watch each agent's live progress (`queued`, `working`, `completed`, `skipped`), execution duration, and data source in the React dashboard via Server-Sent Events (`/api/travel/plan/stream`).
- **Real External Data Grounding**:
  - **Weather**: Live 16-day forecasts and historical seasonal climate references via **Open-Meteo** (never fabricates real-time weather; explicitly marks `unavailable` if unreachable).
  - **Destinations & Attractions**: **Open-Meteo Geocoding**, **Wikipedia REST & GeoSearch**, and **DuckDuckGo (`ddgs`)** web search curated by Groq/Gemini.
  - **Transportation & Routing**: **OSRM** live road distance/duration + Haversine calculations comparing Flight, Train, Bus, and Road/Car options with clear disclaimers (no fake ticket bookings).
- **Budget Optimization**: Categorized breakdown across Accommodation, Transportation, Food & Dining, Activities & Sightseeing, and Local Transit/Misc, with overrun detection and cost-saving alternatives.
- **Travel Validation Agent**: Audits itinerary duration alignment, budget arithmetic, weather source grounding, and missing inputs before issuing a validation confidence score.
- **Persistent MongoDB Storage & JWT Auth**: Register/sign in (`PBKDF2-HMAC-SHA256` + `HS256` JWT) to save, revisit, inspect, and delete itineraries, destinations, and travel search history.
- **Preserved Fact Verification Module**: Verify travel advisories or general claims against live web evidence (`/verify`).

---

## Multi-Agent Architecture

```mermaid
flowchart TD
    User["Traveler / User"] --> UI["React 19 + Vite + Tailwind Dashboard"]
    UI -->|REST + SSE Stream + JWT| API["FastAPI Backend"]
    API --> Orch["Central Multi-Agent Orchestrator"]

    Orch --> A1["1. Travel Planner Agent"]
    A1 -->|Structured Preferences & Flags| A2["2. Destination Research Agent"]
    A2 -->|Coordinates & Attractions| A3["3. Weather Intelligence Agent"]
    A3 -->|Weather & Advisories| A4["4. Transportation Agent"]
    A4 -->|Route & Mode Options| A5["5. Budget Optimization Agent"]
    A5 -->|Itemized Budget & Alternatives| A6["6. Itinerary Generation Agent"]
    A6 -->|Day-Wise Schedule| A7["7. Travel Validation Agent"]

    A2 -->|GeoSearch / REST / Search| Places["Open-Meteo Geo + Wikipedia + DuckDuckGo"]
    A3 -->|Forecast / Archive| Weather["Open-Meteo Weather API"]
    A4 -->|Road Routing| OSRM["OSRM Routing API"]
    A2 & A6 -->|Structured JSON| LLM["Groq (Chat) / Gemini API + Fallback"]

    API --> Auth["JWT Auth & PBKDF2 Security"]
    API --> Mongo[("MongoDB (users, travel_plans, travel_history, destinations)")]
```

### Agent Responsibilities

| # | Agent | File | Responsibility |
| :--- | :--- | :--- | :--- |
| 1 | **Travel Planner Agent** | `backend/agents/travel_planner_agent.py` | Extracts destination, dates, travelers, budget, interests; flags missing info; skips inter-city transport when origin is missing or same-city. |
| 2 | **Destination Research Agent** | `backend/agents/destination_research_agent.py` | Geocodes destination, retrieves Wikipedia overview & nearby landmarks + DuckDuckGo highlights, and curates interest-matched attractions. |
| 3 | **Weather Intelligence Agent** | `backend/agents/weather_intelligence_agent.py` | Queries Open-Meteo live forecast (`<= 16` days) or prior-year climate archive (`> 16` days) and flags rain/heat/cold/wind advisories. |
| 4 | **Transportation Agent** | `backend/agents/transportation_agent.py` | Compares Flight, Train, Bus, and Road/Car using OSRM driving routes and distance models; clearly labels estimates vs. live routing. |
| 5 | **Budget Optimization Agent** | `backend/agents/budget_optimization_agent.py` | Computes 5-category cost estimates, checks feasibility against user budget, and generates actionable cost-saving alternatives. |
| 6 | **Itinerary Generation Agent** | `backend/agents/itinerary_generation_agent.py` | Synthesizes a realistic day-by-day plan with Morning/Afternoon/Evening slots, weather notes, transit tips, and daily expenses. |
| 7 | **Travel Validation Agent** | `backend/agents/travel_validation_agent.py` | Audits day counts, budget arithmetic, weather grounding, and missing info; outputs validation checks, warnings, and confidence score. |

---

## Technology Stack

- **Frontend**: React 19, Vite 8, Tailwind CSS v4, React Router DOM 7, Axios, React Icons
- **Backend**: Python 3.14, FastAPI, Uvicorn, Pydantic v2, HTTPX
- **Database**: MongoDB (`pymongo`)
- **AI / LLM**: Groq API (`groq`) & Google Gemini (`google-genai`) with deterministic grounded fallback
- **External APIs**: Open-Meteo (Geocoding, Forecast, Archive), Wikipedia REST & GeoSearch APIs, OSRM Routing API, DuckDuckGo (`ddgs`)
- **Security**: `PyJWT` (HS256), PBKDF2-HMAC-SHA256 password hashing, CORS middleware
- **Testing**: Pytest

---

## Project Structure

```text
VeriNexus-AI/
├── README.md
├── backend/
│   ├── .env                         # Local secrets (gitignored)
│   ├── .env.example                 # Environment variable template
│   ├── main.py                      # FastAPI entry point, CORS, lifespan, /health
│   ├── config.py                    # Settings loaded from backend/.env
│   ├── database.py                  # MongoDB client, collections & indexes
│   ├── requirements.txt             # Python dependencies
│   ├── agents/
│   │   ├── orchestrator.py          # Central 7-agent coordinator + SSE event emitter
│   │   ├── travel_planner_agent.py
│   │   ├── destination_research_agent.py
│   │   ├── weather_intelligence_agent.py
│   │   ├── transportation_agent.py
│   │   ├── budget_optimization_agent.py
│   │   ├── itinerary_generation_agent.py
│   │   └── travel_validation_agent.py
│   ├── controllers/
│   │   ├── auth_controller.py       # Register & login logic
│   │   └── travel_controller.py     # Plan orchestration, SSE stream & CRUD
│   ├── middleware/
│   │   └── auth.py                  # JWT auth & password hashing
│   ├── models/
│   │   └── schemas.py               # Pydantic v2 schemas & validation
│   ├── routes/
│   │   ├── auth.py                  # /api/auth/*
│   │   ├── travel.py                # /api/travel/*
│   │   └── verify.py                # /verify (preserved fact checker)
│   ├── services/
│   │   ├── llm_service.py           # Unified Groq + Gemini JSON generator
│   │   ├── weather_service.py       # Open-Meteo geocoding, forecast & archive
│   │   ├── places_service.py        # Wikipedia & web highlights discovery
│   │   ├── transport_service.py     # OSRM routing & Haversine mode comparison
│   │   ├── travel_plan_service.py   # MongoDB persistence for plans & history
│   │   ├── search_service.py        # DuckDuckGo web search
│   │   └── gemini_service.py        # Fact verification Gemini service
│   └── tests/
│       ├── conftest.py              # Isolated MongoDB test DB fixture
│       └── test_travel_system.py    # Unit, integration, auth & API tests
└── frontend/
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── App.jsx                  # App routes & AuthProvider
        ├── context/AuthContext.jsx  # JWT session persistence
        ├── services/api.js          # Axios instance + SSE streamTravelPlan()
        ├── components/
        │   ├── Navbar.jsx
        │   ├── Hero.jsx
        │   ├── FeatureCards.jsx
        │   ├── HowItWorks.jsx
        │   ├── TravelForm.jsx       # Trip preference input form
        │   ├── AgentActivityPanel.jsx # Live 7-agent pipeline status view
        │   └── TravelDashboard.jsx  # Weather, budget, transport, itinerary & validation UI
        └── pages/
            ├── Home.jsx             # Landing page & quick trip launcher
            ├── PlanTrip.jsx         # Main AI travel planning dashboard
            ├── History.jsx          # Saved trips & search history
            ├── Result.jsx           # Saved trip detail view
            ├── Auth.jsx             # Sign in / register
            └── FactChecker.jsx      # Preserved claim verification page
```

---

## Setup & Installation (Windows PowerShell)

### Prerequisites

- **Python 3.11+** (existing venv at `backend\venv`)
- **Node.js 20+** and **npm**
- **MongoDB Community Server** running locally on `127.0.0.1:27017` (or a MongoDB Atlas URI)

### 1. Configure Environment Variables

Copy `backend\.env.example` to `backend\.env` (if not already present) and configure your keys:

```powershell
cd c:\Users\Poojitha\VeriNexus-AI
Copy-Item backend\.env.example backend\.env -ErrorAction SilentlyContinue
```

Variables in `backend\.env`:
- `MONGO_URI`: MongoDB connection string (default: `mongodb://127.0.0.1:27017`)
- `MONGO_DB_NAME`: Database name (default: `verinexus_travel`)
- `GROQ_API_KEY`: Optional Groq API key (primary LLM when set)
- `GROQ_MODEL`: Default `llama-3.3-70b-versatile`
- `GEMINI_API_KEY`: Google Gemini API key (fallback LLM & Fact Verification)
- `GEMINI_MODEL`: Default `gemini-3.1-flash-lite-preview`
- `JWT_SECRET`: Secret key for signing auth tokens
- `FRONTEND_ORIGIN`: Allowed CORS origin (default: `http://localhost:5173`)

### 2. Install Backend & Frontend Dependencies

```powershell
# Backend
cd c:\Users\Poojitha\VeriNexus-AI
.\backend\venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt

# Frontend
cd c:\Users\Poojitha\VeriNexus-AI\frontend
npm install
```

---

## Running the Application

Open two terminals in VS Code:

### Terminal 1 — Start FastAPI Backend
```powershell
cd c:\Users\Poojitha\VeriNexus-AI
.\backend\venv\Scripts\uvicorn.exe backend.main:app --reload --host 127.0.0.1 --port 8000
```
- Backend API: `http://127.0.0.1:8000`
- Interactive Swagger Docs: `http://127.0.0.1:8000/docs`
- Health Check: `http://127.0.0.1:8000/health`

### Terminal 2 — Start React Frontend
```powershell
cd c:\Users\Poojitha\VeriNexus-AI\frontend
npm run dev
```
- Frontend Dashboard: `http://localhost:5173`

---

## REST API Endpoints

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Public | Backend health, MongoDB status, and LLM provider status |
| `POST` | `/api/auth/register` | Public | Register a user account in MongoDB and return JWT |
| `POST` | `/api/auth/login` | Public | Authenticate user and return JWT |
| `GET` | `/api/auth/me` | Bearer JWT | Return current authenticated user profile |
| `POST` | `/api/travel/plan` | Optional JWT | Run all 7 agents synchronously and return complete `TravelPlanResponse` |
| `POST` | `/api/travel/plan/stream` | Optional JWT | Stream real-time agent updates + final plan via SSE |
| `POST` | `/api/travel/plans` | Bearer JWT | Save a generated travel plan to MongoDB |
| `GET` | `/api/travel/plans` | Bearer JWT | List saved travel plans for the signed-in user |
| `GET` | `/api/travel/plans/{plan_id}` | Bearer JWT | Retrieve a specific saved itinerary |
| `DELETE` | `/api/travel/plans/{plan_id}` | Bearer JWT | Delete a saved itinerary |
| `GET` | `/api/travel/history` | Bearer JWT | Retrieve user travel search history |
| `GET` | `/api/travel/destinations` | Public | List cached destination summaries |
| `POST` | `/verify` | Public | Preserved AI fact verification endpoint |

---

## Testing & Build Verification

Run the automated backend/MongoDB/agent test suite:

```powershell
cd c:\Users\Poojitha\VeriNexus-AI
.\backend\venv\Scripts\pytest.exe backend\tests -v
```

Run the React production build check:

```powershell
cd c:\Users\Poojitha\VeriNexus-AI\frontend
npm run build
```

---

## Security & Reliability Notes

- All API keys (`GROQ_API_KEY`, `GEMINI_API_KEY`, `JWT_SECRET`, `MONGO_URI`) live strictly in `backend\.env` and are never exposed to the React frontend.
- User-specific saved plans and travel history require a valid JWT Bearer token and enforce user ownership.
- External API timeouts (`API_TIMEOUT_SECONDS`) and structured fallbacks prevent hangs or silent failures; unavailable weather or estimated transport fares are explicitly labeled rather than fabricated.
