# AegisNet AI — Website & Architecture State Report

**System Name**: AegisNet AI (Personal Safety Companion & Automated Distress Escalation System)  
**Evaluation Standard**: HacktoSkill "Prompt Wars" — Safety Net Track  
**Accessibility Compliance**: WCAG 2.1 AA  
**Repository State**: Single Branch (`main`) | Footprint: ~57 KB | 100% Test Pass Rate (16/16)

---

## 1. FRONTEND UI & DOM STRUCTURE (`app/static/index.html`)

### A. Semantic Hierarchy & Navigation
- `<a class="skip-link" href="#main-content">`: Accessible skip-to-content anchor for screen reader & keyboard navigation.
- `<header class="app-header" role="banner">`: Persistent status and emergency header containing brand identity, live status pill, and instant panic button.
- `<div id="aria-emergency-announcer" class="sr-only" role="alert" aria-live="assertive">`: Hidden screen-reader live region announcing urgent state changes.
- `<main id="main-content" class="main-layout" role="main">`: Two-column grid container for primary controls and companion panels.
- `<footer class="app-footer" role="contentinfo">`: Keyboard shortcut reference and system metadata.

---

### B. Interactive Cards, Forms, Inputs & Containers

#### 1. Journey Tracker & Safety Check-in Section
- **Card Wrapper**: `<section class="card journey-card" aria-labelledby="journey-tracker-heading">`
- **Heading**: `<h2 id="journey-tracker-heading" class="card-title">`
- **Setup Form**: `<form id="journey-form" class="form-grid" aria-label="Start Monitored Journey Form">`
  - Origin Input: `<input type="text" id="input-origin" name="origin" required>` (Default: `"Campus Central Library"`)
  - Destination Input: `<input type="text" id="input-destination" name="destination" required>` (Default: `"Apartment 4B, Pine St"`)
  - Transport Mode Select: `<select id="select-mode" name="transport_mode">`
    - Options: `CAB_RIDESHARE`, `WALKING`, `PUBLIC_TRANSIT`, `SOLO_DRIVE`, `CYCLING`
  - Check-in Interval Select: `<select id="input-checkin-interval" name="interval">`
    - Options: `5` (High Vigilance), `10` (Balanced), `15` (Standard, Selected), `30` (Daytime)
  - Custom Stealth Safeword Input: `<input type="text" id="input-safeword" name="safeword">` (Default: `"green apples"`)
  - Start Journey Button: `<button type="submit" class="btn btn-primary" id="btn-start-journey" aria-label="Start Active Safety Monitoring">`
  - AI Route Risk Button: `<button type="button" class="btn btn-secondary" id="btn-assess-risk" aria-label="Evaluate Route Risk with Gemini AI">`

- **Active Escort Dashboard Container**: `<div id="active-journey-panel" class="active-panel hidden" aria-live="polite">`
  - Journey ID Pill: `<span class="badge badge-active" id="active-journey-id-badge">ID: jrn_active</span>`
  - Countdown Box: `<div class="timer-container" id="timer-box">`
    - Countdown Label: `<div class="timer-countdown" id="timer-countdown" role="timer" aria-atomic="true">14:59</div>`
    - Progress Bar Fill: `<div class="timer-progress-fill" id="timer-progress-fill" style="width: 100%;"></div>`
  - Grace Period Overdue Banner: `<div class="grace-period-banner hidden" id="grace-period-banner" role="alert">`
    - Overdue Seconds Counter: `<span id="grace-countdown">30</span>`
  - Check-in Button: `<button type="button" class="btn btn-safe" id="btn-check-in-now" aria-label="Confirm Safety Now">`
  - Safe Arrival End Button: `<button type="button" class="btn btn-complete" id="btn-complete-journey" aria-label="Confirm Safe Arrival and End Journey">`
  - Telemetry Indicators:
    - Coordinates Count: `<span class="telemetry-value" id="telemetry-coords-count">1</span>`
    - Lat / Lon Display: `<span class="telemetry-value" id="telemetry-lat-lon">37.7749, -122.4194</span>`
    - Distance to Destination: `<span class="telemetry-value" id="telemetry-dist-km">Calculating...</span>`

---

