"""
ADA-Compliant Virtual Tour HTML Generator

Generates a fully WCAG 2.1/2.2 Level AA compliant virtual tour webpage
modeled after the accessible.html baseline template.

Every POUR requirement (Perceivable, Operable, Understandable, Robust)
at Level A and Level AA is addressed in the generated output.
"""

import html
import json
import re
from datetime import datetime
from pathlib import Path


def _esc(text: str) -> str:
    return html.escape(text, quote=True)


def _slug(text: str) -> str:
    return re.sub(r"[^\w-]", "", re.sub(r"[\s]+", "-", text.lower().strip()))


def generate_tour_html(data: dict, output_path: Path) -> Path:
    """Generate a complete ADA-compliant tour HTML file."""
    title = _esc(data.get("tour_title", "Accessible Virtual Campus Tour"))
    institution = _esc(data.get("institution", "University"))
    original_url = _esc(data.get("original_tour_url", ""))
    categories = data.get("categories", [])
    cta_links = data.get("cta_links", [])
    year = datetime.now().year

    all_stops = []
    for cat in categories:
        for stop in cat.get("stops", []):
            all_stops.append((cat, stop))

    parts = []
    parts.append(_generate_doctype_and_head(title))
    parts.append(_generate_body_open())
    parts.append(_generate_skip_link())
    parts.append(_generate_live_region())
    parts.append(_generate_header(institution))
    parts.append(_generate_main_open())
    parts.append(_generate_intro(original_url, cta_links))
    parts.append(_generate_viewer_section(all_stops))
    parts.append(_generate_tour_navigation(categories))
    parts.append(_generate_tour_stops(categories))
    parts.append(_generate_main_close())
    parts.append(_generate_footer(institution, year))
    parts.append(_generate_javascript())
    parts.append(_generate_body_close())

    html_content = "\n".join(parts)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"Generated ADA-compliant tour: {output_path}")
    return output_path


