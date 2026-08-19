/**
 * AegisNet AI — Frontend Application Logic (India Specialized Edition)
 * Adheres to WCAG 2.1 AA accessibility, keyboard traps, ERSS 112 integration, and real-time state sync.
 */

// Application State (Defaulted to New Delhi Central / Connaught Place: 28.6304, 77.2177)
const state = {
    activeJourney: null,
    checkInTimerInterval: null,
    stateMachineTickerInterval: null,
    totalCheckInSeconds: 900,
    remainingSeconds: 900,
    isGracePeriod: false,
    graceRemaining: 30,
    currentLatitude: 28.6304,
    currentLongitude: 77.2177
};

// DOM Elements
const elements = {
    // Header & Status
    globalStatusBadge: document.getElementById('global-status-badge'),
    globalStatusText: document.getElementById('global-status-text'),
    btnInstantSos: document.getElementById('btn-instant-sos'),
    ariaEmergencyAnnouncer: document.getElementById('aria-emergency-announcer'),

    // Journey Form & Controls
    journeyForm: document.getElementById('journey-form'),
    inputOrigin: document.getElementById('input-origin'),
    inputDestination: document.getElementById('input-destination'),
    selectMode: document.getElementById('select-mode'),
    inputInterval: document.getElementById('input-checkin-interval'),
    inputSafeword: document.getElementById('input-safeword'),
    btnStartJourney: document.getElementById('btn-start-journey'),
    btnAssessRisk: document.getElementById('btn-assess-risk'),

    // Active Dashboard
    activeJourneyPanel: document.getElementById('active-journey-panel'),
    activeJourneyIdBadge: document.getElementById('active-journey-id-badge'),
    timerCountdown: document.getElementById('timer-countdown'),
    timerProgressFill: document.getElementById('timer-progress-fill'),
    gracePeriodBanner: document.getElementById('grace-period-banner'),
    graceCountdown: document.getElementById('grace-countdown'),
    btnCheckInNow: document.getElementById('btn-check-in-now'),
    btnCompleteJourney: document.getElementById('btn-complete-journey'),
    telemetryCoordsCount: document.getElementById('telemetry-coords-count'),
    telemetryLatLon: document.getElementById('telemetry-lat-lon'),
    telemetryDistKm: document.getElementById('telemetry-dist-km'),

    // AI Guardian Chat
    chatWindow: document.getElementById('chat-window'),
    chatForm: document.getElementById('chat-form'),
    chatInput: document.getElementById('chat-input'),

    // Cab Verifier
    cabVerifyForm: document.getElementById('cab-verify-form'),
    cabDriverName: document.getElementById('cab-driver-name'),
    cabPlate: document.getElementById('cab-plate'),
    cabModel: document.getElementById('cab-model'),
    cabResultBox: document.getElementById('cab-result-box'),

    // Hazards
    hazardList: document.getElementById('hazard-list'),
    btnRefreshHazards: document.getElementById('btn-refresh-hazards'),

    // Modals
    riskModal: document.getElementById('risk-modal'),
    riskModalBody: document.getElementById('risk-modal-body'),
    btnCloseRiskModal: document.getElementById('btn-close-risk-modal'),
    btnAcceptRiskPlan: document.getElementById('btn-accept-risk-plan'),
    sosModal: document.getElementById('sos-modal'),
    sosModalBody: document.getElementById('sos-modal-body'),
    btnCloseSosModal: document.getElementById('btn-close-sos-modal'),
    btnDismissSos: document.getElementById('btn-dismiss-sos')
};

// --- Initialization & Event Listeners ---

document.addEventListener('DOMContentLoaded', () => {
    initKeyboardShortcuts();
    initFormHandlers();
    initChatHandler();
    initCabVerifier();
    initModalHandlers();
    loadHazards();

    // Query browser geolocation if permitted
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            pos => {
                state.currentLatitude = pos.coords.latitude;
                state.currentLongitude = pos.coords.longitude;
            },
            () => console.log('Using default Indian GPS coordinates (28.6304, 77.2177).')
        );
    }
});

// Accessibility: Announce emergency messages to screen readers
function announceAssertive(message) {
    if (elements.ariaEmergencyAnnouncer) {
        elements.ariaEmergencyAnnouncer.textContent = message;
    }
}

// Global Keyboard Shortcut: Ctrl + Alt + S for Instant SOS
function initKeyboardShortcuts() {
    window.addEventListener('keydown', (e) => {
        if ((e.ctrlKey || e.metaKey) && e.altKey && (e.key === 's' || e.key === 'S')) {
            e.preventDefault();
            triggerInstantSOS('KEYBOARD_SHORTCUT_PANIC_112');
        }
    });

    elements.btnInstantSos.addEventListener('click', () => {
        triggerInstantSOS('MANUAL_PANIC_BUTTON_112');
    });
}

