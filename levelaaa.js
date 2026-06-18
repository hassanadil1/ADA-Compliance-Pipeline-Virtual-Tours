const fs = require('fs');
const path = require('path');

function esc(text) {
  return String(text).replace(/\|/g, '\\|').replace(/\n/g, ' ');
}

function mdTable(headers, rows) {
  return [
    '| ' + headers.map(esc).join(' | ') + ' |',
    '| ' + headers.map(() => '---').join(' | ') + ' |',
    ...rows.map(row => '| ' + row.map(esc).join(' | ') + ' |'),
  ].join('\n');
}

function sc(scId, name, req, rationale, impl) {
  return [scId, name, req, rationale, impl];
}

function scTable(rows) {
  return mdTable(
    ['SC', 'Name', 'Requirement', 'Why It Matters (Virtual Tour)', 'Implementation Guidance'],
    rows
  );
}

function h1(text) { return `# ${text}\n`; }
function h2(text) { return `\n## ${text}\n`; }
function h3(text) { return `\n### ${text}\n`; }
function para(text) { return `${text}\n\n`; }
function note(text) { return `> ⚠ ${text}\n\n`; }
function check(text) { return `- [ ] ${text}\n`; }
function rule() { return '\n---\n\n'; }
function principle(text) { return `${rule()}## ${text}\n\n`; }

const lines = [];

// Cover / Intro
lines.push(
  h1('WCAG 2.1 / 2.2 Level AAA'),
  '**Complete Compliance Supplement**\n\n',
  'Nicholls State University — Accessible Virtual Campus Tour\n\n',
  '*Prepared to extend Level A/AA compliance to full Level AAA conformance*\n\n',
  rule()
);

// Preamble
lines.push(
  h2('About This Document'),
  para('This document is a direct supplement to the existing ADA Compliance Requirements & Audit Checklist. That checklist covers every WCAG 2.1 Level A and Level AA criterion, plus all WCAG 2.2 Level A and Level AA additions. This document covers the remaining tier: every WCAG 2.1 and WCAG 2.2 Level AAA success criterion — zero omissions.'),
  para('Level AAA is not mandated by the DOJ Title II rule (which requires WCAG 2.1 Level AA), but achieving it represents the highest standard of digital inclusion. For a public-facing recruitment tool used by prospective students with diverse disabilities, AAA conformance significantly broadens access.'),
  note('W3C guidance states that full site-wide Level AAA conformance is not a realistic goal for most content. However, individual pages or components CAN and SHOULD meet AAA criteria where feasible. Treat this document as a targeted improvement roadmap, not an all-or-nothing mandate.')
);

// How to use
lines.push(
  h2('How to Use This Document'),
  para('For each success criterion:'),
  check('Review the Requirement column for the normative WCAG definition.'),
  check('Read the "Why It Matters" column for virtual-tour–specific impact.'),
  check('Use the Implementation Guidance column to plan remediation or new features.'),
  check('Mark each item: PASS / PARTIAL / FAIL / N/A in your audit tracking system.'),
  '\n'
);

// Principle 1 — Perceivable
lines.push(principle('Principle 1: Perceivable'));

lines.push(h3('1.2  Time-Based Media (AAA criteria)'));
lines.push(scTable([
  sc('1.2.6', 'Sign Language (Prerecorded)',
    'Sign language interpretation is provided for all prerecorded audio content in synchronized media.',
    'Students who are Deaf and whose primary language is ASL receive equivalent access to video content — transcript alone is insufficient.',
    'Embed or overlay an ASL interpreter video track for any campus tour narration videos. Provide a toggle to show/hide the signer window.'),
  sc('1.2.7', 'Extended Audio Description (Prerecorded)',
    'When foreground audio is insufficient to allow pauses for standard audio description, extended audio description (pausing video to insert additional narration) is provided.',
    'Dense tour videos may have continuous narration leaving no gaps for audio description. Extended AD ensures blind/low-vision users receive all visual information.',
    'For any tour video where standard audio description gaps are insufficient, produce an extended audio description version where the video pauses automatically to allow full narration of complex visual scenes.'),
  sc('1.2.8', 'Media Alternative (Prerecorded)',
    'A full text alternative is provided for all prerecorded synchronized media.',
    'Users who cannot access audio or video (deafblind users on braille displays, users in restricted environments) receive complete equivalent content via text.',
    'Create a detailed written transcript for every video that captures all spoken words, meaningful non-speech audio, and descriptions of all visual content — beyond a simple closed-caption file.'),
  sc('1.2.9', 'Audio-only (Live)',
    'A mechanism providing equivalent real-time text alternatives for live audio-only content is available.',
    'If the tour ever includes live narration, audio tours, or real-time audio guides, users who are Deaf/hard-of-hearing need equivalent access.',
    'Implement real-time captioning (CART) or live transcript feeds for any live audio component. For pre-scheduled events, contract a CART provider in advance.'),
]), '\n\n');

