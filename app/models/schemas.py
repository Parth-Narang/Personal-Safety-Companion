"""Pydantic schemas and domain models for AegisNet AI.

Adheres strictly to Single Responsibility Principle, type safety, and input sanitization.
"""

from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator
from datetime import datetime, timezone


class JourneyStatus(str, Enum):
    """Lifecycle status of a journey."""
    NOT_STARTED = "NOT_STARTED"
    ACTIVE = "ACTIVE"
    COMPLETED = "COMPLETED"
    ESCALATED = "ESCALATED"
    CANCELLED = "CANCELLED"


class EscalationState(str, Enum):
    """Deterministic states of the Unresponsive Escalation State Machine."""
    IDLE = "IDLE"
    ACTIVE_SAFE = "ACTIVE_SAFE"
    CHECK_IN_DUE = "CHECK_IN_DUE"
    GRACE_PERIOD = "GRACE_PERIOD"
    ESCALATED_SOS = "ESCALATED_SOS"
    RESOLVED = "RESOLVED"


class TransportMode(str, Enum):
    """Modes of transportation for safety context including Indian transit."""
    AUTO_RICKSHAW = "AUTO_RICKSHAW"
    CAB_OLA_UBER = "CAB_OLA_UBER"
    CAB_RIDESHARE = "CAB_RIDESHARE"
    METRO_TRANSIT = "METRO_TRANSIT"
    BUS_DTC_STATE = "BUS_DTC_STATE"
    PUBLIC_TRANSIT = "PUBLIC_TRANSIT"
    BIKE_RAPIDO = "BIKE_RAPIDO"
    WALKING = "WALKING"
    SOLO_DRIVE = "SOLO_DRIVE"
    CYCLING = "CYCLING"


class RiskLevel(str, Enum):
    """Evaluated environmental/journey risk levels."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class HazardType(str, Enum):
    """Community-reported hazard classifications."""
    POOR_LIGHTING = "POOR_LIGHTING"
    SUSPICIOUS_ACTIVITY = "SUSPICIOUS_ACTIVITY"
    ISOLATED_AREA = "ISOLATED_AREA"
    ROADBLOCK = "ROADBLOCK"
    SAFE_HAVEN = "SAFE_HAVEN"


# --- Geolocation & Breadcrumb Models ---

class GPSCoordinate(BaseModel):
    """Geographical coordinate with precision validation."""
    latitude: float = Field(..., ge=-90.0, le=90.0, description="Latitude in decimal degrees")
    longitude: float = Field(..., ge=-180.0, le=180.0, description="Longitude in decimal degrees")
    accuracy_meters: Optional[float] = Field(default=None, ge=0.0, description="GPS sensor accuracy radius in meters")


class BreadcrumbEntry(BaseModel):
    """Historical coordinate recorded along the user's route."""
    latitude: float
    longitude: float
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    speed_kmh: Optional[float] = Field(default=None, ge=0.0)
    battery_level_percent: Optional[int] = Field(default=None, ge=0, le=100)


# --- Journey Request & Response Models ---

class EmergencyContact(BaseModel):
    """Designated emergency contact or authority helpline."""
    name: str = Field(..., min_length=1, max_length=100)
    phone: str = Field(..., min_length=3, max_length=20)
    relation: Optional[str] = Field(default="Family/Friend", max_length=50)


class JourneyCreateRequest(BaseModel):
    """Request payload to initiate a monitored journey."""
    user_id: str = Field(default="user_default", min_length=1, max_length=64)
    origin_name: str = Field(..., min_length=1, max_length=200)
    origin_coords: GPSCoordinate
    destination_name: str = Field(..., min_length=1, max_length=200)
    destination_coords: GPSCoordinate
    transport_mode: TransportMode = Field(default=TransportMode.CAB_RIDESHARE)
    transport_details: Optional[str] = Field(default=None, max_length=200, description="e.g. Uber White Prius Plate #4ABC123")
    estimated_duration_minutes: int = Field(default=20, ge=1, le=720)
    check_in_interval_minutes: int = Field(default=15, ge=1, le=120)
    custom_safe_word: Optional[str] = Field(default=None, max_length=50, description="Coded phrase triggering stealth alert")
    emergency_contacts: List[EmergencyContact] = Field(default_factory=list)


class LocationUpdateRequest(BaseModel):
    """Payload sent by device to update real-time position."""
    journey_id: str = Field(..., min_length=1)
    coordinate: GPSCoordinate
    speed_kmh: Optional[float] = Field(default=None, ge=0.0)
    battery_level_percent: Optional[int] = Field(default=None, ge=0, le=100)


class CheckInRequest(BaseModel):
    """Payload to confirm user safety upon prompt."""
    journey_id: str = Field(..., min_length=1)
    note: Optional[str] = Field(default=None, max_length=250)


class JourneyResponse(BaseModel):
    """Complete snapshot of journey status and state machine."""
    journey_id: str
    user_id: str
    status: JourneyStatus
    escalation_state: EscalationState
    origin_name: str
    destination_name: str
    transport_mode: TransportMode
    transport_details: Optional[str]
    created_at: datetime
    last_check_in_at: datetime
    next_check_in_due_at: datetime
    grace_period_expires_at: Optional[datetime]
    breadcrumbs_count: int
    latest_coordinate: Optional[GPSCoordinate]
    distance_to_destination_km: Optional[float]
    is_arrived: bool


