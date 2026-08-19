---
name: Vector Control
colors:
  surface: '#121415'
  surface-dim: '#121415'
  surface-bright: '#38393a'
  surface-container-lowest: '#0c0e0f'
  surface-container-low: '#1a1c1d'
  surface-container: '#1e2021'
  surface-container-high: '#282a2b'
  surface-container-highest: '#333536'
  on-surface: '#e2e2e3'
  on-surface-variant: '#c7c6cb'
  inverse-surface: '#e2e2e3'
  inverse-on-surface: '#2f3132'
  outline: '#919095'
  outline-variant: '#46464b'
  surface-tint: '#c7c6cd'
  primary: '#c7c6cd'
  on-primary: '#2f3036'
  primary-container: '#090a0f'
  on-primary-container: '#797980'
  inverse-primary: '#5e5e64'
  secondary: '#c0c6dc'
  on-secondary: '#2a3041'
  secondary-container: '#43495b'
  on-secondary-container: '#b2b8ce'
  tertiary: '#ffb3b6'
  on-tertiary: '#68001a'
  tertiary-container: '#200003'
  on-tertiary-container: '#e9254d'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#e3e1e9'
  primary-fixed-dim: '#c7c6cd'
  on-primary-fixed: '#1a1b21'
  on-primary-fixed-variant: '#46464c'
  secondary-fixed: '#dce2f9'
  secondary-fixed-dim: '#c0c6dc'
  on-secondary-fixed: '#151b2b'
  on-secondary-fixed-variant: '#404658'
  tertiary-fixed: '#ffdada'
  tertiary-fixed-dim: '#ffb3b6'
  on-tertiary-fixed: '#40000c'
  on-tertiary-fixed-variant: '#920028'
  background: '#121415'
  on-background: '#e2e2e3'
  surface-variant: '#333536'
typography:
  display-telemetry:
    fontFamily: JetBrains Mono
    fontSize: 48px
    fontWeight: '700'
    lineHeight: '1.1'
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: JetBrains Mono
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
    letterSpacing: 0.02em
  headline-md:
    fontFamily: JetBrains Mono
    fontSize: 18px
    fontWeight: '600'
    lineHeight: 24px
  body-lg:
    fontFamily: JetBrains Mono
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  body-md:
    fontFamily: JetBrains Mono
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  label-caps:
    fontFamily: JetBrains Mono
    fontSize: 12px
    fontWeight: '700'
    lineHeight: 16px
    letterSpacing: 0.08em
  label-sm:
    fontFamily: JetBrains Mono
    fontSize: 11px
    fontWeight: '500'
    lineHeight: 14px
  code-sm:
    fontFamily: JetBrains Mono
    fontSize: 12px
    fontWeight: '400'
    lineHeight: 16px
spacing:
  unit: 4px
  gutter: 16px
  margin: 24px
  container-padding: 12px
  stack-tight: 4px
  stack-base: 8px
---

## Brand & Style
This design system is built for mission-critical aerospace environments and safety hardware interfaces. The personality is authoritative, precise, and utilitarian, evoking the high-stakes atmosphere of a launch control center. 

The aesthetic follows a **Technical Minimalism** approach combined with **Industrial Brutalism**. It prioritizes information density and instant legibility over decorative flourishes. Visual hierarchy is established through rigid grid alignment and color-coded status indicators rather than depth or shadows. Every pixel serves a functional purpose, with no use of gradients, blurs, or rounded corners to ensure maximum clarity on high-resolution monitoring hardware.

## Colors
The palette is engineered for high-stress monitoring environments where light pollution must be minimized. 

- **Foundational Surfaces:** The base uses Matte Obsidian for deep contrast. Interactive and grouped surfaces use Carbon Slate to provide subtle separation without breaking the dark-room environment.
- **Precision Borders:** 1px borders in Precision Slate are the primary method for defining UI boundaries.
- **Semantic Accents:** Color is used strictly for state and status. 
    - **Crimson Flare:** Reserved for immediate intervention and critical system failure.
    - **Technical Amber:** Used for out-of-tolerance warnings and non-critical hardware alerts.
    - **Precision Emerald:** Indicates nominal operation, safety clearance, and active systems.
- **Text Tiers:** Primary telemetry and data use Off-White for maximum readability. Metadata and labels use Cool Slate to recede visually, focusing the eye on the data.

## Typography
This design system utilizes **JetBrains Mono** exclusively for all roles to maintain a consistent technical cadence. The monospaced nature ensures that numerical telemetry, timers, and coordinates do not shift horizontally as values change, which is vital for real-time monitoring.

- **Scale:** Use `display-telemetry` for primary mission clocks and critical KPIs.
- **Labels:** All data labels should use `label-caps` in `text_cool_slate` to provide clear categorization without competing with the data.
- **Alignment:** Numbers should always be right-aligned or decimal-aligned in data tables to allow for instant visual comparison.
- **Responsive:** On mobile devices, `display-telemetry` scales down to 32px.

## Layout & Spacing
The layout follows a **High-Density Fixed Grid** system based on a 4px baseline unit. 

- **Structure:** Use a 12-column grid for desktop views. Content is contained within "Modules"—rigidly defined rectangular containers that snap to the grid.
- **Density:** Information density is high. Use `stack-tight` (4px) for related label-value pairs and `stack-base` (8px) for separating logical sections within a module.
- **Gutters:** 16px gutters are mandatory between modules to ensure visual separation in the absence of shadows.
- **Mobile:** On mobile devices, the grid collapses to a single column with 12px horizontal margins. High-priority telemetry modules are pinned to the top of the viewport.

## Elevation & Depth
Elevation is communicated solely through **Tonal Layering** and **Precision Outlining**. 

- **Level 0 (Base):** #090A0F. Used for the overall application backdrop.
- **Level 1 (Module):** #131620. All content containers, cards, and panels. 
- **Borders:** Every container must have a 1px solid border (#262C3D). 
- **State Changes:** Hover or active states are indicated by increasing the border brightness or changing the border color to the primary status color (e.g., a critical module gets a 1px #E11D48 border).
- **No Shadows:** Shadows are strictly prohibited. Depth is binary; an element is either on the base or on a surface.

## Shapes
The shape language is strictly **Rectilinear**.

- **Corners:** All UI elements, including buttons, inputs, cards, and dropdowns, must have 0px corner radii (Square Edges). 
- **Visual Logic:** Square edges reinforce the industrial, hardware-centric nature of the design system and ensure that 1px borders remain crisp and pixel-perfect across all display types.

## Components
- **Buttons:** Solid #262C3D background with Off-White text. High-priority "Action" buttons use a 1px border of the relevant status color. No gradients. State change is a simple background color shift to a lighter slate.
- **Status Chips:** Rectangular boxes with 1px borders matching the status color. Background is a 10% opacity tint of the status color. Text is uppercase `label-sm`.
- **Inputs:** Dark #090A0F background with a 1px #262C3D border. Focus state changes border to #F4F4F5.
- **Telemetry Cards:** Must contain a `label-caps` header, a primary value in `headline-lg`, and an optional trend indicator (up/down arrow) using status colors.
- **Data Tables:** No vertical lines. 1px horizontal dividers in #262C3D. Header row uses `label-caps` with a subtle #131620 background fill.
- **Critical Overlays:** For emergency alerts, the module border should pulse between #E11D48 and #090A0F at 1Hz.