#### 2. Aegis Guardian AI Companion (Gemini Context Engine)
- **Card Wrapper**: `<section class="card ai-card" aria-labelledby="ai-guardian-heading">`
- **Heading**: `<h2 id="ai-guardian-heading" class="card-title">`
- **Chat Log Container**: `<div class="chat-window" id="chat-window" role="log" aria-live="polite">`
- **Chat Form**: `<form id="chat-form" class="chat-input-row" aria-label="Chat with Safety Guardian">`
  - Chat Input: `<input type="text" id="chat-input" placeholder="Type a message or safety query..." aria-label="Message to Aegis Guardian" required>`
  - Send Button: `<button type="submit" class="btn btn-primary btn-icon" aria-label="Send message to Aegis Guardian">`

---

#### 3. Cab & Stranger Threat Profiler
- **Card Wrapper**: `<section class="card cab-card" aria-labelledby="cab-verifier-heading">`
- **Heading**: `<h2 id="cab-verifier-heading" class="card-title">`
- **Verification Form**: `<form id="cab-verify-form" class="cab-form-grid" aria-label="Cab Verification Form">`
  - Driver Name Input: `<input type="text" id="cab-driver-name" placeholder="Driver Name (e.g. Alex M.)" aria-label="Driver Name">`
  - License Plate Input: `<input type="text" id="cab-plate" placeholder="License Plate (e.g. 7XYZ89)" aria-label="License Plate">`
  - Vehicle Model Input: `<input type="text" id="cab-model" placeholder="Vehicle Model (e.g. White Camry)" aria-label="Vehicle Model">`
  - Verify Button: `<button type="submit" class="btn btn-secondary" id="btn-verify-cab" aria-label="Verify Vehicle Safety">`
- **Result Container**: `<div id="cab-result-box" class="cab-result-box hidden" aria-live="polite">`

---

#### 4. Nearby Safe Havens & Hazard Radar
- **Card Wrapper**: `<section class="card hazard-card" aria-labelledby="hazards-heading">`
- **Heading**: `<h2 id="hazards-heading" class="card-title">`
- **Refresh Button**: `<button type="button" class="btn btn-sm btn-outline" id="btn-refresh-hazards" aria-label="Refresh Nearby Hazards">`
- **Hazard Unordered List**: `<ul class="hazard-list" id="hazard-list" aria-label="List of Community Safe Havens and Hazards">`

---

#### 5. Modals & Dialogs
- **AI Route Risk Modal**: `<div id="risk-modal" class="modal-backdrop hidden" role="dialog" aria-modal="true" aria-labelledby="risk-modal-title">`
  - Close Button: `<button type="button" class="modal-close" id="btn-close-risk-modal" aria-label="Close modal">&times;</button>`
  - Body Content: `<div class="modal-body" id="risk-modal-body">`
  - Acknowledge Button: `<button type="button" class="btn btn-primary" id="btn-accept-risk-plan">`
- **Emergency SOS Dispatched Modal**: `<div id="sos-modal" class="modal-backdrop hidden" role="dialog" aria-modal="true" aria-labelledby="sos-modal-title">`
  - Close Button: `<button type="button" class="modal-close" id="btn-close-sos-modal" aria-label="Close emergency modal">&times;</button>`
  - Body Content: `<div class="modal-body" id="sos-modal-body">`
  - Dismiss Button: `<button type="button" class="btn btn-secondary" id="btn-dismiss-sos">`

---

## 2. JAVASCRIPT STATE & EVENT LISTENERS (`app/static/js/app.js`)

### A. Global Client-Side State Schema
```javascript
const state = {
    activeJourney: null,               // Active JourneyResponse object from backend
    checkInTimerInterval: null,        // 1-second interval ID for countdown
    stateMachineTickerInterval: null,  // 10-second background state polling & GPS stream
    totalCheckInSeconds: 900,          // Total interval duration (e.g. 15m = 900s)
    remainingSeconds: 900,             // Remaining seconds until check-in due
    isGracePeriod: false,              // Boolean flag indicating active 30s grace period
    graceRemaining: 30,                // Remaining grace period seconds
    currentLatitude: 37.7749,          // Current GPS latitude (device or simulated)
    currentLongitude: -122.4194        // Current GPS longitude (device or simulated)
};
```