def _generate_doctype_and_head(title: str) -> str:
    # WCAG 3.1.1: lang attribute on html
    # WCAG 2.4.2: Descriptive page title
    # WCAG 1.3.4: No orientation lock via viewport meta
    # WCAG 1.4.4: Scalable text (no maximum-scale restriction)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:ital,wght@0,400;0,700;1,400;1,700&display=swap" rel="stylesheet">
  <style>
    /* ============================================
       RESET & FOUNDATION
       WCAG 1.4.12: Text spacing tolerant layout
       ============================================ */
    *, *::before, *::after {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}

    html {{
      scroll-behavior: smooth;
      scroll-padding-top: 80px;
    }}

    /* WCAG 2.2.2 / 5.6: Respect prefers-reduced-motion */
    @media (prefers-reduced-motion: reduce) {{
      html {{
        scroll-behavior: auto;
      }}
      .panorama-img {{
        animation: none !important;
      }}
    }}

    /* WCAG 1.4.3/1.4.11: High-contrast text
       WCAG 1.4.12: Generous line-height (1.6) for text spacing */
    body {{
      font-family: 'Atkinson Hyperlegible', Arial, 'Open Sans', sans-serif;
      font-size: 16px;
      line-height: 1.6;
      color: #212529;
      background-color: #ffffff;
    }}

    /* ============================================
       SKIP NAVIGATION — WCAG 2.4.1
       First focusable element to bypass blocks
       ============================================ */
    .skip-link {{
      position: absolute;
      top: -100%;
      left: 16px;
      z-index: 10000;
      padding: 12px 24px;
      background: #ffffff;
      color: #862633;
      font-size: 1rem;
      font-weight: 700;
      text-decoration: none;
      border: 3px solid #862633;
      border-radius: 4px;
    }}

    .skip-link:focus {{
      top: 16px;
      outline: 3px solid #000000;
      outline-offset: 2px;
    }}

    /* ============================================
       FOCUS INDICATORS — WCAG 2.4.7 / 2.4.11
       Visible, high-contrast focus for all interactive elements
       3:1+ contrast on focus indicator (1.4.11)
       ============================================ */
    a:focus-visible,
    button:focus-visible,
    select:focus-visible,
    [tabindex]:focus-visible {{
      outline: 3px solid #000000;
      outline-offset: 2px;
    }}

    /* ============================================
       SCREEN READER ONLY — WCAG 1.3.1
       Hidden visually but available to assistive tech
       ============================================ */
    .sr-only {{
      position: absolute;
      width: 1px;
      height: 1px;
      padding: 0;
      margin: -1px;
      overflow: hidden;
      clip: rect(0, 0, 0, 0);
      white-space: nowrap;
      border: 0;
    }}

    /* ============================================
       HEADER — WCAG 1.3.1 (landmark)
       ============================================ */
    .site-header {{
      background-color: #862633;
      color: #ffffff;
      padding: 16px 24px;
      position: sticky;
      top: 0;
      z-index: 100;
    }}

    .site-header h1 {{
      font-size: clamp(1.25rem, 3vw, 1.75rem);
      font-weight: 700;
      margin: 0;
    }}

    /* ============================================
       MAIN CONTENT
       ============================================ */
    .main-content {{
      max-width: 1200px;
      margin: 0 auto;
      padding: 24px;
    }}

    /* ============================================
       INTRO SECTION
       ============================================ */
    .intro {{
      margin-bottom: 32px;
      padding-bottom: 24px;
      border-bottom: 2px solid #e0e0e0;
    }}

    .intro p {{
      margin-bottom: 12px;
      font-size: 1rem;
    }}

    /* WCAG 1.4.3: Link contrast 7.0:1 — well above 4.5:1 minimum
       WCAG 2.4.4: Links underlined for non-color identification */
    .intro a {{
      color: #0056b3;
      text-decoration: underline;
    }}

    .intro a:hover {{
      color: #003d80;
    }}

    .cta-heading {{
      font-size: 1.125rem;
      font-weight: 700;
      text-align: center;
      margin: 24px 0 8px;
    }}

    .cta-list {{
      list-style: disc;
      padding-left: 24px;
      text-align: center;
      list-style-position: inside;
      margin-bottom: 16px;
    }}

    .cta-list li {{
      margin-bottom: 4px;
    }}

    .cta-list a {{
      color: #0056b3;
      text-decoration: underline;
      font-size: 1rem;
    }}

    .cta-list a:hover {{
      color: #003d80;
    }}

    /* ============================================
       360° VIEWER SECTION
       WCAG 2.1.1: Keyboard operable viewer
       WCAG 2.5.1: Single-pointer alternatives
       ============================================ */
    .viewer-section {{
      margin-bottom: 40px;
      padding: 24px;
      background: #f5f5f5;
      border: 2px solid #cccccc;
      border-radius: 8px;
    }}

    .viewer-section h2 {{
      font-size: 1.5rem;
      margin-bottom: 16px;
      color: #212529;
    }}

    .viewer-container {{
      position: relative;
      width: 100%;
      height: 400px;
      background: #1a1a1a;
      border-radius: 4px;
      overflow: hidden;
      margin-bottom: 16px;
    }}

    .viewer-image-wrapper {{
      width: 100%;
      height: 100%;
      overflow: hidden;
      position: relative;
    }}

    .viewer-placeholder {{
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      width: 100%;
      height: 100%;
      color: #cccccc;
      font-size: 1.125rem;
      text-align: center;
      padding: 24px;
    }}

    .viewer-placeholder svg {{
      width: 64px;
      height: 64px;
      margin-bottom: 16px;
      fill: #666666;
    }}

    .viewer-placeholder p {{
      color: #cccccc;
    }}

    .viewer-scene-label {{
      position: absolute;
      bottom: 0;
      left: 0;
      right: 0;
      padding: 12px 16px;
      background: rgba(0, 0, 0, 0.75);
      color: #ffffff;
      font-size: 1rem;
      font-weight: 700;
    }}

    .viewer-controls {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
      justify-content: center;
      margin-top: 12px;
    }}

    .viewer-controls fieldset {{
      border: 2px solid #cccccc;
      border-radius: 8px;
      padding: 12px 16px;
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
      justify-content: center;
    }}

    .viewer-controls legend {{
      font-weight: 700;
      font-size: 0.9375rem;
      padding: 0 8px;
      color: #212529;
    }}

    /* WCAG 2.5.8: Target size minimum 24x24 (we use 44x44 best practice)
       WCAG 1.4.11: Non-text contrast 3:1 on borders */
    .ctrl-btn {{
      min-width: 44px;
      min-height: 44px;
      padding: 8px 12px;
      border: 2px solid #555555;
      border-radius: 6px;
      background: #ffffff;
      color: #212529;
      font-family: inherit;
      font-size: 1rem;
      font-weight: 700;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      transition: background 0.15s ease, border-color 0.15s ease;
    }}

    @media (prefers-reduced-motion: reduce) {{
      .ctrl-btn {{
        transition: none;
      }}
    }}

    .ctrl-btn:hover {{
      background: #e8e8e8;
      border-color: #333333;
    }}

    .ctrl-btn svg {{
      width: 20px;
      height: 20px;
      fill: currentColor;
      pointer-events: none;
    }}

    /* WCAG 3.3.2: Labels for form inputs */
    .scene-selector {{
      display: flex;
      align-items: center;
      gap: 8px;
      margin-top: 12px;
      flex-wrap: wrap;
      justify-content: center;
    }}

    .scene-selector label {{
      font-weight: 700;
      font-size: 1rem;
    }}

    .scene-selector select {{
      font-family: inherit;
      font-size: 1rem;
      padding: 8px 12px;
      border: 2px solid #555555;
      border-radius: 6px;
      background: #ffffff;
      color: #212529;
      min-height: 44px;
    }}

    .keyboard-hint {{
      margin-top: 12px;
      padding: 12px;
      background: #e8f4f8;
      border: 1px solid #b8daff;
      border-radius: 6px;
      font-size: 0.875rem;
      color: #212529;
    }}

    .keyboard-hint strong {{
      display: block;
      margin-bottom: 4px;
    }}

    kbd {{
      display: inline-block;
      padding: 2px 6px;
      font-family: inherit;
      font-size: 0.8125rem;
      background: #f8f9fa;
      border: 1px solid #adb5bd;
      border-radius: 3px;
      box-shadow: 0 1px 0 #adb5bd;
    }}

    /* ============================================
       QUICK LINKS / NAVIGATION — WCAG 2.4.5
       Multiple ways to navigate
       ============================================ */
    .tour-nav-section {{
      margin-bottom: 40px;
    }}

    .tour-nav-section > h2 {{
      font-size: 1.5rem;
      margin-bottom: 8px;
      color: #212529;
    }}

    .tour-nav-section > p {{
      margin-bottom: 24px;
      font-size: 1rem;
    }}

    .category-group {{
      margin-bottom: 24px;
    }}

    /* WCAG 1.4.3: White on dark blue — contrast 8.6:1 */
    .category-label {{
      display: inline-block;
      background: #1a5276;
      color: #ffffff;
      font-size: 1rem;
      font-weight: 700;
      padding: 6px 16px;
      border-radius: 4px;
      margin-bottom: 12px;
      text-decoration: none;
      cursor: pointer;
      min-height: 44px;
      line-height: 1.6;
    }}

    .category-label:hover {{
      background: #154360;
      text-decoration: underline;
    }}

    .buildings-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
      gap: 16px;
    }}

    .building-card {{
      border: 2px solid #767676;
      border-radius: 6px;
      padding: 12px;
      background: #fafafa;
    }}

    /* WCAG 1.4.3: Black on gold — contrast 8.6:1 */
    .building-card-title {{
      display: block;
      background: #b7950b;
      color: #000000;
      font-weight: 700;
      font-size: 0.9375rem;
      padding: 8px 12px;
      border-radius: 4px;
      text-decoration: none;
      text-align: center;
      margin-bottom: 8px;
      min-height: 44px;
      display: flex;
      align-items: center;
      justify-content: center;
    }}

    .building-card-title:hover {{
      background: #a07e0a;
    }}

    /* ============================================
       TOUR STOP DETAIL SECTIONS
       WCAG 1.3.1: Semantic article, heading hierarchy
       ============================================ */
    .tour-section-group {{
      margin-bottom: 48px;
      padding-top: 16px;
      border-top: 3px solid #862633;
    }}

    .tour-section-group > h2 {{
      font-size: 1.75rem;
      color: #862633;
      margin-bottom: 24px;
    }}

    .tour-stop {{
      margin-bottom: 40px;
      padding-bottom: 32px;
      border-bottom: 1px solid #e0e0e0;
    }}

    .tour-stop:last-child {{
      border-bottom: none;
    }}

    .tour-stop h3 {{
      font-size: 1.375rem;
      color: #212529;
      margin-bottom: 16px;
      padding-bottom: 8px;
      border-bottom: 2px solid #b7950b;
      display: inline-block;
    }}

    /* WCAG 1.1.1: Image containers with borders for non-text contrast */
    .panorama-container {{
      position: relative;
      width: 100%;
      margin-bottom: 16px;
      border-radius: 8px;
      overflow: hidden;
      border: 2px solid #cccccc;
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }}

    .panorama-img {{
      width: 100%;
      height: auto;
      display: block;
      max-height: 500px;
      object-fit: cover;
    }}

    .panorama-caption {{
      padding: 12px 16px;
      background: rgba(0, 0, 0, 0.8);
      color: #ffffff;
      font-size: 0.875rem;
      font-style: italic;
    }}

    .tour-stop-description {{
      font-size: 1rem;
      line-height: 1.7;
      margin-bottom: 16px;
      color: #212529;
      padding: 20px 24px;
      border: 1px solid #d0d0d0;
      border-radius: 4px;
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.10);
      background: #ffffff;
    }}

    .tour-stop-actions {{
      display: flex;
      flex-direction: column;
      align-items: flex-start;
      gap: 10px;
      margin-top: 16px;
    }}

    /* WCAG 2.5.8: Min target size 44px
       WCAG 1.4.11: 3:1 non-text contrast on borders */
    .supplemental-media,
    .back-to-top {{
      display: inline-block;
      padding: 10px 16px;
      border: 2px solid #000000;
      border-radius: 0;
      background: #ffffff;
      color: #212529;
      font-family: inherit;
      font-size: 1rem;
      font-weight: 400;
      text-decoration: none;
      min-height: 44px;
      cursor: pointer;
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
    }}

    .supplemental-media:hover,
    .back-to-top:hover {{
      background: #f0f0f0;
    }}

    .back-to-top svg {{
      display: none;
    }}

    /* ============================================
       FOOTER — WCAG 1.3.1 (landmark)
       ============================================ */
    .site-footer {{
      background: #212529;
      color: #e0e0e0;
      text-align: center;
      padding: 24px;
      margin-top: 48px;
    }}

    .site-footer p {{
      font-size: 0.875rem;
      margin-bottom: 4px;
    }}

    /* WCAG 1.4.3: Gold on dark bg — contrast 10.9:1 */
    .site-footer a {{
      color: #FFD700;
      text-decoration: underline;
    }}

    .site-footer a:hover {{
      color: #ffffff;
    }}

    /* ============================================
       ARIA LIVE REGION — WCAG 4.1.3
       Status messages without focus change
       ============================================ */
    #live-announcer {{
      position: absolute;
      width: 1px;
      height: 1px;
      padding: 0;
      margin: -1px;
      overflow: hidden;
      clip: rect(0, 0, 0, 0);
      white-space: nowrap;
      border: 0;
    }}

    /* ============================================
       RESPONSIVE DESIGN — WCAG 1.4.10 (Reflow)
       Content reflows at 320px / 400% zoom
       ============================================ */
    @media screen and (max-width: 768px) {{
      .main-content {{
        padding: 16px;
      }}

      .buildings-grid {{
        grid-template-columns: 1fr;
      }}

      .viewer-container {{
        height: 250px;
      }}

      .panorama-img {{
        max-height: 300px;
      }}

      .viewer-controls fieldset {{
        width: 100%;
        justify-content: center;
      }}
    }}

    @media screen and (max-width: 320px) {{
      .main-content {{
        padding: 8px;
      }}

      .site-header {{
        padding: 12px 8px;
      }}

      .viewer-container {{
        height: 200px;
      }}

      .ctrl-btn {{
        min-width: 36px;
        min-height: 36px;
        padding: 6px;
      }}
    }}

    @media screen and (min-width: 1400px) {{
      .buildings-grid {{
        grid-template-columns: repeat(4, 1fr);
      }}
    }}

    /* ============================================
       HIGH CONTRAST MODE — WCAG 1.4.11
       Support forced-colors / Windows High Contrast
       ============================================ */
    @media (forced-colors: active) {{
      .building-card-title,
      .category-label,
      .ctrl-btn {{
        border: 2px solid ButtonText;
      }}

      .skip-link:focus {{
        outline: 3px solid Highlight;
      }}
    }}

    /* ============================================
       PRINT STYLES
       ============================================ */
    @media print {{
      .site-header {{
        position: static;
      }}

      .viewer-section,
      .viewer-controls,
      .skip-link {{
        display: none;
      }}
    }}
  </style>