lines.push(h3('1.3  Adaptable (AAA criterion)'));
lines.push(scTable([
  sc('1.3.6', 'Identify Purpose',
    'The purpose of every UI component, icon, and region can be programmatically determined so that user agents can adapt presentation (e.g., replace icons with familiar symbols, augment labels).',
    'Users with cognitive disabilities benefit from assistive technologies that can transform or augment UI elements when their purpose is machine-readable.',
    'Add purpose tokens to regions and controls via ARIA: role="navigation", role="search", role="main". Use icon fonts or SVGs with accessible names. Apply HTML autocomplete tokens to all form fields beyond the AA-required set.'),
]), '\n\n');

lines.push(h3('1.4  Distinguishable (AAA criteria)'));
lines.push(scTable([
  sc('1.4.6', 'Contrast (Enhanced)',
    'Text and images of text have a contrast ratio of at least 7:1. Large text (≥18pt or bold ≥14pt) has at least 4.5:1.',
    'The existing AA requirement is 4.5:1 for normal text. The AAA threshold of 7:1 provides significantly improved readability for users with moderate low vision who do not use contrast-enhancing software.',
    'Audit ALL foreground/background text combinations with Colour Contrast Analyser targeting 7:1. Pay special attention to Nicholls gold (#C9A227 or #b7950b) on white and white on maroon (#862633) — recalculate and adjust shades until 7:1 is achieved. Use WebAIM Contrast Checker to find compliant alternatives.'),
  sc('1.4.7', 'Low or No Background Audio',
    'Prerecorded speech audio has no or very low background sound (≥20 dB quieter than speech) OR background can be turned off.',
    'Users with auditory processing disorders and hearing aid users are severely affected by background music/sound that competes with speech. This is critical for any audio tour narration.',
    'Record tour narration in a quiet environment. If background ambient audio is desired (campus sounds), mix it at least 20 dB below the narrator voice, or provide separate "narration only" and "ambient only" audio tracks with a user toggle.'),
  sc('1.4.8', 'Visual Presentation',
    'For blocks of text: (a) foreground/background colors can be selected by the user; (b) width is ≤80 characters; (c) text is not justified; (d) line spacing is ≥1.5× within paragraphs and paragraph spacing ≥1.5× line spacing; (e) text can be resized to 200% in a full-screen window without requiring horizontal scrolling.',
    'Users with dyslexia, low vision, and cognitive disabilities benefit greatly from customizable text presentation. Full justification creates uneven spacing (rivers of white) that impedes reading.',
    'In CSS: set `max-width: 75ch` on body text containers; remove `text-align: justify`; set `line-height: 1.6` and `margin-bottom: 1.5em` on paragraphs. Consider a user-facing accessibility widget (Reha, AccessiBe-free alternative) allowing font/spacing/color customization. Ensure 200% zoom does not trigger horizontal scroll on text columns.'),
  sc('1.4.9', 'Images of Text (No Exception)',
    'Images of text are only used for pure decoration or where the visual presentation is essential (e.g., a logotype). No exceptions for customizability.',
    'Stronger than the AA version (1.4.5). Ensures users can always reflow, resize, and customize all text — including in headings and decorative banners.',
    'Audit all campus tour images/banners for embedded text. Any graphic that contains informational text (building name overlays, wayfinding signs, promotional banners) must either: (a) be replaced with CSS/HTML text, or (b) have an identical CSS text element overlaid. Logotypes (Nicholls wordmark) are exempted.'),
]), '\n\n');

// Principle 2 — Operable
lines.push(principle('Principle 2: Operable'));

