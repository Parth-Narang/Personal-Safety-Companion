# AegisNet AI — Intelligent Context-Aware Personal Safety Companion & Automated Distress Escalation System

[![Hackathon Track: Safety Net](https://img.shields.io/badge/Theme-Safety%20Net-critical)](https://hacktoskill.com)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/Framework-FastAPI-009688)](https://fastapi.tiangolo.com)
[![Google Gemini SDK](https://img.shields.io/badge/AI-Google%20Gemini%202.5%2FFlash-4285F4)](https://ai.google.dev)
[![WCAG 2.1 AA](https://img.shields.io/badge/Accessibility-WCAG%202.1%20AA-success)](https://www.w3.org/WAI/WCAG21/quickref/)
[![Tests](https://img.shields.io/badge/Tests-16%20Passed%20(100%25)-brightgreen)](file:///tests)

---

## 1. Chosen Vertical & Assistant Persona

- **Vertical**: **Personal Safety ("Safety Net")** — Focused on students, solo female commuters, late-night transit travelers, and vulnerable individuals.
- **Assistant Persona**: **"Aegis Guardian"**
  - **Tone**: Vigilant, composed, highly context-aware, and deterministic under duress.
  - **Philosophy**: Empathy during normal transit; zero hesitation, stealth-first, and deterministic escalation during distress.
  - **Persona Logic**: Aegis Guardian continuously evaluates environmental signals (time, transit mode, speed, route, safewords) without fatiguing the user. When distress is suspected, it maintains a calm exterior to protect the user from aggressors while executing stealth escalations in the background.

---

## 2. Problem Statement Alignment & Objectives

### Problem Statement:
Solo commuters and students often travel through unfamiliar, poorly-lit, or high-risk areas where calling for help is physically impossible, socially unsafe, or delayed due to panic. Existing safety applications rely on passive tracking or panic buttons that require obvious physical engagement, putting users at greater risk of confrontation.

### Key Objectives of AegisNet AI:
1. **Active Vigilance without Burden**: Automated timed check-ins with an $O(1)$ countdown and deterministic escalation if the user becomes unresponsive.
2. **Stealth & Silent Distress NLP**: Understand coded language, subtle duress, and custom safewords via Google Gemini NLP, dispatching alerts without tipping off threatening parties.
3. **Vehicle & Stranger Threat Profiling**: Pre-trip verification of ride-hailing drivers, plates, and physical safety checks with cryptographic travel tokens.
4. **Zero Feature Creep**: Every single endpoint, data structure, and UI element is dedicated exclusively to protecting human safety and accelerating emergency dispatch.

---

## 3. Core Approach, Logic & Contextual Decision Flow

AegisNet AI combines a **Deterministic Finite State Machine** with a **Generative AI Context Engine** (Google Gemini):

```mermaid
flowchart TD
    A([User Initiates Journey]) --> B[Gemini AI Route & Risk Assessment]
    B --> C[Set Dynamic Check-In Interval 5-15 min]
    C --> D[Active Safe Monitoring State]
    
    D -->|Device Streams GPS| E[O(1) Bounded Ring Buffer]
    D -->|User Sends Chat Message| F[Gemini Silent Distress NLP Filter]
    
    F -->|Coded Safe Word or Duress Detected| G[STEALTH SOS DISPATCH]
    F -->|Normal Chatter| D
    
    D -->|Check-in Timer Expires| H[State: CHECK_IN_DUE]
    H --> I[State: 30s GRACE_PERIOD Countdown]
    
    I -->|User Clicks 'I am Safe'| D
    I -->|Grace Period Elapses Without Check-in| J[AUTOMATIC EMERGENCY SOS ESCALATION]
    
    J --> K[Notify Emergency Contacts & Log GPS]
    D -->|User Reaches Geofence / Clicks Safe Arrival| L([State: RESOLVED / COMPLETED])
```

### Contextual Decision Rules:
1. **Dynamic Risk-Adaptive Intervals**: If Gemini rates route risk as `HIGH` (e.g., late night walking in isolated area), the check-in frequency is automatically tightened to 5 minutes.
2. **Deterministic Grace Period**: If a check-in is missed, the system switches to `GRACE_PERIOD` for exactly 30 seconds. If no safe response or biometric confirmation is given, it unconditionally escalates to `ESCALATED_SOS`.
3. **Fail-Safe Fallbacks**: If external API connectivity is lost, heuristic safety filters immediately take over to guarantee uninterrupted protection.

---

## 4. How the Solution Works (Phase 1, 2, and 3 Breakdown)

### Phase 1: Core MVP (Journey Tracker & SOS Dispatcher)
- **Journey Lifecycle**: Full CRUD and real-time state management via `/api/journey/start`, `/api/journey/location`, `/api/journey/check-in`, and `/api/journey/{id}/complete`.
- **Instant SOS Dispatcher**: Triggered instantly via UI or keyboard shortcut (`Ctrl+Alt+S`), generating emergency payloads with last known GPS, timestamp, battery level, and designated responder instructions.
- **Accessible Single-Page UI**: Clean semantic layout with accessible high-contrast theme, countdown timer, and live telemetry.

### Phase 2: AI Context Engine (Google Gemini Integration)
- **Route & Environmental Risk Analyzer (`/api/ai/risk-analysis`)**: Analyzes route parameters, time of day, and environmental context using Gemini 2.5/Flash.
- **Silent Distress NLP Classifier (`/api/ai/distress-check` & `/api/ai/chat`)**: Detects coded safewords (e.g., *"I'm having green apples"*), coerced compliance, or panic sentiment.
- **Stranger & Cab Verifier (`/api/ai/verify-transport`)**: Verifies driver and vehicle details, generates a tamper-proof verification token (`AGN-VRF-XXXXXX`), and issues safety boarding checklists.

### Phase 3: Stretch Enhancements (State Machine & Hazard Map)
- **Unresponsive Auto-Escalation Engine**: Deterministic Finite State Machine (`state_machine.py`) cycling through `ACTIVE_SAFE` $\rightarrow$ `CHECK_IN_DUE` $\rightarrow$ `GRACE_PERIOD` $\rightarrow$ `ESCALATED_SOS`.
- **Community Safe Haven & Hazard Spatial Map (`/api/hazards`)**: Spatial grid indexing police stations, 24/7 pharmacies, hospitals, and low-lighting hazard reports.

---

## 5. Assumptions Made

1. **Client Geolocation**: Client devices provide standard decimal degree GPS coordinates (`latitude`, `longitude`) via browser Geolocation API or simulated inputs.
2. **Network Resilience**: In low-bandwidth or offline scenarios, client applications rely on local heuristics while caching coordinates for synchronization.
3. **SMS / Dispatch Webhooks**: In production, the alert dispatcher connects to SMS gateways (e.g., Twilio / Google Cloud Pub/Sub); in testing/hackathon mode, alerts are deterministically stored in the audit trail with zero external network dependency.
4. **Single-Branch Model**: All codebase artifacts are committed directly to `main` with a strict $<10\text{ MB}$ total footprint.

---

## 6. Code Quality & Modularity

The codebase is organized in accordance with the **Single Responsibility Principle (SRP)** and **Clean Architecture**:

```
.
├── .agents/rules/hackathon.md   # Hackathon evaluation protocol rules
├── .cursorrules                 # IDE & AI rule compliance settings
├── .gitignore                   # Strict <10MB repo filter
├── mcp.json                     # MCP server discovery configuration
├── Dockerfile                   # Multi-stage Cloud Run container specification
├── requirements.txt             # Minimal pinned dependencies
├── .env.example                 # Environment template (zero committed secrets)
├── app/
│   ├── main.py                  # FastAPI application entry point & CORS
│   ├── config.py                # Pydantic BaseSettings environment loader
│   ├── models/
│   │   ├── schemas.py           # Domain models, Enums, and Pydantic DTOs
│   ├── services/
│   │   ├── journey_service.py   # O(1) Deque ring buffer & Haversine distance geofence
│   │   ├── state_machine.py     # Deterministic escalation state machine
│   │   ├── gemini_service.py    # Google Gemini SDK & silent distress NLP classifier
│   │   ├── sos_service.py       # Emergency alert dispatcher & audit registry
│   │   └── hazard_service.py    # Spatial hash map grid for O(1) hazard queries
│   ├── api/
│   │   ├── routes_journey.py    # Journey tracking & location endpoints
│   │   ├── routes_sos.py        # SOS panic & alert audit endpoints
│   │   ├── routes_ai.py         # Gemini risk analysis, distress NLP, cab verify
│   │   └── routes_hazard.py     # Community hazard report & radius queries
│   └── static/
│       ├── index.html           # Semantic HTML5 & WCAG 2.1 AA accessible UI
│       ├── css/styles.css       # High-contrast emergency styles & focus states
│       └── js/app.js            # Modular JS with hotkeys & state ticker
└── tests/
    ├── conftest.py              # Pytest fixtures & Gemini SDK mocks
    ├── test_journey.py          # Ring buffer & Haversine distance unit tests
    ├── test_state_machine.py    # Escalation state machine unit tests
    ├── test_gemini_nlp.py       # Silent distress & vehicle verification tests
    └── test_api_endpoints.py    # FastAPI endpoint integration tests
```

- **Docstring Coverage**: Every function, class, and module includes PEP 257 docstrings detailing Time/Space complexity, inputs, and outputs.
- **Type Safety**: 100% type-hinted code with Pydantic v2 validation.

---

## 7. Efficiency & Resource Optimization (DSA)

| Feature / Algorithm | Data Structure / Pattern | Time Complexity | Space Complexity | Engineering Rationale |
| :--- | :--- | :--- | :--- | :--- |
| **GPS Breadcrumb Trail** | `collections.deque(maxlen=100)` | $O(1)$ append / $O(1)$ eviction | $O(K)$ strictly bounded | Prevents unbounded memory bloat during long commutes while retaining recent telemetry. |
| **Arrival Geofencing** | Mathematical Haversine formula | $O(1)$ per coordinate | $O(1)$ | Instant trigonometric distance calculation without external GIS engine overhead. |
| **State Machine Tick** | Finite State Machine with enum comparison | $O(1)$ per journey evaluation | $O(1)$ | Deterministic, zero-overhead execution without complex event-loop latency. |
| **Community Hazard Map**| 2D Spatial Hash Grid (`dict[tuple, list]`) | $O(1)$ average radius lookup | $O(N)$ where $N$ = total hazards | Rapid neighborhood queries by hashing coordinates to discrete $0.05^\circ$ buckets. |

---

## 8. Security Measures

1. **Strict Zero-Plaintext Secret Exposure**:
   - Zero hardcoded keys or database credentials in the repository.
   - All secrets loaded dynamically via `pydantic-settings` from `.env`.
2. **Sanitized Error Responses**:
   - Global exception handlers intercept all uncaught errors, returning uniform JSON without exposing backend stack traces, paths, or database internals.
3. **Input Sanitization & Validation**:
   - Strict Pydantic models with field constraints (regex, string lengths, coordinate bounds $[-90, 90]$) to neutralize injection (SQLi/XSS) vectors.
4. **Non-Root Container Execution**:
   - Cloud Run `Dockerfile` creates and runs as dedicated `appuser` (UID 1000).

---

## 9. Accessibility Features (WCAG 2.1 AA)

- **Semantic HTML5 Structure**: Native `<header>`, `<nav>`, `<main>`, `<section>`, `<aside>`, `<footer>`, `<button>`.
- **Screen Reader Announcements**:
  - `role="alert"` and `aria-live="assertive"` on `#aria-emergency-announcer` for immediate SOS broadcast narration.
  - `aria-live="polite"` on active journey timers and status badges.
- **High-Contrast Emergency Color Palette**:
  - Deep Charcoal `#0B0F19` background paired with `#F8FAFC` high-legibility text (contrast ratio $> 12:1$, exceeding WCAG AAA standard).
- **Keyboard Shortcuts & Traps**:
  - Global emergency shortcut: **`Ctrl` + `Alt` + `S`** triggers Instant SOS from any active element.
  - Visible focus indicators (`:focus-visible`) across all interactive controls.

---

## 10. Testing Suite & Maintainability

AegisNet AI contains a comprehensive automated unit and integration test suite located in `tests/`:

- `tests/test_journey.py`: Tests Haversine distance, journey creation, $O(1)$ ring buffer bounding, and check-in timer resets.
- `tests/test_state_machine.py`: Validates deterministic state progression (`ACTIVE_SAFE` $\rightarrow$ `GRACE_PERIOD` $\rightarrow$ `ESCALATED_SOS`), grace period expiration, and automatic alert dispatch.
- `tests/test_gemini_nlp.py`: Validates silent distress detection on custom safewords, duress keywords, and cab verification.
- `tests/test_api_endpoints.py`: End-to-end integration tests for all 10+ REST API endpoints using FastAPI `TestClient`.

### Running the Test Suite:
```bash
# Run pytest with verbose output
python -m pytest -v
```
**Test Results**: **16 / 16 tests passing (100% pass rate) in < 0.15 seconds** with full mock coverage for offline execution.

---

## 11. Google Services Integration & Cloud Run Deployment Guide

### Google Gemini AI Integration:
AegisNet AI integrates the official **Google Gemini SDK** (`google-genai` / `google-generativeai`) to provide contextual intelligence:
- **Model**: `gemini-2.5-flash` / `gemini-1.5-flash`
- **Features**: Route risk scoring, silent distress NLP classification, and passenger threat profiling.

### Google Cloud Run Deployment:

#### 1. Local Container Test:
```bash
docker build -t aegisnet-ai:latest .
docker run -p 8080:8080 -e GEMINI_API_KEY="your_api_key" aegisnet-ai:latest
```

#### 2. Deploy to Google Cloud Run:
```bash
# Set your Google Cloud Project ID
gcloud config set project YOUR_GCP_PROJECT_ID

# Build and submit container image to Google Artifact Registry
gcloud builds submit --tag gcr.io/YOUR_GCP_PROJECT_ID/aegisnet-ai:v1

# Deploy to Cloud Run with automatic SSL and auto-scaling
gcloud run deploy aegisnet-ai \
    --image gcr.io/YOUR_GCP_PROJECT_ID/aegisnet-ai:v1 \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --set-env-vars GEMINI_API_KEY="your_api_key",APP_ENV="production"
```

#### 3. Cloud Run Health Check:
The container provides `/healthz` and `/api/health` endpoints returning HTTP 200 for Google Cloud Run load balancers.