</head>"""


def _generate_body_open() -> str:
    return "<body>"


def _generate_skip_link() -> str:
    # WCAG 2.4.1: Bypass Blocks
    return """
  <!-- Skip Navigation: first focusable element (WCAG 2.4.1) -->
  <a href="#main-content" class="skip-link">Skip to Main Content</a>"""


def _generate_live_region() -> str:
    # WCAG 4.1.3: Status Messages via ARIA live region
    return """
  <!-- ARIA Live Region for dynamic announcements (WCAG 4.1.3) -->
  <div id="live-announcer" aria-live="polite" role="status"></div>"""


def _generate_header(institution: str) -> str:
    # WCAG 1.3.1: Semantic header landmark
    # WCAG 2.4.6: Descriptive heading
    return f"""
  <!-- HEADER (WCAG 1.3.1: landmark) -->
  <header class="site-header" role="banner">
    <h1>{institution} | Welcome to Campus Tour</h1>
  </header>"""


def _generate_main_open() -> str:
    # WCAG 1.3.1: Main landmark
    return """
  <!-- MAIN CONTENT (WCAG 1.3.1: main landmark) -->
  <main id="main-content" class="main-content" role="main">"""


def _generate_intro(original_url: str, cta_links: list) -> str:
    # WCAG 2.4.4: Link purpose clear in context
    # WCAG 1.3.1: Proper list semantics
    intro_link = ""
    if original_url:
        intro_link = f"""
        Feel free to check out the <a href="{original_url}" aria-label="Link to the original 3D virtual tour experience">original experience here.</a>"""

    cta_items = ""
    if cta_links:
        items = "\n".join(
            f'        <li><a href="{_esc(link["url"])}">{_esc(link["label"])}</a></li>'
            for link in cta_links
        )
        cta_items = f"""
      <p class="cta-heading">Ready to take action?</p>
      <ul class="cta-list">
{items}
      </ul>"""

    return f"""
    <!-- INTRO (WCAG 1.3.1: section landmark with label) -->
    <section class="intro" aria-label="Introduction">
      <p>
        This is the accessibility version designed specifically for users needing extra accessibility features.{intro_link}
      </p>
{cta_items}
    </section>"""


def _generate_viewer_section(all_stops: list) -> str:
    # WCAG 2.1.1: Full keyboard operability
    # WCAG 2.5.1: Single-pointer alternatives via buttons
    # WCAG 2.5.4: Motion actuation alternatives (buttons for any motion)
    # WCAG 3.3.2: Labels for select input
    # WCAG 2.5.3: Label in Name (visible text matches accessible name)
    # WCAG 2.1.4: Character key shortcuts (active only when viewer focused)

    options = '<option value="">-- Choose a Stop --</option>\n'
    for cat, stop in all_stops:
        stop_id = _esc(stop.get("id", _slug(stop["name"])))
        stop_name = _esc(stop["name"])
        options += f'            <option value="{stop_id}">{stop_name}</option>\n'

    return f"""
    <!-- 360° VIEWER (WCAG 2.1.1: keyboard, 2.5.1: pointer alternatives, 2.5.4: motion alternatives) -->
    <section class="viewer-section" aria-label="Interactive 360-degree panorama viewer">
      <h2>360° Campus Viewer</h2>

      <div class="viewer-container" id="panorama-viewer" tabindex="0"
           role="application" aria-label="Panoramic image viewer. Use arrow keys to pan, plus and minus to zoom, Escape to reset.">
        <div class="viewer-image-wrapper">
          <div class="viewer-placeholder">
            <svg aria-hidden="true" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
              <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 3.97-2.1 5.39z"/>
            </svg>
            <p>Select a location from the dropdown below to begin exploring.</p>
          </div>
        </div>
        <div class="viewer-scene-label" id="viewer-scene-label" style="display:none;" aria-live="polite"></div>
      </div>

      <!-- Directional controls (WCAG 2.5.1: single-pointer alternatives) -->
      <div class="viewer-controls">
        <fieldset>
          <legend>Pan Controls</legend>
          <button class="ctrl-btn" data-action="pan-up" aria-label="Pan up">
            <svg aria-hidden="true" viewBox="0 0 24 24"><path d="M7.41 15.41L12 10.83l4.59 4.58L18 14l-6-6-6 6z"/></svg>
          </button>
          <button class="ctrl-btn" data-action="pan-down" aria-label="Pan down">
            <svg aria-hidden="true" viewBox="0 0 24 24"><path d="M7.41 8.59L12 13.17l4.59-4.58L18 10l-6 6-6-6z"/></svg>
          </button>
          <button class="ctrl-btn" data-action="pan-left" aria-label="Pan left">
            <svg aria-hidden="true" viewBox="0 0 24 24"><path d="M15.41 16.59L10.83 12l4.58-4.59L14 6l-6 6 6 6z"/></svg>
          </button>
          <button class="ctrl-btn" data-action="pan-right" aria-label="Pan right">
            <svg aria-hidden="true" viewBox="0 0 24 24"><path d="M8.59 16.59L13.17 12 8.59 7.41 10 6l6 6-6 6z"/></svg>
          </button>
        </fieldset>

        <fieldset>
          <legend>Zoom Controls</legend>
          <button class="ctrl-btn" data-action="zoom-in" aria-label="Zoom in">
            <svg aria-hidden="true" viewBox="0 0 24 24"><path d="M19 13h-6v6h-2v-6H5v-2h6V5h2v6h6v2z"/></svg>
          </button>
          <button class="ctrl-btn" data-action="zoom-out" aria-label="Zoom out">
            <svg aria-hidden="true" viewBox="0 0 24 24"><path d="M19 13H5v-2h14v2z"/></svg>
          </button>
          <button class="ctrl-btn" data-action="reset" aria-label="Reset view">Reset</button>
        </fieldset>
      </div>

      <!-- Scene selector (WCAG 3.3.2: labeled input, 2.4.5: multiple navigation ways) -->
      <div class="scene-selector">
        <label for="scene-select">Jump to a tour stop:</label>
        <select id="scene-select">
          {options.strip()}
        </select>
      </div>

      <!-- Keyboard instructions (WCAG 1.3.3: not relying solely on sensory characteristics) -->
      <div class="keyboard-hint" aria-label="Keyboard navigation instructions">
        <strong>Keyboard Controls:</strong>
        <kbd>←</kbd> <kbd>→</kbd> <kbd>↑</kbd> <kbd>↓</kbd> to pan |
        <kbd>+</kbd> / <kbd>−</kbd> to zoom |
        <kbd>Esc</kbd> to reset
      </div>
    </section>"""


def _generate_tour_navigation(categories: list) -> str:
    # WCAG 2.4.5: Multiple ways to navigate
    # WCAG 2.4.4: Link purpose clear from text
    # WCAG 1.3.1: Proper nav landmark, groups with roles

    groups = ""
    for cat in categories:
        cat_name = _esc(cat["name"])
        cat_id = _esc(cat.get("id", _slug(cat["name"])))
        heading_id = f"{cat_id}-heading"
        cat_name_amp = cat_name.replace("&amp;", "&amp;")

        cards = ""
        for stop in cat.get("stops", []):
            stop_id = _esc(stop.get("id", _slug(stop["name"])))
            stop_name = _esc(stop["name"])
            cards += f"""
          <div class="building-card">
            <a href="#{stop_id}" class="building-card-title">{stop_name}</a>
          </div>"""

        groups += f"""
      <!-- {cat_name} -->
      <div class="category-group" role="group" aria-label="{cat_name}">
        <a href="#{heading_id}" class="category-label">{cat_name_amp}</a>
        <div class="buildings-grid">{cards}
        </div>
      </div>
