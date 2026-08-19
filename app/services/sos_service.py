"""SOS and Emergency Dispatch Service.

Handles manual panic triggers, automated unresponsiveness escalations,
and emergency notification fan-out.
"""

import uuid
from datetime import datetime, timezone
from typing import Dict, List, Optional

from app.config import settings
from app.models.schemas import (
    SOSAlertRequest,
    SOSAlertResponse,
    EmergencyContact,
    GPSCoordinate
)


class SOSService:
    """Singleton service managing SOS alerts, audit trail, and simulated dispatch."""

    def __init__(self):
        # In-memory storage for dispatched alerts
        self._alerts: Dict[str, SOSAlertResponse] = {}

    def dispatch_alert(
        self,
        request: SOSAlertRequest,
        contacts: Optional[List[EmergencyContact]] = None,
        last_known_coord: Optional[GPSCoordinate] = None
    ) -> SOSAlertResponse:
        """Execute immediate emergency escalation and notify designated contacts.
        
        Time Complexity: O(C) where C is the number of emergency contacts (typically <= 5)
        Space Complexity: O(1)
        """
        alert_id = f"sos_{uuid.uuid4().hex[:12]}"
        now = datetime.now(timezone.utc)

        resolved_coords = request.current_coords or last_known_coord

        recipients = []
        if contacts:
            for c in contacts:
                recipients.append(f"{c.name} ({c.phone} - {c.relation})")
        else:
            recipients.append("Primary Emergency Contact (Simulated)")
            recipients.append("Campus Security / Emergency Services")

        instructions = (
            f"EMERGENCY ALERT: User ID '{request.user_id}' triggered an SOS ({request.trigger_type}). "
            f"Last location: Lat {resolved_coords.latitude if resolved_coords else 'N/A'}, "
            f"Lon {resolved_coords.longitude if resolved_coords else 'N/A'}. "
            f"Distress note: '{request.distress_note or 'Immediate assistance required'}'. "
            f"Please verify user safety immediately."
        )

        response = SOSAlertResponse(
            alert_id=alert_id,
            journey_id=request.journey_id,
            trigger_type=request.trigger_type,
            dispatched_at=now,
            recipients_notified=recipients,
            last_known_location=resolved_coords,
            escalation_level="CRITICAL_DISPATCH",
            instructions_for_responder=instructions
        )

        self._alerts[alert_id] = response
        return response

    def get_alert(self, alert_id: str) -> Optional[SOSAlertResponse]:
        """Retrieve historical alert by ID."""
        return self._alerts.get(alert_id)

    def list_recent_alerts(self, limit: int = 20) -> List[SOSAlertResponse]:
        """List most recent alerts."""
        alerts = list(self._alerts.values())
        alerts.sort(key=lambda x: x.dispatched_at, reverse=True)
        return alerts[:limit]


# Global singleton instance
sos_service = SOSService()
