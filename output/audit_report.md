# ADA Compliance Audit Report

**Date:** 2026-04-16T22:43:26.417958
**File:** `output\tour.html`
**Standard:** WCAG 2.1 + 2.2 Level AA

---

## Summary

| Metric | Count |
|---|---|
| Total Checks | 63 |
| PASS | 52 |
| FAIL | 0 |
| WARN | 0 |
| N/A | 11 |
| Manual Review | 0 |

**Overall Score: 52/52 applicable checks passed**

---

## Perceivable

| SC | Name | Level | Status | Details |
|---|---|---|---|---|
| 1.1.1 | Non-text Content | A | PASS | All 3 images have alt text; SVGs properly handled. |
| 1.2.1 | Audio-only and Video-only (Prerecorded) | A | N/A | No audio-only or video-only content detected. |
| 1.2.2 | Captions (Prerecorded) | A | N/A | No prerecorded video content detected. |
| 1.2.3 | Audio Description or Media Alternative | A | N/A | No prerecorded video content detected. |
| 1.3.1 | Info and Relationships | A | PASS | Semantic landmarks, headings, labels, and ARIA roles properly structured. |
| 1.3.2 | Meaningful Sequence | A | PASS | DOM order follows logical heading hierarchy. |
| 1.3.3 | Sensory Characteristics | A | PASS | No instructions relying solely on sensory characteristics detected. |
| 1.2.4 | Captions (Live) | AA | N/A | No live audio content detected on static tour page. |
| 1.2.5 | Audio Description (Prerecorded) | AA | N/A | No prerecorded video content detected. |
| 1.3.4 | Orientation | AA | PASS | No orientation restrictions detected. |
| 1.3.5 | Identify Input Purpose | AA | N/A | No personal data input fields detected. |
| 1.4.3 | Contrast (Minimum) | AA | PASS | Body text: 15.4:1 (PASS); Header text: 9.0:1 (PASS); Link text: 7.0:1 (PASS); Category label: 8.4:1 (PASS); Building card: 7.3:1 (PASS); Footer link: 11.0:1 (PASS); Caption text: 21.0:1 (PASS); Keyboa |
| 1.4.4 | Resize Text | AA | PASS | No viewport scaling restrictions; text resizable to 200%+. |
| 1.4.5 | Images of Text | AA | PASS | No images of text detected; real text used throughout. |
| 1.4.10 | Reflow | AA | PASS | Responsive viewport and media queries detected. Manual verification at 320px/400% recommended. |
| 1.4.11 | Non-text Contrast | AA | PASS | Button border: 7.5:1 (PASS); Focus outline: 21.0:1 (PASS); Card border: 4.4:1 (PASS) |
| 1.4.12 | Text Spacing | AA | PASS | Line-height set; layout uses flexible containers. Manual bookmarklet test recommended. |
| 1.4.13 | Content on Hover or Focus | AA | PASS | Hover styles present but no additional content triggered on hover/focus. Basic CSS hover is fine. |

## Operable

| SC | Name | Level | Status | Details |
|---|---|---|---|---|
| 2.1.1 | Keyboard | A | PASS | 26 interactive elements using native HTML; keyboard handlers detected. |
| 2.1.2 | No Keyboard Trap | A | PASS | No focus traps detected; native elements used. Escape key handler present for viewer. |
| 2.2.1 | Timing Adjustable | A | PASS | setTimeout used only for ARIA live region announcement delay (accessibility pattern). |
| 2.2.2 | Pause, Stop, Hide | A | PASS | Animations present but prefers-reduced-motion is respected. |
| 2.3.1 | Three Flashes or Below Threshold | A | PASS | No flashing content detected. |
| 2.4.1 | Bypass Blocks | A | PASS | Skip-to-main-content link found targeting <main> landmark. |
| 2.4.2 | Page Titled | A | PASS | Page title: "Nicholls State University \| Accessible Virtual Campus Tour" |
| 2.4.3 | Focus Order | A | PASS | No positive tabindex values; focus order follows DOM order. |
| 2.4.4 | Link Purpose (In Context) | A | PASS | All 18 links have descriptive text or aria-label. |
| 2.5.1 | Pointer Gestures | A | PASS | Button controls provide single-pointer alternatives for all viewer interactions. |
| 2.5.2 | Pointer Cancellation | A | PASS | Click events (up-event) used for activation; pointer cancellation supported. |
| 2.5.3 | Label in Name | A | PASS | All visible labels contained within their accessible names. |
| 2.5.4 | Motion Actuation | A | PASS | No device motion actuation detected; button alternatives provided for viewer. |
| 2.1.4 | Character Key Shortcuts | AA | PASS | Keyboard shortcuts scoped to focused viewer element (not global). |
| 2.4.5 | Multiple Ways | AA | PASS | Multiple navigation methods: nav=True, dropdown=True, links=True. |
| 2.4.6 | Headings and Labels | AA | PASS | All 8 headings have descriptive text. |
| 2.4.7 | Focus Visible | AA | PASS | Focus-visible styles with outline defined for interactive elements. |
| 2.4.11 | Focus Not Obscured (Minimum) | AA | PASS | Sticky header present with scroll-padding-top to prevent focus obscuring. |
| 2.5.7 | Dragging Movements | AA | PASS | No dragging interactions detected; button alternatives provided. |
| 2.5.8 | Target Size (Minimum) | AA | PASS | Interactive targets use min-height: 44px (exceeds 24px minimum). |