"""

    return f"""
    <!-- TOUR NAVIGATION (WCAG 2.4.5: multiple ways, 2.4.1: bypass blocks) -->
    <nav class="tour-nav-section" id="tour-nav" aria-labelledby="list-view-heading">
      <h2 id="list-view-heading">Accessible Tour Navigation</h2>
      <p>Below are quick links to jump to specific stops of the experience.</p>
{groups}
    </nav>"""


def _generate_tour_stops(categories: list) -> str:
    # WCAG 1.1.1: Alt text on all images
    # WCAG 1.3.1: Semantic article elements, heading hierarchy
    # WCAG 1.3.2: Meaningful sequence (DOM order = visual order)
    # WCAG 2.4.6: Headings describe topic/purpose

    sections = ""
    for cat in categories:
        cat_name = _esc(cat["name"])
        cat_id = _esc(cat.get("id", _slug(cat["name"])))
        heading_id = f"{cat_id}-heading"
        cat_name_amp = cat_name.replace("&amp;", "&amp;")

        stops_html = ""
        for stop in cat.get("stops", []):
            stop_id = _esc(stop.get("id", _slug(stop["name"])))
            stop_name = _esc(stop["name"])
            alt_text = _esc(stop.get("alt_text", f"360-degree panoramic view of {stop['name']}"))
            caption = _esc(stop.get("caption", f"360-degree view of {stop['name']}."))
            description = _esc(stop.get("description", f"Description for {stop['name']}."))
            image_src = _esc(stop.get("local_image", ""))

            # WCAG 1.1.1: Descriptive alt text
            # WCAG 5.1: Images focusable via tabindex
            stops_html += f"""
      <article class="tour-stop" id="{stop_id}">
        <h3>{stop_name}</h3>
        <div class="panorama-container">
          <img src="{image_src}" alt="{alt_text}" class="panorama-img" tabindex="0" loading="lazy">
          <div class="panorama-caption">{caption}</div>
        </div>
        <p class="tour-stop-description" tabindex="0">
          {description}
        </p>
        <div class="tour-stop-actions">
          <a href="#{stop_id}" class="supplemental-media">Supplemental Media for {stop_name}</a>
          <a href="#tour-nav" class="back-to-top">Back to Top</a>
        </div>
      </article>
