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
_query_cache: Dict[str, str] = {}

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
        logger.warning("Google Gemini SDK not initialized. Heuristic fallback engine will be used.")


# Indian Vehicle Registration Number Validation Regex (e.g. DL 01 AB 1234, HR 26 DQ 5555, MH 12 CD 5678, DL 1R TA 4820)
INDIAN_VEHICLE_PLATE_REGEX = re.compile(r"^[A-Z]{2}[ -]?[0-9]{1,2}[A-Z]?[ -]?[A-Z]{1,3}[ -]?[0-9]{4}$", re.IGNORECASE)

# Hinglish and Indian Colloquial Distress Indicators
HINGLISH_PANIC_KEYWORDS = [
    "help", "sos", "danger", "attack", "followed", "scared", "kidnap", "emergency", "call police",
    "bachao", "madad", "madad karo", "police bulao", "chhed", "chhed rahe", "help karo", "dar lag raha",
    "koi peecha kar raha", "bhaiya gaadi roko", "gaadi roko", "chhod do", "maro mat"
]

HINGLISH_COERCION_KEYWORDS = [
    "bhaiya galat rasta", "galat rasta le rahe", "galat route", "ajeeb lag raha", "gaadi me ajeeb",
    "rasta bohot sunsan", "sunsan rasta", "driver phone pe lad raha", "driver ajeeb", "gaadi tez chala raha",
    "darwaza nahi khol raha", "lock laga diya", "gaadi nahi rok raha", "wrong turn", "taking another route",
    "won't let me out", "acting strange", "can't talk"
]


