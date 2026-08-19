"""Google Gemini AI Context Engine API endpoints."""

from fastapi import APIRouter
from pydantic import BaseModel, Field
from typing import Optional

from app.models.schemas import (
    RiskAnalysisRequest,
    RiskAnalysisResponse,
    DistressCheckRequest,
    DistressCheckResponse,
    TransportVerifyRequest,
    TransportVerifyResponse
)
from app.services.gemini_service import gemini_service

router = APIRouter(prefix="/api/ai", tags=["Gemini AI Safety Context Engine"])


from typing import Optional, Union, Dict, Any

class AIChatRequest(BaseModel):
    """Interactive message to Aegis Guardian AI."""
    message: str = Field(..., min_length=1, max_length=1000)
    journey_id: Optional[str] = None
    journey_context: Optional[Union[Dict[str, Any], str]] = None
    custom_safe_word: Optional[str] = None


class AIChatResponse(BaseModel):
    """Persona guardian response with background distress classification."""
    reply: str
    distress_detected: bool
    urgency_level: str
    silent_action_taken: str
    is_fallback: bool = False


@router.post("/risk-analysis", response_model=RiskAnalysisResponse)
def evaluate_route_risk(request: RiskAnalysisRequest) -> RiskAnalysisResponse:
    """Analyze environmental and travel route vulnerabilities using Gemini context engine."""
    return gemini_service.analyze_route_risk(request)


@router.post("/distress-check", response_model=DistressCheckResponse)
def classify_distress_message(request: DistressCheckRequest) -> DistressCheckResponse:
    """Evaluate text input for silent distress, coercion, duress, or coded safewords."""
    return gemini_service.classify_distress_message(request)


@router.post("/verify-transport", response_model=TransportVerifyResponse)
def verify_transport_vehicle(request: TransportVerifyRequest) -> TransportVerifyResponse:
    """Verify driver/license details against threat profile and create verification token."""
    return gemini_service.verify_transport_details(request)


@router.post("/chat", response_model=AIChatResponse)
def chat_with_guardian(request: AIChatRequest) -> AIChatResponse:
    """Interactive conversational interface with Aegis Guardian AI.
    
    Automatically performs dual-purpose processing:
    1. Evaluates background distress / stealth safewords
    2. Returns conversational protective safety guidance
    """
    # 1. Background silent distress & duress evaluation
    ctx_str = str(request.journey_context) if request.journey_context else None
    distress_eval = gemini_service.classify_distress_message(DistressCheckRequest(
        user_message=request.message,
        journey_context=ctx_str,
        custom_safe_word=request.custom_safe_word
    ))

    # 2. Generate conversational reply
    if distress_eval.distress_detected and distress_eval.classification_category == "CODED_SAFEWORD":
        # Covert de-escalating reply for safeword
        reply_text = distress_eval.ai_guardian_reply
    else:
        # Generate protective context-aware guardian response
        reply_text = gemini_service.generate_guardian_chat(
            user_message=request.message,
            journey_context=request.journey_context
        )

    return AIChatResponse(
        reply=reply_text,
        distress_detected=distress_eval.distress_detected,
        urgency_level=distress_eval.extracted_urgency,
        silent_action_taken=distress_eval.suggested_silent_action,
        is_fallback=distress_eval.is_fallback_response
    )