lines.push(h3('2.1  Keyboard Accessible (AAA criterion)'));
lines.push(scTable([
  sc('2.1.3', 'Keyboard (No Exception)',
    'ALL functionality is operable through a keyboard interface with no exceptions — including content that requires specific timing for individual keystrokes.',
    'The AA version (2.1.1) allows exceptions for "paths" — e.g., freehand drawing. AAA removes this. For a virtual tour, all panoramic controls, gesture-based navigation, and drag operations must have keyboard equivalents.',
    'Audit the panorama viewer for any mouse-exclusive interactions. Implement: (1) arrow key panning, (2) +/- or Page Up/Down for zoom, (3) Tab/Enter for hotspot selection, (4) full drag-replacement via keyboard-activated "grab mode". Document keyboard shortcut help (accessible via "?" or help button).'),
]), '\n\n');

lines.push(h3('2.2  Enough Time (AAA criteria)'));
lines.push(scTable([
  sc('2.2.3', 'No Timing',
    'Timing is not an essential part of the activity or event presented by the content, except for non-interactive synchronized media (video) and real-time events.',
    'Users with motor disabilities, cognitive disabilities, and those using screen readers need unlimited time to complete interactions without being timed out.',
    'Remove all session timeouts, timed interactions, and auto-advancing content from the virtual tour. If session management (e.g., form submissions) requires a timeout, implement the AA-level extension mechanism AND additionally provide a "no timeout" option.'),
  sc('2.2.4', 'Interruptions',
    'Interruptions (alerts, updates, prompts) can be postponed or suppressed by the user, except for emergencies.',
    'Pop-ups, notification banners, and auto-advancing announcements disrupt screen reader users and those with attention/cognitive disabilities mid-task.',
    'Any notification or alert on the tour page (e.g., "New campus building added!") must include a dismiss/postpone control. Use ARIA live regions set to `aria-live="polite"` (not "assertive") for non-emergency updates. Avoid modal interruptions during navigation flows.'),
  sc('2.2.5', 'Re-authenticating',
    'When an authenticated session expires, the user can continue the activity after re-authenticating without loss of data.',
    'If the tour requires sign-in (e.g., personalized bookmarks), a session timeout must not discard tour progress, saved stops, or form data.',
    'Implement client-side session persistence: serialize tour state (current stop, saved locations, form inputs) to localStorage/sessionStorage before session expiry. On re-authentication, restore state. Provide a "Save progress" option so users can resume later.'),
  sc('2.2.6', 'Timeouts (WCAG 2.1 new)',
    'Users are warned of the duration of any user inactivity that could cause data loss, unless data is preserved for more than 20 hours.',
    'Users with cognitive disabilities may take breaks mid-task. Unexpected data loss on session expiry is disorienting and creates barriers.',
    'Display a visible warning at least 1 minute before session expiry (e.g., "Your session will expire in 60 seconds — click to extend"). Alternatively, preserve all tour state data for ≥20 hours of inactivity.'),
]), '\n\n');

lines.push(h3('2.3  Seizures and Physical Reactions (AAA criterion)'));
lines.push(scTable([
  sc('2.3.2', 'Three Flashes',
    'Web pages do not contain anything that flashes more than three times in any one-second period — no exceptions for small area or below threshold.',
    'The AA version (2.3.1) has exceptions for flash frequency and luminance. AAA eliminates all exceptions, providing full protection for photosensitive users.',
    'Audit all animations, transitions, and interactive effects on the virtual tour. No element may flash more than 3× per second, regardless of size or luminance. For panoramic transitions, ensure the transition effect does not create a strobe-like flash. Use CSS animation tools to verify frame rates.'),
  sc('2.3.3', 'Animation from Interactions (WCAG 2.1 new)',
    'Motion animation triggered by interaction can be disabled unless essential to functionality or information.',
    'Triggered animation (parallax, spinning, transition effects) can cause nausea, disorientation, or seizures for users with vestibular disorders or photosensitivity.',
    'Build on the existing prefers-reduced-motion implementation by ALSO providing an explicit in-page toggle to disable all motion animations. This serves users on browsers/systems that do not support the prefers-reduced-motion media query, or who share a device with different motion preferences.'),
]), '\n\n');

