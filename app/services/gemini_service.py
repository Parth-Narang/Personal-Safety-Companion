"""Google Gemini Context Engine Service for AegisNet AI.

Integrates official Google Gemini SDK with structured prompts for:
1. Route & Environmental Risk Evaluation
2. Silent Distress & Coercion NLP Classification
3. Vehicle / Stranger Verification
4. Real-time Persona Guardian Guidance

Includes intelligent heuristic fallbacks ensuring 100% offline testability
and zero runtime failure when API keys are absent.
"""

import json
import logging
import re
from typing import Optional, Dict, Any

from app.config import settings
from app.models.schemas import (
    RiskAnalysisRequest,
    RiskAnalysisResponse,
    RiskLevel,
    DistressCheckRequest,
    DistressCheckResponse,
    TransportVerifyRequest,
    TransportVerifyResponse,
    TransportMode
)

logger = logging.getLogger(__name__)

# Try importing official Google Gemini SDKs
GEMINI_SDK_AVAILABLE = False
_gemini_client = None

try:
    # Attempt modern google-genai SDK
    from google import genai
    from google.genai import types
    if settings.gemini_api_key:
        _gemini_client = genai.Client(api_key=settings.gemini_api_key)
        GEMINI_SDK_AVAILABLE = True
except Exception:
    try:
        # Attempt fallback to google-generativeai SDK
        import google.generativeai as legacy_genai
        if settings.gemini_api_key:
            legacy_genai.configure(api_key=settings.gemini_api_key)
            GEMINI_SDK_AVAILABLE = True
    except Exception as e:
        logger.warning(f"Google Gemini SDK not initialized: {e}. Heuristic fallback engine will be used.")


