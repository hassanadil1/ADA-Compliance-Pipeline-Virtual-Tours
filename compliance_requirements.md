# ADA-Compliant Virtual Campus Tour — Compliance Requirements & Audit Checklist

> **Prepared for:** Nicholls State University Accessible Virtual Campus Tour
> **Standard:** WCAG 2.1 Level AA (DOJ mandate) + WCAG 2.2 Level AA (recommended best practice)
> **Last Updated:** March 2, 2026

---

## Table of Contents

1. [Regulatory & Legal Foundation](#1-regulatory--legal-foundation)
2. [What Makes a Virtual Tour ADA-Compliant](#2-what-makes-a-virtual-tour-ada-compliant)
3. [WCAG 2.1 AA — Full Success Criteria Checklist](#3-wcag-21-aa--full-success-criteria-checklist)
4. [WCAG 2.2 AA — Additional Success Criteria](#4-wcag-22-aa--additional-success-criteria)
5. [Virtual Tour–Specific Requirements](#5-virtual-tourspecific-requirements)
6. [Audit Checklist for the Nicholls State Accessible Tour](#6-audit-checklist-for-the-nicholls-state-accessible-tour)
7. [Testing Methodology & Tools](#7-testing-methodology--tools)
8. [International Standards Reference](#8-international-standards-reference)
9. [Legal Precedents & Enforcement](#9-legal-precedents--enforcement)
10. [Sources & References](#10-sources--references)

---

## 1. Regulatory & Legal Foundation

### 1.1 ADA Title II — The April 2026 Deadline

In **April 2024**, the U.S. Department of Justice (DOJ) issued a final rule under **Title II of the Americans with Disabilities Act** requiring state and local government entities — including **public colleges and universities** — to ensure their web content and mobile applications conform to **WCAG 2.1 Level AA**.

| Entity Size | Compliance Deadline |
|---|---|
| Population ≥ 50,000 | **April 24, 2026** |
| Population < 50,000 | **April 26, 2027** |

**Scope:** The rule covers all digital content provided directly by the institution or through contractual, licensing, or other arrangements with third-party vendors. This includes websites, student portals, learning management systems, virtual tours, financial aid services, social media posts, and all electronic documents (PDFs, Word, Excel, PowerPoint).

**Key point:** If a university uses a third-party vendor for virtual tour software, **the institution remains legally responsible** for ensuring the content is accessible. Procurement processes should require vendors to provide current WCAG 2.1 Level AA conformance documentation (VPAT/ACR).

### 1.2 ADA Title III — Private Institutions

While private institutions are not subject to the same federal technical deadline, courts increasingly use **WCAG 2.1 Level AA** as the legal benchmark for accessibility in litigation under Title III.

### 1.3 Section 508 of the Rehabilitation Act

Section 508 mandates that all U.S. federal agencies ensure their Information and Communication Technology (ICT) is accessible. Current Section 508 standards incorporate **WCAG 2.0 Level AA** as the benchmark, though alignment with WCAG 2.1/2.2 is expected. Institutions receiving federal funding must also comply with **Section 504**, which requires equal access and reasonable accommodations.

### 1.4 Narrow Exceptions Under the DOJ Rule

- **Archived web content** created before the compliance deadline and maintained solely for reference (not actively used for programs or services).
- **Pre-existing conventional electronic documents** available before the compliance date, unless currently used for active programs.
- **Third-party content** posted by independent parties not acting under contract with the institution.
- **Individualized, secure documents** (e.g., personal billing statements).
- **Pre-existing social media posts** published before the compliance date.

> **Virtual tours do NOT fall under any exception.** They are active, public-facing recruitment tools and must be fully compliant.

---

## 2. What Makes a Virtual Tour ADA-Compliant

A virtual campus tour is ADA-compliant when it satisfies **all** of the following:

### 2.1 Core Accessibility Principles (POUR)

| Principle | Meaning |
|---|---|
| **Perceivable** | All content (images, video, audio, text) can be perceived by all users, including those using screen readers, magnifiers, or braille displays. |
| **Operable** | All functionality works via keyboard, switch devices, voice control, and other assistive input methods — not just mouse/touch. |
| **Understandable** | The interface is predictable, instructions are clear, errors are explained, and language is identified programmatically. |
| **Robust** | The tour works across browsers, platforms, and assistive technologies — now and in the future. |

### 2.2 Non-Negotiable Requirements for Any Virtual Tour

1. **Alternative text** for every image, panorama, and visual element.
2. **Captions and transcripts** for all audio and video content.
3. **Full keyboard navigability** — every interactive element reachable and operable without a mouse.
4. **Logical heading structure** and predictable navigation flow.
5. **Color contrast** meeting minimum ratios (4.5:1 for text, 3:1 for non-text UI components).
6. **Accessible controls** — all hotspots, buttons, dropdowns, and interactive elements usable by assistive technology.
7. **No autoplay** of audio or video.
8. **Reduced motion support** — respect `prefers-reduced-motion` for users with vestibular disorders.
9. **Focus management** — visible focus indicators on all interactive elements.
10. **ARIA live regions** for dynamic content announcements.
11. **Skip navigation** links to bypass repetitive content.
12. **Responsive design** that reflows correctly at 400% zoom.

---

## 3. WCAG 2.1 AA — Full Success Criteria Checklist

Below is every Level A and Level AA success criterion required for WCAG 2.1 conformance. **All** must be satisfied.

### Principle 1: Perceivable

#### Level A

| SC | Name | Requirement |
|---|---|---|
| 1.1.1 | Non-text Content | All non-text content (images, icons, controls) has a text alternative that serves the equivalent purpose. Decorative images use `alt=""`. |
| 1.2.1 | Audio-only and Video-only (Prerecorded) | Provide a transcript for audio-only content and either a transcript or audio description for video-only content. |
| 1.2.2 | Captions (Prerecorded) | All prerecorded audio in synchronized media has accurate, synchronized captions. |
| 1.2.3 | Audio Description or Media Alternative (Prerecorded) | Provide audio description or a full text alternative for prerecorded video. |
| 1.3.1 | Info and Relationships | Information, structure, and relationships conveyed through presentation are programmatically determinable (proper headings, lists, tables, form labels, landmarks). |
| 1.3.2 | Meaningful Sequence | The reading order is correct and meaningful when CSS is disabled. |
| 1.3.3 | Sensory Characteristics | Instructions do not rely solely on shape, color, size, visual location, orientation, or sound. |

#### Level AA

| SC | Name | Requirement |
|---|---|---|
| 1.2.4 | Captions (Live) | Live audio content has real-time captions. |
| 1.2.5 | Audio Description (Prerecorded) | Prerecorded video has audio description narrating important visual information. |
| 1.3.4 | Orientation | Content does not restrict display to a single orientation (portrait/landscape) unless essential. |
| 1.3.5 | Identify Input Purpose | The purpose of form input fields collecting user data can be programmatically determined (using `autocomplete` attributes). |
| 1.4.3 | Contrast (Minimum) | Text has a contrast ratio of at least **4.5:1** (normal text) or **3:1** (large text: ≥18pt or bold ≥14pt). |
| 1.4.4 | Resize Text | Text can be resized up to 200% without loss of content or functionality. |
| 1.4.5 | Images of Text | Text is used instead of images of text, unless essential or customizable. |
| 1.4.10 | Reflow | Content reflows to fit a 320px-wide viewport (equivalent to 400% zoom) without horizontal scrolling, except for content that requires 2D layout (tables, maps). |
| 1.4.11 | Non-Text Contrast | UI components (buttons, inputs, focus indicators) and meaningful graphics have at least **3:1** contrast against adjacent colors. |
| 1.4.12 | Text Spacing | No loss of content or functionality when users override: line-height to 1.5×, paragraph spacing to 2×, letter spacing to 0.12×, word spacing to 0.16×. |
| 1.4.13 | Content on Hover or Focus | Additional content triggered by hover/focus is dismissible (Escape), hoverable (mouse can move over it), and persistent (stays visible until dismissed). |

### Principle 2: Operable

#### Level A

| SC | Name | Requirement |
|---|---|---|
| 2.1.1 | Keyboard | All functionality is operable through a keyboard interface. |
| 2.1.2 | No Keyboard Trap | Keyboard focus can be moved away from any component using standard keys. If non-standard keys are needed, the user is advised. |
| 2.2.1 | Timing Adjustable | Time limits can be turned off, adjusted, or extended (with at least 10× the default). |
| 2.2.2 | Pause, Stop, Hide | Moving, blinking, scrolling, or auto-updating content can be paused, stopped, or hidden by the user. |
| 2.3.1 | Three Flashes or Below Threshold | Content does not flash more than 3 times per second (or stays below the general flash and red flash thresholds). |
| 2.4.1 | Bypass Blocks | A mechanism exists to bypass blocks of repeated content (e.g., skip-to-main-content link). |
| 2.4.2 | Page Titled | Pages have titles that describe their topic or purpose. |
| 2.4.3 | Focus Order | Focusable components receive focus in a meaningful, logical sequence. |
| 2.4.4 | Link Purpose (In Context) | The purpose of each link can be determined from the link text alone or from the link text together with its context. |
| 2.5.1 | Pointer Gestures | Multipoint or path-based gestures have single-pointer alternatives. |
| 2.5.2 | Pointer Cancellation | For single-pointer activation: the down-event does not trigger the function; or the function completes on the up-event with an ability to abort or undo. |
| 2.5.3 | Label in Name | If a component has a visible text label, the accessible name contains that text. |
| 2.5.4 | Motion Actuation | Functions triggered by device motion (tilting, shaking) have UI alternatives and can be disabled. |

#### Level AA

| SC | Name | Requirement |
|---|---|---|
| 2.1.4 | Character Key Shortcuts | If single-character key shortcuts exist, they can be turned off, remapped, or are only active on focus. |
| 2.4.5 | Multiple Ways | More than one way is available to locate a page within a site (e.g., navigation + search + site map). |
| 2.4.6 | Headings and Labels | Headings and labels describe the topic or purpose of their content. |
| 2.4.7 | Focus Visible | Keyboard focus indicator is visible on all interactive elements. |

### Principle 3: Understandable

#### Level A

| SC | Name | Requirement |
|---|---|---|
| 3.1.1 | Language of Page | The default human language of the page is programmatically set (`<html lang="en">`). |
| 3.2.1 | On Focus | Receiving focus does not trigger a change of context. |
| 3.2.2 | On Input | Changing a form setting does not automatically trigger a change of context unless the user is advised beforehand. |
| 3.3.1 | Error Identification | Errors are automatically detected and described to the user in text. |
| 3.3.2 | Labels or Instructions | Labels or instructions are provided for user input. |

#### Level AA

| SC | Name | Requirement |
|---|---|---|
| 3.1.2 | Language of Parts | The language of each passage or phrase can be programmatically determined when it differs from the page default. |
| 3.2.3 | Consistent Navigation | Navigation mechanisms are in the same relative order across pages. |
| 3.2.4 | Consistent Identification | Components with the same functionality are identified consistently across pages. |
| 3.3.3 | Error Suggestion | When an error is detected, suggestions for correction are provided (unless it would compromise security). |
| 3.3.4 | Error Prevention (Legal, Financial, Data) | For pages with legal commitments or financial transactions: submissions are reversible, data is checked, and confirmation is provided. |

### Principle 4: Robust

#### Level A

| SC | Name | Requirement |
|---|---|---|
| 4.1.2 | Name, Role, Value | All UI components have programmatically determinable names, roles, and values. States and properties are correctly set via ARIA or native HTML. |

#### Level AA

| SC | Name | Requirement |
|---|---|---|
| 4.1.3 | Status Messages | Status messages (success, error, progress) are programmatically determinable via ARIA roles (`role="status"`, `role="alert"`, `aria-live`) without receiving focus. |

> **Note:** SC 4.1.1 (Parsing) has been marked obsolete in WCAG 2.2 and is no longer required.

---

## 4. WCAG 2.2 AA — Additional Success Criteria

WCAG 2.2 (W3C Recommendation, October 2023) adds the following Level A and AA criteria. While the DOJ rule mandates WCAG 2.1, adopting 2.2 is **strongly recommended** to future-proof compliance and provide better accessibility.

### New Level A Criteria

| SC | Name | Requirement |
|---|---|---|
| 3.2.6 | Consistent Help | Help mechanisms (contact info, FAQ, chatbot) appear in the same relative order on every page. |
| 3.3.7 | Redundant Entry | Information previously entered in a multi-step process is auto-populated or available for selection. |

### New Level AA Criteria

| SC | Name | Requirement |
|---|---|---|
| 2.4.11 | Focus Not Obscured (Minimum) | When an element receives keyboard focus, it is not entirely hidden behind sticky headers, footers, or other author-created overlays. |
| 2.5.7 | Dragging Movements | Any functionality requiring dragging has an equivalent single-pointer (click/tap) alternative. |
| 2.5.8 | Target Size (Minimum) | Interactive targets are at least **24×24 CSS pixels**, with exceptions for inline text, spacing-sufficient targets, and essential presentations. |
| 3.3.8 | Accessible Authentication (Minimum) | Authentication does not require cognitive function tests (memorizing passwords, solving puzzles) unless an alternative or assistive mechanism is provided. |

---

## 5. Virtual Tour–Specific Requirements

These requirements apply specifically to 360-degree panoramic virtual tours and interactive campus experiences.

### 5.1 Image & Panorama Accessibility

- [ ] Every panoramic image has **descriptive alt text** explaining what is visible (buildings, landmarks, surroundings, sky conditions).
- [ ] Alt text is concise but meaningful (1–2 sentences). Do **not** include the word "image" — screen readers announce the role automatically.
- [ ] Alt text starts with a capital letter and does not end with a period.
- [ ] Decorative images use `alt=""` to be skipped by screen readers.
- [ ] Complex images have extended descriptions via `aria-describedby` or a linked long description.
- [ ] Images are focusable via `tabindex="0"` so keyboard/screen reader users can reach them.

### 5.2 Keyboard Navigation

- [ ] All tour stops, controls, and navigation links are reachable via **Tab / Shift+Tab**.
- [ ] **Enter** and **Space** activate buttons and links.
- [ ] **Arrow keys** control panning/zooming within the viewer (if applicable).
- [ ] **Escape** resets the view or closes overlays/modals.
- [ ] No keyboard traps — focus can always move away from any element.
- [ ] Tab order follows the logical visual reading order (top-to-bottom, left-to-right for LTR content).
- [ ] Focus is programmatically managed when navigating between tour stops (e.g., moving focus to the heading of a selected stop).

### 5.3 Focus Indicators

- [ ] All focusable elements have a **visible focus indicator** (outline, border, or background change).
- [ ] Focus indicator has at least **3:1 contrast** against adjacent colors (WCAG 2.2 AAA recommends specific size/contrast, but 3:1 non-text contrast is the AA floor).
- [ ] Focus is **not obscured** by sticky headers, overlays, or other fixed elements.

### 5.4 ARIA & Semantic HTML

- [ ] Page uses proper landmark roles: `<header>`, `<main>`, `<nav>`, `<footer>` (or equivalent ARIA roles).
- [ ] Sections use `aria-labelledby` or `aria-label` to provide descriptive names.
- [ ] ARIA `live` regions (`aria-live="polite"`) announce dynamic content changes (e.g., scene transitions, navigation announcements).
- [ ] Interactive groups use `role="group"` with `aria-label`.
- [ ] Custom controls have correct `role`, `aria-label`, and state attributes (`aria-expanded`, `aria-pressed`, etc.).
- [ ] Native HTML elements are used **before** ARIA — "No ARIA is better than bad ARIA."

### 5.5 Multimedia

- [ ] **No autoplay** of audio or video content.
- [ ] All prerecorded video has **synchronized captions**.
- [ ] All prerecorded video has **audio description** (or an integrated narration that describes visual content).
- [ ] All audio content has a **text transcript**.
- [ ] Media players are fully keyboard accessible (play, pause, volume, seek, captions toggle).
- [ ] Content does not flash more than 3 times per second.

### 5.6 Motion & Animation

- [ ] Respect `prefers-reduced-motion: reduce` — disable animations, auto-rotation, and smooth scrolling.
- [ ] Auto-rotating panoramas can be paused, stopped, or hidden.
- [ ] Features relying on device motion (gyroscope, tilt) have UI button alternatives and can be disabled.

### 5.7 Responsive & Zoom

- [ ] Content reflows without horizontal scrolling at **320px viewport width** (400% zoom).
- [ ] Text can be resized to 200% without loss of content.
- [ ] Touch targets are at least **44×44px** (WCAG 2.1 best practice) or **24×24px** (WCAG 2.2 AA minimum).
- [ ] Layout adapts for mobile, tablet, and desktop viewports.
- [ ] Content works in both portrait and landscape orientations.

### 5.8 Color & Contrast

- [ ] Normal text (< 18pt / < 14pt bold): **4.5:1** contrast ratio minimum.
- [ ] Large text (≥ 18pt / ≥ 14pt bold): **3:1** contrast ratio minimum.
- [ ] Non-text UI components (buttons, borders, icons): **3:1** contrast ratio minimum.
- [ ] Color is **never the sole means** of conveying information (always paired with text, icons, or patterns).
- [ ] High contrast mode / `forced-colors: active` is supported.

### 5.9 Navigation & Wayfinding

- [ ] **Skip navigation** link as the first focusable element on the page.
- [ ] **Table of contents** or quick-link navigation to jump to specific tour stops.
- [ ] **Back to top** links at the end of each section.
- [ ] Multiple ways to navigate (quick links, dropdown selector, sequential browsing).
- [ ] Heading hierarchy is logical and sequential (h1 → h2 → h3, no skipped levels).

### 5.10 Third-Party Content

- [ ] If using a third-party tour platform (e.g., Concept3D, 3DVista, Matterport), the institution has verified WCAG 2.1 AA conformance via the vendor's **VPAT/ACR**.
- [ ] If the third-party platform is inaccessible, an **equivalent accessible alternative** is provided (e.g., the accessible HTML version this project represents).
- [ ] Third-party embeds are **not loaded in iframes** that break keyboard navigation or ARIA semantics.

---

## 6. Audit Checklist for the Nicholls State Accessible Tour

This checklist audits the specific `accessible.html` file against all applicable requirements.

### 6.1 Document Structure & Metadata

| # | Requirement | Status | Notes |
|---|---|---|---|
| 1 | `<html lang="en">` is set | PASS | Line 2 |
| 2 | `<meta charset="UTF-8">` is set | PASS | Line 4 |
| 3 | `<meta name="viewport">` is set for responsiveness | PASS | Line 5 |
| 4 | `<title>` is descriptive | PASS | "Nicholls State University \| Accessible Virtual Campus Tour" |
| 5 | Page uses semantic HTML5 elements (`<header>`, `<main>`, `<nav>`, `<footer>`, `<article>`, `<section>`) | PASS | All landmark elements present |
| 6 | Heading hierarchy is logical (h1 → h2 → h3) | PASS | Single h1, h2 for sections, h3 for stops |

### 6.2 Skip Navigation & Bypass Blocks

| # | Requirement | Status | Notes |
|---|---|---|---|
| 7 | Skip-to-main-content link is the first focusable element | PASS | `<a href="#main-content" class="skip-link">` |
| 8 | Skip link is visually hidden until focused | PASS | CSS positions it off-screen, appears on focus |
| 9 | Skip link target (`#main-content`) exists and is correct | PASS | `<main id="main-content">` |
| 10 | Quick-link navigation to tour stops is provided | PASS | Nav section with building cards |

### 6.3 Keyboard Navigation

| # | Requirement | Status | Notes |
|---|---|---|---|
| 11 | All interactive elements (links, buttons) are keyboard accessible | PASS | Native `<a>` and `<button>` elements used |
| 12 | Images are focusable via Tab | PASS | `tabindex="0"` on all `.panorama-img` |
| 13 | Descriptions are focusable via Tab | PASS | `tabindex="0"` on all `.tour-stop-description` |
| 14 | Tab order follows logical reading order | PASS | DOM order matches visual layout |
| 15 | No keyboard traps exist | PASS | All elements allow focus to move away |
| 16 | Focus moves to heading when navigating via scene selector | PASS | JS sets `tabindex="-1"` and calls `.focus()` |
| 17 | Viewer supports arrow key pan and +/- zoom | PASS | Keyboard event handlers present |

### 6.4 Focus Indicators

| # | Requirement | Status | Notes |
|---|---|---|---|
| 18 | All focusable elements have visible focus indicator | PASS | `outline: 3px solid #000000` on `:focus-visible` |
| 19 | Focus indicator has sufficient contrast (≥ 3:1) | PASS | Black (#000000) on white/light backgrounds |
| 20 | Focus not obscured by sticky header | REVIEW | Sticky header may cover focused elements — verify with `scroll-padding-top: 80px` is sufficient for all viewports |

### 6.5 Images & Alt Text

| # | Requirement | Status | Notes |
|---|---|---|---|
| 21 | All panoramic images have descriptive alt text | PASS | Detailed alt text on all 10 tour images |
| 22 | Alt text is meaningful and descriptive | PASS | Describes buildings, surroundings, features visible in each panorama |
| 23 | Decorative SVG icons use `aria-hidden="true"` | PASS | SVGs in Back to Top links are hidden (CSS `display: none`) |
| 24 | Alt text does not begin with "image of" or "picture of" | PASS | Begins with "360-degree panoramic view of..." |

### 6.6 Color & Contrast

| # | Requirement | Status | Notes |
|---|---|---|---|
| 25 | Body text (#212529 on #ffffff) meets 4.5:1 | PASS | Contrast ratio ≈ 14.7:1 |
| 26 | Header text (#ffffff on #862633) meets 4.5:1 | REVIEW | Verify — maroon backgrounds must be checked. Estimated ≈ 7.2:1 |
| 27 | Link text (#0056b3 on #ffffff) meets 4.5:1 | PASS | Contrast ratio ≈ 7.0:1 |
| 28 | Button borders meet 3:1 non-text contrast | PASS | Black (#000000) borders on white background |
| 29 | Category labels (#ffffff on #1a5276) meet 4.5:1 | REVIEW | Verify dark blue background contrast |
| 30 | Building card titles (#000000 on #b7950b) meet 4.5:1 | REVIEW | Black on gold — verify ratio meets threshold |
| 31 | Footer links (#FFD700 on #212529) meet 4.5:1 | REVIEW | Gold on dark gray — verify ratio |
| 32 | Color is not the sole indicator of information | PASS | Links are underlined, sections use headings |

### 6.7 ARIA & Screen Reader Support

| # | Requirement | Status | Notes |
|---|---|---|---|
| 33 | ARIA live region for dynamic announcements | PASS | `<div id="live-announcer" aria-live="polite" role="status">` |
| 34 | Landmark roles are properly assigned | PASS | `role="banner"`, `role="main"`, `role="contentinfo"` (note: redundant with HTML5 elements but not harmful) |
| 35 | Sections use `aria-labelledby` | PASS | Tour section groups reference heading IDs |
| 36 | Category groups use `role="group"` with `aria-label` | PASS | Four category groups labeled |
| 37 | External links have descriptive `aria-label` | PARTIAL | Original tour link has `aria-label`; some footer links could benefit from more context (e.g., `target="_blank"` should warn users) |
| 38 | Scene changes are announced via live region | PASS | JS `announce()` function updates live region |

### 6.8 Typography & Readability

| # | Requirement | Status | Notes |
|---|---|---|---|
| 39 | Font is accessibility-optimized | PASS | Atkinson Hyperlegible — designed specifically for low-vision readability |
| 40 | Base font size is at least 16px | PASS | `font-size: 16px` on body |
| 41 | Line height is at least 1.5 | PASS | `line-height: 1.6` on body; `1.7` on descriptions |
| 42 | Text can resize to 200% without loss | REVIEW | Verify no overflow/clipping when browser font size is doubled |
| 43 | Text spacing overrides do not break layout | REVIEW | Test with bookmarklet: line-height 1.5×, paragraph 2×, letter 0.12×, word 0.16× |

### 6.9 Responsive Design & Reflow

| # | Requirement | Status | Notes |
|---|---|---|---|
| 44 | Content reflows at 320px width (400% zoom) | REVIEW | Media queries exist for 768px; test at 320px specifically |
| 45 | No horizontal scrolling at 400% zoom | REVIEW | Verify panorama containers and grids do not overflow |
| 46 | Touch targets are at least 44×44px | PASS | `min-height: 44px` on buttons and links; `min-width: 44px` on control buttons |
| 47 | Portrait and landscape orientations supported | REVIEW | No orientation lock detected — verify |

### 6.10 Motion & Animation

| # | Requirement | Status | Notes |
|---|---|---|---|
| 48 | `prefers-reduced-motion` is respected | PASS | CSS disables animations; JS disables smooth scrolling |
| 49 | No auto-playing media | PASS | No autoplay audio or video detected |
| 50 | No content flashes more than 3 times/second | PASS | No flashing content present |

### 6.11 Print Styles

| # | Requirement | Status | Notes |
|---|---|---|---|
| 51 | Print stylesheet is provided | PASS | `@media print` hides viewer controls, makes header static |

### 6.12 High Contrast Mode

| # | Requirement | Status | Notes |
|---|---|---|---|
| 52 | `forced-colors: active` support | PASS | Borders set to `ButtonText`, focus outline uses `Highlight` |

### 6.13 Multimedia (If Added)

| # | Requirement | Status | Notes |
|---|---|---|---|
| 53 | Prerecorded video has synchronized captions | N/A | No video currently present — required if video is added |
| 54 | Prerecorded video has audio description | N/A | Required if video is added |
| 55 | Audio content has text transcript | N/A | Required if audio guides are added |
| 56 | Media player is keyboard accessible | N/A | Required if media player is added |

### 6.14 Links & Navigation

| # | Requirement | Status | Notes |
|---|---|---|---|
| 57 | External links open in same tab OR warn user about new tab | REVIEW | Footer links use `target="_blank"` — add `aria-label` noting "opens in new tab" or add visible indicator |
| 58 | Link purposes are clear from text or context | PASS | Building names, category names, "Back to Top" are descriptive |
| 59 | Multiple navigation methods available | PASS | Quick links, category navigation, sequential browsing |
| 60 | "Back to Top" at each tour stop | PASS | Present on all 10 stops |

---

## 7. Testing Methodology & Tools

### 7.1 Automated Testing Tools

| Tool | Purpose | Coverage |
|---|---|---|
| **axe DevTools** (Deque) | Industry-standard automated scanner; ~96 rules, zero false positives | ~30–40% of WCAG issues |
| **WAVE** (WebAIM) | Visual overlay showing errors, warnings, and structural features | Quick page-level audits |
| **Google Lighthouse** | Built into Chrome/Edge DevTools; accessibility + performance + SEO | High-level benchmarking (subset of axe rules) |
| **Pa11y** | CLI-based automated testing for CI/CD pipelines | Regression testing |
| **Colour Contrast Analyser** (TPGi) | Desktop tool for precise foreground/background contrast checks | Color compliance |

### 7.2 Manual Testing (Required)

Automated tools catch **only 30–40%** of accessibility issues. Manual testing is **mandatory**.

| Test | Method |
|---|---|
| **Keyboard-only navigation** | Unplug mouse; navigate entire page with Tab, Shift+Tab, Enter, Space, Arrow keys, Escape |
| **Screen reader testing** | Test with **NVDA + Firefox** (free), **JAWS + Chrome/Edge** (enterprise), **VoiceOver + Safari** (macOS) |
| **Zoom testing** | Zoom browser to 200% and 400%; verify no content loss or horizontal scroll |
| **Text spacing test** | Apply WCAG text spacing overrides via bookmarklet; verify no clipping |
| **High contrast mode** | Enable Windows High Contrast or `forced-colors: active`; verify usability |
| **Mobile screen reader** | Test with **TalkBack + Chrome** (Android) and **VoiceOver + Safari** (iOS) |
| **Content review** | Verify alt text quality, heading logic, link purpose clarity — things automation cannot judge |

### 7.3 Recommended Screen Reader Pairings

| Platform | Screen Reader | Browser |
|---|---|---|
| Windows | NVDA (free) | Firefox |
| Windows | JAWS | Chrome / Edge |
| macOS | VoiceOver (built-in) | Safari |
| iOS | VoiceOver (built-in) | Safari |
| Android | TalkBack (built-in) | Chrome |

### 7.4 Testing Frequency

- **During development:** Run axe/Lighthouse on every significant change.
- **Before launch:** Full manual audit with screen reader + keyboard + zoom + contrast testing.
- **Quarterly:** Automated scan + spot-check manual testing.
- **After any content update:** Re-verify new/changed content meets all criteria.

---

## 8. International Standards Reference

While the primary compliance target is U.S. ADA Title II / WCAG 2.1 AA, institutions should be aware of international frameworks:

| Regulation | Region | Technical Standard | Applies To |
|---|---|---|---|
| **ADA Title II** (DOJ 2024 Rule) | United States | WCAG 2.1 Level AA | Public universities, state/local government |
| **ADA Title III** | United States | WCAG 2.1 AA (de facto) | Private sector, including private universities |
| **Section 508** | United States | WCAG 2.0 Level AA | Federal agencies and contractors |
| **Section 504** | United States | Equal access | Any institution receiving federal funding |
| **EN 301 549** | European Union | WCAG 2.1 Level AA + ICT extensions | Public sector; private sector under EAA |
| **European Accessibility Act (EAA)** | European Union | EN 301 549 | Products and services in EU market (from June 2025) |
| **Accessible Canada Act** | Canada | WCAG 2.0/2.1 AA | Federal organizations |
| **AODA** | Ontario, Canada | WCAG 2.0 Level AA | Public and private organizations |
| **Equality Act 2010** | United Kingdom | EN 301 549 | Service providers |
| **Disability Discrimination Act** | Australia | WCAG 2.0 AA recommended | All service providers |

**Recommendation:** Adopt **WCAG 2.2 Level AA** as the compliance target. It is backwards compatible with 2.1 and 2.0, satisfies all major international regulations, and future-proofs against upcoming policy updates.

---

## 9. Legal Precedents & Enforcement

Understanding enforcement history helps prioritize compliance efforts.

### 9.1 Notable Higher Education Cases

| Institution | Year | Issue | Outcome |
|---|---|---|---|
| **Harvard University** | 2022 | Inaccessible MOOC videos lacking captions | $1,575,000 settlement (attorneys' fees) |
| **UC Berkeley** | 2022 | DOJ investigation — uncaptioned online videos | Required to caption all online videos |
| **Miami University (Ohio)** | — | Inaccessible web content and LMS | DOJ agreement to remediate |
| **Louisiana Tech University** | — | Inaccessible online learning product for blind student | DOJ agreement to remediate |

### 9.2 Litigation Trends

- **Digital accessibility lawsuits** under Title III have increased steadily, with thousands filed annually in the U.S.
- Courts increasingly treat **WCAG 2.1 Level AA** as the de facto standard for ADA compliance.
- **Virtual tours** are especially high-risk because they are public-facing recruitment tools — the exact type of content the DOJ rule targets.
- Institutions are held liable for **third-party vendor** content if it is part of their services.

### 9.3 Risk Mitigation

1. **Adopt WCAG 2.1 AA as mandatory** for all digital assets.
2. **Audit regularly** — both automated and manual.
3. **Require vendor VPATs** in procurement.
4. **Maintain an accessibility statement** on the website.
5. **Establish a grievance/feedback procedure** for users to report barriers.
6. **Train staff** — content creators, developers, and procurement teams.
7. **Document everything** — audits, remediations, and training for legal defensibility.

---

## 10. Sources & References

### W3C / WAI Standards
- [WCAG 2.1 Specification](https://www.w3.org/TR/WCAG21/)
- [WCAG 2.2 Specification](https://www.w3.org/TR/WCAG22/)
- [What's New in WCAG 2.2](https://www.w3.org/WAI/standards-guidelines/wcag/new-in-22/)
- [ARIA Authoring Practices Guide](https://www.w3.org/WAI/ARIA/apg/)
- [Providing Accessible Names and Descriptions](https://www.w3.org/WAI/ARIA/apg/practices/names-and-descriptions/)

### U.S. Federal Government
- [DOJ ADA Title II Web Accessibility Final Rule (Fact Sheet)](https://www.ada.gov/resources/2024-03-08-web-rule/)
- [ADA.gov — First Steps Toward Compliance](https://www.ada.gov/resources/web-rule-first-steps/)
- [Section508.gov — Guide to Accessible Web Design](https://www.section508.gov/develop/guide-accessible-web-design-development/)

### Higher Education Guidance
- [ADA Compliance Requirements Road Map for Higher Ed](https://accessibility.works/blog/higher-ed-ada-compliance-requirements-road-map/)
- [Federal Digital Accessibility Requirements for Higher Ed](https://onlinelearningconsortium.org/olc-insights/2025/09/federal-digital-a11y-requirements/)
- [April 2026 ADA Deadline for Campuses](https://www.terminalfour.com/blog/posts/april-2026-is-the-ada-web-accessibility-deadline-your-campus-cant-ignore.html)

### Virtual Tour Accessibility
- [UMD Guide to 360-Degree Virtual Tours for Accessibility](https://www.cedi.umd.edu/portfolio-item/a-guide-to-360-degree-virtual-tours-for-accessibility-in-physical-spaces/)
- [Concept3D Tour Builder Accessibility Recommendations](https://help.concept3d.com/hc/en-us/articles/4406360217875-Tour-Builder-Web-Accessibility-Recommendations)

### Testing Tools
- [W3C WAI Evaluation Tools List](https://www.w3.org/WAI/test-evaluate/tools/list/)
- [axe DevTools (Deque)](https://www.deque.com/axe/)
- [WAVE Web Accessibility Evaluator](https://wave.webaim.org/)
- [WebAIM Contrast Checker](https://webaim.org/resources/contrastchecker/)

### WCAG Checklists
- [Level Access WCAG 2.2 AA Checklist](https://www.levelaccess.com/blog/wcag-2-2-aa-summary-and-checklist-for-website-owners/)
- [Accessible.org WCAG Checklist](https://accessible.org/wcag/)
- [Cleveland State University WCAG 2.1 Checklist](https://www.csuohio.edu/accessibility/wcag-21-success-criteria-checklist)

### International
- [European Accessibility Act (European Commission)](https://commission.europa.eu/strategy-and-policy/policies/justice-and-fundamental-rights/disability/european-accessibility-act-eaa_en)
- [Level Access International Accessibility Laws Guide](https://www.levelaccess.com/blog/navigating-international-accessibility-laws/)

---

## Summary of Key Action Items for the Nicholls State Tour

| Priority | Item | Status |
|---|---|---|
| **Critical** | Verify all color contrast ratios with a tool (especially gold/maroon backgrounds) | REVIEW NEEDED |
| **Critical** | Add "opens in new tab" warnings to external `target="_blank"` links | REVIEW NEEDED |
| **Critical** | Test complete page at 400% zoom / 320px viewport for reflow | REVIEW NEEDED |
| **Critical** | Test with NVDA + Firefox and VoiceOver + Safari screen readers | REVIEW NEEDED |
| **Critical** | Apply WCAG text spacing overrides and verify no content clipping | REVIEW NEEDED |
| **High** | Verify sticky header does not obscure focused elements at all viewport sizes | REVIEW NEEDED |
| **High** | Add captions/transcripts if any video or audio content is added | N/A (no media yet) |
| **Medium** | Consider adding an accessibility statement page with feedback mechanism | RECOMMENDED |
| **Medium** | Generate a VPAT/ACR documenting conformance status | RECOMMENDED |
| **Low** | Upgrade compliance target from WCAG 2.1 AA to WCAG 2.2 AA | RECOMMENDED |
