"""Community Hazard & Incident Spatial Indexing Service.

Provides spatial hash indexing for genuine citizen-reported incidents,
route hazards (poor lighting, road blockages, isolated corridors),
and coordinate validation for emergency routing.
"""

import math
import uuid
from datetime import datetime, timezone
from typing import Dict, List, Tuple

from app.models.schemas import (
    HazardType,
    HazardReportRequest,
    HazardResponse,
    HazardNearbyQuery,
    GPSCoordinate
)
from app.services.journey_service import calculate_haversine_distance_km


class HazardService:
    """Spatial hash map for verified citizen-reported incidents and hazard warnings."""

    def __init__(self, grid_size_deg: float = 0.05):
        # Grid cell resolution (~5.5 km per cell)
        self.grid_size_deg = grid_size_deg
        # Hash table: (grid_lat, grid_lon) -> List[HazardResponse]
        self._spatial_grid: Dict[Tuple[int, int], List[HazardResponse]] = {}
        self._all_hazards: Dict[str, HazardResponse] = {}

    def _to_grid_key(self, lat: float, lon: float) -> Tuple[int, int]:
        """Convert latitude and longitude to grid cell coordinates.
        
        Time Complexity: O(1)
        """
        grid_lat = int(math.floor(lat / self.grid_size_deg))
        grid_lon = int(math.floor(lon / self.grid_size_deg))
        return (grid_lat, grid_lon)

    def report_hazard(self, request: HazardReportRequest) -> HazardResponse:
        """Add a new citizen hazard report or alert into the spatial index.
        
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        hazard_id = f"hz_{uuid.uuid4().hex[:10]}"
        hazard = HazardResponse(
            hazard_id=hazard_id,
            hazard_type=request.hazard_type,
            category=request.category or ("SAFE_HAVEN" if request.hazard_type == HazardType.SAFE_HAVEN else "HAZARD"),
            latitude=request.latitude,
            longitude=request.longitude,
            description=request.description,
            phone=request.phone or "112",
            operating_hours=request.operating_hours or "Open 24/7",
            address=request.address or "Civic Transit Corridor",
            reported_at=datetime.now(timezone.utc),
            active=True
        )

        # Store in master dictionary
        self._all_hazards[hazard_id] = hazard

        # Store in spatial grid bucket
        key = self._to_grid_key(request.latitude, request.longitude)
        if key not in self._spatial_grid:
            self._spatial_grid[key] = []
        self._spatial_grid[key].append(hazard)

        return hazard

    def find_nearby_hazards(self, query: HazardNearbyQuery) -> List[HazardResponse]:
        """Find active citizen-reported hazards within radius_km using spatial hash bucket search,
        calculating dynamic Haversine distance from the user's live GPS coordinates.
        
        Time Complexity: O(B + K log K)
        Space Complexity: O(K)
        """
        center_coord = GPSCoordinate(latitude=query.latitude, longitude=query.longitude)
        deg_radius = query.radius_km / 111.0
        min_lat = query.latitude - deg_radius
        max_lat = query.latitude + deg_radius
        min_lon = query.longitude - deg_radius
        max_lon = query.longitude + deg_radius

        min_grid_lat = int(math.floor(min_lat / self.grid_size_deg))
        max_grid_lat = int(math.floor(max_lat / self.grid_size_deg))
        min_grid_lon = int(math.floor(min_lon / self.grid_size_deg))
        max_grid_lon = int(math.floor(max_lon / self.grid_size_deg))

        results: List[HazardResponse] = []
        seen_ids = set()

        for glat in range(min_grid_lat, max_grid_lat + 1):
            for glon in range(min_grid_lon, max_grid_lon + 1):
                bucket = self._spatial_grid.get((glat, glon), [])
                for h in bucket:
                    if not h.active or h.hazard_id in seen_ids:
                        continue
                    seen_ids.add(h.hazard_id)
                    h_coord = GPSCoordinate(latitude=h.latitude, longitude=h.longitude)
                    dist_km = calculate_haversine_distance_km(center_coord, h_coord)
                    if dist_km <= query.radius_km:
                        h_copy = h.model_copy()
                        h_copy.distance_km = round(dist_km, 2)
                        results.append(h_copy)

        results.sort(key=lambda item: item.distance_km if item.distance_km is not None else 999.0)
        return results

    def get_nearby_hazards(self, latitude: float, longitude: float, radius_km: float = 5.0) -> List[HazardResponse]:
        """Convenience method to query nearby hazards by coordinates."""
        return self.find_nearby_hazards(HazardNearbyQuery(latitude=latitude, longitude=longitude, radius_km=radius_km))

    def list_all(self) -> List[HazardResponse]:
        """List all registered citizen hazards."""
        return list(self._all_hazards.values())


# Global singleton instance
hazard_service = HazardService()
