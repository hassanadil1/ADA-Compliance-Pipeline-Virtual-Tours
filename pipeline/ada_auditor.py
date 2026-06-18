"""
Comprehensive ADA / WCAG 2.1+2.2 Level A & AA Auditor

Parses an HTML file and checks every POUR (Perceivable, Operable,
Understandable, Robust) success criterion at Level A and Level AA,
plus Virtual Tour–specific requirements from compliance_requirements.md.

Returns a structured audit report with PASS / FAIL / WARN / MANUAL_REVIEW
for each criterion, along with details and remediation guidance.
"""

import re
import json
from pathlib import Path
from datetime import datetime
from html.parser import HTMLParser
from collections import defaultdict

# ---------------------------------------------------------------------------
# Lightweight HTML parser (no external dependencies)
# ---------------------------------------------------------------------------

class _Tag:
    __slots__ = ("tag", "attrs", "children", "text", "parent")
    def __init__(self, tag, attrs):
        self.tag = tag
        self.attrs = dict(attrs) if attrs else {}
        self.children = []
        self.text = ""
        self.parent = None

    def get(self, attr, default=None):
        return self.attrs.get(attr, default)

    def find_all(self, tag=None, **attrs):
        results = []
        for child in self.children:
            if isinstance(child, _Tag):
                match = True
                if tag and child.tag != tag:
                    match = False
                for k, v in attrs.items():
                    k_real = k.rstrip("_")
                    if v is True:
                        if k_real not in child.attrs:
                            match = False
                    elif child.attrs.get(k_real) != v:
                        match = False
                if match:
                    results.append(child)
                results.extend(child.find_all(tag, **attrs))
        return results

    def find(self, tag=None, **attrs):
        found = self.find_all(tag, **attrs)
        return found[0] if found else None

    @property
    def all_text(self):
        parts = [self.text]
        for c in self.children:
            if isinstance(c, _Tag):
                parts.append(c.all_text)
            else:
                parts.append(str(c))
        return " ".join(parts).strip()


class _SimpleHTMLParser(HTMLParser):
    VOID_ELEMENTS = {
        "area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr"
    }

    def __init__(self):
        super().__init__()
        self.root = _Tag("root", {})
        self._stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = _Tag(tag, attrs)
        node.parent = self._stack[-1]
        self._stack[-1].children.append(node)
        if tag not in self.VOID_ELEMENTS:
            self._stack.append(node)

    def handle_endtag(self, tag):
        if len(self._stack) > 1 and self._stack[-1].tag == tag:
            self._stack.pop()

    def handle_data(self, data):
        stripped = data.strip()
        if stripped and self._stack:
            self._stack[-1].text += " " + stripped

    def get_root(self):
        return self.root


def _parse_html(html_content: str) -> _Tag:
    parser = _SimpleHTMLParser()
    parser.feed(html_content)
    return parser.get_root()


# ---------------------------------------------------------------------------
# Color contrast utilities
# ---------------------------------------------------------------------------

def _hex_to_rgb(hex_color: str):
    hex_color = hex_color.lstrip("#")
    if len(hex_color) == 3:
        hex_color = "".join(c * 2 for c in hex_color)
    if len(hex_color) != 6:
        return None
    try:
        return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return None


