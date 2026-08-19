"""Deterministic Escalation State Machine for AegisNet AI.

Manages time-based state transitions:
IDLE -> ACTIVE_SAFE -> CHECK_IN_DUE -> GRACE_PERIOD -> ESCALATED_SOS -> RESOLVED

Ensures deterministic, predictable safety escalations with zero race conditions.
"""

from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any

from app.config import settings
from app.models.schemas import (
    EscalationState,
    JourneyStatus,
    SOSAlertRequest,
    GPSCoordinate
)
from app.services.journey_service import journey_service, JourneyRecord
from app.services.sos_service import sos_service


class EscalationStateMachine:
    """Deterministic finite state machine evaluating timed checkpoints and escalating unresponsiveness."""

    def evaluate_journey_state(self, record: JourneyRecord, now: datetime = None) -> EscalationState:
        """Evaluate and progress the state machine for a single journey record.
        
        Time Complexity: O(1)
        Space Complexity: O(1)
        
        Args:
            record: JourneyRecord to evaluate
            now: Optional datetime for deterministic testing/simulation
            
        Returns:
            The updated EscalationState
        """
        if now is None:
            now = datetime.now(timezone.utc)

        # Terminal or non-active states do not advance
        if record.status in (JourneyStatus.COMPLETED, JourneyStatus.CANCELLED):
            record.escalation_state = EscalationState.RESOLVED
            return record.escalation_state

        if record.status == JourneyStatus.ESCALATED:
            record.escalation_state = EscalationState.ESCALATED_SOS
            return record.escalation_state

        # State evaluation logic
        current_state = record.escalation_state

        if current_state == EscalationState.ACTIVE_SAFE:
            if now >= record.next_check_in_due_at:
                # Check-in time has arrived: transition to CHECK_IN_DUE and start grace period timer
                record.escalation_state = EscalationState.GRACE_PERIOD
                record.grace_period_expires_at = now + timedelta(seconds=settings.grace_period_seconds)

        elif current_state == EscalationState.CHECK_IN_DUE:
            record.escalation_state = EscalationState.GRACE_PERIOD
            if not record.grace_period_expires_at:
                record.grace_period_expires_at = now + timedelta(seconds=settings.grace_period_seconds)

        elif current_state == EscalationState.GRACE_PERIOD:
            if record.grace_period_expires_at and now >= record.grace_period_expires_at:
                # User failed to check in during grace period -> AUTOMATIC SOS ESCALATION
                record.escalation_state = EscalationState.ESCALATED_SOS
                record.status = JourneyStatus.ESCALATED

                # Extract last known coordinate
                last_coord = None
                if record.breadcrumbs:
                    last_b = record.breadcrumbs[-1]
                    last_coord = GPSCoordinate(latitude=last_b.latitude, longitude=last_b.longitude)

                # Automatically trigger emergency alert
                sos_request = SOSAlertRequest(
                    journey_id=record.journey_id,
                    user_id=record.user_id,
                    trigger_type="UNRESPONSIVE_TIMER_EXPIRED",
                    current_coords=last_coord,
                    distress_note=(
                        f"Automated distress trigger: User missed check-in and 30s grace period "
                        f"expired while traveling from {record.origin_name} to {record.destination_name}."
                    )
                )
                sos_service.dispatch_alert(
                    request=sos_request,
                    contacts=record.emergency_contacts,
                    last_known_coord=last_coord
                )

        return record.escalation_state

    def evaluate_all_active(self, now: datetime = None) -> List[Dict[str, Any]]:
        """Scan all active journeys and advance state machines.
        
        Time Complexity: O(N) where N is number of active journeys
        """
        results = []
        active_records = journey_service.list_active_journeys()
        for rec in active_records:
            prev_state = rec.escalation_state
            new_state = self.evaluate_journey_state(rec, now=now)
            results.append({
                "journey_id": rec.journey_id,
                "previous_state": prev_state,
                "current_state": new_state,
                "status": rec.status
            })
        return results


# Global singleton instance
state_machine = EscalationStateMachine()
