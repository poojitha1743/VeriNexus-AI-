# ✈️ VeriNexus AI: Multi-Agent Travel Planner

VeriNexus AI is a full-stack travel planning platform where **7 AI agents** work together to create, budget and validate day-wise itineraries using real-world data. It also includes an **AI Fact Checker** for travel advisories and general claims.

## ✨ Features

- 🤖 **7-agent workflow** coordinated by a central orchestrator
- ⚡ **Live progress tracking** for each agent using Server-Sent Events
- 🌦️ **Weather insights** from Open-Meteo forecasts and historical climate data
- 📍 **Attraction discovery** using Wikipedia and DuckDuckGo
- 🚆 **Transport comparison** for flight, train, bus and road (estimates only, no bookings)
- 💰 **Budget breakdown** with overspending alerts and cheaper alternatives
- ✅ **Plan validation** with a confidence score
- 🔐 **Secure login** and saved trip history (JWT + MongoDB)
- 🔍 **Fact verification** against live web evidence

## 🧠 Agents

| Agent | What it does |
|---|---|
| 🗺️ Travel Planner | Reads your destination, dates, budget and interests |
| 🏛️ Destination Research | Finds attractions that match your interests |
| 🌦️ Weather Intelligence | Checks weather and flags advisories |
| 🚗 Transportation | Compares travel options and routes |
| 💰 Budget Optimization | Estimates costs and checks your budget |
| 📅 Itinerary Generation | Builds a morning, afternoon and evening plan |
| ✅ Travel Validation | Checks the plan for errors and gaps |

## 🛠️ Tech Stack

| Layer | Technologies |
|---|---|
| 🎨 Frontend | React, Vite, Tailwind CSS |
| ⚙️ Backend | Python, FastAPI, Pydantic |
| 🗄️ Database | MongoDB |
| 🧠 AI | Groq, Google Gemini |
| 🌐 APIs | Open-Meteo, Wikipedia, OSRM, DuckDuckGo |

## 📂 Project Structure

```
VeriNexus-AI/
├── backend/
│   ├── agents/      # 7 agents + orchestrator
│   ├── routes/      # API endpoints
│   ├── services/    # LLM, weather, places, transport
│   ├── tests/       # Pytest suite
│   └── main.py      # FastAPI entry point
└── frontend/
    └── src/         # React pages and components
```

## 🚀 Getting Started

The commands below are for Windows PowerShell. Run them from the project root.

### 📋 Prerequisites

- Python 3.11+
- Node.js 20+
- MongoDB (local or Atlas)

### 1️⃣ Set up environment variables

```powershell
Copy-Item backend\.env.example backend\.env
```

Add your values to `backend\.env`:

| Variable | Purpose |
|---|---|
| `MONGO_URI` | MongoDB connection string |
| `GROQ_API_KEY` | Primary LLM (optional) |
| `GEMINI_API_KEY` | Fallback LLM and fact checking |
| `JWT_SECRET` | Secret for login tokens |

### 2️⃣ Start the backend

```powershell
python -m venv backend\venv
.\backend\venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
uvicorn backend.main:app --reload
```

### 3️⃣ Start the frontend (new terminal)

```powershell
cd frontend
npm install
npm run dev
```

🌐 App: http://localhost:5173
📘 API docs: http://127.0.0.1:8000/docs

## 🧪 Testing

With the virtual environment active:

```powershell
pytest backend\tests -v
```

## 🔮 Future Enhancements

- 🎫 Live flight, train and bus fares
- 🏨 Hotel recommendations with real-time prices
- 🗺️ Interactive map view of the itinerary
- 💬 Chat-based editing of generated plans
- 🌍 Multi-city trip planning
- 📄 Export itineraries as PDF
- 👥 Trip sharing and group planning
- 🗣️ Multilingual support
- ☁️ Docker setup and cloud deployment