# --- SOS & Dispatch Models ---

class SOSAlertRequest(BaseModel):
    """Manual or automated SOS trigger payload."""
    journey_id: Optional[str] = None
    user_id: str = Field(default="user_default")
    trigger_type: str = Field(default="MANUAL_PANIC", description="MANUAL_PANIC | UNRESPONSIVE_TIMER | SILENT_DISTRESS")
    current_coords: Optional[GPSCoordinate] = None
    distress_note: Optional[str] = Field(default=None, max_length=500)
    battery_level_percent: Optional[int] = Field(default=None, ge=0, le=100)


class SOSAlertResponse(BaseModel):
    """SOS dispatch confirmation and audit log with Indian ERSS 112 integration."""
    alert_id: str
    journey_id: Optional[str]
    trigger_type: str
    dispatched_at: datetime
    recipients_notified: List[str]
    last_known_location: Optional[GPSCoordinate]
    escalation_level: str
    instructions_for_responder: str
    national_emergency_helpline_112: str = Field(default="Active 112 ERSS Response Feed")
    women_helpline_1091: str = Field(default="1091 (National Women Safety)")
    whatsapp_sos_payload: Optional[str] = None


# --- Gemini AI Integration Models ---

class RiskAnalysisRequest(BaseModel):
    """Input payload for Gemini environmental and route risk analysis."""
    origin_name: str
    destination_name: str
    transport_mode: TransportMode
    current_time_str: Optional[str] = Field(default=None, description="e.g. 11:45 PM")
    neighborhood_context: Optional[str] = Field(default=None, description="Any specific concerns, e.g. dark alleyways, rain")


class RiskAnalysisResponse(BaseModel):
    """Gemini-evaluated risk profile with actionable guardian advice."""
    risk_level: RiskLevel
    risk_score_percent: int = Field(ge=0, le=100)
    key_vulnerabilities: List[str]
    safe_recommendations: List[str]
    recommended_check_in_frequency_minutes: int
    persona_guardian_message: str
    is_fallback_response: bool = False


class DistressCheckRequest(BaseModel):
    """Text sent to Gemini NLP classifier for distress/coercion detection."""
    user_message: str = Field(..., min_length=1, max_length=1000)
    journey_context: Optional[str] = Field(default=None)
    custom_safe_word: Optional[str] = Field(default=None)


class DistressCheckResponse(BaseModel):
    """Classification result from the silent distress engine."""
    distress_detected: bool
    confidence_score: float = Field(ge=0.0, le=1.0)
    classification_category: str = Field(description="SAFE | COERCION_UNDER_DURESS | CODED_SAFEWORD | EXPLICIT_PANIC")
    extracted_urgency: str = Field(description="LOW | MEDIUM | HIGH | CRITICAL")
    suggested_silent_action: str
    ai_guardian_reply: str
    is_fallback_response: bool = False


class TransportVerifyRequest(BaseModel):
    """Vehicle/Driver verification details for threat profiling."""
    driver_name: Optional[str] = Field(default=None, max_length=100)
    license_plate: Optional[str] = Field(default=None, max_length=20)
    vehicle_model: Optional[str] = Field(default=None, max_length=100)
    vehicle_color: Optional[str] = Field(default=None, max_length=50)
    booking_service_name: Optional[str] = Field(default="Uber/Lyft/Taxi", max_length=50)


class TransportVerifyResponse(BaseModel):
    """Verification results and safety checklist."""
    verification_status: str = Field(description="VERIFIED | CAUTION_SUSPICIOUS | UNKNOWN")
    risk_level: RiskLevel
    safety_checklist: List[str]
    tamper_proof_token: str
    guardian_advice: str
    is_fallback_response: bool = False


# --- Community Hazard Models ---

class HazardReportRequest(BaseModel):
    """Citizen or commuter reported safety hazard or verified safe haven."""
    hazard_type: HazardType
    category: Optional[str] = Field(default="SAFE_HAVEN", description="POLICE | HOSPITAL | PHARMACY | METRO_SECURITY | FUEL_STATION | HAZARD")
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    description: str = Field(..., min_length=3, max_length=300)
    phone: Optional[str] = Field(default="112", max_length=30)
    operating_hours: Optional[str] = Field(default="Open 24/7", max_length=100)
    address: Optional[str] = Field(default=None, max_length=250)
    reported_by: str = Field(default="Anonymous Citizen")


class HazardResponse(BaseModel):
    """Hazard and emergency safe haven entry with spatial metadata."""
    hazard_id: str
    hazard_type: HazardType
    category: Optional[str] = "SAFE_HAVEN"
    latitude: float
    longitude: float
    description: str
    phone: Optional[str] = "112"
    operating_hours: Optional[str] = "Open 24/7"
    address: Optional[str] = None
    distance_km: Optional[float] = None
    reported_at: datetime
    active: bool


class HazardNearbyQuery(BaseModel):
    """Spatial radius query for hazards."""
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    radius_km: float = Field(default=3.0, ge=0.1, le=50.0)