class GeminiContextEngine:
    """Intelligent context-aware guardian engine powered by Gemini AI tailored for Indian commuter safety."""

    def __init__(self):
        self.api_key = settings.gemini_api_key
        self.model_name = settings.gemini_model_name

    def analyze_route_risk(self, request: RiskAnalysisRequest) -> RiskAnalysisResponse:
        """Analyze travel risk using Gemini context engine with heuristic fallback.
        
        Evaluates mode, route characteristics, time of day, and environmental vulnerabilities for Indian cities.
        """
        # If API key is available and client initialized, call Gemini
        if self.api_key and GEMINI_SDK_AVAILABLE:
            try:
                prompt = (
                    f"You are 'Aegis Guardian India', an elite personal safety AI specialized in Indian urban commuter security.\n"
                    f"Analyze this route in India:\n"
                    f"- Origin: {request.origin_name}\n"
                    f"- Destination: {request.destination_name}\n"
                    f"- Transport Mode: {request.transport_mode.value}\n"
                    f"- Time: {request.current_time_str or 'Night/Current IST'}\n"
                    f"- Context / Concerns: {request.neighborhood_context or 'Standard Indian urban transit'}\n\n"
                    f"Include advice regarding ERSS 112, Delhi/City Metro CISF posts, or well-lit fuel stations.\n"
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
                        key_vulnerabilities=parsed.get("key_vulnerabilities", ["Isolated stretch along route"]),
                        safe_recommendations=parsed.get("safe_recommendations", ["Keep 112 ERSS speed dial ready", "Share live link on WhatsApp"]),
                        recommended_check_in_frequency_minutes=int(parsed.get("recommended_check_in_frequency_minutes", 10)),
                        persona_guardian_message=parsed.get("persona_guardian_message", "Aegis Guardian India active. Monitoring your transit across the corridor."),
                        is_fallback_response=False
                    )
            except Exception as e:
                logger.warning(f"Gemini API call failed, switching to deterministic heuristic: {e}")

        # Deterministic Heuristic Fallback Engine
        return self._heuristic_route_risk(request)

    def classify_distress_message(self, request: DistressCheckRequest) -> DistressCheckResponse:
        """Evaluate chat or status updates for silent distress, coercion, safewords, or Hinglish phrases."""
        text_lower = request.user_message.strip().lower()

        # 1. Check for custom safeword match (including cultural safewords)
        if request.custom_safe_word and request.custom_safe_word.strip().lower() in text_lower:
            return DistressCheckResponse(
                distress_detected=True,
                confidence_score=0.99,
                classification_category="CODED_SAFEWORD",
                extracted_urgency="CRITICAL",
                suggested_silent_action="SILENT_SOS_TRIGGERED",
                ai_guardian_reply="Understood. Aegis Guardian India is holding a vigilant watch on your route.",
                is_fallback_response=False
            )

        # 2. Check deterministic heuristic rules (immediate priority for safety keywords)
        heuristic_res = self._heuristic_distress_check(request)
        if heuristic_res.distress_detected:
            return heuristic_res

        # 3. If no explicit keyword matched, leverage Gemini NLP with Hinglish context
        if self.api_key and GEMINI_SDK_AVAILABLE:
            try:
                prompt = (
                    f"You are the silent distress classifier for AegisNet AI (India).\n"
                    f"Analyze this message from an Indian commuter: \"{request.user_message}\"\n"
                    f"Journey context: {request.journey_context or 'Traveling in India'}\n\n"
                    f"Detect distress, coercion under duress, or subtle panic in English, Hindi, or Hinglish "
                    f"(e.g. 'bhaiya galat rasta le rahe hain', 'dar lag raha hai', 'driver ajeeb hai').\n"
                    f"Return ONLY valid JSON:\n"
                    f"{{\n"
                    f'  "distress_detected": true|false,\n'
                    f'  "confidence_score": <float 0.0-1.0>,\n'
                    f'  "classification_category": "SAFE"|"COERCION_UNDER_DURESS"|"CODED_SAFEWORD"|"EXPLICIT_PANIC",\n'
                    f'  "extracted_urgency": "LOW"|"MEDIUM"|"HIGH"|"CRITICAL",\n'
                    f'  "suggested_silent_action": "NONE"|"MONITOR_CLOSELY"|"TRIGGER_STEALTH_ALERT",\n'
                    f'  "ai_guardian_reply": "calm, reassuring response in natural Hinglish/English"\n'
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
                        ai_guardian_reply=parsed.get("ai_guardian_reply", "Main aapke saath hoon. Surakshit rahiye aur bataye agar koi pareshani ho."),
                        is_fallback_response=False
                    )
            except Exception as e:
                logger.warning(f"Gemini distress check failed: {e}")

        return heuristic_res

    def verify_transport_details(self, request: TransportVerifyRequest) -> TransportVerifyResponse:
        """Cross-examine Indian vehicle details (Auto/Cab/Bus) and validate registration regex."""
        plate = (request.license_plate or "").strip().upper()
        driver = (request.driver_name or "").strip()
        model = (request.vehicle_model or "").strip()
        color = (request.vehicle_color or "").strip()
        service = (request.booking_service_name or "Auto / Ola / Uber / DTC").strip()

        token = f"IND-VRF-{abs(hash(f'{plate}_{driver}_{model}')) % 1000000:06d}"

        # Indian License Plate Regex check
        is_valid_indian_plate = bool(INDIAN_VEHICLE_PLATE_REGEX.match(plate)) if plate else False

        # If API key is available, use Gemini for Indian vehicle safety profiling
        if self.api_key and GEMINI_SDK_AVAILABLE:
            try:
                prompt = (
                    f"Analyze Indian transport verification for a commuter:\n"
                    f"- Service / Transit: {service}\n"
                    f"- Driver Name / Badge: {driver}\n"
                    f"- License Plate: {plate} (Valid Indian Format: {is_valid_indian_plate})\n"
                    f"- Vehicle Model: {color} {model}\n\n"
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
                        verification_status=parsed.get("verification_status", "VERIFIED" if is_valid_indian_plate else "CAUTION_SUSPICIOUS"),
                        risk_level=RiskLevel(parsed.get("risk_level", "LOW" if is_valid_indian_plate else "MEDIUM")),
                        safety_checklist=parsed.get("safety_checklist", [
                            "Match vehicle number with booking app or yellow commercial plate",
                            "Verify driver photo & display badge inside auto/cab",
                            "Ensure child lock is disabled on rear doors",
                            "Keep emergency 112 speed-dial accessible"
                        ]),
                        tamper_proof_token=token,
                        guardian_advice=parsed.get("guardian_advice", f"Vehicle profile logged under Indian Safety Protocol. Token {token}"),
                        is_fallback_response=False
                    )
            except Exception as e:
                logger.warning(f"Gemini transport verification failed: {e}")

        # Deterministic Heuristic Fallback for Indian Vehicle verification
        status = "VERIFIED" if (is_valid_indian_plate and driver) else ("CAUTION_SUSPICIOUS" if plate and not is_valid_indian_plate else "VERIFIED" if driver or plate else "UNKNOWN")
        risk = RiskLevel.LOW if status == "VERIFIED" else RiskLevel.MEDIUM

        return TransportVerifyResponse(
            verification_status=status,
            risk_level=risk,
            safety_checklist=[
                "Verify registration plate matches RTO standard format (e.g. DL/HR/MH/KA/UP).",
                "Ask 'Kiski booking hai?' — do not volunteer your name first.",
                "Check that rear doors can be opened from inside (child lock disabled).",
                "Share live AegisNet WhatsApp tracking link with your emergency contacts."
            ],
            tamper_proof_token=token,
            guardian_advice=(
                f"Vehicle {color} {model} ({plate or 'Unregistered'}) recorded with token {token}. "
                f"For emergencies in India, dial 112 (ERSS) or 1091 (Women Safety)."
            ),
            is_fallback_response=True
        )

    # --- Heuristic Fallback Methods ---

    def _heuristic_route_risk(self, request: RiskAnalysisRequest) -> RiskAnalysisResponse:
        """Rule-based risk evaluator for Indian urban commuter routes."""
        score = 25
        vulns = []
        recs = [
            "Keep phone battery above 20% and location services enabled.",
            "Stay along well-lit main corridors (e.g. Ring Road, Metro corridors).",
            "Emergency dialer 112 & 1091 active on speed dial."
        ]

        if request.transport_mode in (TransportMode.WALKING, "WALKING"):
            score += 25
            vulns.append("Pedestrian vulnerability in dimly-lit alleyways / underpasses")
            recs.append("Avoid wearing both earphones while walking.")
        elif request.transport_mode in (TransportMode.AUTO_RICKSHAW, "AUTO_RICKSHAW"):
            score += 15
            vulns.append("Open three-wheeler vehicle; verify meter/route navigation")
            recs.append("Check driver badge on dashboard and keep GPS tracking on.")
        elif request.transport_mode in (TransportMode.CAB_OLA_UBER, TransportMode.CAB_RIDESHARE, "CAB_OLA_UBER", "CAB_RIDESHARE"):
            score += 10
            vulns.append("Third-party rideshare transit; check rear child lock")
            recs.append("Verify number plate against Ola/Uber app before boarding.")

        # Check neighborhood context strings for Indian colloquial terms
        ctx = (request.neighborhood_context or "").lower()
        if any(w in ctx for w in ["dark", "night", "rain", "isolated", "alone", "sketchy", "unsafe", "sunsan", "andhera", "sunsaan", "khali rasta"]):
            score += 30
            vulns.append("Adverse environmental / isolated area condition flagged")
            recs.append("Share active WhatsApp SOS beacon immediately with primary contact.")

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
            key_vulnerabilities=vulns or ["Standard urban transit risks in metropolitan corridor"],
            safe_recommendations=recs,
            recommended_check_in_frequency_minutes=interval,
            persona_guardian_message=(
                f"Aegis Guardian India active. Assessed route from {request.origin_name} "
                f"to {request.destination_name}. Risk is rated {level.value}. ERSS 112 safety net engaged."
            ),
            is_fallback_response=True
        )

    def _heuristic_distress_check(self, request: DistressCheckRequest) -> DistressCheckResponse:
        """Rule-based distress and panic NLP classifier supporting English and Hinglish."""
        text = request.user_message.lower()

        # Check explicit panic keywords
        if any(w in text for w in HINGLISH_PANIC_KEYWORDS):
            return DistressCheckResponse(
                distress_detected=True,
                confidence_score=0.95,
                classification_category="EXPLICIT_PANIC",
                extracted_urgency="CRITICAL",
                suggested_silent_action="TRIGGER_STEALTH_ALERT",
                ai_guardian_reply="Emergency alert triggered. Stay calm. 112 ERSS beacon transmitted with your live GPS.",
                is_fallback_response=True
            )

        # Check coercion and duress in Hinglish
        if any(w in text for w in HINGLISH_COERCION_KEYWORDS):
            return DistressCheckResponse(
                distress_detected=True,
                confidence_score=0.88,
                classification_category="COERCION_UNDER_DURESS",
                extracted_urgency="HIGH",
                suggested_silent_action="MONITOR_CLOSELY",
                ai_guardian_reply="Note logged. Check-in interval tightened to 3 minutes. Surakshit rahiye.",
                is_fallback_response=True
            )

        return DistressCheckResponse(
            distress_detected=False,
            confidence_score=0.10,
            classification_category="SAFE",
            extracted_urgency="LOW",
            suggested_silent_action="NONE",
            ai_guardian_reply="Understood. Sab theek hai. Aegis Guardian India is actively monitoring your transit.",
            is_fallback_response=True
        )

    # --- Internal Helpers ---

    def _call_gemini_model(self, prompt: str) -> str:
        """Execute model call across available SDK client formats with caching & quota bounding."""
        global _gemini_client, _query_cache
        
        cache_key = prompt.strip()
        if cache_key in _query_cache:
            return _query_cache[cache_key]

        res_text = ""
        if _gemini_client is not None:
            # Modern google-genai client with Free Tier generation config
            try:
                from google.genai import types
                config = types.GenerateContentConfig(
                    max_output_tokens=350,
                    temperature=0.2
                )
                response = _gemini_client.models.generate_content(
                    model=self.model_name,
                    contents=prompt,
                    config=config
                )
                res_text = response.text or ""
            except Exception:
                response = _gemini_client.models.generate_content(
                    model=self.model_name,
                    contents=prompt
                )
                res_text = response.text or ""
        else:
            # Legacy google-generativeai client with token limit
            import google.generativeai as legacy_genai
            model = legacy_genai.GenerativeModel(
                self.model_name,
                generation_config=legacy_genai.types.GenerationConfig(
                    max_output_tokens=350,
                    temperature=0.2
                )
            )
            response = model.generate_content(prompt)
            res_text = response.text or ""

        # Limit cache size to 250 entries to conserve memory
        if len(_query_cache) >= 250:
            _query_cache.pop(next(iter(_query_cache)))
        _query_cache[cache_key] = res_text
        return res_text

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