lines.push(h3('2.4  Navigable (AAA criteria)'));
lines.push(scTable([
  sc('2.4.8', 'Location',
    'Information about the user\'s location within a set of web pages is available (e.g., breadcrumbs, highlighted nav item, step indicator).',
    'Users who navigate non-linearly (via links, search, bookmarks) need orientation cues. Screen reader users especially benefit from programmatic location indicators.',
    'Implement: (1) a visible breadcrumb with aria-label="Breadcrumb" and aria-current="page" on current item; (2) highlight the active navigation link with aria-current="page"; (3) if the tour is multi-page, add a step/progress indicator accessible to screen readers.'),
  sc('2.4.9', 'Link Purpose (Link Only)',
    'The purpose of every link can be determined from the link text alone — without needing surrounding context.',
    'Stronger than AA (2.4.4). Screen reader users who navigate by listing links hear only link text. Ambiguous links like "Click here", "More", "View" are meaningless in isolation.',
    'Audit all links. Replace "More info", "Click here", "View", "Learn more" with descriptive text: "Learn more about Ellender Hall", "View the Science Building panorama". If the visible label must stay short, use aria-label or aria-describedby to provide the full accessible name.'),
  sc('2.4.10', 'Section Headings',
    'Section headings are used to organize content.',
    'Users with cognitive disabilities and screen reader users rely on heading structure to comprehend page organization and skim to relevant sections.',
    'Ensure every logical content section of the virtual tour has a descriptive heading at the appropriate level (H1→H2→H3). Avoid skipping levels. The tour stop sections, category groups, navigation sections, and footer should each have programmatic headings — not just visually styled text.'),
  sc('2.4.12', 'Focus Not Obscured (Enhanced) — WCAG 2.2',
    'When a keyboard-focused component is visible, no part of it is hidden by author-created content. The component must be fully visible (no partial obscuring).',
    'The AA version (2.4.11) only requires the component not be "entirely" hidden. AAA requires it be fully visible. Sticky headers, cookie banners, or popups that partially cover focused elements cause confusion.',
    'Implement scroll-padding-top equal to the full height of all sticky elements (header + any banners). Test at all viewport sizes. For absolutely positioned overlays, ensure z-index stacking does not partially clip focused elements. Use JavaScript to detect and scroll focused elements fully into view.'),
  sc('2.4.13', 'Focus Appearance — WCAG 2.2',
    'The keyboard focus indicator: (a) encloses the component; (b) has a contrast ratio ≥ 3:1 between focused and unfocused states; (c) has a contrast ratio ≥ 3:1 against adjacent colors; AND (d) has an area ≥ the perimeter of the component × 2px (i.e., a solid 2px outline around the entire element).',
    'This is the AAA upgrade to 2.4.7 (Focus Visible). Codifies minimum size and contrast for focus indicators, making them reliably visible for low-vision and cognitively diverse users.',
    'Define a CSS focus-visible rule: `outline: 3px solid #005FCC; outline-offset: 2px;` Verify the 3px outline achieves 3:1 contrast on all backgrounds (especially gold and maroon). Consider a double-ring outline (thin dark + thin light) for universally visible contrast: `outline: 2px solid #000; outline-offset: 2px; box-shadow: 0 0 0 4px #fff;`'),
]), '\n\n');

lines.push(h3('2.5  Input Modalities (AAA criteria — WCAG 2.1 new)'));
lines.push(scTable([
  sc('2.5.5', 'Target Size (Enhanced)',
    'The size of pointer input targets is at least 44×44 CSS pixels — with limited exceptions (inline text links, sizing determined by user agent, essential small targets).',
    'The existing tour passes the WCAG 2.2 AA minimum of 24×24px. The AAA standard of 44×44px ensures users with motor impairments, tremors, and those on small touchscreens can reliably activate controls.',
    'Verify all interactive elements meet 44×44px minimum: panorama hotspots (often small pins), navigation arrows, close buttons, filter tags, and "Back to Top" links. Use padding (not just visual size) to expand click/tap targets without changing visual appearance: `padding: min(8px, (44px - height)/2);`'),
  sc('2.5.6', 'Concurrent Input Mechanisms',
    'Web content does not restrict use of input modalities available on a platform except where the restriction is essential, security-related, or required to respect user settings.',
    'The virtual tour must not lock users to a single input mode. A user should be able to switch between mouse, keyboard, touch, and voice during a session without the interface breaking.',
    'Audit the panorama viewer and all controls for input-mode-specific locks. Ensure: (1) adding keyboard interactions does not disable mouse; (2) touch pan does not disable keyboard arrow navigation; (3) pointer events and keyboard events are handled independently. Do not use JavaScript to disable default touch/mouse behaviours globally.'),
]), '\n\n');