## Understandable

| SC | Name | Level | Status | Details |
|---|---|---|---|---|
| 3.1.1 | Language of Page | A | PASS | <html lang="en"> set. |
| 3.2.1 | On Focus | A | PASS | No context changes triggered on focus. |
| 3.2.2 | On Input | A | PASS | Select element uses change event for scene navigation (expected user-initiated action with announcement). |
| 3.3.1 | Error Identification | A | N/A | No form submissions requiring error identification. |
| 3.3.2 | Labels or Instructions | A | PASS | All form controls have associated labels. |
| 3.1.2 | Language of Parts | AA | PASS | Page content is in a single language (English). No foreign-language passages requiring lang attributes detected. |
| 3.2.3 | Consistent Navigation | AA | PASS | Single-page tour with consistent navigation structure (nav, viewer, stops). |
| 3.2.4 | Consistent Identification | AA | PASS | Repeating components use consistent naming (Back to Top: 3, Supplemental: 3). |
| 3.3.3 | Error Suggestion | AA | N/A | No form submissions requiring error suggestions. |
| 3.3.4 | Error Prevention (Legal, Financial, Data) | AA | N/A | No legal/financial transactions on this tour page. |
| 3.2.6 | Consistent Help | A | PASS | Footer with help/contact information present in consistent location. |
| 3.3.7 | Redundant Entry | A | N/A | No multi-step forms requiring redundant entry prevention. |
| 3.3.8 | Accessible Authentication (Minimum) | AA | N/A | No authentication mechanism on this page. |

## Robust

| SC | Name | Level | Status | Details |
|---|---|---|---|---|
| 4.1.2 | Name, Role, Value | A | PASS | All 7 buttons and 18 links have accessible names; ARIA states correct. |
| 4.1.3 | Status Messages | AA | PASS | ARIA live region with role='status' and announce() function handles dynamic messages. |

## Tour-Specific

| SC | Name | Level | Status | Details |
|---|---|---|---|---|
| VT-5.1 | Panorama Alt Text Quality | Tour | PASS | All 3 panoramic images have quality alt text. |
| VT-5.2 | Tour Keyboard Navigation | Tour | PASS | Keyboard features: tabindex on images/descriptions, arrow key pan controls, Escape to reset, keyboard instructions provided. |
| VT-5.3 | Tour Focus Indicators | Tour | PASS | Focus indicators defined with outline for interactive tour elements. |
| VT-5.4 | Tour ARIA & Semantic HTML | Tour | PASS | All landmarks present (header, main, nav, footer), articles for stops, ARIA live region, groups. |
| VT-5.5 | No Autoplay Media | Tour | PASS | No autoplay audio or video content. |
| VT-5.6 | Reduced Motion Support | Tour | PASS | prefers-reduced-motion media query detected and respected. |
| VT-5.7 | Responsive & Zoom | Tour | PASS | Responsive features: responsive media queries, 44px minimum touch targets, max-width constraints. |
| VT-5.8 | High Contrast Mode Support | Tour | PASS | forced-colors media query present for Windows High Contrast support. |
| VT-5.9 | Tour Navigation & Wayfinding | Tour | PASS | Navigation features: skip navigation, table of contents / quick links, back-to-top links, dropdown scene selector. |
| VT-PRINT | Print Styles | Tour | PASS | Print stylesheet present. |