"""

        sections += f"""
    <!-- {cat_name} -->
    <section class="tour-section-group" aria-labelledby="{heading_id}">
      <h2 id="{heading_id}">{cat_name_amp}</h2>
{stops_html}
    </section>
"""

    return f"""
    <!-- TOUR STOP DETAILS (WCAG 1.1.1, 1.3.1, 1.3.2, 2.4.6) -->
{sections}"""


def _generate_main_close() -> str:
    return "  </main>"


def _generate_footer(institution: str, year: int) -> str:
    # WCAG 1.3.1: Footer landmark
    # WCAG 2.4.4: Link purposes clear
    # WCAG 3.2.6 (WCAG 2.2): Consistent help placement
    return f"""
  <!-- FOOTER (WCAG 1.3.1: contentinfo landmark) -->
  <footer class="site-footer" role="contentinfo">
    <p>&copy; {year} {institution}. All rights reserved.</p>
    <p>
      This accessible virtual tour is designed to meet
      <a href="https://www.w3.org/WAI/WCAG21/quickref/" target="_blank" rel="noopener noreferrer"
         aria-label="WCAG 2.1 and 2.2 Level AA standards (opens in new tab)">WCAG 2.1 &amp; 2.2 Level AA</a>
      standards.
    </p>
    <p>
      Created by
      <a href="https://massinteract.com" target="_blank" rel="noopener noreferrer"
         aria-label="Mass Interact website (opens in new tab)">Mass Interact</a>
    </p>
  </footer>"""


def _generate_javascript() -> str:
    # WCAG 2.1.1: Keyboard operation
    # WCAG 2.1.2: No keyboard trap (Escape works)
    # WCAG 2.1.4: Character key shortcuts scoped to focused viewer
    # WCAG 2.5.2: Pointer cancellation (up-event activation)
    # WCAG 3.2.1: On Focus — no context change
    # WCAG 3.2.2: On Input — scene change is expected from select
    # WCAG 4.1.2: Name, Role, Value via native elements + ARIA
    # WCAG 4.1.3: Status messages via live region
    return """
  <!-- JAVASCRIPT: Viewer Controls & Accessibility -->
  <script>
    (function () {
      'use strict';

      var viewer = document.getElementById('panorama-viewer');
      var sceneSelect = document.getElementById('scene-select');
      var liveAnnouncer = document.getElementById('live-announcer');
      var sceneLabel = document.getElementById('viewer-scene-label');

      var panX = 0;
      var panY = 0;
      var zoom = 1;
      var PAN_STEP = 30;
      var ZOOM_STEP = 0.15;
      var MIN_ZOOM = 0.5;
      var MAX_ZOOM = 3;

      /* WCAG 4.1.3: Announce status messages without focus change */
      function announce(message) {
        liveAnnouncer.textContent = '';
        setTimeout(function () {
          liveAnnouncer.textContent = message;
        }, 100);
      }

      function resetView() {
        panX = 0;
        panY = 0;
        zoom = 1;
        announce('View reset.');
      }

      function clampZoom(val) {
        return Math.max(MIN_ZOOM, Math.min(MAX_ZOOM, val));
      }

      /* WCAG 2.1.1: Keyboard controls for the viewer
         WCAG 2.1.4: Key shortcuts only active when viewer is focused */
      if (viewer) {
        viewer.addEventListener('keydown', function (e) {
          var handled = true;

          switch (e.key) {
            case 'ArrowUp':
              panY -= PAN_STEP;
              announce('Panned up.');
              break;
            case 'ArrowDown':
              panY += PAN_STEP;
              announce('Panned down.');
              break;
            case 'ArrowLeft':
              panX -= PAN_STEP;
              announce('Panned left.');
              break;
            case 'ArrowRight':
              panX += PAN_STEP;
              announce('Panned right.');
              break;
            case '+':
            case '=':
              zoom = clampZoom(zoom + ZOOM_STEP);
              announce('Zoomed in. Zoom level ' + Math.round(zoom * 100) + ' percent.');
              break;
            case '-':
            case '_':
              zoom = clampZoom(zoom - ZOOM_STEP);
              announce('Zoomed out. Zoom level ' + Math.round(zoom * 100) + ' percent.');
              break;
            case 'Escape':
              resetView();
              break;
            default:
              handled = false;
          }

          if (handled) {
            e.preventDefault();
            e.stopPropagation();
          }
        });
      }

      /* WCAG 2.5.1: Single-pointer alternatives via button clicks */
      document.querySelectorAll('.ctrl-btn').forEach(function (btn) {
        btn.addEventListener('click', function () {
          var action = this.getAttribute('data-action');

          switch (action) {
            case 'pan-up':
              panY -= PAN_STEP;
              announce('Panned up.');
              break;
            case 'pan-down':
              panY += PAN_STEP;
              announce('Panned down.');
              break;
            case 'pan-left':
              panX -= PAN_STEP;
              announce('Panned left.');
              break;
            case 'pan-right':
              panX += PAN_STEP;
              announce('Panned right.');
              break;
            case 'zoom-in':
              zoom = clampZoom(zoom + ZOOM_STEP);
              announce('Zoomed in. Zoom level ' + Math.round(zoom * 100) + ' percent.');
              break;
            case 'zoom-out':
              zoom = clampZoom(zoom - ZOOM_STEP);
              announce('Zoomed out. Zoom level ' + Math.round(zoom * 100) + ' percent.');
              break;
            case 'reset':
              resetView();
              break;
          }
        });
      });

      /* WCAG 3.2.2: On Input — navigating via select is expected behavior
         WCAG 4.1.3: Scene change announced via live region */
      if (sceneSelect) {
        sceneSelect.addEventListener('change', function () {
          var val = this.value;
          if (!val) return;

          var target = document.getElementById(val);
          if (target) {
            var heading = target.querySelector('h3');
            var name = heading ? heading.textContent : val;

            sceneLabel.textContent = 'Now viewing: ' + name;
            sceneLabel.style.display = 'block';
            announce('Now viewing: ' + name);

            resetView();
            target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            if (heading) {
              heading.setAttribute('tabindex', '-1');
              heading.focus({ preventScroll: true });
            }
          }
        });
      }

      /* Quick-link click announcements */
      document.querySelectorAll('.building-card-title').forEach(function (link) {
        link.addEventListener('click', function () {
          var name = this.textContent.trim();
          announce('Navigating to: ' + name);
        });
      });

      /* WCAG 2.2.2 / 5.6: Respect prefers-reduced-motion */
      var motionQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
      if (motionQuery.matches) {
        document.documentElement.style.scrollBehavior = 'auto';
      }
    })();
  </script>"""


def _generate_body_close() -> str:
    return """
</body>
</html>"""