// Principle 3 — Understandable
lines.push(principle('Principle 3: Understandable'));

lines.push(h3('3.1  Readable (AAA criteria)'));
lines.push(scTable([
  sc('3.1.3', 'Unusual Words',
    'A mechanism is available to identify specific definitions for unusual, technical, or specialized words and phrases, including idioms and jargon.',
    'Campus tour content uses institutional jargon (department names, programme titles, building abbreviations) that may be unfamiliar to prospective students and non-native speakers.',
    'Implement a glossary linked from the tour. For inline terms, use the HTML <dfn> element with aria-describedby linking to the definition, or a tooltip pattern meeting SC 1.4.13. Abbreviations like "SGA", "LPN", "COLA" must be expanded on first use and/or linked to definitions.'),
  sc('3.1.4', 'Abbreviations',
    'A mechanism is available to identify the expanded form or meaning of abbreviations.',
    'Building codes (TH, HB, AD), programme names (BSN, CPA), and campus acronyms are used throughout the tour. Screen reader pronunciation of abbreviations is inconsistent without expansion.',
    'Use the HTML <abbr title="expanded form"> element for all abbreviations. Provide a linked abbreviations guide accessible from the tour footer. Ensure screen readers announce expansions — test with NVDA and VoiceOver.'),
  sc('3.1.5', 'Reading Level',
    'When text requires reading ability more advanced than lower secondary level (approximately Grade 8, CEFR B1), a supplemental version or visual/audio aid is provided.',
    'Prospective students include first-generation college students, international students, and students with learning disabilities who benefit from plain-language summaries.',
    'Run all tour copy through a readability tool (Hemingway App, Flesch-Kincaid). Aim for Grade 8 or below. Where advanced language is essential (programme descriptions, accreditation details), provide plain-language summaries. Offer audio narration as a supplemental reading aid.'),
  sc('3.1.6', 'Pronunciation',
    'A mechanism is available to identify the specific pronunciation of words where meaning is ambiguous without knowing pronunciation.',
    'Proper nouns like "Nicholls", Louisiana parish names, and Cajun cultural terms may be mispronounced by screen readers and confusing to non-local users.',
    'Add pronunciation guides for ambiguous words inline (using hidden accessible text or tooltip): e.g., "Nicholls (NICK-ulls)". For audio content, ensure narrator pronunciation is correct. Consider providing a phonetic pronunciation guide in the glossary for campus-specific terms.'),
]), '\n\n');

lines.push(h3('3.2  Predictable (AAA criterion)'));
lines.push(scTable([
  sc('3.2.5', 'Change on Request',
    'Changes of context are initiated only by user request, or a mechanism to turn off such changes is available.',
    'Stronger than AA (3.2.1/3.2.2). No page transitions, navigations, or context changes may occur without explicit user action — not just focus or form change events.',
    'Audit all JavaScript event handlers. Ensure: (1) no automatic page/section changes on scroll position; (2) no auto-advancing panoramas or carousels; (3) no new windows/tabs open without user intent; (4) any "recommended next stop" suggestions require a click to activate. Provide a setting to disable all auto-advancing features.'),
]), '\n\n');

