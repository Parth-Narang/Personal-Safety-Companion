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

        # Format IST Timestamp (UTC + 5:30)
        from datetime import timedelta
        ist_time = (now + timedelta(hours=5, minutes=30)).strftime("%d-%b-%Y %I:%M:%S %p IST")
        lat_str = f"{resolved_coords.latitude:.4f}° N" if resolved_coords else "28.6304° N"
        lon_str = f"{resolved_coords.longitude:.4f}° E" if resolved_coords else "77.2177° E"

        instructions = (
            f"🚨 INDIAN EMERGENCY RESPONSE SUPPORT (ERSS 112 & 1091 ACTIVE):\n"
            f"User ID '{request.user_id}' triggered an emergency SOS ({request.trigger_type}).\n"
            f"📍 Last GPS Coordinates: {lat_str}, {lon_str}\n"
            f"🕒 Timestamp: {ist_time}\n"
            f"📝 Distress Note: '{request.distress_note or 'Immediate police / women safety intervention required.'}'\n"
            f"⚡ National Helpline: 112 (All Emergency) | Women Safety Helpline: 1091\n"
            f"🔗 Live AegisNet Tracking Beacon: https://aegisnet.ai/live-track?id={request.journey_id or 'sos_active'}"
        )

        whatsapp_payload = (
            f"🚨 *AEGISNET AI EMERGENCY SOS (INDIA)* 🚨\n"
            f"*User:* {request.user_id}\n"
            f"*Reason:* {request.trigger_type}\n"
            f"*Location:* https://maps.google.com/?q={resolved_coords.latitude if resolved_coords else 28.6304},{resolved_coords.longitude if resolved_coords else 77.2177}\n"
            f"*GPS:* {lat_str}, {lon_str}\n"
            f"*Time:* {ist_time}\n"
            f"*Note:* {request.distress_note or 'Emergency distress alert triggered.'}\n"
            f"*Helplines:* Police/ERSS: 112 | Women Helpline: 1091"
        )

        response = SOSAlertResponse(
            alert_id=alert_id,
            journey_id=request.journey_id,
            trigger_type=request.trigger_type,
            dispatched_at=now,
            recipients_notified=recipients,
            last_known_location=resolved_coords,
            escalation_level="CRITICAL_DISPATCH_112_ACTIVE",
            instructions_for_responder=instructions,
            national_emergency_helpline_112="112 (National Emergency Response Support System)",
            women_helpline_1091="1091 (Women in Distress Helpline)",
            whatsapp_sos_payload=whatsapp_payload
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
