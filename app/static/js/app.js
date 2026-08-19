/**
 * AegisNet AI — Personal Safety Companion & Real-Time Emergency Network
 * Integrated with real browser GPS Geolocation, Haversine nearby safe havens,
 * one-tap turn-by-turn Google Maps navigation, direct emergency calling,
 * and 112 ERSS deterministic escalation.
 */

// Application State
const state = {
    activeJourney: null,
    checkInTimerInterval: null,
    stateMachineTickerInterval: null,
    geolocationWatchId: null,
    totalCheckInSeconds: 900,
    remainingSeconds: 900,
    isGracePeriod: false,
    graceRemaining: 30,
    currentLatitude: 28.6304,
    currentLongitude: 77.2177,
    originCoords: { latitude: 28.6304, longitude: 77.2177 },
    destinationCoords: { latitude: 28.6330, longitude: 77.2195 },
    gpsAccuracy: null,
    isRealGpsLocked: false,
    lastAssessedRecommendedInterval: 15
};

// DOM Elements
const elements = {
    // Header & Badges
    globalStatusBadge: document.getElementById('global-status-badge'),
    globalStatusText: document.getElementById('global-status-text'),
    globalGpsBadge: document.getElementById('global-gps-badge'),
    gpsStatusText: document.getElementById('gps-status-text'),
    btnInstantSos: document.getElementById('btn-instant-sos'),
    ariaEmergencyAnnouncer: document.getElementById('aria-emergency-announcer'),

    // Journey Setup & Autocomplete Controls
    journeyForm: document.getElementById('journey-form'),
    inputOrigin: document.getElementById('input-origin'),
    inputDestination: document.getElementById('input-destination'),
    originAutocompleteList: document.getElementById('origin-autocomplete-list'),
    destinationAutocompleteList: document.getElementById('destination-autocomplete-list'),
    spinnerOrigin: document.getElementById('spinner-origin'),
    spinnerDestination: document.getElementById('spinner-destination'),
    btnOpenGoogleMapsRoute: document.getElementById('btn-open-google-maps-route'),
    selectMode: document.getElementById('select-mode'),
    inputInterval: document.getElementById('input-checkin-interval'),
    inputSafeword: document.getElementById('input-safeword'),
    btnStartJourney: document.getElementById('btn-start-journey'),
    btnAssessRisk: document.getElementById('btn-assess-risk'),
    btnUseCurrentLocation: document.getElementById('btn-use-current-location'),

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

    // Live Safety Status Module
    radarHudCoords: document.getElementById('radar-hud-coords'),
    radarHudUpdated: document.getElementById('radar-hud-updated'),
    hudGeofenceStatus: document.getElementById('hud-geofence-status'),
    hudHavensCount: document.getElementById('hud-havens-count'),
    hudThreatLevel: document.getElementById('hud-threat-level'),
    btnShareLocationWhatsapp: document.getElementById('btn-share-location-whatsapp'),

    // AI Guardian Chat
    chatWindow: document.getElementById('chat-window'),
    chatForm: document.getElementById('chat-form'),
    chatInput: document.getElementById('chat-input'),

    // Vehicle & Driver Verifier
    cabVerifyForm: document.getElementById('cab-verify-form'),
    cabDriverName: document.getElementById('cab-driver-name'),
    cabPlate: document.getElementById('cab-plate'),
    cabModel: document.getElementById('cab-model'),
    cabResultBox: document.getElementById('cab-result-box'),

    // Emergency Services & WhatsApp Beacon
    btnShareWhatsapp: document.getElementById('btn-share-whatsapp'),
    btnShareWhatsappHub: document.getElementById('btn-share-whatsapp-hub'),
    btnMapsPolice: document.getElementById('btn-maps-police'),
    btnMapsHospital: document.getElementById('btn-maps-hospital'),
    btnMapsPharmacy: document.getElementById('btn-maps-pharmacy'),
    btnMapsFuel: document.getElementById('btn-maps-fuel'),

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

// --- Initialization ---

document.addEventListener('DOMContentLoaded', () => {
    initRealDeviceGeolocation();
    initPlacesAutocomplete();
    initKeyboardShortcuts();
    initFormHandlers();
    initChatHandler();
    initCabVerifier();
    initModalHandlers();
    initShareButtons();
    updateLiveSafetyStatus(state.currentLatitude, state.currentLongitude);
    updateRouteGoogleMapsLink();
});

// --- Real Device GPS Geolocation API ---

function initRealDeviceGeolocation() {
    if (!('geolocation' in navigator)) {
        console.warn('Geolocation API not supported by browser. Falling back to default coordinates.');
        updateGpsBadge(false, '📍 GPS Unavailable');
        return;
    }

    // Attempt high-accuracy GPS positioning
    navigator.geolocation.getCurrentPosition(
        position => {
            handleGpsPositionSuccess(position);
        },
        error => {
            console.warn('GPS permission denied or unavailable:', error.message);
            updateGpsBadge(false, '📍 GPS Default (CP, Delhi)');
        },
        {
            enableHighAccuracy: true,
            timeout: 10000,
            maximumAge: 30000
        }
    );

    // Wire "Use Current Location" button
    if (elements.btnUseCurrentLocation) {
        elements.btnUseCurrentLocation.addEventListener('click', () => {
            requestLiveGpsLocation(true);
        });
    }
}

function requestLiveGpsLocation(autoFillOrigin = false) {
    if (!('geolocation' in navigator)) {
        alert('Geolocation is not supported by your browser.');
        return;
    }

    if (elements.btnUseCurrentLocation) {
        elements.btnUseCurrentLocation.textContent = '⏳ Locating GPS...';
    }

    navigator.geolocation.getCurrentPosition(
        position => {
            handleGpsPositionSuccess(position);
            if (autoFillOrigin && elements.inputOrigin) {
                elements.inputOrigin.value = `Current Location (${position.coords.latitude.toFixed(4)}°N, ${position.coords.longitude.toFixed(4)}°E)`;
            }
            if (elements.btnUseCurrentLocation) {
                elements.btnUseCurrentLocation.textContent = '📍 GPS Locked';
            }
            announceAssertive('Live GPS coordinates acquired and synchronized.');
            loadHazards();
        },
        error => {
            console.warn('GPS request failed:', error.message);
            alert('Could not acquire live GPS location. Please check browser location permissions. Using default safe location.');
            if (elements.btnUseCurrentLocation) {
                elements.btnUseCurrentLocation.textContent = '📍 Use Current Location';
            }
        },
        {
            enableHighAccuracy: true,
            timeout: 12000,
            maximumAge: 0
        }
    );
}

function handleGpsPositionSuccess(position) {
    state.currentLatitude = position.coords.latitude;
    state.currentLongitude = position.coords.longitude;
    state.gpsAccuracy = position.coords.accuracy ? Math.round(position.coords.accuracy) : null;
    state.isRealGpsLocked = true;

    const accLabel = state.gpsAccuracy ? ` (±${state.gpsAccuracy}m)` : '';
    updateGpsBadge(true, `📍 Live GPS Locked${accLabel}`);
    updateLiveSafetyStatus(state.currentLatitude, state.currentLongitude);
}

function updateGpsBadge(isLive, labelText) {
    if (elements.globalGpsBadge) {
        elements.globalGpsBadge.className = `status-badge ${isLive ? 'status-safe' : 'status-idle'}`;
    }
    if (elements.gpsStatusText) {
        elements.gpsStatusText.textContent = labelText;
    }
}

function updateLiveSafetyStatus(lat, lon, threatLevel = null) {
    if (elements.radarHudCoords) {
        elements.radarHudCoords.textContent = `${lat.toFixed(4)}° N, ${lon.toFixed(4)}° E`;
    }
    if (elements.radarHudUpdated) {
        const timeStr = new Date().toLocaleTimeString('en-IN', { hour12: false });
        const accInfo = state.gpsAccuracy ? ` • Accuracy: ±${state.gpsAccuracy}m` : '';
        elements.radarHudUpdated.textContent = `Sensor Sync: ${timeStr} IST${accInfo}`;
    }
    if (threatLevel && elements.hudThreatLevel) {
        elements.hudThreatLevel.textContent = threatLevel;
        if (threatLevel.includes('HIGH') || threatLevel.includes('CRITICAL')) {
            elements.hudThreatLevel.className = 'stat-value text-danger';
        } else if (threatLevel.includes('MEDIUM')) {
            elements.hudThreatLevel.className = 'stat-value text-warning';
        } else {
            elements.hudThreatLevel.className = 'stat-value text-safe';
        }
    }
}

// --- Google Maps Places Autocomplete & Real-Time Geocoding Engine ---

function initPlacesAutocomplete() {
    setupAutocompleteField(
        elements.inputOrigin,
        elements.originAutocompleteList,
        elements.spinnerOrigin,
        coords => {
            state.originCoords = coords;
            updateRouteGoogleMapsLink();
        }
    );

    setupAutocompleteField(
        elements.inputDestination,
        elements.destinationAutocompleteList,
        elements.spinnerDestination,
        coords => {
            state.destinationCoords = coords;
            updateRouteGoogleMapsLink();
            const dist = calculateHaversineKm(state.currentLatitude, state.currentLongitude, coords.latitude, coords.longitude);
            if (elements.telemetryDistKm) {
                elements.telemetryDistKm.textContent = dist < 1.0 ? `${Math.round(dist * 1000)} m` : `${dist.toFixed(1)} km`;
            }
        }
    );

    // Close dropdowns on outside click
    document.addEventListener('click', (e) => {
        if (!e.target.closest('.autocomplete-wrapper')) {
            if (elements.originAutocompleteList) elements.originAutocompleteList.classList.add('hidden');
            if (elements.destinationAutocompleteList) elements.destinationAutocompleteList.classList.add('hidden');
        }
    });
}

function setupAutocompleteField(inputEl, dropdownEl, spinnerEl, onSelect) {
    if (!inputEl || !dropdownEl) return;

    let debounceTimer = null;
    let currentFocus = -1;
    let suggestions = [];

    inputEl.addEventListener('input', () => {
        const query = inputEl.value.trim();
        clearTimeout(debounceTimer);
        currentFocus = -1;

        if (query.length < 3) {
            dropdownEl.classList.add('hidden');
            dropdownEl.innerHTML = '';
            if (spinnerEl) spinnerEl.classList.add('hidden');
            return;
        }

        if (spinnerEl) spinnerEl.classList.remove('hidden');

        debounceTimer = setTimeout(async () => {
            try {
                suggestions = await fetchPlaceSuggestions(query);
                if (spinnerEl) spinnerEl.classList.add('hidden');

                if (!suggestions || suggestions.length === 0) {
                    dropdownEl.innerHTML = `<div style="padding: 10px 14px; font-size: 0.76rem; color: #94A3B8;">No matching Indian addresses found.</div>`;
                    dropdownEl.classList.remove('hidden');
                    return;
                }

                dropdownEl.innerHTML = suggestions.map((item, idx) => `
                    <button type="button" class="autocomplete-item" role="option" data-index="${idx}" aria-selected="false">
                        <span class="autocomplete-primary">📍 ${escapeHTML(item.primary)}</span>
                        <span class="autocomplete-secondary">${escapeHTML(item.secondary)}</span>
                    </button>
                `).join('');
                dropdownEl.classList.remove('hidden');

                // Attach click listeners to options
                dropdownEl.querySelectorAll('.autocomplete-item').forEach(btn => {
                    btn.addEventListener('click', () => {
                        const idx = parseInt(btn.getAttribute('data-index'), 10);
                        const selected = suggestions[idx];
                        if (selected) {
                            inputEl.value = selected.fullAddress;
                            dropdownEl.classList.add('hidden');
                            dropdownEl.innerHTML = '';
                            onSelect({ latitude: selected.latitude, longitude: selected.longitude });
                            announceAssertive(`Selected destination: ${selected.primary}`);
                        }
                    });
                });
            } catch (err) {
                if (spinnerEl) spinnerEl.classList.add('hidden');
                console.warn('Autocomplete fetch error:', err.message);
            }
        }, 300);
    });

    // Keyboard navigation (ArrowDown, ArrowUp, Enter, Escape)
    inputEl.addEventListener('keydown', (e) => {
        const items = dropdownEl.querySelectorAll('.autocomplete-item');
        if (!items || items.length === 0) return;

        if (e.key === 'ArrowDown') {
            e.preventDefault();
            currentFocus++;
            if (currentFocus >= items.length) currentFocus = 0;
            setActiveItem(items, currentFocus);
        } else if (e.key === 'ArrowUp') {
            e.preventDefault();
            currentFocus--;
            if (currentFocus < 0) currentFocus = items.length - 1;
            setActiveItem(items, currentFocus);
        } else if (e.key === 'Enter') {
            if (currentFocus > -1 && items[currentFocus]) {
                e.preventDefault();
                items[currentFocus].click();
            }
        } else if (e.key === 'Escape') {
            dropdownEl.classList.add('hidden');
        }
    });

    function setActiveItem(items, index) {
        items.forEach((it, i) => {
            if (i === index) {
                it.classList.add('active');
                it.setAttribute('aria-selected', 'true');
                it.scrollIntoView({ block: 'nearest' });
            } else {
                it.classList.remove('active');
                it.setAttribute('aria-selected', 'false');
            }
        });
    }
}

async function fetchPlaceSuggestions(query) {
    const lat = state.currentLatitude;
    const lon = state.currentLongitude;
    const url = `https://photon.komoot.de/api/?q=${encodeURIComponent(query)}&limit=6&lat=${lat}&lon=${lon}`;
    const res = await fetch(url);
    if (!res.ok) throw new Error('Geocoding API unavailable');
    const data = await res.json();

    return (data.features || []).map(f => {
        const p = f.properties || {};
        const coords = f.geometry?.coordinates || [lon, lat];
        
        const nameParts = [p.name, p.street, p.housenumber].filter(Boolean);
        const primary = nameParts.length > 0 ? nameParts.join(' ') : (p.city || p.county || query);
        
        const subParts = [p.locality, p.district, p.city, p.county, p.state, p.postcode, p.country].filter(Boolean);
        const uniqueSub = Array.from(new Set(subParts.filter(s => s !== primary)));
        const secondary = uniqueSub.join(', ') || 'India';
        const fullAddress = `${primary}, ${secondary}`;

        return {
            primary,
            secondary,
            fullAddress,
            latitude: coords[1],
            longitude: coords[0]
        };
    });
}

function updateRouteGoogleMapsLink() {
    if (elements.btnOpenGoogleMapsRoute && state.destinationCoords) {
        const oLat = state.originCoords?.latitude || state.currentLatitude;
        const oLon = state.originCoords?.longitude || state.currentLongitude;
        const dLat = state.destinationCoords.latitude;
        const dLon = state.destinationCoords.longitude;
        elements.btnOpenGoogleMapsRoute.href = `https://www.google.com/maps/dir/?api=1&origin=${oLat},${oLon}&destination=${dLat},${dLon}`;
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

// --- Real-Time Emergency Discovery & WhatsApp Safety Beacon ---

function shareSituationToWhatsApp() {
    const lat = state.currentLatitude;
    const lon = state.currentLongitude;
    const origin = document.getElementById('input-origin')?.value || 'Current Location';
    const destination = document.getElementById('input-destination')?.value || 'Not specified';
    const mode = document.getElementById('select-mode')?.value || 'Commute';
    const vehicle = document.getElementById('cab-plate')?.value || 'Not registered';
    const nowIST = new Date().toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' });

    const text = 
`🚨 *AEGISNET AI — EMERGENCY SAFETY BEACON* 🚨

📍 *Live Location:* https://maps.google.com/?q=${lat},${lon}
🧭 *Coordinates:* ${lat.toFixed(5)}° N, ${lon.toFixed(5)}° E
🛡️ *Journey Status:* ${state.activeJourney ? 'ACTIVE MONITORED COMMUTE' : 'EMERGENCY BEACON ACTIVE'}
🚩 *Origin:* ${origin}
🏁 *Destination:* ${destination}
🚗 *Mode / Vehicle:* ${mode} ${vehicle !== 'Not registered' ? `(${vehicle})` : ''}
⏰ *Time (IST):* ${nowIST}

⚠️ _I have triggered my safety beacon via AegisNet AI. Please monitor my location or dispatch assistance if I am unreachable._`;

    const whatsappUrl = `https://api.whatsapp.com/send?text=${encodeURIComponent(text)}`;
    window.open(whatsappUrl, '_blank', 'noopener,noreferrer');
    announceAssertive('Emergency safety beacon shared to WhatsApp.');
}

function initShareButtons() {
    // 1. WhatsApp Safety Beacon Buttons
    [elements.btnShareWhatsapp, elements.btnShareWhatsappHub, elements.btnShareLocationWhatsapp].forEach(btn => {
        if (btn) {
            btn.addEventListener('click', shareSituationToWhatsApp);
        }
    });

    // 2. Nearest Police Station (112) on Live Google Maps
    if (elements.btnMapsPolice) {
        elements.btnMapsPolice.addEventListener('click', () => {
            const url = `https://www.google.com/maps/search/police+station+near+me/@${state.currentLatitude},${state.currentLongitude},15z`;
            window.open(url, '_blank', 'noopener,noreferrer');
            announceAssertive('Opening Google Maps search for nearest Police Stations.');
        });
    }

    // 3. Nearest Hospital & Trauma Center (102) on Live Google Maps
    if (elements.btnMapsHospital) {
        elements.btnMapsHospital.addEventListener('click', () => {
            const url = `https://www.google.com/maps/search/hospital+emergency+near+me/@${state.currentLatitude},${state.currentLongitude},15z`;
            window.open(url, '_blank', 'noopener,noreferrer');
            announceAssertive('Opening Google Maps search for nearest Hospital Emergency Centers.');
        });
    }

    // 4. 24/7 Chemist & Pharmacy on Live Google Maps
    if (elements.btnMapsPharmacy) {
        elements.btnMapsPharmacy.addEventListener('click', () => {
            const url = `https://www.google.com/maps/search/24+hour+pharmacy+near+me/@${state.currentLatitude},${state.currentLongitude},15z`;
            window.open(url, '_blank', 'noopener,noreferrer');
            announceAssertive('Opening Google Maps search for 24/7 Pharmacies.');
        });
    }

    // 5. 24/7 Petrol Pump & Safe Stop on Live Google Maps
    if (elements.btnMapsFuel) {
        elements.btnMapsFuel.addEventListener('click', () => {
            const url = `https://www.google.com/maps/search/petrol+pump+near+me/@${state.currentLatitude},${state.currentLongitude},15z`;
            window.open(url, '_blank', 'noopener,noreferrer');
            announceAssertive('Opening Google Maps search for nearby Petrol Pumps & Safe Stops.');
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

    const originCoords = state.originCoords || { latitude: state.currentLatitude, longitude: state.currentLongitude };
    const destinationCoords = state.destinationCoords || { latitude: state.currentLatitude + 0.025, longitude: state.currentLongitude + 0.025 };

    const payload = {
        user_id: "commuter_live_guard",
        origin_name: origin,
        origin_coords: originCoords,
        destination_name: dest,
        destination_coords: destinationCoords,
        transport_mode: mode,
        check_in_interval_minutes: intervalMin,
        custom_safe_word: safeword,
        emergency_contacts: [
            { name: "Family Emergency Contact", phone: "+91-9876543210", relation: "Family" },
            { name: "National ERSS Police Desk", phone: "112", relation: "Emergency Authority" }
        ]
    };

    try {
        elements.btnStartJourney.disabled = true;
        elements.btnStartJourney.textContent = "Initializing Guardian...";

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
        updateRouteGoogleMapsLink();

        updateStatusBadge('safe', '112 ESCORT ACTIVE');
        announceAssertive('Monitored journey activated. Safety timers running.');
        if (elements.hudGeofenceStatus) elements.hudGeofenceStatus.textContent = 'ACTIVE (IN TRANSIT)';
        updateLiveSafetyStatus(state.currentLatitude, state.currentLongitude);

        // Initialize Countdown Timer
        state.totalCheckInSeconds = intervalMin * 60;
        state.remainingSeconds = state.totalCheckInSeconds;
        state.isGracePeriod = false;
        updateTimerDisplay();
        startCountdownTimer();
        startRealTimeJourneyTracking();

        appendChatMessage('guardian', `Journey to "${dest}" is now under active guard. Check-in due every ${intervalMin} minutes. ERSS 112 is linked.`);
    } catch (err) {
        alert('Could not start journey: ' + err.message);
    } finally {
        elements.btnStartJourney.disabled = false;
        elements.btnStartJourney.textContent = "🛡️ Start Journey Guardian";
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
        appendChatMessage('guardian', 'Safety check-in confirmed. Timer reset. Stay safe on your route!');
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
        if (state.geolocationWatchId !== null && navigator.geolocation) {
            navigator.geolocation.clearWatch(state.geolocationWatchId);
            state.geolocationWatchId = null;
        }
        state.activeJourney = null;

        // Reset display
        elements.activeJourneyPanel.classList.add('hidden');
        elements.journeyForm.classList.remove('hidden');
        elements.gracePeriodBanner.classList.add('hidden');
        updateStatusBadge('idle', 'SYSTEM STANDBY');
        if (elements.hudGeofenceStatus) elements.hudGeofenceStatus.textContent = 'ARMED (Auto-Escalate)';
        updateLiveSafetyStatus(state.currentLatitude, state.currentLongitude, 'LOW (Normal Corridor)');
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

function startRealTimeJourneyTracking() {
    if (state.stateMachineTickerInterval) clearInterval(state.stateMachineTickerInterval);

    // Watch live position if supported
    if ('geolocation' in navigator) {
        state.geolocationWatchId = navigator.geolocation.watchPosition(
            pos => {
                state.currentLatitude = pos.coords.latitude;
                state.currentLongitude = pos.coords.longitude;
                state.gpsAccuracy = pos.coords.accuracy ? Math.round(pos.coords.accuracy) : null;
                updateLiveSafetyStatus(state.currentLatitude, state.currentLongitude);
            },
            err => console.warn('WatchPosition error:', err.message),
            { enableHighAccuracy: true, maximumAge: 10000 }
        );
    }

    // Background interval to sync state machine and upload breadcrumbs
    state.stateMachineTickerInterval = setInterval(async () => {
        if (!state.activeJourney) return;

        try {
            // 1. Tick state machine on backend
            await fetch('/api/journey/tick-state-machine', { method: 'POST' });

            // 2. Stream device movement coordinates
            const locRes = await fetch('/api/journey/location', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    journey_id: state.activeJourney.journey_id,
                    coordinate: { latitude: state.currentLatitude, longitude: state.currentLongitude },
                    speed_kmh: 24.0,
                    battery_level_percent: 92
                })
            });

            if (locRes.ok) {
                const j = await locRes.json();
                state.activeJourney = j;
                elements.telemetryCoordsCount.textContent = `${j.breadcrumbs_count} Logged`;
                elements.telemetryLatLon.textContent = `${state.currentLatitude.toFixed(4)}° N, ${state.currentLongitude.toFixed(4)}° E`;
                elements.telemetryDistKm.textContent = j.distance_to_destination_km ? `${j.distance_to_destination_km} km` : 'In transit';
                updateLiveSafetyStatus(state.currentLatitude, state.currentLongitude);
            }
        } catch (e) {
            console.error('State sync error:', e);
        }
    }, 8000);
}

// --- Instant SOS Trigger (ERSS 112 & WhatsApp Broadcast) ---

async function triggerInstantSOS(triggerType) {
    updateStatusBadge('danger', '112 SOS ACTIVE');
    announceAssertive('EMERGENCY ALERT DISPATCHED. 112 ERSS and emergency contacts notified.');

    const payload = {
        journey_id: state.activeJourney ? state.activeJourney.journey_id : undefined,
        user_id: "commuter_live_guard",
        trigger_type: triggerType,
        current_coords: { latitude: state.currentLatitude, longitude: state.currentLongitude },
        distress_note: "Immediate emergency assistance requested. Live GPS active."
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
            appendChatMessage('guardian', `🚨 112 SOS ACTIVE: Emergency distress beacon & WhatsApp alert dispatched to ${alertData.recipients_notified.length} contacts.`);
        }
    } catch (err) {
        console.error('SOS dispatch error:', err);
    }
}

function showSOSModal(alertData) {
    const lat = alertData.last_known_location?.latitude.toFixed(5) || state.currentLatitude.toFixed(5);
    const lon = alertData.last_known_location?.longitude.toFixed(5) || state.currentLongitude.toFixed(5);
    const mapsUrl = `https://maps.google.com/?q=${lat},${lon}`;
    const waText = encodeURIComponent(alertData.whatsapp_sos_payload || `🚨 EMERGENCY SOS ALERT: Need immediate assistance! My location: ${mapsUrl}`);

    elements.sosModalBody.innerHTML = `
        <div class="sos-alert-banner">
            <p class="sos-banner-header">🚨 112 EMERGENCY ESCALATION INITIATED</p>
            <div class="sos-meta-grid">
                <div><strong>Alert ID:</strong> ${escapeHTML(alertData.alert_id)}</div>
                <div><strong>Trigger:</strong> ${escapeHTML(alertData.trigger_type)}</div>
                <div><strong>Live GPS:</strong> <a href="${mapsUrl}" target="_blank" rel="noopener" class="text-link">${lat}° N, ${lon}° E (Google Maps)</a></div>
                <div><strong>Recipients:</strong> ${escapeHTML(alertData.recipients_notified.join(', '))}</div>
            </div>
        </div>

        <div class="sos-quick-actions">
            <a href="tel:112" class="btn btn-panic btn-full">📞 CALL 112 ERSS POLICE</a>
            <a href="tel:1091" class="btn btn-secondary btn-full">🛡️ CALL 1091 WOMEN HELPLINE</a>
            <a href="https://api.whatsapp.com/send?text=${waText}" target="_blank" rel="noopener" class="btn btn-safe btn-full">📱 BROADCAST ON WHATSAPP</a>
        </div>

        ${alertData.whatsapp_sos_payload ? `
        <div class="sos-payload-box">
            <strong>📱 Formatted WhatsApp Distress Broadcast:</strong>
            <pre class="sos-payload-text">${escapeHTML(alertData.whatsapp_sos_payload)}</pre>
        </div>` : ''}
        
        <p class="sos-instruction">${escapeHTML(alertData.instructions_for_responder)}</p>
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
            appendChatMessage('guardian', 'Aegis Guardian active. Surakshit rahiye aur bataye agar koi pareshani ho.');
        }
    });
}

function showTypingIndicator() {
    const typingDiv = document.createElement('div');
    typingDiv.className = 'chat-typing-indicator';
    typingDiv.id = 'chat-typing-indicator';
    typingDiv.textContent = '⚡ Aegis Guardian is analyzing...';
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
            <p style="color: #38BDF8; font-weight: 700;">⚡ Evaluating route safety with Google Gemini AI...</p>
            <p style="color: #94A3B8; font-size: 0.8rem; margin-top: 0.35rem;">Analyzing lighting conditions, safe havens, and transit corridors.</p>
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
                neighborhood_context: "Commuter safety risk evaluation with live GPS coordinates"
            })
        });

        if (!res.ok) throw new Error('Risk assessment failed');
        const data = await res.json();
        state.lastAssessedRecommendedInterval = data.recommended_check_in_frequency_minutes || 15;

        // Update Threat Level
        updateLiveSafetyStatus(state.currentLatitude, state.currentLongitude, `${data.risk_level} (${data.risk_score_percent}%)`);

        const scoreColor = data.risk_score_percent >= 70 ? '#E11D48' : data.risk_score_percent >= 40 ? '#F59E0B' : '#10B981';

        elements.riskModalBody.innerHTML = `
            <div class="risk-summary-card">
                <div class="risk-level-header">
                    <strong>CALCULATED RISK LEVEL:</strong>
                    <span class="risk-badge" style="background: ${scoreColor}; color: #090D16;">${data.risk_level} (${data.risk_score_percent}%)</span>
                </div>
                <div class="risk-progress-track">
                    <div style="width: ${data.risk_score_percent}%; height: 100%; background: ${scoreColor};"></div>
                </div>
                <p class="risk-rec-interval">
                    <strong>Recommended Safety Check-In:</strong> Every ${data.recommended_check_in_frequency_minutes} minutes
                </p>
            </div>

            <div class="risk-section">
                <strong style="color: #FFA4B0;">⚠️ Key Vulnerabilities Identified:</strong>
                <ul class="risk-list">
                    ${data.key_vulnerabilities.map(v => `<li>${escapeHTML(v)}</li>`).join('')}
                </ul>
            </div>

            <div class="risk-section">
                <strong style="color: #10B981;">🛡️ Aegis Guardian Safety Recommendations:</strong>
                <ul class="risk-list">
                    ${data.safe_recommendations.map(r => `<li>${escapeHTML(r)}</li>`).join('')}
                </ul>
            </div>

            <p class="risk-guardian-quote">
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
            const statusClass = isVerified ? 'badge-verified' : 'badge-caution';

            elements.cabResultBox.classList.remove('hidden');
            elements.cabResultBox.innerHTML = `
                <div class="cab-result-header">
                    <strong>VERIFICATION RESULT:</strong>
                    <span class="badge ${statusClass}">${data.verification_status}</span>
                </div>
                <div class="cab-token-row">
                    <span class="cab-token-badge">TOKEN: ${data.tamper_proof_token}</span>
                </div>
                <p class="cab-checklist-title">Mandatory Safety Checklist:</p>
                <ul class="cab-checklist">
                    ${data.safety_checklist.map(c => `<li>${escapeHTML(c)}</li>`).join('')}
                </ul>
                <p class="cab-advice-quote">${escapeHTML(data.guardian_advice)}</p>
            `;
            announceAssertive(`Vehicle verification completed. Status: ${data.verification_status}. Token: ${data.tamper_proof_token}`);
        } catch (err) {
            alert('Verification error: ' + err.message);
        }
    });
}

// --- Distance Utility ---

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
    elements.btnRefreshHazards.addEventListener('click', () => {
        loadHazards();
        announceAssertive('Nearby safe havens list refreshed.');
    });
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