lines.push(h3('3.3  Input Assistance (AAA criteria)'));
lines.push(scTable([
  sc('3.3.5', 'Help',
    'Context-sensitive help is available for all user input that requires complex interaction.',
    'Users with cognitive disabilities benefit from in-context help that explains what is expected in input fields and interactive controls, reducing errors and abandonment.',
    'Add help text (not just placeholder text, which disappears) below each form field explaining the expected input. For the panorama controls, provide a visible "Keyboard Controls" help panel accessible via a button. Implement inline tooltips for all non-obvious interactive elements.'),
  sc('3.3.6', 'Error Prevention (All)',
    'For ALL pages where users submit information (not just legal/financial): submissions are reversible, OR verified and corrected before submission, OR confirmed before submission.',
    'Stronger than AA (3.3.4 which applies only to legal/financial). Applies to any form on the tour: contact forms, feedback forms, newsletter sign-ups, event registrations.',
    'For every form submission: implement a confirmation step ("You are about to submit feedback — confirm?") or an undo mechanism (toast notification with "Undo" for 5 seconds post-submit). Provide clear error messages before submission prevents wrong submissions.'),
  sc('3.3.8', 'Accessible Authentication (Enhanced) — WCAG 2.2',
    'Authentication does not require a cognitive function test. Unlike AA (3.3.8), there is NO exception for providing an alternative method or assistance.',
    'This AAA criterion is an absolute requirement: even if an alternative authentication method exists, a cognitive test (CAPTCHA, puzzle, memorized password without manager support) cannot be required.',
    'Implement: (1) passwordless/magic-link authentication; (2) OAuth/SSO (Google, Microsoft) login options; (3) copy-paste enabled password fields (never disable paste); (4) no CAPTCHAs — use server-side rate limiting and honeypot fields instead; (5) biometric authentication support on supported devices.'),
  sc('3.3.9', 'Redundant Entry (AAA enhancement) — WCAG 2.2',
    'Information previously entered by or provided to the user that is required again in the same session is either auto-populated or available for the user to select.',
    'This is the AAA upgrade to the WCAG 2.2 Level A criterion 3.3.7. At AAA, there are no exceptions for essential re-entry.',
    'Ensure the virtual tour application auto-populates all previously entered user data across multi-step forms or multi-page flows with no exceptions. This includes contact forms that pre-fill name/email if previously submitted, and any multi-step registration or inquiry processes.'),
]), '\n\n');

// Principle 4 — Robust
lines.push(principle('Principle 4: Robust'));
lines.push(para('WCAG 2.1 and 2.2 introduce no Level AAA criteria under Principle 4. All Principle 4 criteria (4.1.1 Parsing — now obsolete, 4.1.2 Name/Role/Value, 4.1.3 Status Messages) are at Level A or AA and are covered in the existing checklist. Full Level AA conformance on Principle 4 satisfies the complete Principle 4 requirements.'));

// Virtual Tour–Specific AAA Requirements
lines.push(h1('Virtual Tour–Specific AAA Implementation Checklist'));

function checklistSection(title, items) {
  lines.push(h3(title));
  items.forEach(item => lines.push(check(item)));
  lines.push('\n');
}

checklistSection('Panoramic Viewer Controls', [
  'All panoramic controls operable by keyboard with no timing exceptions (SC 2.1.3).',
  'Arrow key panning is available and accelerates with hold (reduces keystrokes for motor-impaired users).',
  'Zoom in/out via +/- keys with full range of motion available (no scroll-wheel exclusivity).',
  'Hotspot navigation cycles via Tab/Shift+Tab; Enter activates; Escape cancels.',
  'A keyboard help panel (toggled via ? or a visible Help button) lists all keyboard shortcuts — meets SC 3.3.5.',
  '"Reset view" control is keyboard accessible and announced via live region on activation.',
]);

checklistSection('Text & Readability', [
  'All body text containers have max-width ≤ 80 characters per line (SC 1.4.8).',
  'Text-align is left (not justified) for all body copy and descriptions (SC 1.4.8).',
  'All text achieves 7:1 contrast ratio (SC 1.4.6) — audit gold, maroon, and gold-on-dark combinations.',
  'No background audio in video narration competes with speech — or a "narration only" track is provided (SC 1.4.7).',
  'Users can select their preferred foreground/background text colors via browser override or in-page accessibility panel (SC 1.4.8).',
  'Reading level of all tour copy is Grade 8 or below, or supplemental plain-language summaries are provided (SC 3.1.5).',
  'All abbreviations are marked up with <abbr title="..."> or defined in a linked glossary (SC 3.1.4).',
  'Unusual terms (campus jargon, department names) are linked to definitions via <dfn> or tooltip (SC 3.1.3).',
  'Pronunciation guides provided for ambiguous proper nouns: "Nicholls", parish names, Cajun terms (SC 3.1.6).',
]);