// --- Form & Journey Management ---

function initFormHandlers() {
    elements.journeyForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        await startMonitoredJourney();
    });

    elements.btnAssessRisk.addEventListener('click', async () => {
        await evaluateRouteRisk();
    });

    elements.btnCheckInNow.addEventListener('click', async () => {
        await performSafetyCheckIn();
    });

    elements.btnCompleteJourney.addEventListener('click', async () => {
        await completeActiveJourney();
    });
}

async function startMonitoredJourney() {
    const origin = elements.inputOrigin.value.trim();
    const dest = elements.inputDestination.value.trim();
    const mode = elements.selectMode.value;
    const intervalMin = parseInt(elements.inputInterval.value, 10) || 15;
    const safeword = elements.inputSafeword.value.trim() || undefined;

    const payload = {
        user_id: "student_commuter_india",
        origin_name: origin,
        origin_coords: { latitude: state.currentLatitude, longitude: state.currentLongitude },
        destination_name: dest,
        destination_coords: { latitude: state.currentLatitude + 0.025, longitude: state.currentLongitude + 0.025 },
        transport_mode: mode,
        check_in_interval_minutes: intervalMin,
        custom_safe_word: safeword,
        emergency_contacts: [
            { name: "Priya (Sister)", phone: "+91-9876543210", relation: "Family" },
            { name: "National ERSS Desk", phone: "112", relation: "Emergency Police" }
        ]
    };

    try {
        elements.btnStartJourney.disabled = true;
        elements.btnStartJourney.textContent = "Starting Protocol...";

        const res = await fetch('/api/journey/start', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        if (!res.ok) throw new Error('Failed to start journey');
        const journey = await res.json();
        state.activeJourney = journey;

        // Transition UI to Active Guard Mode
        elements.activeJourneyPanel.classList.remove('hidden');
        elements.activeJourneyIdBadge.textContent = `ID: ${journey.journey_id}`;
        elements.journeyForm.classList.add('hidden');

        updateStatusBadge('safe', '112 ESCORT ACTIVE');
        announceAssertive('Monitored Indian transit journey activated. Safety timers running.');

        // Initialize Countdown Timer
        state.totalCheckInSeconds = intervalMin * 60;
        state.remainingSeconds = state.totalCheckInSeconds;
        state.isGracePeriod = false;
        startCountdownTimer();
        startBackgroundStateTicker();

        appendChatMessage('guardian', `Journey to "${dest}" is now under active guard. Check-in due every ${intervalMin} minutes. ERSS 112 linked.`);
    } catch (err) {
        alert('Could not start journey: ' + err.message);
    } finally {
        elements.btnStartJourney.disabled = false;
        elements.btnStartJourney.textContent = "🛡️ Initialize Protocol";
    }
}

async function performSafetyCheckIn() {
    if (!state.activeJourney) return;

    try {
        const res = await fetch('/api/journey/check-in', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ journey_id: state.activeJourney.journey_id })
        });

        if (!res.ok) throw new Error('Check-in failed');
        const updated = await res.json();
        state.activeJourney = updated;

        // Reset timer
        state.remainingSeconds = state.totalCheckInSeconds;
        state.isGracePeriod = false;
        elements.gracePeriodBanner.classList.add('hidden');
        updateStatusBadge('safe', '112 ESCORT ACTIVE');
        announceAssertive('Safety confirmed. Countdown reset.');
        appendChatMessage('guardian', 'Safety check-in confirmed. Timer reset. Surakshit rahiye.');
    } catch (err) {
        console.error('Check-in error:', err);
    }
}

async function completeActiveJourney() {
    if (!state.activeJourney) return;

    try {
        const res = await fetch(`/api/journey/${state.activeJourney.journey_id}/complete`, {
            method: 'POST'
        });
        if (!res.ok) throw new Error('Could not complete journey');

        clearInterval(state.checkInTimerInterval);
        clearInterval(state.stateMachineTickerInterval);
        state.activeJourney = null;

        elements.activeJourneyPanel.classList.add('hidden');
        elements.journeyForm.classList.remove('hidden');
        updateStatusBadge('idle', 'SYSTEM STANDBY');
        announceAssertive('Journey safely completed. Escort deactivated.');
        appendChatMessage('guardian', 'Safe arrival confirmed! Journey escort concluded successfully.');
    } catch (err) {
        alert('Error completing journey: ' + err.message);
    }
}

