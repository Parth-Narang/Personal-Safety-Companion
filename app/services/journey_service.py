"""Journey Tracker Service.

Implements high-performance coordinate tracking using an O(1) collections.deque
ring buffer and O(1) Haversine distance geofencing.
"""

import math
import uuid
from collections import deque
from datetime import datetime, timedelta, timezone
from typing import Dict, Optional, List, Tuple

from app.config import settings
from app.models.schemas import (
    JourneyCreateRequest,
    JourneyResponse,
    JourneyStatus,
    EscalationState,
    BreadcrumbEntry,
    GPSCoordinate,
    CheckInRequest,
    LocationUpdateRequest
)


def calculate_haversine_distance_km(coord1: GPSCoordinate, coord2: GPSCoordinate) -> float:
    """Calculate the great circle distance between two points on earth in kilometers.
    
    Time Complexity: O(1)
    Space Complexity: O(1)
    
    Args:
        coord1: Starting GPS coordinate (lat, lon)
        coord2: Ending GPS coordinate (lat, lon)
        
    Returns:
        Distance in kilometers
    """
    # Earth radius in kilometers
    r = 6371.0

    lat1_rad = math.radians(coord1.latitude)
    lon1_rad = math.radians(coord1.longitude)
    lat2_rad = math.radians(coord2.latitude)
    lon2_rad = math.radians(coord2.longitude)

    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad

    # Haversine formula
    a = math.sin(dlat / 2.0) ** 2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2.0) ** 2
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))

    return r * c


class JourneyRecord:
    """In-memory domain model for an active journey."""

    def __init__(self, request: JourneyCreateRequest, journey_id: str):
        self.journey_id: str = journey_id
        self.user_id: str = request.user_id
        self.origin_name: str = request.origin_name
        self.origin_coords: GPSCoordinate = request.origin_coords
        self.destination_name: str = request.destination_name
        self.destination_coords: GPSCoordinate = request.destination_coords
        self.transport_mode = request.transport_mode
        self.transport_details = request.transport_details
        self.check_in_interval_minutes: int = request.check_in_interval_minutes
        self.custom_safe_word: Optional[str] = request.custom_safe_word
        self.emergency_contacts = request.emergency_contacts

        self.status: JourneyStatus = JourneyStatus.ACTIVE
        self.escalation_state: EscalationState = EscalationState.ACTIVE_SAFE
        now = datetime.now(timezone.utc)
        self.created_at: datetime = now
        self.last_check_in_at: datetime = now
        self.next_check_in_due_at: datetime = self.created_at + timedelta(minutes=self.check_in_interval_minutes)
        self.grace_period_expires_at: Optional[datetime] = None

        # O(1) bounded ring buffer for GPS coordinates to prevent unbounded memory growth
        self.breadcrumbs: deque[BreadcrumbEntry] = deque(maxlen=settings.max_breadcrumbs_ring_buffer)

        # Seed initial breadcrumb
        self.breadcrumbs.append(BreadcrumbEntry(
            latitude=request.origin_coords.latitude,
            longitude=request.origin_coords.longitude,
            timestamp=self.created_at
        ))