checklistSection('Animation & Motion', [
  'No content flashes more than 3 times per second — no size or luminance exceptions (SC 2.3.2).',
  'An in-page "Disable all animations" toggle is provided (SC 2.3.3) — distinct from the OS-level prefers-reduced-motion.',
  'All animated transitions use CSS animations (not JavaScript setInterval) to respect prefers-reduced-motion.',
  'Panorama load transitions do not produce flash-like effects during image rendering.',
]);

checklistSection('Navigation & Location', [
  'Breadcrumb navigation present on all pages with aria-label="Breadcrumb" and aria-current="page" on current stop (SC 2.4.8).',
  'Active navigation item is visually highlighted AND carries aria-current="page" (SC 2.4.8).',
  'Every link\'s purpose is clear from link text alone, without surrounding context (SC 2.4.9).',
  'Every content section has a descriptive heading at the correct hierarchy level (SC 2.4.10).',
  'Focus indicator is fully visible — no partial obscuring by sticky headers, overlays, or banners at any viewport (SC 2.4.12).',
  'Focus indicator is ≥ 2px outline, enclosing the component, with 3:1 contrast against both focused/unfocused states and adjacent background (SC 2.4.13).',
]);

checklistSection('Forms & Authentication', [
  'All form fields include context-sensitive help text below the field explaining expected input (SC 3.3.5).',
  'All form submissions provide a confirmation step or undo mechanism (SC 3.3.6).',
  'No CAPTCHA or cognitive puzzle is required for any interaction (SC 3.3.8 AAA — no exceptions).',
  'Authentication supports OAuth/SSO, magic links, or biometric — password fields allow paste (SC 3.3.8).',
  'All previously entered information is auto-populated in the same session with no exceptions (SC 3.3.9).',
  'Session expiry warning shown ≥ 1 minute before timeout; tour state persisted ≥ 20 hours (SC 2.2.6).',
  'No data is lost on session expiry — re-authenticating restores all tour progress and form data (SC 2.2.5).',
]);

checklistSection('Multimedia (When Video/Audio Is Added)', [
  'Prerecorded video includes an ASL-interpreted version or embedded interpreter window (SC 1.2.6).',
  'Extended audio descriptions available where standard AD gaps are insufficient (SC 1.2.7).',
  'Full text alternative (not just captions) provided for all prerecorded synchronized media (SC 1.2.8).',
  'Live audio content has real-time CART captioning or equivalent live transcript (SC 1.2.9).',
  'All audio narration recorded without competing background sound, OR mixing ensures speech is ≥ 20 dB louder (SC 1.4.7).',
]);

// Summary Table
lines.push(h1('Complete WCAG 2.1 + 2.2 Level AAA Criteria Summary'));
lines.push(para('All 28 Level AAA success criteria covered in this document, mapped to priority for the virtual tour context.'));