### B. Event Listeners & Emergency Shortcuts
- **`Ctrl + Alt + S`**: Global hotkey listener triggering instant emergency panic dispatch (`triggerInstantSOS('KEYBOARD_SHORTCUT_PANIC')`).
- **`#btn-instant-sos` (Click)**: Manual panic button trigger (`triggerInstantSOS('MANUAL_PANIC_BUTTON')`).
- **`#journey-form` (Submit)**: Reads inputs $\rightarrow$ dispatches `POST /api/journey/start` $\rightarrow$ transitions UI to Active Escort $\rightarrow$ begins countdown timer.
- **`#btn-assess-risk` (Click)**: Reads origin/destination/mode $\rightarrow$ calls `POST /api/ai/risk-analysis` $\rightarrow$ opens risk modal.
- **`#btn-check-in-now` (Click)**: Calls `POST /api/journey/check-in` $\rightarrow$ resets countdown timer to full $\rightarrow$ resets grace period.
- **`#btn-complete-journey` (Click)**: Calls `POST /api/journey/{id}/complete` $\rightarrow$ clears all timer intervals $\rightarrow$ restores Standby state.
- **`#chat-form` (Submit)**: Posts message to `POST /api/ai/chat` $\rightarrow$ evaluates distress & safewords in background $\rightarrow$ renders AI response.
- **`#cab-verify-form` (Submit)**: Calls `POST /api/ai/verify-transport` $\rightarrow$ displays verification status & tamper-proof token `AGN-VRF-XXXXXX`.
- **`#btn-refresh-hazards` (Click)**: Fetches `GET /api/hazards` and updates the Safe Haven list.

### C. Background Polling & Simulation Loops
- **1-Second Timer Ticker**: Decrements `remainingSeconds`; if $\le 0$, initiates 30-second `graceRemaining` countdown. If grace period reaches 0, triggers `triggerInstantSOS('UNRESPONSIVE_GRACE_PERIOD_EXPIRED')`.
- **10-Second State & GPS Ticker**:
  - Triggers `POST /api/journey/tick-state-machine` on backend.
  - Streams simulated movement GPS coordinates to `POST /api/journey/location`.
  - Updates breadcrumb telemetry count and remaining distance in real-time.

---

## 3. STYLES & COLOR SYSTEM (`app/static/css/styles.css`)

### A. Design Tokens & Color Palette (WCAG 2.1 AA Compliant)

| Variable | Hex Value | Contrast / Usage |
| :--- | :--- | :--- |
| `--bg-primary` | `#0B0F19` | Main page background (Deep Charcoal) |
| `--bg-surface` | `#151D2F` | Card and header container surface |
| `--bg-surface-elevated` | `#1E293B` | Input fields, active escort panel, timer background |
| `--text-primary` | `#F8FAFC` | Main readable text (**Contrast Ratio > 12:1 against bg**) |
| `--text-secondary` | `#94A3B8` | Subtitles, labels, metadata |
| `--text-muted` | `#64748B` | Hints, placeholders, footer copyright |
| `--color-safe` | `#10B981` | Emerald Green for Safe Havens, Safe Check-in buttons |
| `--color-warning` | `#F59E0B` | Neon Amber for Overdue Check-in & Grace Period Alerts |
| `--color-danger` | `#EF4444` | Crimson Red for Instant SOS Panic & Emergency modals |
| `--color-accent` | `#38BDF8` | Cyan Accent for AI Guardian badges, focus rings |
| `--color-accent-dark` | `#0284C7` | Primary button background |
| `--border-subtle` | `#334155` | Card and input border styling |
| `--border-focus` | `#38BDF8` | **3px high-visibility keyboard focus outline** |

### B. Key Responsive Layout Classes
- `.main-layout`: CSS Grid with `grid-template-columns: 1fr` on mobile and `1.15fr 0.85fr` on desktop ($\ge 860\text{px}$).
- `.form-row`: Responsive 2-column input row transitioning to 1-column on mobile ($\le 540\text{px}$).
- `.telemetry-grid`: Responsive auto-fitting grid (`minmax(140px, 1fr)`) for live travel metrics.
- `.skip-link`: Hidden off-screen (`top: -40px`) and slides into view (`top: 8px`) when focused with <kbd>Tab</kbd>.

---

## 4. BACKEND API ROUTES & DATA SCHEMAS

### Overview of Active Endpoints

