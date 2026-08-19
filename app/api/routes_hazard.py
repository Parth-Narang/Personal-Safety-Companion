"""Community Hazard and Safe Haven map endpoints."""

from typing import List
from fastapi import APIRouter, status

from app.models.schemas import (
    HazardReportRequest,
    HazardResponse,
    HazardNearbyQuery
)
from app.services.hazard_service import hazard_service

router = APIRouter(prefix="/api/hazards", tags=["Community Hazard Map"])


@router.post("/report", response_model=HazardResponse, status_code=status.HTTP_201_CREATED)
def report_community_hazard(request: HazardReportRequest) -> HazardResponse:
    """Submit a localized safety hazard or 24/7 safe haven to the community spatial grid."""
    return hazard_service.report_hazard(request)


@router.post("/nearby", response_model=List[HazardResponse])
def get_nearby_hazards(query: HazardNearbyQuery) -> List[HazardResponse]:
    """Retrieve all hazards and safe havens within a radial distance (km) in O(1) grid buckets."""
    return hazard_service.find_nearby_hazards(query)


@router.get("", response_model=List[HazardResponse])
def list_all_hazards() -> List[HazardResponse]:
    """Retrieve all active community hazard reports and safe havens."""
    return hazard_service.list_all()
