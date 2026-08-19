# HACKATHON EVALUATION PROTOCOL (WEIGHTED IMPACT MATRIX)

## [TIER 1: HIGH IMPACT - PRIMARY SCORING DRIVERS]
1. PROBLEM STATEMENT ALIGNMENT & PERSONA LOGIC:
   - Target the exact Safety Net challenge and user pain points.
   - Assistant Persona: Vigilant, calm, context-aware safety guardian for vulnerable situations.
   - Zero feature creep: Every module must directly protect the user or assist community safety.

2. CODE QUALITY & ARCHITECTURE:
   - Clean, modular, production-ready codebase following the Single Responsibility Principle.
   - Adhere to strict language standards (e.g., PEP 8, TypeScript strict mode).
   - Comprehensive docstrings and comments on every function/module explaining inputs, outputs, and business logic. No magic numbers.

## [TIER 2: MEDIUM IMPACT - SYSTEM INTEGRITY]
3. EFFICIENCY & RESOURCE UTILIZATION:
   - Optimal Time and Space Complexity (O(1), O(log N), O(N)).
   - Implement efficient data structures for coordinate tracking, risk logs, and event handling.
   - Zero dead code, zero unused dependencies, and minimal memory footprint.

4. SECURITY & SAFE PRACTICES:
   - FATAL ERROR if API keys or secrets are committed in plaintext. Force all configuration into `.env`.
   - Sanitize and validate all user inputs (prevent SQLi, XSS). Return generic, sanitized error messages without exposing backend stack traces.

## [TIER 3: LOW IMPACT - MANDATORY POLISH]
5. ACCESSIBILITY:
   - Semantic HTML (<nav>, <main>, <article>, <section>, <button>).
   - Explicit ARIA attributes (`aria-label`, `aria-expanded`, `role`) on all interactive controls, SOS triggers, and modals.
   - WCAG 2.1 AA color contrast and full keyboard navigation for rapid emergency access.

6. TESTING & MAINTAINABILITY:
   - Maintain a dedicated `tests/` directory with automated unit tests for core decision-making flows and alert dispatches.
   - Mock all external/Google API calls for instant, offline test execution.

## [TIER 4: PLATFORM REQUIREMENTS]
7. GOOGLE SERVICES INTEGRATION:
   - Official Google Gemini SDK integration for risk evaluation, NLP distress classification, and safety advice.
   - Provide a production-ready `Dockerfile` optimized for Google Cloud Run deployment.

8. PARSER-OPTIMIZED README.md:
   - Maintain a `README.md` containing these exact required sections:
     - ## 1. Chosen Vertical & Assistant Persona
     - ## 2. Problem Statement Alignment & Objectives
     - ## 3. Core Approach, Logic & Contextual Decision Flow
     - ## 4. How the Solution Works (Phase 1, 2, and 3 Breakdown)
     - ## 5. Assumptions Made
     - ## 6. Code Quality & Modularity
     - ## 7. Efficiency & Resource Optimization (DSA)
     - ## 8. Security Measures
     - ## 9. Accessibility Features
     - ## 10. Testing Suite & Maintainability
     - ## 11. Google Services Integration & Cloud Run Deployment Guide