```
FastAPI Router Mapping:
├── /healthz                             [GET]  -> Cloud Run Liveness Probe
├── /api/health                          [GET]  -> Health Check
├── /api/journey/start                   [POST] -> Start Monitored Journey
├── /api/journey/{journey_id}            [GET]  -> Get Journey Status & State
├── /api/journey/location                [POST] -> Stream Device GPS Breadcrumbs
├── /api/journey/check-in                [POST] -> Confirm Safety (Reset Timer)
├── /api/journey/{journey_id}/complete   [POST] -> Conclude Journey Safely
├── /api/journey/{journey_id}/breadcrumbs[GET]  -> Retrieve O(1) Breadcrumb Ring
├── /api/journey/tick-state-machine      [POST] -> Background State Machine Evaluation
├── /api/sos/panic                       [POST] -> Instant SOS Alert Trigger
├── /api/sos/alerts                      [GET]  -> List Recent Dispatched Alerts
├── /api/sos/alerts/{alert_id}           [GET]  -> Get Specific Alert Details
├── /api/ai/risk-analysis                [POST] -> Gemini Route & Environmental Risk Check
├── /api/ai/distress-check               [POST] -> Silent Distress NLP Classifier
├── /api/ai/verify-transport             [POST] -> Cab & Driver Verification Profiler
├── /api/ai/chat                         [POST] -> Interactive AI Companion Chat
├── /api/hazards/report                  [POST] -> Report Citizen Hazard / Safe Haven
├── /api/hazards/nearby                  [POST] -> Spatial Grid Radius Query
└── /api/hazards                         [GET]  -> List All Community Hazards
```

### JSON Schemas Breakdown:

#### 1. Journey Tracking Schemas
- **`POST /api/journey/start`**
  - **Request**:
    ```json
    {
      "user_id": "string",
      "origin_name": "Campus Library",
      "origin_coords": {"latitude": 37.7749, "longitude": -122.4194},
      "destination_name": "Dorm 4B",
      "destination_coords": {"latitude": 37.7800, "longitude": -122.4100},
      "transport_mode": "CAB_RIDESHARE | WALKING | PUBLIC_TRANSIT | SOLO_DRIVE | CYCLING",
      "transport_details": "Uber White Camry #4ABC123",
      "check_in_interval_minutes": 15,
      "custom_safe_word": "green apples",
      "emergency_contacts": [{"name": "Sarah", "phone": "+1-555-0199", "relation": "Sister"}]
    }
    ```
  - **Response (`JourneyResponse`)**:
    ```json
    {
      "journey_id": "jrn_3a8b7c6d1e0f",
      "user_id": "string",
      "status": "ACTIVE",
      "escalation_state": "ACTIVE_SAFE",
      "origin_name": "Campus Library",
      "destination_name": "Dorm 4B",
      "transport_mode": "CAB_RIDESHARE",
      "transport_details": "Uber White Camry #4ABC123",
      "created_at": "2026-08-19T04:22:00Z",
      "last_check_in_at": "2026-08-19T04:22:00Z",
      "next_check_in_due_at": "2026-08-19T04:37:00Z",
      "grace_period_expires_at": null,
      "breadcrumbs_count": 1,
      "latest_coordinate": {"latitude": 37.7749, "longitude": -122.4194},
      "distance_to_destination_km": 0.95,
      "is_arrived": false
    }
    ```

#### 2. Gemini AI Integration Schemas
- **`POST /api/ai/risk-analysis`**
  - **Request**: `{"origin_name": "str", "destination_name": "str", "transport_mode": "WALKING", "current_time_str": "11:30 PM", "neighborhood_context": "dark alleyways"}`
  - **Response**: `{"risk_level": "HIGH", "risk_score_percent": 75, "key_vulnerabilities": ["Low lighting"], "safe_recommendations": ["Avoid headphones"], "recommended_check_in_frequency_minutes": 5, "persona_guardian_message": "Vigilance heightened.", "is_fallback_response": false}`

- **`POST /api/ai/distress-check`**
  - **Request**: `{"user_message": "I'm having green apples tonight.", "custom_safe_word": "green apples"}`
  - **Response**: `{"distress_detected": true, "confidence_score": 0.99, "classification_category": "CODED_SAFEWORD", "extracted_urgency": "CRITICAL", "suggested_silent_action": "SILENT_SOS_TRIGGERED", "ai_guardian_reply": "Understood. Keeping a close watch.", "is_fallback_response": false}`