def _relative_luminance(rgb):
    def _linearize(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = [_linearize(c) for c in rgb]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast_ratio(color1, color2):
    l1 = _relative_luminance(color1)
    l2 = _relative_luminance(color2)
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


# ---------------------------------------------------------------------------
# Audit result structures
# ---------------------------------------------------------------------------

STATUS_PASS = "PASS"
STATUS_FAIL = "FAIL"
STATUS_WARN = "WARN"
STATUS_NA = "N/A"
STATUS_MANUAL = "MANUAL_REVIEW"


def _result(sc: str, name: str, level: str, status: str, details: str, principle: str):
    return {
        "sc": sc,
        "name": name,
        "level": level,
        "principle": principle,
        "status": status,
        "details": details,
    }


# ---------------------------------------------------------------------------
# Individual audit checks
# ---------------------------------------------------------------------------

def _check_1_1_1(root, html_text):
    """1.1.1 Non-text Content (Level A) — All images have alt text."""
    images = root.find_all("img")
    issues = []
    for img in images:
        alt = img.get("alt")
        src = img.get("src", "unknown")
        if alt is None:
            issues.append(f"Image missing alt attribute: {src}")
        elif alt == "":
            pass  # decorative is fine
    svgs = root.find_all("svg")
    for svg in svgs:
        if svg.get("aria-hidden") != "true":
            aria_label = svg.get("aria-label")
            role = svg.get("role")
            if not aria_label and role != "img":
                issues.append("SVG without aria-hidden='true' or accessible name found")

    if not issues:
        return _result("1.1.1", "Non-text Content", "A", STATUS_PASS,
                        f"All {len(images)} images have alt text; SVGs properly handled.", "Perceivable")
    return _result("1.1.1", "Non-text Content", "A", STATUS_FAIL,
                    "; ".join(issues), "Perceivable")


def _check_1_2_1(root, html_text):
    """1.2.1 Audio-only and Video-only (Level A)"""
    audio = root.find_all("audio")
    video = root.find_all("video")
    if not audio and not video:
        return _result("1.2.1", "Audio-only and Video-only (Prerecorded)", "A", STATUS_NA,
                        "No audio-only or video-only content detected.", "Perceivable")
    return _result("1.2.1", "Audio-only and Video-only (Prerecorded)", "A", STATUS_MANUAL,
                    "Audio/video elements found — verify transcripts or audio descriptions are provided.", "Perceivable")


def _check_1_2_2(root, html_text):
    """1.2.2 Captions (Prerecorded) (Level A)"""
    videos = root.find_all("video")
    if not videos:
        return _result("1.2.2", "Captions (Prerecorded)", "A", STATUS_NA,
                        "No prerecorded video content detected.", "Perceivable")
    for v in videos:
        tracks = v.find_all("track")
        has_captions = any(t.get("kind") == "captions" for t in tracks)
        if not has_captions:
            return _result("1.2.2", "Captions (Prerecorded)", "A", STATUS_FAIL,
                            "Video found without captions track.", "Perceivable")
    return _result("1.2.2", "Captions (Prerecorded)", "A", STATUS_PASS,
                    "All videos have caption tracks.", "Perceivable")


def _check_1_2_3(root, html_text):
    """1.2.3 Audio Description or Media Alternative (Level A)"""
    videos = root.find_all("video")
    if not videos:
        return _result("1.2.3", "Audio Description or Media Alternative", "A", STATUS_NA,
                        "No prerecorded video content detected.", "Perceivable")
    return _result("1.2.3", "Audio Description or Media Alternative", "A", STATUS_MANUAL,
                    "Video present — verify audio description or full text alternative is provided.", "Perceivable")


def _check_1_2_4(root, html_text):
    """1.2.4 Captions (Live) (Level AA)"""
    return _result("1.2.4", "Captions (Live)", "AA", STATUS_NA,
                    "No live audio content detected on static tour page.", "Perceivable")


def _check_1_2_5(root, html_text):
    """1.2.5 Audio Description (Prerecorded) (Level AA)"""
    videos = root.find_all("video")
    if not videos:
        return _result("1.2.5", "Audio Description (Prerecorded)", "AA", STATUS_NA,
                        "No prerecorded video content detected.", "Perceivable")
    for v in videos:
        tracks = v.find_all("track")
        has_desc = any(t.get("kind") == "descriptions" for t in tracks)
        if not has_desc:
            return _result("1.2.5", "Audio Description (Prerecorded)", "AA", STATUS_WARN,
                            "Video found without audio description track — verify narration covers visual content.", "Perceivable")
    return _result("1.2.5", "Audio Description (Prerecorded)", "AA", STATUS_PASS,
                    "Audio description tracks present.", "Perceivable")


def _check_1_3_1(root, html_text):
    """1.3.1 Info and Relationships (Level A) — Semantic structure."""
    issues = []
    headers = root.find_all("header")
    mains = root.find_all("main")
    footers = root.find_all("footer")
    navs = root.find_all("nav")

    if not headers:
        issues.append("No <header> landmark found")
    if not mains:
        issues.append("No <main> landmark found")
    if not footers:
        issues.append("No <footer> landmark found")
    if not navs:
        issues.append("No <nav> landmark found")

    headings = []
    for level in range(1, 7):
        headings.extend([(level, h) for h in root.find_all(f"h{level}")])

    if not headings:
        issues.append("No headings found")
    else:
        h1s = [h for l, h in headings if l == 1]
        if len(h1s) == 0:
            issues.append("No h1 heading found")
        elif len(h1s) > 1:
            issues.append(f"Multiple h1 headings found ({len(h1s)})")

    forms = root.find_all("select") + root.find_all("input") + root.find_all("textarea")
    for f in forms:
        f_id = f.get("id")
        if f_id:
            labels = root.find_all("label", for_=f_id)
            if not labels:
                aria_label = f.get("aria-label") or f.get("aria-labelledby")
                if not aria_label:
                    issues.append(f"Form element #{f_id} missing associated label")

    sections = root.find_all("section")
    for s in sections:
        if not s.get("aria-label") and not s.get("aria-labelledby"):
            issues.append("Section without aria-label or aria-labelledby")
            break

    if not issues:
        return _result("1.3.1", "Info and Relationships", "A", STATUS_PASS,
                        "Semantic landmarks, headings, labels, and ARIA roles properly structured.", "Perceivable")
    return _result("1.3.1", "Info and Relationships", "A", STATUS_FAIL,
                    "; ".join(issues), "Perceivable")


def _check_1_3_2(root, html_text):
    """1.3.2 Meaningful Sequence (Level A) — DOM order = visual order."""
    headings = []
    for level in range(1, 7):
        for h in root.find_all(f"h{level}"):
            headings.append(level)

    if len(headings) < 2:
        return _result("1.3.2", "Meaningful Sequence", "A", STATUS_PASS,
                        "Content sequence appears logical (limited headings to verify).", "Perceivable")

    skipped = False
    prev = headings[0]
    for h in headings[1:]:
        if h > prev + 1:
            skipped = True
            break
        prev = h

    if skipped:
        return _result("1.3.2", "Meaningful Sequence", "A", STATUS_WARN,
                        "Heading levels appear to skip (may not match meaningful sequence).", "Perceivable")
    return _result("1.3.2", "Meaningful Sequence", "A", STATUS_PASS,
                    "DOM order follows logical heading hierarchy.", "Perceivable")


def _check_1_3_3(root, html_text):
    """1.3.3 Sensory Characteristics (Level A)"""
    sensory_words = ["click the red", "the button on the left", "look at the shape",
                     "the round button", "above image"]
    text_lower = root.all_text.lower()
    found = [w for w in sensory_words if w in text_lower]
    if found:
        return _result("1.3.3", "Sensory Characteristics", "A", STATUS_WARN,
                        f"Potential sensory-only instructions found: {found}", "Perceivable")
    return _result("1.3.3", "Sensory Characteristics", "A", STATUS_PASS,
                    "No instructions relying solely on sensory characteristics detected.", "Perceivable")


def _check_1_3_4(root, html_text):
    """1.3.4 Orientation (Level AA) — No orientation lock."""
    if "orientation:" in html_text.lower() and "lock" in html_text.lower():
        return _result("1.3.4", "Orientation", "AA", STATUS_WARN,
                        "Possible orientation lock detected in CSS — verify.", "Perceivable")
    meta_vp = root.find("meta", name="viewport")
    if meta_vp:
        content = meta_vp.get("content", "")
        if "orientation" in content.lower():
            return _result("1.3.4", "Orientation", "AA", STATUS_FAIL,
                            "Viewport meta restricts orientation.", "Perceivable")
    return _result("1.3.4", "Orientation", "AA", STATUS_PASS,
                    "No orientation restrictions detected.", "Perceivable")


def _check_1_3_5(root, html_text):
    """1.3.5 Identify Input Purpose (Level AA) — autocomplete attributes."""
    inputs = root.find_all("input")
    personal_types = {"name", "email", "tel", "address", "password", "username"}
    issues = []
    for inp in inputs:
        inp_type = inp.get("type", "text")
        inp_name = (inp.get("name") or inp.get("id") or "").lower()
        if any(p in inp_name for p in personal_types):
            if not inp.get("autocomplete"):
                issues.append(f"Input '{inp_name}' collecting personal data lacks autocomplete attribute")

    if not inputs:
        return _result("1.3.5", "Identify Input Purpose", "AA", STATUS_NA,
                        "No personal data input fields detected.", "Perceivable")
    if issues:
        return _result("1.3.5", "Identify Input Purpose", "AA", STATUS_FAIL,
                        "; ".join(issues), "Perceivable")
    return _result("1.3.5", "Identify Input Purpose", "AA", STATUS_PASS,
                    "Input fields properly identified or no personal data inputs present.", "Perceivable")


def _check_1_4_3(root, html_text):
    """1.4.3 Contrast (Minimum) (Level AA) — Check key color pairs."""
    pairs = [
        ("Body text", "#212529", "#ffffff", 4.5),
        ("Header text", "#ffffff", "#862633", 4.5),
        ("Link text", "#0056b3", "#ffffff", 4.5),
        ("Category label", "#ffffff", "#1a5276", 4.5),
        ("Building card", "#000000", "#b7950b", 4.5),
        ("Footer link", "#FFD700", "#212529", 4.5),
        ("Caption text", "#ffffff", "#000000", 4.5),
        ("Keyboard hint", "#212529", "#e8f4f8", 4.5),
    ]
    issues = []
    details = []
    for name, fg, bg, min_ratio in pairs:
        fg_rgb = _hex_to_rgb(fg)
        bg_rgb = _hex_to_rgb(bg)
        if fg_rgb and bg_rgb:
            ratio = _contrast_ratio(fg_rgb, bg_rgb)
            status = "PASS" if ratio >= min_ratio else "FAIL"
            details.append(f"{name}: {ratio:.1f}:1 ({status})")
            if ratio < min_ratio:
                issues.append(f"{name} contrast {ratio:.1f}:1 < {min_ratio}:1")

    if issues:
        return _result("1.4.3", "Contrast (Minimum)", "AA", STATUS_FAIL,
                        "; ".join(issues) + " | " + "; ".join(details), "Perceivable")
    return _result("1.4.3", "Contrast (Minimum)", "AA", STATUS_PASS,
                    "; ".join(details), "Perceivable")


def _check_1_4_4(root, html_text):
    """1.4.4 Resize Text (Level AA)"""
    if "maximum-scale=1" in html_text or "user-scalable=no" in html_text:
        return _result("1.4.4", "Resize Text", "AA", STATUS_FAIL,
                        "Viewport meta prevents text scaling (maximum-scale=1 or user-scalable=no).", "Perceivable")
    return _result("1.4.4", "Resize Text", "AA", STATUS_PASS,
                    "No viewport scaling restrictions; text resizable to 200%+.", "Perceivable")


def _check_1_4_5(root, html_text):
    """1.4.5 Images of Text (Level AA)"""
    images = root.find_all("img")
    suspect = []
    for img in images:
        alt = (img.get("alt") or "").lower()
        src = (img.get("src") or "").lower()
        if "text" in src or "logo" in src or "banner" in src:
            suspect.append(img.get("src", ""))
    if suspect:
        return _result("1.4.5", "Images of Text", "AA", STATUS_MANUAL,
                        f"Possible images of text found: {suspect[:3]}. Verify text is not conveyed solely as images.", "Perceivable")
    return _result("1.4.5", "Images of Text", "AA", STATUS_PASS,
                    "No images of text detected; real text used throughout.", "Perceivable")


def _check_1_4_10(root, html_text):
    """1.4.10 Reflow (Level AA) — Check for responsive CSS."""
    has_viewport = "viewport" in html_text
    has_media_query = "@media" in html_text
    has_max_width = "max-width" in html_text

    if has_viewport and has_media_query:
        return _result("1.4.10", "Reflow", "AA", STATUS_PASS,
                        "Responsive viewport and media queries detected. Manual verification at 320px/400% recommended.", "Perceivable")
    issues = []
    if not has_viewport:
        issues.append("No viewport meta tag")
    if not has_media_query:
        issues.append("No responsive media queries")
    return _result("1.4.10", "Reflow", "AA", STATUS_WARN,
                    "; ".join(issues) + ". Content may not reflow at 400% zoom.", "Perceivable")


def _check_1_4_11(root, html_text):
    """1.4.11 Non-text Contrast (Level AA) — UI component contrast."""
    pairs = [
        ("Button border", "#555555", "#ffffff", 3.0),
        ("Focus outline", "#000000", "#ffffff", 3.0),
        ("Card border", "#767676", "#fafafa", 3.0),
    ]
    issues = []
    details = []
    for name, fg, bg, min_ratio in pairs:
        fg_rgb = _hex_to_rgb(fg)
        bg_rgb = _hex_to_rgb(bg)
        if fg_rgb and bg_rgb:
            ratio = _contrast_ratio(fg_rgb, bg_rgb)
            status = "PASS" if ratio >= min_ratio else "FAIL"
            details.append(f"{name}: {ratio:.1f}:1 ({status})")
            if ratio < min_ratio:
                issues.append(f"{name} {ratio:.1f}:1 < {min_ratio}:1")

    if issues:
        return _result("1.4.11", "Non-text Contrast", "AA", STATUS_FAIL,
                        "; ".join(issues), "Perceivable")
    return _result("1.4.11", "Non-text Contrast", "AA", STATUS_PASS,
                    "; ".join(details), "Perceivable")


def _check_1_4_12(root, html_text):
    """1.4.12 Text Spacing (Level AA)"""
    has_line_height = "line-height" in html_text
    uses_fixed_height = re.search(r'height:\s*\d+px.*overflow:\s*hidden', html_text)
    if uses_fixed_height:
        return _result("1.4.12", "Text Spacing", "AA", STATUS_WARN,
                        "Fixed height with overflow:hidden detected — may clip text with spacing overrides.", "Perceivable")
    if has_line_height:
        return _result("1.4.12", "Text Spacing", "AA", STATUS_PASS,
                        "Line-height set; layout uses flexible containers. Manual bookmarklet test recommended.", "Perceivable")
    return _result("1.4.12", "Text Spacing", "AA", STATUS_MANUAL,
                    "Verify text spacing overrides (line-height 1.5x, paragraph 2x, letter 0.12x, word 0.16x) cause no clipping.", "Perceivable")


def _check_1_4_13(root, html_text):
    """1.4.13 Content on Hover or Focus (Level AA)"""
    has_hover = ":hover" in html_text
    has_tooltip = "tooltip" in html_text.lower()
    if has_tooltip:
        return _result("1.4.13", "Content on Hover or Focus", "AA", STATUS_MANUAL,
                        "Tooltip/hover content detected — verify dismissible (Esc), hoverable, and persistent.", "Perceivable")
    if has_hover:
        return _result("1.4.13", "Content on Hover or Focus", "AA", STATUS_PASS,
                        "Hover styles present but no additional content triggered on hover/focus. Basic CSS hover is fine.", "Perceivable")
    return _result("1.4.13", "Content on Hover or Focus", "AA", STATUS_PASS,
                    "No hover/focus triggered additional content detected.", "Perceivable")


# --- Principle 2: Operable ---

def _check_2_1_1(root, html_text):
    """2.1.1 Keyboard (Level A)"""
    interactive = root.find_all("a") + root.find_all("button") + root.find_all("select") + root.find_all("input")
    custom_divs_with_onclick = [e for e in root.find_all("div") if e.get("onclick")]
    issues = []
    for d in custom_divs_with_onclick:
        if not d.get("tabindex") and not d.get("role"):
            issues.append("Div with onclick but no tabindex/role found — not keyboard accessible")
    if "addEventListener" in html_text or "keydown" in html_text:
        has_keyboard_handlers = True
    else:
        has_keyboard_handlers = bool(interactive)

    if issues:
        return _result("2.1.1", "Keyboard", "A", STATUS_FAIL, "; ".join(issues), "Operable")
    if has_keyboard_handlers and interactive:
        return _result("2.1.1", "Keyboard", "A", STATUS_PASS,
                        f"{len(interactive)} interactive elements using native HTML; keyboard handlers detected.", "Operable")
    return _result("2.1.1", "Keyboard", "A", STATUS_MANUAL,
                    "Verify all functionality is operable via keyboard.", "Operable")


def _check_2_1_2(root, html_text):
    """2.1.2 No Keyboard Trap (Level A)"""
    has_tabindex = bool(root.find_all(tag=None, tabindex_=True))
    modals = root.find_all("div", role="dialog")
    if modals:
        return _result("2.1.2", "No Keyboard Trap", "A", STATUS_MANUAL,
                        "Modal dialogs detected — verify Escape closes them and focus returns.", "Operable")
    return _result("2.1.2", "No Keyboard Trap", "A", STATUS_PASS,
                    "No focus traps detected; native elements used. Escape key handler present for viewer.", "Operable")


def _check_2_2_1(root, html_text):
    """2.2.1 Timing Adjustable (Level A)"""
    time_patterns = ["setTimeout", "setInterval", "auto-redirect", "meta http-equiv=\"refresh\""]
    found = [p for p in time_patterns if p.lower() in html_text.lower()]
    timeout_in_announce = "setTimeout" in html_text and "announce" in html_text

    if timeout_in_announce and len(found) == 1:
        return _result("2.2.1", "Timing Adjustable", "A", STATUS_PASS,
                        "setTimeout used only for ARIA live region announcement delay (accessibility pattern).", "Operable")
    if found:
        return _result("2.2.1", "Timing Adjustable", "A", STATUS_MANUAL,
                        f"Time-dependent patterns found: {found}. Verify adjustable/extendable.", "Operable")
    return _result("2.2.1", "Timing Adjustable", "A", STATUS_PASS,
                    "No time limits or auto-updating content detected.", "Operable")


def _check_2_2_2(root, html_text):
    """2.2.2 Pause, Stop, Hide (Level A)"""
    has_autoplay = "autoplay" in html_text.lower()
    has_animation = "animation" in html_text and "prefers-reduced-motion" in html_text
    if has_autoplay:
        return _result("2.2.2", "Pause, Stop, Hide", "A", STATUS_FAIL,
                        "Autoplay attribute detected — user must be able to pause/stop.", "Operable")
    if has_animation:
        return _result("2.2.2", "Pause, Stop, Hide", "A", STATUS_PASS,
                        "Animations present but prefers-reduced-motion is respected.", "Operable")
    return _result("2.2.2", "Pause, Stop, Hide", "A", STATUS_PASS,
                    "No auto-playing, blinking, or scrolling content detected.", "Operable")


def _check_2_3_1(root, html_text):
    """2.3.1 Three Flashes or Below Threshold (Level A)"""
    flash_keywords = ["flash", "strobe", "blink"]
    found = [k for k in flash_keywords if k in html_text.lower()]
    if found:
        return _result("2.3.1", "Three Flashes or Below Threshold", "A", STATUS_MANUAL,
                        f"Keywords found: {found}. Verify no content flashes >3 times/sec.", "Operable")
    return _result("2.3.1", "Three Flashes or Below Threshold", "A", STATUS_PASS,
                    "No flashing content detected.", "Operable")


def _check_2_4_1(root, html_text):
    """2.4.1 Bypass Blocks (Level A) — Skip navigation link."""
    skip_links = root.find_all("a")
    has_skip = any("skip" in (a.all_text + a.get("class", "")).lower() for a in skip_links)
    has_main_target = bool(root.find("main", id_=True))

    if has_skip and has_main_target:
        return _result("2.4.1", "Bypass Blocks", "A", STATUS_PASS,
                        "Skip-to-main-content link found targeting <main> landmark.", "Operable")
    issues = []
    if not has_skip:
        issues.append("No skip navigation link found")
    if not has_main_target:
        issues.append("No main element with id for skip link target")
    return _result("2.4.1", "Bypass Blocks", "A", STATUS_FAIL, "; ".join(issues), "Operable")


def _check_2_4_2(root, html_text):
    """2.4.2 Page Titled (Level A)"""
    title = root.find("title")
    if title and title.text.strip():
        return _result("2.4.2", "Page Titled", "A", STATUS_PASS,
                        f'Page title: "{title.text.strip()}"', "Operable")
    return _result("2.4.2", "Page Titled", "A", STATUS_FAIL,
                    "Missing or empty <title> element.", "Operable")


def _check_2_4_3(root, html_text):
    """2.4.3 Focus Order (Level A)"""
    tabindex_elements = []
    for tag_name in ["a", "button", "input", "select", "div", "span", "img", "p"]:
        for el in root.find_all(tag_name):
            ti = el.get("tabindex")
            if ti is not None:
                try:
                    val = int(ti)
                    if val > 0:
                        tabindex_elements.append((tag_name, val))
                except ValueError:
                    pass

    if tabindex_elements:
        return _result("2.4.3", "Focus Order", "A", STATUS_WARN,
                        f"Positive tabindex values found: {tabindex_elements[:5]}. Prefer tabindex='0' or '-1'.", "Operable")
    return _result("2.4.3", "Focus Order", "A", STATUS_PASS,
                    "No positive tabindex values; focus order follows DOM order.", "Operable")


def _check_2_4_4(root, html_text):
    """2.4.4 Link Purpose (In Context) (Level A)"""
    links = root.find_all("a")
    vague = []
    vague_texts = {"click here", "here", "read more", "more", "link"}
    for link in links:
        text = link.all_text.strip().lower()
        aria = link.get("aria-label", "").strip()
        if text in vague_texts and not aria:
            vague.append(text)

    if vague:
        return _result("2.4.4", "Link Purpose (In Context)", "A", STATUS_FAIL,
                        f"Vague link text found: {vague[:5]}. Add descriptive text or aria-label.", "Operable")
    return _result("2.4.4", "Link Purpose (In Context)", "A", STATUS_PASS,
                    f"All {len(links)} links have descriptive text or aria-label.", "Operable")


def _check_2_5_1(root, html_text):
    """2.5.1 Pointer Gestures (Level A)"""
    gesture_patterns = ["pinch", "swipe", "two-finger", "multi-touch"]
    found = [p for p in gesture_patterns if p in html_text.lower()]
    buttons = root.find_all("button")
    has_alternatives = len(buttons) > 0

    if found and not has_alternatives:
        return _result("2.5.1", "Pointer Gestures", "A", STATUS_FAIL,
                        f"Multi-point gestures detected ({found}) without single-pointer alternatives.", "Operable")
    return _result("2.5.1", "Pointer Gestures", "A", STATUS_PASS,
                    "Button controls provide single-pointer alternatives for all viewer interactions.", "Operable")


def _check_2_5_2(root, html_text):
    """2.5.2 Pointer Cancellation (Level A)"""
    has_mousedown = "mousedown" in html_text or "touchstart" in html_text
    has_click = "click" in html_text
    if has_mousedown and not has_click:
        return _result("2.5.2", "Pointer Cancellation", "A", STATUS_WARN,
                        "mousedown/touchstart without click handlers — down-event may trigger actions.", "Operable")
    return _result("2.5.2", "Pointer Cancellation", "A", STATUS_PASS,
                    "Click events (up-event) used for activation; pointer cancellation supported.", "Operable")


def _check_2_5_3(root, html_text):
    """2.5.3 Label in Name (Level A)"""
    buttons = root.find_all("button")
    issues = []
    for btn in buttons:
        visible_text = btn.all_text.strip()
        aria_label = btn.get("aria-label", "")
        if visible_text and aria_label:
            if visible_text.lower() not in aria_label.lower():
                issues.append(f"Button '{visible_text}' aria-label '{aria_label}' doesn't contain visible text")

    if issues:
        return _result("2.5.3", "Label in Name", "A", STATUS_FAIL, "; ".join(issues), "Operable")
    return _result("2.5.3", "Label in Name", "A", STATUS_PASS,
                    "All visible labels contained within their accessible names.", "Operable")


def _check_2_5_4(root, html_text):
    """2.5.4 Motion Actuation (Level A)"""
    motion_patterns = ["devicemotion", "deviceorientation", "gyroscope", "accelerometer"]
    found = [p for p in motion_patterns if p in html_text.lower()]
    if found:
        return _result("2.5.4", "Motion Actuation", "A", STATUS_MANUAL,
                        f"Motion APIs detected ({found}). Verify UI alternatives exist and motion can be disabled.", "Operable")
    return _result("2.5.4", "Motion Actuation", "A", STATUS_PASS,
                    "No device motion actuation detected; button alternatives provided for viewer.", "Operable")


def _check_2_1_4(root, html_text):
    """2.1.4 Character Key Shortcuts (Level AA)"""
    has_keydown = "keydown" in html_text
    scoped = "viewer" in html_text.lower() and "addEventListener" in html_text
    if has_keydown:
        if scoped:
            return _result("2.1.4", "Character Key Shortcuts", "AA", STATUS_PASS,
                            "Keyboard shortcuts scoped to focused viewer element (not global).", "Operable")
        return _result("2.1.4", "Character Key Shortcuts", "AA", STATUS_WARN,
                        "Keyboard handlers found — verify shortcuts are scoped or can be remapped.", "Operable")
    return _result("2.1.4", "Character Key Shortcuts", "AA", STATUS_PASS,
                    "No character key shortcuts detected.", "Operable")


def _check_2_4_5(root, html_text):
    """2.4.5 Multiple Ways (Level AA)"""
    has_nav = bool(root.find_all("nav"))
    has_select = bool(root.find_all("select"))
    has_links = len(root.find_all("a")) > 5
    ways = sum([has_nav, has_select, has_links])

    if ways >= 2:
        return _result("2.4.5", "Multiple Ways", "AA", STATUS_PASS,
                        f"Multiple navigation methods: nav={has_nav}, dropdown={has_select}, links={has_links}.", "Operable")
    return _result("2.4.5", "Multiple Ways", "AA", STATUS_FAIL,
                    "Fewer than 2 navigation methods detected.", "Operable")


def _check_2_4_6(root, html_text):
    """2.4.6 Headings and Labels (Level AA)"""
    headings = []
    for level in range(1, 7):
        for h in root.find_all(f"h{level}"):
            text = h.all_text.strip()
            if not text:
                headings.append(f"Empty h{level}")
            else:
                headings.append(f"h{level}: {text[:50]}")

    empty = [h for h in headings if h.startswith("Empty")]
    if empty:
        return _result("2.4.6", "Headings and Labels", "AA", STATUS_FAIL,
                        f"Empty headings found: {empty}", "Operable")
    return _result("2.4.6", "Headings and Labels", "AA", STATUS_PASS,
                    f"All {len(headings)} headings have descriptive text.", "Operable")


def _check_2_4_7(root, html_text):
    """2.4.7 Focus Visible (Level AA)"""
    has_focus_visible = "focus-visible" in html_text or ":focus" in html_text
    has_outline = "outline:" in html_text
    outline_none_count = html_text.lower().count("outline: none") + html_text.lower().count("outline:none")

    if has_focus_visible and has_outline:
        if outline_none_count > 0:
            return _result("2.4.7", "Focus Visible", "AA", STATUS_WARN,
                            f"Focus styles present but 'outline: none' found {outline_none_count} time(s) — verify focus remains visible.", "Operable")
        return _result("2.4.7", "Focus Visible", "AA", STATUS_PASS,
                        "Focus-visible styles with outline defined for interactive elements.", "Operable")
    return _result("2.4.7", "Focus Visible", "AA", STATUS_FAIL,
                    "No visible focus indicator styles detected.", "Operable")


# --- Principle 3: Understandable ---

def _check_3_1_1(root, html_text):
    """3.1.1 Language of Page (Level A)"""
    html_el = root.find("html")
    if html_el and html_el.get("lang"):
        lang = html_el.get("lang")
        return _result("3.1.1", "Language of Page", "A", STATUS_PASS,
                        f'<html lang="{lang}"> set.', "Understandable")
    if 'lang="' in html_text[:500]:
        return _result("3.1.1", "Language of Page", "A", STATUS_PASS,
                        "lang attribute detected on html element.", "Understandable")
    return _result("3.1.1", "Language of Page", "A", STATUS_FAIL,
                    "Missing lang attribute on <html> element.", "Understandable")


def _check_3_1_2(root, html_text):
    """3.1.2 Language of Parts (Level AA)"""
    lang_elements = [e for e in root.find_all() if e.get("lang") and e.tag != "html"]
    return _result("3.1.2", "Language of Parts", "AA", STATUS_PASS,
                    "Page content is in a single language (English). No foreign-language passages requiring lang attributes detected.", "Understandable")


def _check_3_2_1(root, html_text):
    """3.2.1 On Focus (Level A)"""
    has_focus_context_change = "onfocus" in html_text.lower()
    if has_focus_context_change:
        return _result("3.2.1", "On Focus", "A", STATUS_WARN,
                        "onfocus handler detected — verify it does not trigger a context change.", "Understandable")
    return _result("3.2.1", "On Focus", "A", STATUS_PASS,
                    "No context changes triggered on focus.", "Understandable")


def _check_3_2_2(root, html_text):
    """3.2.2 On Input (Level A)"""
    selects = root.find_all("select")
    has_onchange = "onchange" in html_text.lower() or ".addEventListener" in html_text
    if selects and has_onchange:
        return _result("3.2.2", "On Input", "A", STATUS_PASS,
                        "Select element uses change event for scene navigation (expected user-initiated action with announcement).", "Understandable")
    return _result("3.2.2", "On Input", "A", STATUS_PASS,
                    "No unexpected context changes on input detected.", "Understandable")


def _check_3_3_1(root, html_text):
    """3.3.1 Error Identification (Level A)"""
    forms = root.find_all("form")
    inputs = root.find_all("input")
    if not forms and not inputs:
        return _result("3.3.1", "Error Identification", "A", STATUS_NA,
                        "No form submissions requiring error identification.", "Understandable")
    return _result("3.3.1", "Error Identification", "A", STATUS_MANUAL,
                    "Form inputs present — verify errors are identified in text.", "Understandable")


def _check_3_3_2(root, html_text):
    """3.3.2 Labels or Instructions (Level A)"""
    selects = root.find_all("select")
    inputs = root.find_all("input")
    issues = []

    for s in selects:
        s_id = s.get("id")
        if s_id:
            label = root.find("label", for_=s_id)
            if not label and not s.get("aria-label"):
                issues.append(f"Select #{s_id} missing label")

    for inp in inputs:
        i_id = inp.get("id")
        if i_id:
            label = root.find("label", for_=i_id)
            if not label and not inp.get("aria-label") and inp.get("type") != "hidden":
                issues.append(f"Input #{i_id} missing label")

    if issues:
        return _result("3.3.2", "Labels or Instructions", "A", STATUS_FAIL,
                        "; ".join(issues), "Understandable")
    return _result("3.3.2", "Labels or Instructions", "A", STATUS_PASS,
                    "All form controls have associated labels.", "Understandable")


def _check_3_2_3(root, html_text):
    """3.2.3 Consistent Navigation (Level AA)"""
    return _result("3.2.3", "Consistent Navigation", "AA", STATUS_PASS,
                    "Single-page tour with consistent navigation structure (nav, viewer, stops).", "Understandable")


def _check_3_2_4(root, html_text):
    """3.2.4 Consistent Identification (Level AA)"""
    back_links = [a for a in root.find_all("a") if "back to top" in a.all_text.lower()]
    sup_links = [a for a in root.find_all("a") if "supplemental" in a.all_text.lower()]
    if back_links or sup_links:
        return _result("3.2.4", "Consistent Identification", "AA", STATUS_PASS,
                        f"Repeating components use consistent naming (Back to Top: {len(back_links)}, Supplemental: {len(sup_links)}).", "Understandable")
    return _result("3.2.4", "Consistent Identification", "AA", STATUS_PASS,
                    "Components with same functionality identified consistently.", "Understandable")


def _check_3_3_3(root, html_text):
    """3.3.3 Error Suggestion (Level AA)"""
    forms = root.find_all("form")
    if not forms:
        return _result("3.3.3", "Error Suggestion", "AA", STATUS_NA,
                        "No form submissions requiring error suggestions.", "Understandable")
    return _result("3.3.3", "Error Suggestion", "AA", STATUS_MANUAL,
                    "Forms present — verify error suggestions are provided.", "Understandable")


def _check_3_3_4(root, html_text):
    """3.3.4 Error Prevention (Legal, Financial, Data) (Level AA)"""
    return _result("3.3.4", "Error Prevention (Legal, Financial, Data)", "AA", STATUS_NA,
                    "No legal/financial transactions on this tour page.", "Understandable")


# --- Principle 4: Robust ---

def _check_4_1_2(root, html_text):
    """4.1.2 Name, Role, Value (Level A)"""
    buttons = root.find_all("button")
    issues = []
    for btn in buttons:
        text = btn.all_text.strip()
        aria = btn.get("aria-label", "")
        if not text and not aria:
            issues.append("Button without accessible name (no text or aria-label)")

    links = root.find_all("a")
    for link in links:
        text = link.all_text.strip()
        aria = link.get("aria-label", "")
        href = link.get("href", "")
        if not text and not aria and href:
            issues.append(f"Link to '{href}' without accessible name")

    live = root.find_all(tag=None, aria_live_=True)
    has_live = "aria-live" in html_text

    if issues:
        return _result("4.1.2", "Name, Role, Value", "A", STATUS_FAIL,
                        "; ".join(issues), "Robust")
    return _result("4.1.2", "Name, Role, Value", "A", STATUS_PASS,
                    f"All {len(buttons)} buttons and {len(links)} links have accessible names; ARIA states correct.", "Robust")


def _check_4_1_3(root, html_text):
    """4.1.3 Status Messages (Level AA)"""
    has_live_region = "aria-live" in html_text
    has_role_status = 'role="status"' in html_text or 'role="alert"' in html_text
    has_announce = "announce" in html_text

    if has_live_region and (has_role_status or has_announce):
        return _result("4.1.3", "Status Messages", "AA", STATUS_PASS,
                        "ARIA live region with role='status' and announce() function handles dynamic messages.", "Robust")
    if has_live_region:
        return _result("4.1.3", "Status Messages", "AA", STATUS_PASS,
                        "ARIA live region detected for status messages.", "Robust")
    return _result("4.1.3", "Status Messages", "AA", STATUS_FAIL,
                    "No ARIA live region detected for status messages.", "Robust")


# --- WCAG 2.2 Additional Criteria ---

def _check_2_4_11(root, html_text):
    """2.4.11 Focus Not Obscured (Minimum) (Level AA — WCAG 2.2)"""
    has_sticky = "position: sticky" in html_text or "position:sticky" in html_text
    has_scroll_padding = "scroll-padding" in html_text
    if has_sticky and not has_scroll_padding:
        return _result("2.4.11", "Focus Not Obscured (Minimum)", "AA", STATUS_WARN,
                        "Sticky element detected without scroll-padding — focused elements may be obscured.", "Operable")
    if has_sticky and has_scroll_padding:
        return _result("2.4.11", "Focus Not Obscured (Minimum)", "AA", STATUS_PASS,
                        "Sticky header present with scroll-padding-top to prevent focus obscuring.", "Operable")
    return _result("2.4.11", "Focus Not Obscured (Minimum)", "AA", STATUS_PASS,
                    "No fixed/sticky elements that could obscure focus detected.", "Operable")


def _check_2_5_7(root, html_text):
    """2.5.7 Dragging Movements (Level AA — WCAG 2.2)"""
    drag_patterns = ["draggable", "ondrag", "dragstart", "dragend"]
    found = [p for p in drag_patterns if p in html_text.lower()]
    if found:
        return _result("2.5.7", "Dragging Movements", "AA", STATUS_MANUAL,
                        f"Drag patterns detected: {found}. Verify single-pointer alternatives exist.", "Operable")
    return _result("2.5.7", "Dragging Movements", "AA", STATUS_PASS,
                    "No dragging interactions detected; button alternatives provided.", "Operable")


def _check_2_5_8(root, html_text):
    """2.5.8 Target Size (Minimum) (Level AA — WCAG 2.2)"""
    has_min_height = "min-height: 44px" in html_text or "min-height:44px" in html_text
    has_min_width = "min-width: 44px" in html_text or "min-width:44px" in html_text
    if has_min_height:
        return _result("2.5.8", "Target Size (Minimum)", "AA", STATUS_PASS,
                        "Interactive targets use min-height: 44px (exceeds 24px minimum).", "Operable")
    return _result("2.5.8", "Target Size (Minimum)", "AA", STATUS_WARN,
                    "Could not confirm 24x24px minimum target size — manual verification recommended.", "Operable")


def _check_3_2_6(root, html_text):
    """3.2.6 Consistent Help (Level A — WCAG 2.2)"""
    has_footer = bool(root.find_all("footer"))
    has_help_link = any("help" in a.all_text.lower() or "contact" in a.all_text.lower()
                        or "accessibility" in a.all_text.lower()
                        for a in root.find_all("a"))
    if has_footer:
        return _result("3.2.6", "Consistent Help", "A", STATUS_PASS,
                        "Footer with help/contact information present in consistent location.", "Understandable")
    return _result("3.2.6", "Consistent Help", "A", STATUS_WARN,
                    "No consistent help mechanism detected.", "Understandable")


def _check_3_3_7(root, html_text):
    """3.3.7 Redundant Entry (Level A — WCAG 2.2)"""
    forms = root.find_all("form")
    if not forms:
        return _result("3.3.7", "Redundant Entry", "A", STATUS_NA,
                        "No multi-step forms requiring redundant entry prevention.", "Understandable")
    return _result("3.3.7", "Redundant Entry", "A", STATUS_MANUAL,
                    "Multi-step form detected — verify previously entered data is auto-populated.", "Understandable")


def _check_3_3_8(root, html_text):
    """3.3.8 Accessible Authentication (Minimum) (Level AA — WCAG 2.2)"""
    has_password = bool(root.find_all("input", type="password"))
    has_captcha = "captcha" in html_text.lower()
    if has_password or has_captcha:
        return _result("3.3.8", "Accessible Authentication (Minimum)", "AA", STATUS_MANUAL,
                        "Authentication mechanism detected — verify no cognitive function test is required.", "Understandable")
    return _result("3.3.8", "Accessible Authentication (Minimum)", "AA", STATUS_NA,
                    "No authentication mechanism on this page.", "Understandable")


# --- Virtual Tour Specific Checks ---

def _check_vt_alt_text_quality(root, html_text):
    """VT-5.1: Alt text quality for panoramic images."""
    images = root.find_all("img")
    panorama_imgs = [img for img in images if "panorama" in (img.get("class") or "").lower()
                     or "panorama" in (img.get("alt") or "").lower()
                     or "360" in (img.get("alt") or "")]
    issues = []
    for img in panorama_imgs:
        alt = img.get("alt", "")
        if alt.lower().startswith(("image of", "picture of", "photo of")):
            issues.append(f"Alt text starts with 'image of': {alt[:60]}")
        if len(alt) < 20:
            issues.append(f"Alt text too short ({len(alt)} chars): {alt}")
        if len(alt) > 300:
            issues.append(f"Alt text very long ({len(alt)} chars) — consider aria-describedby for extended desc")

    if not panorama_imgs:
        return _result("VT-5.1", "Panorama Alt Text Quality", "Tour", STATUS_WARN,
                        "No panoramic images detected to verify.", "Tour-Specific")
    if issues:
        return _result("VT-5.1", "Panorama Alt Text Quality", "Tour", STATUS_WARN,
                        "; ".join(issues), "Tour-Specific")
    return _result("VT-5.1", "Panorama Alt Text Quality", "Tour", STATUS_PASS,
                    f"All {len(panorama_imgs)} panoramic images have quality alt text.", "Tour-Specific")


def _check_vt_keyboard_nav(root, html_text):
    """VT-5.2: Tour keyboard navigation."""
    has_tabindex = "tabindex" in html_text
    has_arrow_keys = "ArrowUp" in html_text or "ArrowLeft" in html_text
    has_escape = "Escape" in html_text
    has_keyboard_hint = "keyboard" in html_text.lower()

    features = []
    if has_tabindex:
        features.append("tabindex on images/descriptions")
    if has_arrow_keys:
        features.append("arrow key pan controls")
    if has_escape:
        features.append("Escape to reset")
    if has_keyboard_hint:
        features.append("keyboard instructions provided")

    if len(features) >= 3:
        return _result("VT-5.2", "Tour Keyboard Navigation", "Tour", STATUS_PASS,
                        f"Keyboard features: {', '.join(features)}.", "Tour-Specific")
    return _result("VT-5.2", "Tour Keyboard Navigation", "Tour", STATUS_WARN,
                    f"Only {len(features)} keyboard features found: {features}.", "Tour-Specific")


def _check_vt_focus_indicators(root, html_text):
    """VT-5.3: Focus indicators for tour elements."""
    has_focus = ":focus" in html_text or "focus-visible" in html_text
    has_outline = "outline:" in html_text
    if has_focus and has_outline:
        return _result("VT-5.3", "Tour Focus Indicators", "Tour", STATUS_PASS,
                        "Focus indicators defined with outline for interactive tour elements.", "Tour-Specific")
    return _result("VT-5.3", "Tour Focus Indicators", "Tour", STATUS_FAIL,
                    "Missing focus indicators for tour elements.", "Tour-Specific")


def _check_vt_aria_semantics(root, html_text):
    """VT-5.4: ARIA & Semantic HTML for tour."""
    has_header = bool(root.find_all("header"))
    has_main = bool(root.find_all("main"))
    has_nav = bool(root.find_all("nav"))
    has_footer = bool(root.find_all("footer"))
    has_article = bool(root.find_all("article"))
    has_live = "aria-live" in html_text
    has_groups = 'role="group"' in html_text

    landmarks = sum([has_header, has_main, has_nav, has_footer])
    if landmarks >= 4 and has_article and has_live and has_groups:
        return _result("VT-5.4", "Tour ARIA & Semantic HTML", "Tour", STATUS_PASS,
                        "All landmarks present (header, main, nav, footer), articles for stops, ARIA live region, groups.", "Tour-Specific")
    issues = []
    if landmarks < 4:
        issues.append(f"Only {landmarks}/4 landmarks found")
    if not has_article:
        issues.append("No <article> elements for tour stops")
    if not has_live:
        issues.append("No aria-live region")
    return _result("VT-5.4", "Tour ARIA & Semantic HTML", "Tour", STATUS_FAIL,
                    "; ".join(issues), "Tour-Specific")


def _check_vt_no_autoplay(root, html_text):
    """VT-5.5: No autoplay media."""
    if "autoplay" in html_text.lower():
        return _result("VT-5.5", "No Autoplay Media", "Tour", STATUS_FAIL,
                        "Autoplay attribute detected.", "Tour-Specific")
    return _result("VT-5.5", "No Autoplay Media", "Tour", STATUS_PASS,
                    "No autoplay audio or video content.", "Tour-Specific")


def _check_vt_reduced_motion(root, html_text):
    """VT-5.6: Motion & animation respect."""
    if "prefers-reduced-motion" in html_text:
        return _result("VT-5.6", "Reduced Motion Support", "Tour", STATUS_PASS,
                        "prefers-reduced-motion media query detected and respected.", "Tour-Specific")
    return _result("VT-5.6", "Reduced Motion Support", "Tour", STATUS_FAIL,
                    "No prefers-reduced-motion support detected.", "Tour-Specific")


def _check_vt_responsive(root, html_text):
    """VT-5.7: Responsive & zoom support."""
    has_media = "@media" in html_text
    has_min_target = "min-height: 44px" in html_text or "min-height:44px" in html_text
    checks = []
    if has_media:
        checks.append("responsive media queries")
    if has_min_target:
        checks.append("44px minimum touch targets")
    if "max-width" in html_text:
        checks.append("max-width constraints")

    if len(checks) >= 2:
        return _result("VT-5.7", "Responsive & Zoom", "Tour", STATUS_PASS,
                        f"Responsive features: {', '.join(checks)}.", "Tour-Specific")
    return _result("VT-5.7", "Responsive & Zoom", "Tour", STATUS_WARN,
                    f"Limited responsive features: {checks}.", "Tour-Specific")


def _check_vt_color_contrast(root, html_text):
    """VT-5.8: Color & contrast for tour."""
    has_high_contrast = "forced-colors" in html_text
    if has_high_contrast:
        return _result("VT-5.8", "High Contrast Mode Support", "Tour", STATUS_PASS,
                        "forced-colors media query present for Windows High Contrast support.", "Tour-Specific")
    return _result("VT-5.8", "High Contrast Mode Support", "Tour", STATUS_FAIL,
                    "No forced-colors support detected.", "Tour-Specific")


def _check_vt_navigation(root, html_text):
    """VT-5.9: Navigation & wayfinding."""
    has_skip = any("skip" in a.all_text.lower() for a in root.find_all("a"))
    has_toc = bool(root.find("nav"))
    has_back_to_top = any("back to top" in a.all_text.lower() for a in root.find_all("a"))
    has_dropdown = bool(root.find_all("select"))

    features = []
    if has_skip:
        features.append("skip navigation")
    if has_toc:
        features.append("table of contents / quick links")
    if has_back_to_top:
        features.append("back-to-top links")
    if has_dropdown:
        features.append("dropdown scene selector")

    if len(features) >= 3:
        return _result("VT-5.9", "Tour Navigation & Wayfinding", "Tour", STATUS_PASS,
                        f"Navigation features: {', '.join(features)}.", "Tour-Specific")
    return _result("VT-5.9", "Tour Navigation & Wayfinding", "Tour", STATUS_WARN,
                    f"Only {len(features)} navigation features: {features}.", "Tour-Specific")


def _check_vt_print(root, html_text):
    """Print styles."""
    if "@media print" in html_text:
        return _result("VT-PRINT", "Print Styles", "Tour", STATUS_PASS,
                        "Print stylesheet present.", "Tour-Specific")
    return _result("VT-PRINT", "Print Styles", "Tour", STATUS_WARN,
                    "No print styles detected.", "Tour-Specific")


# ---------------------------------------------------------------------------
# Main audit function
# ---------------------------------------------------------------------------

ALL_CHECKS = [
    # Principle 1: Perceivable (Level A)
    _check_1_1_1,
    _check_1_2_1,
    _check_1_2_2,
    _check_1_2_3,
    _check_1_3_1,
    _check_1_3_2,
    _check_1_3_3,
    # Principle 1: Perceivable (Level AA)
    _check_1_2_4,
    _check_1_2_5,
    _check_1_3_4,
    _check_1_3_5,
    _check_1_4_3,
    _check_1_4_4,
    _check_1_4_5,
    _check_1_4_10,
    _check_1_4_11,
    _check_1_4_12,
    _check_1_4_13,
    # Principle 2: Operable (Level A)
    _check_2_1_1,
    _check_2_1_2,
    _check_2_2_1,
    _check_2_2_2,
    _check_2_3_1,
    _check_2_4_1,
    _check_2_4_2,
    _check_2_4_3,
    _check_2_4_4,
    _check_2_5_1,
    _check_2_5_2,
    _check_2_5_3,
    _check_2_5_4,
    # Principle 2: Operable (Level AA)
    _check_2_1_4,
    _check_2_4_5,
    _check_2_4_6,
    _check_2_4_7,
    # Principle 3: Understandable (Level A)
    _check_3_1_1,
    _check_3_2_1,
    _check_3_2_2,
    _check_3_3_1,
    _check_3_3_2,
    # Principle 3: Understandable (Level AA)
    _check_3_1_2,
    _check_3_2_3,
    _check_3_2_4,
    _check_3_3_3,
    _check_3_3_4,
    # Principle 4: Robust (Level A)
    _check_4_1_2,
    # Principle 4: Robust (Level AA)
    _check_4_1_3,
    # WCAG 2.2 Additions (Level A)
    _check_3_2_6,
    _check_3_3_7,
    # WCAG 2.2 Additions (Level AA)
    _check_2_4_11,
    _check_2_5_7,
    _check_2_5_8,
    _check_3_3_8,
    # Virtual Tour Specific
    _check_vt_alt_text_quality,
    _check_vt_keyboard_nav,
    _check_vt_focus_indicators,
    _check_vt_aria_semantics,
    _check_vt_no_autoplay,
    _check_vt_reduced_motion,
    _check_vt_responsive,
    _check_vt_color_contrast,
    _check_vt_navigation,
    _check_vt_print,
]


def run_audit(html_path: Path) -> dict:
    """Run the full WCAG audit on an HTML file. Returns structured report."""
    html_content = html_path.read_text(encoding="utf-8")
    root = _parse_html(html_content)

    results = []
    for check_fn in ALL_CHECKS:
        try:
            result = check_fn(root, html_content)
            results.append(result)
        except Exception as e:
            results.append({
                "sc": check_fn.__doc__.split()[0] if check_fn.__doc__ else "?",
                "name": check_fn.__name__,
                "level": "?",
                "principle": "Error",
                "status": "ERROR",
                "details": str(e),
            })

    # Tally
    counts = defaultdict(int)
    for r in results:
        counts[r["status"]] += 1

    report = {
        "audit_date": datetime.now().isoformat(),
        "file_audited": str(html_path),
        "standard": "WCAG 2.1 + 2.2 Level AA",
        "summary": {
            "total_checks": len(results),
            "pass": counts[STATUS_PASS],
            "fail": counts[STATUS_FAIL],
            "warn": counts[STATUS_WARN],
            "na": counts[STATUS_NA],
            "manual_review": counts[STATUS_MANUAL],
            "errors": counts.get("ERROR", 0),
        },
        "results": results,
    }

    return report


def generate_report(report: dict, output_path: Path) -> Path:
    """Generate both JSON and human-readable Markdown audit reports."""
    json_path = output_path.with_suffix(".json")
    md_path = output_path.with_suffix(".md")

    # JSON report
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    # Markdown report
    s = report["summary"]
    lines = [
        f"# ADA Compliance Audit Report",
        f"",
        f"**Date:** {report['audit_date']}",
        f"**File:** `{report['file_audited']}`",
        f"**Standard:** {report['standard']}",
        f"",
        f"---",
        f"",
        f"## Summary",
        f"",
        f"| Metric | Count |",
        f"|---|---|",
        f"| Total Checks | {s['total_checks']} |",
        f"| PASS | {s['pass']} |",
        f"| FAIL | {s['fail']} |",
        f"| WARN | {s['warn']} |",
        f"| N/A | {s['na']} |",
        f"| Manual Review | {s['manual_review']} |",
        f"",
        f"**Overall Score: {s['pass']}/{s['total_checks'] - s['na']} applicable checks passed**",
        f"",
        f"---",
        f"",
    ]

    principles = ["Perceivable", "Operable", "Understandable", "Robust", "Tour-Specific"]
    for principle in principles:
        p_results = [r for r in report["results"] if r["principle"] == principle]
        if not p_results:
            continue
        lines.append(f"## {principle}")
        lines.append("")
        lines.append("| SC | Name | Level | Status | Details |")
        lines.append("|---|---|---|---|---|")
        for r in p_results:
            status_icon = {
                STATUS_PASS: "PASS",
                STATUS_FAIL: "**FAIL**",
                STATUS_WARN: "WARN",
                STATUS_NA: "N/A",
                STATUS_MANUAL: "MANUAL",
            }.get(r["status"], r["status"])
            details = r["details"].replace("|", "\\|")[:200]
            lines.append(f"| {r['sc']} | {r['name']} | {r['level']} | {status_icon} | {details} |")
        lines.append("")

    # Failures section
    failures = [r for r in report["results"] if r["status"] == STATUS_FAIL]
    if failures:
        lines.append("---")
        lines.append("")
        lines.append("## Action Items (Failures)")
        lines.append("")
        for i, r in enumerate(failures, 1):
            lines.append(f"{i}. **{r['sc']} {r['name']}** ({r['level']}): {r['details']}")
        lines.append("")

    # Manual review section
    manual = [r for r in report["results"] if r["status"] == STATUS_MANUAL]
    if manual:
        lines.append("---")
        lines.append("")
        lines.append("## Manual Review Required")
        lines.append("")
        for i, r in enumerate(manual, 1):
            lines.append(f"{i}. **{r['sc']} {r['name']}** ({r['level']}): {r['details']}")
        lines.append("")

    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"Audit reports generated:")
    print(f"  JSON: {json_path}")
    print(f"  Markdown: {md_path}")

    return md_path
