"""Preserved Fact Verification route from original VeriNexus AI codebase."""

from fastapi import APIRouter
from backend.models.schemas import ClaimRequest
from backend.services.gemini_service import verify_claim
from backend.services.search_service import search_claim

router = APIRouter(tags=["Fact Verification (Preserved)"])


@router.post("/verify")
def verify(data: ClaimRequest):
    claim = data.claim
    sources = search_claim(claim)
    ai_result = verify_claim(claim, sources)
    return {
        "claim": claim,
        "analysis": ai_result,
        "sources": sources,
    }
