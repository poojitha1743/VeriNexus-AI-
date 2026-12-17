"""FastAPI application entry point for VeriNexus AI."""

import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# Support running both from repo root (`uvicorn backend.main:app`) and from backend/ (`uvicorn main:app`)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.config import get_settings  # noqa: E402
from backend.database import check_mongo_health, init_indexes  # noqa: E402
from backend.routes import auth, travel, verify  # noqa: E402

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize MongoDB indexes on startup when database is reachable."""
    try:
        health = check_mongo_health()
        if health.get("connected"):
            init_indexes()
    except Exception as exc:
        print(f"MongoDB startup index check deferred: {exc}")
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-Powered Multi-Agent Travel Planning System (with preserved Fact Verification).",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_ORIGIN, "http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(_request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal server error occurred while processing your request."},
    )


@app.get("/health", tags=["System"])
def health():
    mongo = check_mongo_health()
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "mongodb": mongo,
        "llm_configured": {
            "groq": bool(settings.GROQ_API_KEY),
            "gemini": bool(settings.GEMINI_API_KEY),
        },
    }


app.include_router(auth.router)
app.include_router(travel.router)
app.include_router(verify.router)