class JourneyService:
    """Singleton service managing in-flight journeys and real-time breadcrumbs."""

    def __init__(self):
        # In-memory dictionary for O(1) journey lookups
        self._journeys: Dict[str, JourneyRecord] = {}

    def create_journey(self, request: JourneyCreateRequest) -> JourneyResponse:
        """Initialize a new monitored journey and setup initial timer checkpoints.
        
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        journey_id = f"jrn_{uuid.uuid4().hex[:12]}"
        record = JourneyRecord(request, journey_id)
        self._journeys[journey_id] = record
        return self._to_response(record)

    def get_journey(self, journey_id: str) -> Optional[JourneyResponse]:
        """Retrieve journey status by ID.
        
        Time Complexity: O(1)
        """
        record = self._journeys.get(journey_id)
        if not record:
            return None
        return self._to_response(record)

    def get_raw_journey(self, journey_id: str) -> Optional[JourneyRecord]:
        """Get direct reference to internal domain record."""
        return self._journeys.get(journey_id)

    def update_location(self, request: LocationUpdateRequest) -> Optional[JourneyResponse]:
        """Append a new location to the O(1) ring buffer and evaluate geofence proximity.
        
        Time Complexity: O(1)
        """
        record = self._journeys.get(request.journey_id)
        if not record or record.status != JourneyStatus.ACTIVE:
            return None

        # Append to ring buffer (automatically drops oldest if capacity exceeded in O(1))
        entry = BreadcrumbEntry(
            latitude=request.coordinate.latitude,
            longitude=request.coordinate.longitude,
            timestamp=datetime.now(timezone.utc),
            speed_kmh=request.speed_kmh,
            battery_level_percent=request.battery_level_percent
        )
        record.breadcrumbs.append(entry)

        # Evaluate geofence arrival
        dist_to_dest = calculate_haversine_distance_km(request.coordinate, record.destination_coords)
        if dist_to_dest <= settings.arrival_geofence_threshold_km:
            record.status = JourneyStatus.COMPLETED
            record.escalation_state = EscalationState.RESOLVED

        return self._to_response(record)

    def record_check_in(self, request: CheckInRequest) -> Optional[JourneyResponse]:
        """Reset check-in countdown timer and return state to ACTIVE_SAFE.
        
        Time Complexity: O(1)
        """
        record = self._journeys.get(request.journey_id)
        if not record or record.status != JourneyStatus.ACTIVE:
            return None

        now = datetime.now(timezone.utc)
        record.last_check_in_at = now
        record.next_check_in_due_at = now + timedelta(minutes=record.check_in_interval_minutes)
        record.grace_period_expires_at = None
        record.escalation_state = EscalationState.ACTIVE_SAFE

        return self._to_response(record)

    def complete_journey(self, journey_id: str) -> Optional[JourneyResponse]:
        """Gracefully complete journey upon safe arrival confirmation.
        
        Time Complexity: O(1)
        """
        record = self._journeys.get(journey_id)
        if not record:
            return None
        record.status = JourneyStatus.COMPLETED
        record.escalation_state = EscalationState.RESOLVED
        return self._to_response(record)

    def get_breadcrumbs(self, journey_id: str) -> List[BreadcrumbEntry]:
        """Retrieve recent breadcrumb list for rendering track.
        
        Time Complexity: O(K) where K is capped at max_breadcrumbs_ring_buffer (bounded constant)
        """
        record = self._journeys.get(journey_id)
        if not record:
            return []
        return list(record.breadcrumbs)

    def list_active_journeys(self) -> List[JourneyRecord]:
        """Return all currently active journeys for state machine evaluation."""
        return [j for j in self._journeys.values() if j.status == JourneyStatus.ACTIVE]

    def _to_response(self, record: JourneyRecord) -> JourneyResponse:
        """Helper to transform internal record to external Pydantic response."""
        latest_coord = None
        dist_km = None
        is_arrived = False

        if record.breadcrumbs:
            last_entry = record.breadcrumbs[-1]
            latest_coord = GPSCoordinate(
                latitude=last_entry.latitude,
                longitude=last_entry.longitude
            )
            dist_km = calculate_haversine_distance_km(latest_coord, record.destination_coords)
            is_arrived = dist_km <= settings.arrival_geofence_threshold_km

        return JourneyResponse(
            journey_id=record.journey_id,
            user_id=record.user_id,
            status=record.status,
            escalation_state=record.escalation_state,
            origin_name=record.origin_name,
            destination_name=record.destination_name,
            transport_mode=record.transport_mode,
            transport_details=record.transport_details,
            created_at=record.created_at,
            last_check_in_at=record.last_check_in_at,
            next_check_in_due_at=record.next_check_in_due_at,
            grace_period_expires_at=record.grace_period_expires_at,
            breadcrumbs_count=len(record.breadcrumbs),
            latest_coordinate=latest_coord,
            distance_to_destination_km=round(dist_km, 3) if dist_km is not None else None,
            is_arrived=is_arrived
        )


# Global singleton instance
journey_service = JourneyService()