// --- Timers & State Machine Progression ---

function startCountdownTimer() {
    if (state.checkInTimerInterval) clearInterval(state.checkInTimerInterval);

    state.checkInTimerInterval = setInterval(() => {
        if (state.remainingSeconds > 0) {
            state.remainingSeconds--;
            updateTimerDisplay();
        } else {
            // Check-in overdue -> enter grace period
            if (!state.isGracePeriod) {
                state.isGracePeriod = true;
                state.graceRemaining = 30;
                elements.gracePeriodBanner.classList.remove('hidden');
                updateStatusBadge('warning', 'CHECK-IN DUE');
                announceAssertive('Warning: Safety check-in overdue. 30 seconds until automated 112 SOS dispatch.');
            } else {
                if (state.graceRemaining > 0) {
                    state.graceRemaining--;
                    elements.graceCountdown.textContent = state.graceRemaining;
                } else {
                    // Grace period expired -> Auto SOS
                    clearInterval(state.checkInTimerInterval);
                    triggerInstantSOS('UNRESPONSIVE_GRACE_PERIOD_EXPIRED_112');
                }
            }
        }
    }, 1000);
}

function updateTimerDisplay() {
    const mins = Math.floor(state.remainingSeconds / 60);
    const secs = state.remainingSeconds % 60;
    elements.timerCountdown.textContent = `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
    
    const pct = Math.max(0, (state.remainingSeconds / state.totalCheckInSeconds) * 100);
    elements.timerProgressFill.style.width = `${pct}%`;
}

function startBackgroundStateTicker() {
    if (state.stateMachineTickerInterval) clearInterval(state.stateMachineTickerInterval);

    // Poll backend state machine every 10 seconds & simulate coordinate stream
    state.stateMachineTickerInterval = setInterval(async () => {
        if (!state.activeJourney) return;

        try {
            // 1. Tick state machine on backend
            await fetch('/api/journey/tick-state-machine', { method: 'POST' });

            // 2. Stream simulated movement GPS coordinate (Delhi corridor)
            state.currentLatitude += 0.0003;
            state.currentLongitude += 0.0003;

            const locRes = await fetch('/api/journey/location', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    journey_id: state.activeJourney.journey_id,
                    coordinate: { latitude: state.currentLatitude, longitude: state.currentLongitude },
                    speed_kmh: 28.0,
                    battery_level_percent: 88
                })
            });

            if (locRes.ok) {
                const j = await locRes.json();
                state.activeJourney = j;
                elements.telemetryCoordsCount.textContent = `${j.breadcrumbs_count} Recorded`;
                elements.telemetryLatLon.textContent = `${state.currentLatitude.toFixed(4)}°N, ${state.currentLongitude.toFixed(4)}°E`;
                elements.telemetryDistKm.textContent = j.distance_to_destination_km ? `${j.distance_to_destination_km} KM REMAINING` : 'In transit';
            }
        } catch (e) {
            console.error('State ticker error:', e);
        }
    }, 10000);
}

// --- Instant SOS Trigger (ERSS 112 & WhatsApp Payload) ---

async function triggerInstantSOS(triggerType) {
    updateStatusBadge('danger', '112 SOS ACTIVE');
    announceAssertive('EMERGENCY ALERT DISPATCHED. 112 ERSS and emergency contacts notified.');

    const payload = {
        journey_id: state.activeJourney ? state.activeJourney.journey_id : undefined,
        user_id: "student_commuter_india",
        trigger_type: triggerType,
        current_coords: { latitude: state.currentLatitude, longitude: state.currentLongitude },
        distress_note: "Immediate Indian police & women helpline intervention requested."
    };

    try {
        const res = await fetch('/api/sos/panic', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        if (res.ok) {
            const alertData = await res.json();
            showSOSModal(alertData);
            appendChatMessage('guardian', `🚨 112 SOS ACTIVE: Emergency beacon & WhatsApp alert dispatched to ${alertData.recipients_notified.length} contacts.`);
        }
    } catch (err) {
        console.error('SOS dispatch error:', err);
    }
}

function showSOSModal(alertData) {
    elements.sosModalBody.innerHTML = `
        <div style="background: rgba(225,29,72,0.15); border: 1px solid #E11D48; padding: 0.85rem; margin-bottom: 0.85rem; font-family: monospace;">
            <p><strong>ALERT ID:</strong> ${alertData.alert_id}</p>
            <p><strong>TRIGGER:</strong> ${alertData.trigger_type}</p>
            <p><strong>NATIONAL HELPLINE:</strong> ${alertData.national_emergency_helpline_112 || '112 (ERSS Active)'}</p>
            <p><strong>WOMEN SAFETY:</strong> ${alertData.women_helpline_1091 || '1091 (Women in Distress)'}</p>
            <p><strong>GPS COORDINATES:</strong> ${alertData.last_known_location?.latitude.toFixed(4) || '28.6304'}°N, ${alertData.last_known_location?.longitude.toFixed(4) || '77.2177'}°E</p>
        </div>
        ${alertData.whatsapp_sos_payload ? `
        <div style="background: #131620; border: 1px solid #262C3D; padding: 0.75rem; margin-bottom: 0.85rem;">
            <strong style="color: #10B981;">📱 Formatted WhatsApp Distress Beacon:</strong>
            <pre style="white-space: pre-wrap; font-size: 0.75rem; color: #C7C6CB; margin-top: 0.35rem;">${escapeHTML(alertData.whatsapp_sos_payload)}</pre>
        </div>` : ''}
        <p style="font-size: 0.75rem; color: #C7C6CB;">${escapeHTML(alertData.instructions_for_responder)}</p>
    `;
    elements.sosModal.classList.remove('hidden');
}

// --- Gemini AI Context Engine & Hinglish NLP Chat ---

function initChatHandler() {
    // Quick prompt chips
    document.querySelectorAll('.btn-chip').forEach(chip => {
        chip.addEventListener('click', () => {
            const promptText = chip.getAttribute('data-prompt');
            if (promptText) {
                elements.chatInput.value = promptText;
                elements.chatForm.dispatchEvent(new Event('submit'));
            }
        });
    });

    elements.chatForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const msg = elements.chatInput.value.trim();
        if (!msg) return;

        appendChatMessage('user', msg);
        elements.chatInput.value = '';

        try {
            const res = await fetch('/api/ai/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: msg,
                    journey_id: state.activeJourney ? state.activeJourney.journey_id : undefined,
                    custom_safe_word: elements.inputSafeword.value.trim() || undefined
                })
            });

            if (!res.ok) throw new Error('Chat failed');
            const data = await res.json();

            appendChatMessage('guardian', data.reply);

            // If distress detected in background NLP
            if (data.distress_detected) {
                if (data.silent_action_taken === 'TRIGGER_STEALTH_ALERT') {
                    triggerInstantSOS('SILENT_DISTRESS_HINGLISH_TRIGGER');
                } else {
                    updateStatusBadge('warning', '112 VIGILANCE');
                    announceAssertive('Guardian alert: Heightened vigilance and 3-min ping active.');
                }
            }
        } catch (err) {
            appendChatMessage('guardian', 'Aegis Guardian India is active. Surakshit rahiye.');
        }
    });
}

function appendChatMessage(role, text) {
    const msgDiv = document.createElement('div');
    msgDiv.className = `chat-message chat-${role}`;
    msgDiv.innerHTML = `<strong>${role === 'user' ? 'You' : 'Aegis Guardian India'}:</strong> ${escapeHTML(text)}`;
    elements.chatWindow.appendChild(msgDiv);
    elements.chatWindow.scrollTop = elements.chatWindow.scrollHeight;
}

// --- Route Risk Analysis ---

async function evaluateRouteRisk() {
    const origin = elements.inputOrigin.value.trim();
    const dest = elements.inputDestination.value.trim();
    const mode = elements.selectMode.value;

    elements.riskModalBody.innerHTML = '<p>Evaluating Indian transit corridor with Google Gemini Context Engine...</p>';
    elements.riskModal.classList.remove('hidden');

    try {
        const res = await fetch('/api/ai/risk-analysis', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                origin_name: origin,
                destination_name: dest,
                transport_mode: mode,
                current_time_str: new Date().toLocaleTimeString(),
                neighborhood_context: "Solo commuter evening transit in Delhi NCR corridor"
            })
        });

        if (!res.ok) throw new Error('Risk assessment failed');
        const data = await res.json();

        elements.riskModalBody.innerHTML = `
            <div style="margin-bottom: 0.85rem;">
                <p><strong>Assessed Risk Level:</strong> <span style="color: ${data.risk_level === 'LOW' ? '#10B981' : data.risk_level === 'MEDIUM' ? '#F59E0B' : '#E11D48'}; font-weight: 800;">${data.risk_level} (${data.risk_score_percent}%)</span></p>
                <p><strong>Recommended Check-in:</strong> Every ${data.recommended_check_in_frequency_minutes} minutes</p>
            </div>
            <div style="margin-bottom: 0.85rem;">
                <strong>Identified Vulnerabilities:</strong>
                <ul style="margin-left: 1.25rem; margin-top: 0.25rem;">
                    ${data.key_vulnerabilities.map(v => `<li>${escapeHTML(v)}</li>`).join('')}
                </ul>
            </div>
            <div style="margin-bottom: 0.85rem;">
                <strong>Aegis Guardian Recommendations (India):</strong>
                <ul style="margin-left: 1.25rem; margin-top: 0.25rem;">
                    ${data.safe_recommendations.map(r => `<li>${escapeHTML(r)}</li>`).join('')}
                </ul>
            </div>
            <p style="color: #C7C6CD; border-left: 2px solid #C7C6CD; padding-left: 0.5rem;"><em>"${escapeHTML(data.persona_guardian_message)}"</em></p>
        `;

        // Automatically set recommended interval in dropdown
        elements.inputInterval.value = String(data.recommended_check_in_frequency_minutes <= 5 ? 5 : data.recommended_check_in_frequency_minutes <= 10 ? 10 : 15);
    } catch (err) {
        elements.riskModalBody.innerHTML = `<p style="color: #E11D48;">Error assessing risk: ${err.message}</p>`;
    }
}

// --- Indian Vehicle & Auto/Cab Verifier ---

function initCabVerifier() {
    elements.cabVerifyForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const driver = elements.cabDriverName.value.trim();
        const plate = elements.cabPlate.value.trim();
        const model = elements.cabModel.value.trim();

        if (!plate && !driver) {
            alert('Please enter at least a license plate or driver name.');
            return;
        }

        try {
            const res = await fetch('/api/ai/verify-transport', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    driver_name: driver,
                    license_plate: plate,
                    vehicle_model: model,
                    booking_service_name: "Indian Rideshare / Auto / Taxi"
                })
            });

            if (!res.ok) throw new Error('Verification failed');
            const data = await res.json();

            elements.cabResultBox.classList.remove('hidden');
            elements.cabResultBox.innerHTML = `
                <p><strong>Status:</strong> <span style="color: ${data.verification_status === 'VERIFIED' ? '#10B981' : '#F59E0B'}; font-weight: 800;">${data.verification_status}</span></p>
                <div class="cab-token-badge">Security Token: ${data.tamper_proof_token}</div>
                <p style="margin-top: 0.35rem;"><strong>Safety Checklist:</strong></p>
                <ul style="margin-left: 1.25rem; font-size: 0.75rem;">
                    ${data.safety_checklist.map(c => `<li>${escapeHTML(c)}</li>`).join('')}
                </ul>
                <p style="margin-top: 0.35rem; color: #94A3B8;"><em>${escapeHTML(data.guardian_advice)}</em></p>
            `;
            announceAssertive(`Vehicle verification completed. Token ${data.tamper_proof_token}`);
        } catch (err) {
            alert('Verification error: ' + err.message);
        }
    });
}

// --- Community Hazards ---

async function loadHazards() {
    try {
        const res = await fetch('/api/hazards');
        if (!res.ok) return;
        const hazards = await res.json();

        elements.hazardList.innerHTML = hazards.map(h => `
            <li class="hazard-item ${h.hazard_type === 'SAFE_HAVEN' ? 'hazard-safe' : 'hazard-warning'}">
                <div>
                    <strong>${escapeHTML(h.description)}</strong>
                    <br><small>Lat: ${h.latitude.toFixed(4)}°N, Lon: ${h.longitude.toFixed(4)}°E</small>
                </div>
                <span class="hazard-tag">
                    ${h.hazard_type.replace('_', ' ')}
                </span>
            </li>
        `).join('');
    } catch (e) {
        console.error('Error loading hazards:', e);
    }
}

elements.btnRefreshHazards.addEventListener('click', loadHazards);

// --- Modal Handlers & Helpers ---

function initModalHandlers() {
    elements.btnCloseRiskModal.addEventListener('click', () => elements.riskModal.classList.add('hidden'));
    elements.btnAcceptRiskPlan.addEventListener('click', () => elements.riskModal.classList.add('hidden'));

    elements.btnCloseSosModal.addEventListener('click', () => elements.sosModal.classList.add('hidden'));
    elements.btnDismissSos.addEventListener('click', () => {
        elements.sosModal.classList.add('hidden');
        updateStatusBadge('idle', 'SYSTEM STANDBY');
    });
}

function updateStatusBadge(type, text) {
    elements.globalStatusBadge.className = `status-badge status-${type}`;
    elements.globalStatusText.textContent = text;
}

function escapeHTML(str) {
    if (!str) return '';
    return str.replace(/[&<>'"]/g, tag => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        "'": '&#39;',
        '"': '&quot;'
    }[tag] || tag));
}