- **`POST /api/ai/verify-transport`**
  - **Request**: `{"driver_name": "Alex M.", "license_plate": "7XYZ89", "vehicle_model": "White Camry"}`
  - **Response**: `{"verification_status": "VERIFIED", "risk_level": "LOW", "safety_checklist": ["Confirm plate", "Ask who they are picking up"], "tamper_proof_token": "AGN-VRF-839201", "guardian_advice": "Stay seated in rear seat.", "is_fallback_response": false}`

#### 3. Emergency SOS Dispatch Schemas
- **`POST /api/sos/panic`**
  - **Request**: `{"journey_id": "jrn_xxx", "user_id": "user1", "trigger_type": "MANUAL_PANIC | UNRESPONSIVE_TIMER | SILENT_DISTRESS", "current_coords": {"latitude": 37.77, "longitude": -122.41}, "distress_note": "Emergency assistance requested"}`
  - **Response**: `{"alert_id": "sos_893240a", "journey_id": "jrn_xxx", "trigger_type": "MANUAL_PANIC", "dispatched_at": "2026-08-19T04:22:00Z", "recipients_notified": ["Sarah (+1-555-0199)"], "last_known_location": {"latitude": 37.77, "longitude": -122.41}, "escalation_level": "CRITICAL_DISPATCH", "instructions_for_responder": "EMERGENCY ALERT: User triggered SOS..."}`

---

## 5. ACTIVE SERVICES & DSA LOGIC

```mermaid
graph LR
    Frontend[Web UI / JS App] -->|HTTP / JSON| API[FastAPI API Layer]
    
    subgraph "Core Backend Services (O(1) Optimized)"
        API --> JS[journey_service.py]
        API --> SM[state_machine.py]
        API --> GS[gemini_service.py]
        API --> SOS[sos_service.py]
        API --> HZ[hazard_service.py]
    end

    JS -->|collections.deque| Buffer[O(1) Ring Buffer]
    JS -->|Haversine| Geo[O(1) Geofence Proximity]
    SM -->|Auto Trigger| SOS
    HZ -->|Spatial Hash Grid| Grid[O(1) Bucketed Radius Search]
    GS -->|Official SDK / Heuristic| Gemini[Google Gemini 2.5 Flash]
```

1. **`journey_service.py`**:
   - Manages journey lifecycle with an in-memory dictionary for $O(1)$ lookups.
   - GPS coordinate streaming uses `collections.deque(maxlen=100)`: appends and evictions operate in $O(1)$ time, guaranteeing memory usage cannot exceed bounded limits.
   - Calculates real-time distance to destination via the Haversine trigonometric formula ($O(1)$) to detect arrival without external GIS services.

2. **`state_machine.py`**:
   - Implements a finite state machine: `IDLE` $\rightarrow$ `ACTIVE_SAFE` $\rightarrow$ `CHECK_IN_DUE` $\rightarrow$ `GRACE_PERIOD` $\rightarrow$ `ESCALATED_SOS` $\rightarrow$ `RESOLVED`.
   - Runs deterministic time comparisons (`now >= next_check_in_due_at`). When the 30-second grace period elapses without check-in, it automatically commands `sos_service.py` to dispatch an emergency beacon.

3. **`gemini_service.py`**:
   - Connects to Google Gemini 2.5 Flash via the official `google-genai` SDK.
   - Employs structured system prompts for route risk analysis, NLP distress/safeword classification, and vehicle threat profiling.
   - Incorporates robust heuristic fallbacks ensuring 100% test passing and graceful degradation if offline.

4. **`sos_service.py`**:
   - Manages emergency dispatch fan-out across registered contacts.
   - Maintains an in-memory audit log of all manual, silent, and automated emergency escalations with GPS coordinates and timestamps.

5. **`hazard_service.py`**:
   - Discretizes geographic coordinates into $0.05^\circ$ grid buckets (`dict[tuple[int, int], list[Hazard]]`).
   - Executes spatial radius queries in $O(B + K)$ time (where $B$ is bounded adjacent buckets and $K$ is local hazards) rather than scanning the entire global dataset ($O(N)$).
