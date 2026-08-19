/**
 * AegisNet AI — Complete Full-Stack Frontend Application Logic (India Edition)
 * Fully wired for WCAG 2.1 AA accessibility, dynamic responsiveness, ERSS 112, and real-time state machine sync.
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
    currentLongitude: 77.2177,
    lastAssessedRecommendedInterval: 15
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

    // SVG Tactical Radar & HUD Elements
    radarHudCoords: document.getElementById('radar-hud-coords'),
    radarHudUpdated: document.getElementById('radar-hud-updated'),
    hudGeofenceStatus: document.getElementById('hud-geofence-status'),
    hudHavensCount: document.getElementById('hud-havens-count'),
    hudThreatLevel: document.getElementById('hud-threat-level'),
    radarUserBlip: document.getElementById('radar-user-blip'),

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
    updateRadarTelemetry(state.currentLatitude, state.currentLongitude);

    // Query browser geolocation if permitted
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            pos => {
                state.currentLatitude = pos.coords.latitude;
                state.currentLongitude = pos.coords.longitude;
                updateRadarTelemetry(state.currentLatitude, state.currentLongitude);
            },
            () => console.log('Using default Indian GPS coordinates (28.6304, 77.2177).')
        );
    }
});

function updateRadarTelemetry(lat, lon, threatLevel = null) {
    if (elements.radarHudCoords) {
        elements.radarHudCoords.textContent = `LAT: ${lat.toFixed(4)}° N | LON: ${lon.toFixed(4)}° E | ALT: 216m`;
    }
    if (elements.radarHudUpdated) {
        const timeStr = new Date().toLocaleTimeString('en-IN', { hour12: false });
        elements.radarHudUpdated.textContent = `SYS CLK: ${timeStr} IST`;
    }
    if (threatLevel && elements.hudThreatLevel) {
        elements.hudThreatLevel.textContent = threatLevel;
        if (threatLevel.includes('HIGH')) {
            elements.hudThreatLevel.style.color = '#E11D48';
        } else if (threatLevel.includes('MEDIUM')) {
            elements.hudThreatLevel.style.color = '#F59E0B';
        } else {
            elements.hudThreatLevel.style.color = '#10B981';
        }
    }
}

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
        if (e.key === 'Escape') {
            closeAllModals();
        }
    });

    if (elements.btnInstantSos) {
        elements.btnInstantSos.addEventListener('click', () => {
            triggerInstantSOS('MANUAL_PANIC_BUTTON_112');
        });
    }
}

// --- Form & Journey Management ---

function initFormHandlers() {
    if (elements.journeyForm) {
        elements.journeyForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            await startMonitoredJourney();
        });
    }

    if (elements.btnAssessRisk) {
        elements.btnAssessRisk.addEventListener('click', async () => {
            await evaluateRouteRisk();
        });
    }

    if (elements.btnCheckInNow) {
        elements.btnCheckInNow.addEventListener('click', async () => {
            await performSafetyCheckIn();
        });
    }

    if (elements.btnCompleteJourney) {
        elements.btnCompleteJourney.addEventListener('click', async () => {
            await completeActiveJourney();
        });
    }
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
        elements.journeyForm.classList.add('hidden');
        elements.activeJourneyPanel.classList.remove('hidden');
        elements.activeJourneyIdBadge.textContent = `ID: ${journey.journey_id}`;

        updateStatusBadge('safe', '112 ESCORT ACTIVE');
        announceAssertive('Monitored Indian transit journey activated. Safety timers running.');
        if (elements.hudGeofenceStatus) elements.hudGeofenceStatus.textContent = 'ARMED (IN TRANSIT)';
        updateRadarTelemetry(state.currentLatitude, state.currentLongitude);

        // Initialize Countdown Timer
        state.totalCheckInSeconds = intervalMin * 60;
        state.remainingSeconds = state.totalCheckInSeconds;
        state.isGracePeriod = false;
        updateTimerDisplay();
        startCountdownTimer();
        startBackgroundStateTicker();

        appendChatMessage('guardian', `Journey to "${dest}" is now under active guard. Check-in due every ${intervalMin} minutes. ERSS 112 is synced.`);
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

        // Reset timer immediately
        state.remainingSeconds = state.totalCheckInSeconds;
        state.isGracePeriod = false;
        elements.gracePeriodBanner.classList.add('hidden');
        updateTimerDisplay();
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

        // Reset display
        elements.activeJourneyPanel.classList.add('hidden');
        elements.journeyForm.classList.remove('hidden');
        elements.gracePeriodBanner.classList.add('hidden');
        updateStatusBadge('idle', 'SYSTEM STANDBY');
        if (elements.hudGeofenceStatus) elements.hudGeofenceStatus.textContent = 'ARMED (100m)';
        updateRadarTelemetry(state.currentLatitude, state.currentLongitude, 'NOMINAL (LOW)');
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

    // Poll backend state machine every 8 seconds & simulate coordinate stream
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
                elements.telemetryLatLon.textContent = `${state.currentLatitude.toFixed(4)}° N, ${state.currentLongitude.toFixed(4)}° E`;
                elements.telemetryDistKm.textContent = j.distance_to_destination_km ? `${j.distance_to_destination_km} km` : 'In transit';
                updateRadarTelemetry(state.currentLatitude, state.currentLongitude);
            }
        } catch (e) {
            console.error('State ticker error:', e);
        }
    }, 8000);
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
    const lat = alertData.last_known_location?.latitude.toFixed(4) || '28.6304';
    const lon = alertData.last_known_location?.longitude.toFixed(4) || '77.2177';
    const mapsUrl = `https://maps.google.com/?q=${lat},${lon}`;
    const waText = encodeURIComponent(alertData.whatsapp_sos_payload || `EMERGENCY ALERT: Location: ${mapsUrl}`);

    elements.sosModalBody.innerHTML = `
        <div style="background: rgba(225,29,72,0.18); border: 2px solid #E11D48; padding: 1rem; margin-bottom: 1rem; font-family: var(--font-mono);">
            <p style="font-weight: 800; color: #FFA4B0; font-size: 0.9rem; margin-bottom: 0.5rem;">🚨 112 EMERGENCY DISPATCH ACTIVE</p>
            <p><strong>ALERT ID:</strong> ${alertData.alert_id}</p>
            <p><strong>TRIGGER TYPE:</strong> ${alertData.trigger_type}</p>
            <p><strong>GPS COORDINATES:</strong> <a href="${mapsUrl}" target="_blank" rel="noopener" style="color: #38BDF8; text-decoration: underline;">${lat}°N, ${lon}°E (View on Google Maps)</a></p>
            <p><strong>RECIPIENTS NOTIFIED:</strong> ${alertData.recipients_notified.join(', ')}</p>
        </div>

        <div style="display: flex; gap: 0.6rem; margin-bottom: 1rem; flex-wrap: wrap;">
            <a href="tel:112" class="btn btn-panic" style="flex: 1 1 140px; text-decoration: none;">📞 CALL 112 ERSS</a>
            <a href="tel:1091" class="btn btn-panic" style="flex: 1 1 140px; text-decoration: none;">🛡️ CALL 1091 (WOMEN)</a>
            <a href="https://api.whatsapp.com/send?text=${waText}" target="_blank" rel="noopener" class="btn btn-safe" style="flex: 1 1 180px; text-decoration: none;">📱 SHARE ON WHATSAPP</a>
        </div>

        ${alertData.whatsapp_sos_payload ? `
        <div style="background: #131620; border: 1px solid #262C3D; padding: 0.85rem; margin-bottom: 1rem;">
            <strong style="color: #10B981;">📱 Formatted WhatsApp Distress Broadcast:</strong>
            <pre style="white-space: pre-wrap; font-size: 0.75rem; color: #C7C6CB; margin-top: 0.4rem; line-height: 1.45;">${escapeHTML(alertData.whatsapp_sos_payload)}</pre>
        </div>` : ''}
        
        <p style="font-size: 0.75rem; color: #C7C6CB; line-height: 1.45;">${escapeHTML(alertData.instructions_for_responder)}</p>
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

        // Show typing indicator
        const typingEl = showTypingIndicator();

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

            removeTypingIndicator(typingEl);

            if (!res.ok) throw new Error('Chat request failed');
            const data = await res.json();

            appendChatMessage('guardian', data.reply);

            // If distress detected in background NLP
            if (data.distress_detected) {
                if (data.silent_action_taken === 'TRIGGER_STEALTH_ALERT') {
                    triggerInstantSOS('SILENT_DISTRESS_HINGLISH_TRIGGER');
                } else {
                    updateStatusBadge('warning', '112 VIGILANCE');
                    announceAssertive('Guardian alert: Heightened vigilance active.');
                }
            }
        } catch (err) {
            removeTypingIndicator(typingEl);
            appendChatMessage('guardian', 'Aegis Guardian India active. Surakshit rahiye aur bataye agar koi pareshani ho.');
        }
    });
}

function showTypingIndicator() {
    const typingDiv = document.createElement('div');
    typingDiv.className = 'chat-typing-indicator';
    typingDiv.id = 'chat-typing-indicator';
    typingDiv.textContent = '⚡ Aegis Guardian India is analyzing...';
    elements.chatWindow.appendChild(typingDiv);
    elements.chatWindow.scrollTop = elements.chatWindow.scrollHeight;
    return typingDiv;
}

function removeTypingIndicator(el) {
    if (el && el.parentNode) {
        el.parentNode.removeChild(el);
    } else {
        const fallback = document.getElementById('chat-typing-indicator');
        if (fallback) fallback.remove();
    }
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

    elements.riskModalBody.innerHTML = `
        <div style="text-align: center; padding: 1.5rem 0;">
            <p style="color: #38BDF8; font-weight: 700;">⚡ Evaluating Indian transit corridor with Google Gemini AI...</p>
            <p style="color: #797980; font-size: 0.75rem; margin-top: 0.35rem;">Analyzing lighting conditions, CISF metro corridors, and police safe havens.</p>
        </div>
    `;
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
                neighborhood_context: "Commuter safety risk evaluation in Delhi NCR corridor"
            })
        });

        if (!res.ok) throw new Error('Risk assessment failed');
        const data = await res.json();
        state.lastAssessedRecommendedInterval = data.recommended_check_in_frequency_minutes || 15;

        // Update Radar Threat Level
        updateRadarTelemetry(state.currentLatitude, state.currentLongitude, `${data.risk_level} (${data.risk_score_percent}%)`);

        const scoreColor = data.risk_score_percent >= 70 ? '#E11D48' : data.risk_score_percent >= 40 ? '#F59E0B' : '#10B981';

        elements.riskModalBody.innerHTML = `
            <div style="margin-bottom: 1rem; background: #131620; padding: 1rem; border: 1px solid #262C3D;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                    <strong>CALCULATED RISK LEVEL:</strong>
                    <span style="background: ${scoreColor}; color: #090A0F; padding: 0.25rem 0.6rem; font-weight: 800; font-size: 0.75rem;">${data.risk_level} (${data.risk_score_percent}%)</span>
                </div>
                <div style="height: 6px; background: #1E2021; overflow: hidden; margin-top: 0.4rem;">
                    <div style="width: ${data.risk_score_percent}%; height: 100%; background: ${scoreColor};"></div>
                </div>
                <p style="font-size: 0.72rem; color: #C7C6CB; margin-top: 0.5rem;">
                    <strong>Recommended Ping Interval:</strong> Every ${data.recommended_check_in_frequency_minutes} minutes
                </p>
            </div>

            <div style="margin-bottom: 1rem;">
                <strong style="color: #FFA4B0;">⚠️ Key Vulnerabilities Identified:</strong>
                <ul style="margin-left: 1.25rem; margin-top: 0.35rem; font-size: 0.78rem;">
                    ${data.key_vulnerabilities.map(v => `<li>${escapeHTML(v)}</li>`).join('')}
                </ul>
            </div>

            <div style="margin-bottom: 1rem;">
                <strong style="color: #10B981;">🛡️ Aegis Guardian Safety Recommendations:</strong>
                <ul style="margin-left: 1.25rem; margin-top: 0.35rem; font-size: 0.78rem;">
                    ${data.safe_recommendations.map(r => `<li>${escapeHTML(r)}</li>`).join('')}
                </ul>
            </div>

            <p style="color: #C7C6CD; border-left: 3px solid #38BDF8; padding-left: 0.65rem; font-style: italic;">
                "${escapeHTML(data.persona_guardian_message)}"
            </p>
        `;
    } catch (err) {
        elements.riskModalBody.innerHTML = `<p style="color: #E11D48;">Error assessing risk: ${err.message}</p>`;
    }
}

// --- Indian Vehicle & Auto/Cab Verifier ---

function initCabVerifier() {
    if (!elements.cabVerifyForm) return;

    elements.cabVerifyForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const driver = elements.cabDriverName.value.trim();
        const plate = elements.cabPlate.value.trim();
        const model = elements.cabModel.value.trim();

        if (!plate && !driver) {
            alert('Please enter at least a vehicle number plate or driver name.');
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
                    booking_service_name: "Indian Transit (Ola / Uber / Auto)"
                })
            });

            if (!res.ok) throw new Error('Verification request failed');
            const data = await res.json();

            const isVerified = data.verification_status === 'VERIFIED';
            const statusColor = isVerified ? '#10B981' : '#F59E0B';

            elements.cabResultBox.classList.remove('hidden');
            elements.cabResultBox.innerHTML = `
                <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #262C3D; padding-bottom: 0.4rem; margin-bottom: 0.5rem;">
                    <strong>VERIFICATION RESULT:</strong>
                    <span style="background: ${statusColor}; color: #090A0F; padding: 0.2rem 0.5rem; font-weight: 800; font-size: 0.72rem;">${data.verification_status}</span>
                </div>
                <div><span class="cab-token-badge">TOKEN: ${data.tamper_proof_token}</span></div>
                <p style="margin-top: 0.4rem; font-weight: 700; color: #C7C6CD;">Mandatory Safety Checklist:</p>
                <ul style="margin-left: 1.25rem; font-size: 0.75rem; margin-top: 0.25rem;">
                    ${data.safety_checklist.map(c => `<li>${escapeHTML(c)}</li>`).join('')}
                </ul>
                <p style="margin-top: 0.5rem; color: #94A3B8; font-style: italic;">${escapeHTML(data.guardian_advice)}</p>
            `;
            announceAssertive(`Vehicle verification completed. Status: ${data.verification_status}. Token: ${data.tamper_proof_token}`);
        } catch (err) {
            alert('Verification error: ' + err.message);
        }
    });
}

// --- Community Hazards & Safe Havens ---

async function loadHazards() {
    try {
        const res = await fetch('/api/hazards');
        if (!res.ok) return;
        const hazards = await res.json();

        const safeCount = hazards.filter(h => h.hazard_type === 'SAFE_HAVEN').length;
        if (elements.hudHavensCount) {
            elements.hudHavensCount.textContent = `${safeCount} IN RADAR RANGE`;
        }

        elements.hazardList.innerHTML = hazards.map(h => {
            const isSafe = h.hazard_type === 'SAFE_HAVEN';
            const dist = calculateHaversineKm(state.currentLatitude, state.currentLongitude, h.latitude, h.longitude);
            return `
                <li class="hazard-item ${isSafe ? 'hazard-safe' : 'hazard-warning'}">
                    <div>
                        <strong>${escapeHTML(h.description)}</strong>
                        <br><small style="color: #797980;">${dist.toFixed(1)} KM AWAY • Lat: ${h.latitude.toFixed(4)}°N, Lon: ${h.longitude.toFixed(4)}°E</small>
                    </div>
                    <span class="hazard-tag">
                        ${h.hazard_type.replace('_', ' ')}
                    </span>
                </li>
            `;
        }).join('');
    } catch (e) {
        console.error('Error loading hazards:', e);
    }
}

function calculateHaversineKm(lat1, lon1, lat2, lon2) {
    const R = 6371.0;
    const dLat = (lat2 - lat1) * (Math.PI / 180.0);
    const dLon = (lon2 - lon1) * (Math.PI / 180.0);
    const a = Math.sin(dLat / 2) * Math.sin(dLat / 2) +
              Math.cos(lat1 * (Math.PI / 180.0)) * Math.cos(lat2 * (Math.PI / 180.0)) *
              Math.sin(dLon / 2) * Math.sin(dLon / 2);
    const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
    return R * c;
}

if (elements.btnRefreshHazards) {
    elements.btnRefreshHazards.addEventListener('click', loadHazards);
}

// --- Modal Handlers & Helpers ---

function initModalHandlers() {
    if (elements.btnCloseRiskModal) {
        elements.btnCloseRiskModal.addEventListener('click', () => elements.riskModal.classList.add('hidden'));
    }
    if (elements.btnAcceptRiskPlan) {
        elements.btnAcceptRiskPlan.addEventListener('click', () => {
            elements.riskModal.classList.add('hidden');
            if (state.lastAssessedRecommendedInterval && elements.inputInterval) {
                elements.inputInterval.value = String(state.lastAssessedRecommendedInterval <= 5 ? 5 : state.lastAssessedRecommendedInterval <= 10 ? 10 : 15);
            }
        });
    }

    if (elements.btnCloseSosModal) {
        elements.btnCloseSosModal.addEventListener('click', () => elements.sosModal.classList.add('hidden'));
    }
    if (elements.btnDismissSos) {
        elements.btnDismissSos.addEventListener('click', () => {
            elements.sosModal.classList.add('hidden');
            updateStatusBadge('idle', 'SYSTEM STANDBY');
        });
    }

    // Backdrop click close
    [elements.riskModal, elements.sosModal].forEach(modal => {
        if (modal) {
            modal.addEventListener('click', (e) => {
                if (e.target === modal) {
                    modal.classList.add('hidden');
                }
            });
        }
    });
}

function closeAllModals() {
    if (elements.riskModal) elements.riskModal.classList.add('hidden');
    if (elements.sosModal) elements.sosModal.classList.add('hidden');
}

function updateStatusBadge(type, text) {
    if (elements.globalStatusBadge) {
        elements.globalStatusBadge.className = `status-badge status-${type}`;
    }
    if (elements.globalStatusText) {
        elements.globalStatusText.textContent = text;
    }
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
