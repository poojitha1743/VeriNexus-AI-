"""Pydantic v2 request and response schemas for VeriNexus AI (Travel Planning + preserved Fact Verification)."""

from datetime import date, datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator


# ==================== Preserved Fact Verification Schemas ====================

class ClaimRequest(BaseModel):
    claim: str = Field(..., min_length=2)


class VerificationResponse(BaseModel):
    claim: str
    verdict: str
    confidence: int
    explanation: str
    sources: List[Dict[str, Any]] | List[str]


# ==================== Auth & User Schemas ====================

class UserRegister(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class UserProfile(BaseModel):
    id: str
    name: str
    email: EmailStr
    preferences: Dict[str, Any] = Field(default_factory=dict)


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserProfile


# ==================== Multi-Agent Travel Planning Schemas ====================

class TravelPreferencesRequest(BaseModel):
    starting_location: Optional[str] = Field(default="", max_length=120)
    destination: str = Field(..., min_length=2, max_length=150)
    departure_date: date
    return_date: date
    travelers: int = Field(default=2, ge=1, le=20)
    total_budget: float = Field(..., gt=0, le=10_000_000)
    currency: str = Field(default="USD", min_length=3, max_length=6)
    travel_style: str = Field(default="Balanced", max_length=60)
    interests: List[str] = Field(default_factory=lambda: ["nature", "food", "historical places"])
    preferred_transportation: str = Field(default="Any", max_length=40)
    notes: Optional[str] = Field(default="", max_length=500)

    @field_validator("destination", "starting_location", mode="before")
    @classmethod
    def _clean_str(cls, v: Any) -> str:
        return str(v or "").strip()

    @model_validator(mode="after")
    def _validate_dates(self) -> "TravelPreferencesRequest":
        if self.return_date < self.departure_date:
            raise ValueError("Return date must be on or after departure date.")
        days = (self.return_date - self.departure_date).days + 1
        if days > 21:
            raise ValueError("Trip duration cannot exceed 21 days in a single itinerary.")
        return self


class AgentActivityStep(BaseModel):
    agent_id: str
    agent_name: str
    status: str  # pending | running | completed | skipped | failed
    summary: str
    duration_ms: Optional[int] = None
    data_source: Optional[str] = None


class DestinationRecommendation(BaseModel):
    name: str
    country: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    overview: str
    best_match_reasons: List[str] = Field(default_factory=list)


class AttractionItem(BaseModel):
    name: str
    category: str
    description: str
    why_recommended: str
    estimated_duration_hours: float = 2.0
    estimated_entry_cost: float = 0.0
    source: str = "external_api"
    url: Optional[str] = None


class WeatherDay(BaseModel):
    date: str
    condition: str
    temp_min_c: Optional[float] = None
    temp_max_c: Optional[float] = None
    precipitation_mm: Optional[float] = None
    wind_kmh: Optional[float] = None
    advisory: Optional[str] = None


class WeatherAnalysis(BaseModel):
    data_source: str  # api_live | historical_climate_reference | unavailable
    location_resolved: str
    summary: str
    concerns: List[str] = Field(default_factory=list)
    recommended_activity_adjustments: List[str] = Field(default_factory=list)
    daily_forecast: List[WeatherDay] = Field(default_factory=list)


class TransportOption(BaseModel):
    mode: str  # Flight | Train | Bus | Road / Car | Local Transit
    provider_or_route: str
    estimated_duration: str
    estimated_cost_total: float
    currency: str
    data_source: str  # osrm_live_route | computed_estimate | skipped
    is_recommended: bool = False
    notes: str


class TransportationAnalysis(BaseModel):
    origin: Optional[str] = None
    destination: str
    distance_km: Optional[float] = None
    skipped: bool = False
    summary: str
    disclaimer: str = "Estimates are for planning only; no tickets are booked or reserved."
    options: List[TransportOption] = Field(default_factory=list)


class BudgetCategory(BaseModel):
    category: str
    estimated_amount: float
    share_pct: float
    notes: str


class BudgetBreakdown(BaseModel):
    currency: str
    total_budget: float
    estimated_total_cost: float
    remaining_or_deficit: float
    exceeds_budget: bool
    cost_per_person: float
    categories: List[BudgetCategory] = Field(default_factory=list)
    cost_saving_alternatives: List[str] = Field(default_factory=list)


class ItineraryActivity(BaseModel):
    time_slot: str
    place: str
    description: str
    duration: str
    estimated_cost: float
    transport_note: str


class ItineraryDay(BaseModel):
    day_number: int
    date: str
    theme: str
    weather_note: str
    places_to_visit: List[str]
    activities: List[ItineraryActivity]
    estimated_daily_expense: float
    transportation_suggestion: str


class ValidationCheck(BaseModel):
    check_name: str
    passed: bool
    details: str


class ValidationReport(BaseModel):
    is_valid: bool
    confidence_score: int
    checks: List[ValidationCheck] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    missing_info: List[str] = Field(default_factory=list)
    factual_grounding_notes: List[str] = Field(default_factory=list)


class TravelPlanResponse(BaseModel):
    plan_id: Optional[str] = None
    trip_title: str
    duration_days: int
    preferences: TravelPreferencesRequest
    missing_information: List[str] = Field(default_factory=list)
    destination_summary: DestinationRecommendation
    attractions: List[AttractionItem] = Field(default_factory=list)
    weather: WeatherAnalysis
    transportation: TransportationAnalysis
    budget: BudgetBreakdown
    itinerary: List[ItineraryDay] = Field(default_factory=list)
    validation: ValidationReport
    travel_tips: List[str] = Field(default_factory=list)
    agent_activity: List[AgentActivityStep] = Field(default_factory=list)
    llm_provider_used: str = "deterministic"
    created_at: Optional[datetime] = None


class SaveTravelPlanRequest(BaseModel):
    plan: TravelPlanResponse
    custom_title: Optional[str] = Field(default=None, max_length=150)
