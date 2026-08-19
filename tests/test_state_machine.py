"""Unit tests for the Deterministic Escalation State Machine."""

from datetime import datetime, timedelta, timezone
from app.models.schemas import EscalationState, JourneyStatus
from app.services.journey_service import JourneyRecord, JourneyService
from app.services.state_machine import EscalationStateMachine
from app.services.sos_service import sos_service


def test_state_machine_transition_to_grace_period(sample_journey_request):
    """Verify transition from ACTIVE_SAFE to GRACE_PERIOD upon elapsed check-in timestamp."""
    record = JourneyRecord(sample_journey_request, "jrn_test_sm_1")
    sm = EscalationStateMachine()

    now = datetime.now(timezone.utc)
    # Initially should be ACTIVE_SAFE
    state = sm.evaluate_journey_state(record, now=now)
    assert state == EscalationState.ACTIVE_SAFE

    # Advance simulated time past next_check_in_due_at
    future_time = record.next_check_in_due_at + timedelta(seconds=5)
    state = sm.evaluate_journey_state(record, now=future_time)

    assert state == EscalationState.GRACE_PERIOD
    assert record.grace_period_expires_at is not None


def test_state_machine_auto_escalates_to_sos_when_unresponsive(sample_journey_request):
    """Verify that expiring the 30s grace period automatically dispatches an SOS alert."""
    record = JourneyRecord(sample_journey_request, "jrn_test_sm_2")
    sm = EscalationStateMachine()

    # Step 1: Trigger grace period
    future_time = record.next_check_in_due_at + timedelta(seconds=1)
    sm.evaluate_journey_state(record, now=future_time)
    assert record.escalation_state == EscalationState.GRACE_PERIOD

    # Step 2: Advance time past grace period expiration
    post_grace_time = record.grace_period_expires_at + timedelta(seconds=2)
    state = sm.evaluate_journey_state(record, now=post_grace_time)

    assert state == EscalationState.ESCALATED_SOS
    assert record.status == JourneyStatus.ESCALATED

    # Verify that an automated SOS alert was recorded in the SOS service
    recent_alerts = sos_service.list_recent_alerts(limit=5)
    matching = [a for a in recent_alerts if a.journey_id == "jrn_test_sm_2"]
    assert len(matching) > 0
    assert matching[0].trigger_type == "UNRESPONSIVE_TIMER_EXPIRED"


def test_state_machine_terminal_states(sample_journey_request):
    """Verify completed journeys transition gracefully to RESOLVED."""
    record = JourneyRecord(sample_journey_request, "jrn_test_sm_3")
    record.status = JourneyStatus.COMPLETED
    sm = EscalationStateMachine()

    state = sm.evaluate_journey_state(record)
    assert state == EscalationState.RESOLVED
