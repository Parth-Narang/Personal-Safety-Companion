"""Community Hazard & Safe Haven Spatial Indexing Service.

Implements an efficient spatial hash grid for O(1) nearby hazard lookups
without requiring heavy GIS database dependencies.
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
    """Spatial hash map for fast radius queries of hazards and safe havens."""

    def __init__(self, grid_size_deg: float = 0.05):
        # Grid cell resolution (~5.5 km per cell)
        self.grid_size_deg = grid_size_deg
        # Hash table: (grid_lat, grid_lon) -> List[HazardResponse]
        self._spatial_grid: Dict[Tuple[int, int], List[HazardResponse]] = {}
        self._all_hazards: Dict[str, HazardResponse] = {}

        # Seed with initial common safe havens & community hazard reports
        self._seed_default_locations()

    def _to_grid_key(self, lat: float, lon: float) -> Tuple[int, int]:
        """Convert latitude and longitude to grid cell coordinates.
        
        Time Complexity: O(1)
        """
        grid_lat = int(math.floor(lat / self.grid_size_deg))
        grid_lon = int(math.floor(lon / self.grid_size_deg))
        return (grid_lat, grid_lon)

    def report_hazard(self, request: HazardReportRequest) -> HazardResponse:
        """Add a new citizen hazard report or safe haven into the spatial index.
        
        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        hazard_id = f"hz_{uuid.uuid4().hex[:10]}"
        hazard = HazardResponse(
            hazard_id=hazard_id,
            hazard_type=request.hazard_type,
            latitude=request.latitude,
            longitude=request.longitude,
            description=request.description,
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
        """Find all active hazards within radius_km using spatial hash bucket search.
        
        Time Complexity: O(B + K) where B is bounded neighborhood buckets and K is hazards in cells
        Space Complexity: O(K)
        """
        center_coord = GPSCoordinate(latitude=query.latitude, longitude=query.longitude)
        
        # Calculate cell search radius in degrees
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

        # Iterate over adjacent grid buckets
        for glat in range(min_grid_lat, max_grid_lat + 1):
            for glon in range(min_grid_lon, max_grid_lon + 1):
                bucket = self._spatial_grid.get((glat, glon), [])
                for h in bucket:
                    if not h.active:
                        continue
                    h_coord = GPSCoordinate(latitude=h.latitude, longitude=h.longitude)
                    dist_km = calculate_haversine_distance_km(center_coord, h_coord)
                    if dist_km <= query.radius_km:
                        results.append(h)

        return results

    def list_all(self) -> List[HazardResponse]:
        """List all registered hazards and safe havens."""
        return list(self._all_hazards.values())

    def _seed_default_locations(self):
        """Seed sample safe havens and caution zones for immediate demo usability."""
        sample_data = [
            (HazardType.SAFE_HAVEN, 28.6139, 77.2090, "Central Metro Police Safe Station (24/7 Verified)"),
            (HazardType.SAFE_HAVEN, 37.7749, -122.4194, "City Central Hospital 24/7 Emergency Wing"),
            (HazardType.POOR_LIGHTING, 37.7800, -122.4150, "Underpass construction with defective streetlights"),
            (HazardType.SAFE_HAVEN, 40.7128, -74.0060, "24-Hour Well-lit Pharmacy Safe Spot"),
            (HazardType.ISOLATED_AREA, 40.7200, -73.9900, "Industrial stretch with low pedestrian traffic after 9 PM")
        ]
        for h_type, lat, lon, desc in sample_data:
            self.report_hazard(HazardReportRequest(
                hazard_type=h_type,
                latitude=lat,
                longitude=lon,
                description=desc,
                reported_by="Aegis Community Verified"
            ))


# Global singleton instance
hazard_service = HazardService()
