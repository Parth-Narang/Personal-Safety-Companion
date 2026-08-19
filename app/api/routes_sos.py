"""Emergency SOS and Dispatch API endpoints."""

from typing import List
from fastapi import APIRouter, HTTPException, status

from app.models.schemas import (
    SOSAlertRequest,
    SOSAlertResponse
)
from app.services.journey_service import journey_service
from app.services.sos_service import sos_service

router = APIRouter(prefix="/api/sos", tags=["SOS Emergency Dispatch"])


@router.post("/panic", response_model=SOSAlertResponse, status_code=status.HTTP_201_CREATED)
def trigger_manual_panic(request: SOSAlertRequest) -> SOSAlertResponse:
    """Trigger an instant SOS emergency alert across designated contacts and response channels."""
    contacts = None
    last_known_coord = None

    if request.journey_id:
        record = journey_service.get_raw_journey(request.journey_id)
        if record:
            contacts = record.emergency_contacts
            if record.breadcrumbs:
                from app.models.schemas import GPSCoordinate
                last_b = record.breadcrumbs[-1]
                last_known_coord = GPSCoordinate(latitude=last_b.latitude, longitude=last_b.longitude)

    return sos_service.dispatch_alert(
        request=request,
        contacts=contacts,
        last_known_coord=last_known_coord
    )


@router.get("/alerts", response_model=List[SOSAlertResponse])
def list_dispatched_alerts(limit: int = 20) -> List[SOSAlertResponse]:
    """Retrieve audit log of recent emergency alert dispatches."""
    return sos_service.list_recent_alerts(limit=limit)


@router.get("/alerts/{alert_id}", response_model=SOSAlertResponse)
def get_alert_detail(alert_id: str) -> SOSAlertResponse:
    """Retrieve details for a specific alert dispatch by ID."""
    alert = sos_service.get_alert(alert_id)
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Alert with ID '{alert_id}' not found."
        )
    return alert
