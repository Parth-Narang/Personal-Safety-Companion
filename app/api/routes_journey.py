"""Journey management and coordinate tracking endpoints."""

from typing import List
from fastapi import APIRouter, HTTPException, status

from app.models.schemas import (
    JourneyCreateRequest,
    JourneyResponse,
    LocationUpdateRequest,
    CheckInRequest,
    BreadcrumbEntry
)
from app.services.journey_service import journey_service
from app.services.state_machine import state_machine

router = APIRouter(prefix="/api/journey", tags=["Journey Tracking"])


@router.post("/start", response_model=JourneyResponse, status_code=status.HTTP_201_CREATED)
def start_journey(request: JourneyCreateRequest) -> JourneyResponse:
    """Initialize and start a monitored journey with active check-in schedule."""
    return journey_service.create_journey(request)


@router.get("/{journey_id}", response_model=JourneyResponse)
def get_journey_status(journey_id: str) -> JourneyResponse:
    """Retrieve current journey details, timer status, and escalation state."""
    # First evaluate state machine for up-to-date state
    record = journey_service.get_raw_journey(journey_id)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Journey with ID '{journey_id}' not found."
        )
    state_machine.evaluate_journey_state(record)
    response = journey_service.get_journey(journey_id)
    return response


@router.post("/location", response_model=JourneyResponse)
def update_user_location(request: LocationUpdateRequest) -> JourneyResponse:
    """Stream device GPS coordinate into O(1) ring buffer and evaluate geofence."""
    updated = journey_service.update_location(request)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Active journey '{request.journey_id}' not found."
        )
    return updated


@router.post("/check-in", response_model=JourneyResponse)
def record_safety_check_in(request: CheckInRequest) -> JourneyResponse:
    """Acknowledge safety prompt, reset check-in countdown, and return state to ACTIVE_SAFE."""
    updated = journey_service.record_check_in(request)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Active journey '{request.journey_id}' not found."
        )
    return updated


@router.post("/{journey_id}/complete", response_model=JourneyResponse)
def complete_journey_safe(journey_id: str) -> JourneyResponse:
    """Conclude monitored trip safely."""
    completed = journey_service.complete_journey(journey_id)
    if not completed:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Journey '{journey_id}' not found."
        )
    return completed


@router.get("/{journey_id}/breadcrumbs", response_model=List[BreadcrumbEntry])
def get_journey_breadcrumbs(journey_id: str) -> List[BreadcrumbEntry]:
    """Retrieve the recent coordinate breadcrumbs from the O(1) buffer."""
    breadcrumbs = journey_service.get_breadcrumbs(journey_id)
    return breadcrumbs


@router.post("/tick-state-machine")
def tick_state_machine():
    """Trigger background check on all active journeys (for state machine progression)."""
    results = state_machine.evaluate_all_active()
    return {"status": "ok", "evaluated_count": len(results), "evaluations": results}