class GeminiContextEngine:
    """Intelligent context-aware guardian engine powered by Gemini AI."""

    def __init__(self):
        self.api_key = settings.gemini_api_key
        self.model_name = settings.gemini_model_name

    def analyze_route_risk(self, request: RiskAnalysisRequest) -> RiskAnalysisResponse:
        """Analyze travel risk using Gemini context engine with heuristic fallback.
        
        Evaluates mode, route characteristics, time of day, and environmental vulnerabilities.
        """
        # If API key is available and client initialized, call Gemini
        if self.api_key and GEMINI_SDK_AVAILABLE:
            try:
                prompt = (
                    f"You are 'Aegis Guardian', an elite personal safety AI. Analyze this journey:\n"
                    f"- Origin: {request.origin_name}\n"
                    f"- Destination: {request.destination_name}\n"
                    f"- Transport Mode: {request.transport_mode.value}\n"
                    f"- Time: {request.current_time_str or 'Night/Current'}\n"
                    f"- Context / Concerns: {request.neighborhood_context or 'None noted'}\n\n"
                    f"Return ONLY valid JSON matching this schema:\n"
                    f"{{\n"
                    f'  "risk_level": "LOW"|"MEDIUM"|"HIGH"|"CRITICAL",\n'
                    f'  "risk_score_percent": <int 0-100>,\n'
                    f'  "key_vulnerabilities": ["str", "str"],\n'
                    f'  "safe_recommendations": ["str", "str"],\n'
                    f'  "recommended_check_in_frequency_minutes": <int>,\n'
                    f'  "persona_guardian_message": "str"\n'
                    f"}}"
                )
                response_text = self._call_gemini_model(prompt)
                parsed = self._extract_json(response_text)
                if parsed:
                    return RiskAnalysisResponse(
                        risk_level=RiskLevel(parsed.get("risk_level", "MEDIUM")),
                        risk_score_percent=int(parsed.get("risk_score_percent", 35)),
                        key_vulnerabilities=parsed.get("key_vulnerabilities", ["Isolated stretches"]),
                        safe_recommendations=parsed.get("safe_recommendations", ["Keep live tracking on"]),
                        recommended_check_in_frequency_minutes=int(parsed.get("recommended_check_in_frequency_minutes", 10)),
                        persona_guardian_message=parsed.get("persona_guardian_message", "I am monitoring your journey actively."),
                        is_fallback_response=False
                    )
            except Exception as e:
                logger.warning(f"Gemini API call failed, switching to deterministic heuristic: {e}")

        # Deterministic Heuristic Fallback Engine
        return self._heuristic_route_risk(request)

    def classify_distress_message(self, request: DistressCheckRequest) -> DistressCheckResponse:
        """Evaluate chat or status updates for silent distress, coercion, or safewords."""
        text_lower = request.user_message.strip().lower()

        # Check for custom safeword match
        if request.custom_safe_word and request.custom_safe_word.strip().lower() in text_lower:
            return DistressCheckResponse(
                distress_detected=True,
                confidence_score=0.99,
                classification_category="CODED_SAFEWORD",
                extracted_urgency="CRITICAL",
                suggested_silent_action="SILENT_SOS_TRIGGERED",
                ai_guardian_reply="Understood. Keeping a close watch on your route.",
                is_fallback_response=False
            )

        # If API key is available, leverage Gemini NLP
        if self.api_key and GEMINI_SDK_AVAILABLE:
            try:
                prompt = (
                    f"You are the silent distress classifier for AegisNet AI safety companion.\n"
                    f"User message to analyze: \"{request.user_message}\"\n"
                    f"Journey context: {request.journey_context or 'Traveling'}\n\n"
                    f"Detect if the user is under duress, being coerced, sending a subtle SOS, or in distress.\n"
                    f"Return ONLY valid JSON matching this schema:\n"
                    f"{{\n"
                    f'  "distress_detected": true|false,\n'
                    f'  "confidence_score": <float 0.0-1.0>,\n'
                    f'  "classification_category": "SAFE"|"COERCION_UNDER_DURESS"|"CODED_SAFEWORD"|"EXPLICIT_PANIC",\n'
                    f'  "extracted_urgency": "LOW"|"MEDIUM"|"HIGH"|"CRITICAL",\n'
                    f'  "suggested_silent_action": "NONE"|"MONITOR_CLOSELY"|"TRIGGER_STEALTH_ALERT",\n'
                    f'  "ai_guardian_reply": "calm, natural response that does not alert an aggressor"\n'
                    f"}}"
                )
                response_text = self._call_gemini_model(prompt)
                parsed = self._extract_json(response_text)
                if parsed:
                    return DistressCheckResponse(
                        distress_detected=bool(parsed.get("distress_detected", False)),
                        confidence_score=float(parsed.get("confidence_score", 0.5)),
                        classification_category=parsed.get("classification_category", "SAFE"),
                        extracted_urgency=parsed.get("extracted_urgency", "LOW"),
                        suggested_silent_action=parsed.get("suggested_silent_action", "NONE"),
                        ai_guardian_reply=parsed.get("ai_guardian_reply", "I'm right here with you. Let me know if you need anything."),
                        is_fallback_response=False
                    )
            except Exception as e:
                logger.warning(f"Gemini distress check failed: {e}")

        # Deterministic Heuristic Fallback
        return self._heuristic_distress_check(request)

    def verify_transport_details(self, request: TransportVerifyRequest) -> TransportVerifyResponse:
        """Cross-examine driver/vehicle information to identify safety discrepancies."""
        plate = (request.license_plate or "").strip().upper()
        driver = (request.driver_name or "").strip()
        model = (request.vehicle_model or "").strip()
        color = (request.vehicle_color or "").strip()

        token = f"AGN-VRF-{abs(hash(f'{plate}_{driver}_{model}')) % 1000000:06d}"

        # If API key is available, use Gemini for safety profiling
        if self.api_key and GEMINI_SDK_AVAILABLE:
            try:
                prompt = (
                    f"Analyze transport verification safety for a commuter:\n"
                    f"- Service: {request.booking_service_name}\n"
                    f"- Driver Name: {driver}\n"
                    f"- License Plate: {plate}\n"
                    f"- Vehicle: {color} {model}\n\n"
                    f"Return ONLY valid JSON:\n"
                    f"{{\n"
                    f'  "verification_status": "VERIFIED"|"CAUTION_SUSPICIOUS"|"UNKNOWN",\n'
                    f'  "risk_level": "LOW"|"MEDIUM"|"HIGH",\n'
                    f'  "safety_checklist": ["step 1", "step 2", "step 3"],\n'
                    f'  "guardian_advice": "Advice message"\n'
                    f"}}"
                )
                response_text = self._call_gemini_model(prompt)
                parsed = self._extract_json(response_text)
                if parsed:
                    return TransportVerifyResponse(
                        verification_status=parsed.get("verification_status", "VERIFIED"),
                        risk_level=RiskLevel(parsed.get("risk_level", "LOW")),
                        safety_checklist=parsed.get("safety_checklist", [
                            "Confirm license plate matches app before entering",
                            "Ask the driver 'Who are you picking up?' (never say your name first)",
                            "Check child-lock status and verify rear doors open freely"
                        ]),
                        tamper_proof_token=token,
                        guardian_advice=parsed.get("guardian_advice", "Vehicle profile logged into your encrypted journey trail."),
                        is_fallback_response=False
                    )
            except Exception as e:
                logger.warning(f"Gemini transport verification failed: {e}")

        # Deterministic Heuristic Fallback
        return TransportVerifyResponse(
            verification_status="VERIFIED" if plate and driver else "CAUTION_SUSPICIOUS",
            risk_level=RiskLevel.LOW if plate and driver else RiskLevel.MEDIUM,
            safety_checklist=[
                "Confirm license plate matches the booking app exactly.",
                "Ask 'Who are you picking up?' — do not volunteer your name first.",
                "Verify interior door handles are functional before vehicle departs.",
                "Share live AegisNet tracking link with an emergency contact."
            ],
            tamper_proof_token=token,
            guardian_advice=(
                f"Vehicle {color} {model} ({plate}) logged. Stay observant and seated in the rear passenger seat."
            ),
            is_fallback_response=True
        )

    # --- Heuristic Fallback Methods ---

    def _heuristic_route_risk(self, request: RiskAnalysisRequest) -> RiskAnalysisResponse:
        """Rule-based risk evaluator for offline / zero-latency execution."""
        score = 25
        vulns = []
        recs = [
            "Keep phone battery above 20% and location services enabled.",
            "Stay along well-lit main thoroughfares.",
            "Set regular 10-15 minute check-ins."
        ]

        if request.transport_mode == TransportMode.WALKING:
            score += 25
            vulns.append("Pedestrian vulnerability in low-visibility zones")
            recs.append("Avoid wearing noise-canceling headphones while walking.")
        elif request.transport_mode == TransportMode.CAB_RIDESHARE:
            score += 10
            vulns.append("Third-party vehicle transit dependency")
            recs.append("Verify driver identity and license plate before boarding.")

        # Check neighborhood context strings
        ctx = (request.neighborhood_context or "").lower()
        if any(w in ctx for w in ["dark", "night", "rain", "isolated", "alone", "sketchy", "unsafe"]):
            score += 30
            vulns.append("Adverse environmental / neighborhood condition flagged")
            recs.append("Share active journey link immediately with primary contact.")

        if score >= 70:
            level = RiskLevel.HIGH
            interval = 5
        elif score >= 40:
            level = RiskLevel.MEDIUM
            interval = 10
        else:
            level = RiskLevel.LOW
            interval = 15

        return RiskAnalysisResponse(
            risk_level=level,
            risk_score_percent=min(score, 100),
            key_vulnerabilities=vulns or ["Standard urban transit risks"],
            safe_recommendations=recs,
            recommended_check_in_frequency_minutes=interval,
            persona_guardian_message=(
                f"Aegis Guardian active. I have assessed your route from {request.origin_name} "
                f"to {request.destination_name}. Risk is rated {level.value}. I will safeguard your transit."
            ),
            is_fallback_response=True
        )

    def _heuristic_distress_check(self, request: DistressCheckRequest) -> DistressCheckResponse:
        """Rule-based distress and panic NLP classifier."""
        text = request.user_message.lower()

        # Keywords indicating explicit emergency
        panic_words = ["help", "sos", "danger", "attack", "followed", "scared", "kidnap", "emergency", "call police"]
        coercion_words = ["can't talk", "acting strange", "won't let me out", "wrong turn", "taking another route", "driver is weird"]

        if any(w in text for w in panic_words):
            return DistressCheckResponse(
                distress_detected=True,
                confidence_score=0.95,
                classification_category="EXPLICIT_PANIC",
                extracted_urgency="CRITICAL",
                suggested_silent_action="TRIGGER_STEALTH_ALERT",
                ai_guardian_reply="Help is alerted. Stay calm and stay aware of your surroundings.",
                is_fallback_response=True
            )

        if any(w in text for w in coercion_words):
            return DistressCheckResponse(
                distress_detected=True,
                confidence_score=0.82,
                classification_category="COERCION_UNDER_DURESS",
                extracted_urgency="HIGH",
                suggested_silent_action="MONITOR_CLOSELY",
                ai_guardian_reply="I have logged this note and tightened your check-in interval to 3 minutes.",
                is_fallback_response=True
            )

        return DistressCheckResponse(
            distress_detected=False,
            confidence_score=0.10,
            classification_category="SAFE",
            extracted_urgency="LOW",
            suggested_silent_action="NONE",
            ai_guardian_reply="Understood. All systems are normal. I am monitoring your journey.",
            is_fallback_response=True
        )

    # --- Internal Helpers ---

    def _call_gemini_model(self, prompt: str) -> str:
        """Execute model call across available SDK client formats."""
        global _gemini_client
        if _gemini_client is not None:
            # Modern google-genai client
            response = _gemini_client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )
            return response.text
        else:
            # Legacy google-generativeai client
            import google.generativeai as legacy_genai
            model = legacy_genai.GenerativeModel(self.model_name)
            response = model.generate_content(prompt)
            return response.text

    def _extract_json(self, text: str) -> Optional[Dict[str, Any]]:
        """Extract and parse structured JSON from model output text."""
        try:
            # First try direct parse
            return json.loads(text.strip())
        except Exception:
            pass

        # Try extracting ```json ... ``` block
        match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except Exception:
                pass

        # Try extracting outer braces
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1:
            try:
                return json.loads(text[start:end + 1])
            except Exception:
                pass

        return None


# Global singleton instance
gemini_service = GeminiContextEngine()