lines.push(mdTable(
  ['SC', 'Name', 'Priority', 'Virtual Tour Impact'],
  [
    ['1.2.6', 'Sign Language (Prerecorded)', 'High', 'Required when any video narration is added'],
    ['1.2.7', 'Extended Audio Description (Prerecorded)', 'High', 'Required for complex narrated tour videos'],
    ['1.2.8', 'Media Alternative (Prerecorded)', 'Medium', 'Full text transcript beyond captions'],
    ['1.2.9', 'Audio-only (Live)', 'Lower', 'Only if live audio tours are implemented'],
    ['1.3.6', 'Identify Purpose', 'High', 'ARIA tokens and icon purpose markup'],
    ['1.4.6', 'Contrast (Enhanced) 7:1', 'Critical', 'Requires re-audit of all color combinations'],
    ['1.4.7', 'Low/No Background Audio', 'High', 'Critical for audio narration quality'],
    ['1.4.8', 'Visual Presentation', 'High', 'Max-width, no justification, user color control'],
    ['1.4.9', 'Images of Text (No Exception)', 'Medium', 'Audit all banner/overlay text'],
    ['2.1.3', 'Keyboard (No Exception)', 'Critical', 'All panorama gestures need keyboard equivalents'],
    ['2.2.3', 'No Timing', 'High', 'Remove all session timeouts'],
    ['2.2.4', 'Interruptions', 'High', 'All alerts/notifications must be dismissible'],
    ['2.2.5', 'Re-authenticating', 'Medium', 'Preserve tour state across session renewal'],
    ['2.2.6', 'Timeouts', 'High', 'Warn before expiry; preserve state 20+ hours'],
    ['2.3.2', 'Three Flashes (No Exception)', 'Critical', 'Stricter than AA — no size/luminance carve-outs'],
    ['2.3.3', 'Animation from Interactions', 'High', 'In-page toggle beyond prefers-reduced-motion'],
    ['2.4.8', 'Location', 'High', 'Breadcrumb + aria-current on all pages'],
    ['2.4.9', 'Link Purpose (Link Only)', 'Critical', 'All link text self-explanatory without context'],
    ['2.4.10', 'Section Headings', 'High', 'Every section has a descriptive heading'],
    ['2.4.12', 'Focus Not Obscured (Enhanced)', 'Critical', 'Focus fully visible — not partially covered'],
    ['2.4.13', 'Focus Appearance', 'Critical', '2px+ enclosing outline with 3:1 contrast'],
    ['2.5.5', 'Target Size (Enhanced) 44px', 'High', 'Hotspots and small controls need larger targets'],
    ['2.5.6', 'Concurrent Input Mechanisms', 'Medium', 'No input-mode locks in panorama viewer'],
    ['3.1.3', 'Unusual Words', 'Medium', 'Glossary + <dfn> for campus jargon'],
    ['3.1.4', 'Abbreviations', 'High', '<abbr> markup for all campus abbreviations'],
    ['3.1.5', 'Reading Level', 'High', 'Grade 8 target; plain-language summaries'],
    ['3.1.6', 'Pronunciation', 'Medium', 'Phonetic guide for Nicholls and Louisiana terms'],
    ['3.2.5', 'Change on Request', 'High', 'No unsolicited context changes or auto-navigation'],
    ['3.3.5', 'Help', 'High', 'Context-sensitive help on all inputs and controls'],
    ['3.3.6', 'Error Prevention (All)', 'High', 'Confirm/undo on all form submissions'],
    ['3.3.8 (AAA)', 'Accessible Authentication (Enhanced)', 'Critical', 'Absolute — no CAPTCHA, no cognitive tests, no exceptions'],
    ['3.3.9 (AAA)', 'Redundant Entry (Enhanced)', 'Medium', 'Auto-populate in session — no exceptions'],
  ]
), '\n\n');

// Implementation Roadmap
lines.push(h1('Recommended AAA Implementation Roadmap'));
lines.push(mdTable(
  ['Phase', 'Timeline', 'Priority Criteria'],
  [
    ['Phase 1', 'Immediate (pre-launch / within 30 days)', '1.4.6 (7:1 contrast), 2.1.3 (keyboard no exception), 2.3.2 (three flashes), 2.4.9 (link purpose), 2.4.12/13 (focus fully visible), 3.3.8 (no CAPTCHA)'],
    ['Phase 2', 'Short-term (1–3 months)', '1.3.6, 1.4.7, 1.4.8, 2.2.4, 2.2.6, 2.3.3, 2.4.8, 2.4.10, 2.5.5, 3.1.4, 3.1.5, 3.2.5, 3.3.5, 3.3.6'],
    ['Phase 3', 'Medium-term (3–6 months)', '1.2.8, 1.4.9, 2.2.3, 2.2.5, 2.5.6, 3.1.3, 3.1.6, 3.3.9'],
    ['Phase 4', 'On video/audio addition', '1.2.6, 1.2.7, 1.2.9 — implement before any audio/video content goes live'],
  ]
), '\n\n');

// Footer
lines.push(
  rule(),
  '**References:** WCAG 2.1 — https://www.w3.org/TR/WCAG21/  |  WCAG 2.2 — https://www.w3.org/TR/WCAG22/  |  Understanding WCAG 2.1 — https://www.w3.org/WAI/WCAG21/Understanding/\n\n',
  '*Document prepared as a supplement to the Nicholls State University ADA Compliance Requirements & Audit Checklist (March 2026 edition).*\n'
);

const outputPath = path.join(__dirname, 'WCAG_AAA_Supplement_Nicholls.md');
fs.writeFileSync(outputPath, lines.join(''), 'utf8');
console.log(`Done. Wrote ${outputPath}`);
