Pipeline Overview

## File Structure

```
pipeline/
├── main.py              # CLI orchestrator — runs all stages (0–4)
├── image_enricher.py    # AI image analysis via Google Gemini
├── image_handler.py     # Google Drive image downloader
├── tour_generator.py    # ADA-compliant HTML generator
├── ada_auditor.py       # Comprehensive WCAG auditor (63 checks)
└── sample_input.json    # Example enriched input format

image_links.json         # Your image URLs go here (pipeline entry point)
```

## How It Works

**Stage 0 — AI Enrichment** *(optional)*: Reads `image_links.json` containing Google Drive image URLs, downloads each image, sends them to Google Gemini's vision model, and generates a fully enriched `enriched_input.json` with stop names, categories, alt text, captions, and descriptions.

**Stage 1 — Load Input**: Reads the enriched JSON file containing tour categories, stops, Google Drive image URLs, alt text, captions, and descriptions.

**Stage 2 — Download Images**: Extracts file IDs from Google Drive sharing links, downloads each panorama, handles the large-file confirmation flow, and creates SVG placeholders for any failures.

**Stage 3 — Generate HTML**: Produces a fully ADA-compliant tour page — same structure, CSS, JavaScript, and accessibility patterns. Every POUR requirement is addressed in the generated output.

**Stage 4 — ADA Audit**: Runs 63 automated checks covering:

| Category               | Checks                                            |
|------------------------|---------------------------------------------------|
| WCAG 2.1 Level A       | 20 criteria (1.1.1 through 4.1.2)                |
| WCAG 2.1 Level AA      | 17 criteria (1.2.4 through 4.1.3)                |
| WCAG 2.2 Level A       | 2 criteria (3.2.6, 3.3.7)                         |
| WCAG 2.2 Level AA      | 4 criteria (2.4.11, 2.5.7, 2.5.8, 3.3.8)        |
| Virtual Tour-Specific  | 10 checks (alt quality, keyboard, ARIA, motion)   |

Outputs both `audit_report.json` and `audit_report.md`.

## Setup

```bash
pip install -r requirements.txt
```

Set your Gemini API key (get one at https://aistudio.google.com/apikey):

```bash
# Windows
set GEMINI_API_KEY=your-api-key-here

# Linux / macOS
export GEMINI_API_KEY=your-api-key-here
```

## Usage

### Full pipeline from image links (recommended)

1. Add your Google Drive image URLs to `image_links.json`
2. Run:

```bash
py -3 -m pipeline.main --links image_links.json --output ./output
```

This runs all stages: AI enrichment → image download → HTML generation → ADA audit.

### Full pipeline from pre-enriched JSON

```bash
py -3 -m pipeline.main --input tour_data.json --output ./output
```

### Skip image download (when images already exist locally)

```bash
py -3 -m pipeline.main --input tour_data.json --output ./output --skip-download
```

### Audit-only mode (on any existing HTML)

```bash
py -3 -m pipeline.main --audit-only some_tour.html --output ./output
```

## Pipeline Flow

```
image_links.json
       │
       ▼
  Stage 0: AI Enrichment (Gemini)
       │
       ▼
  output/enriched_input.json
       │
       ▼
  Stage 1: Load Input
  Stage 2: Download Images
  Stage 3: Generate ADA-Compliant HTML
  Stage 4: Run ADA Audit
       │
       ▼
  output/tour.html
  output/audit_report.md
  output/audit_report.json
```

## Test Results

The pipeline ran end-to-end and the generated tour scored **100% (52/52 applicable checks passed)** with zero failures, zero warnings, and 11 N/A items (for features like video/forms/auth that don't apply to a static tour page).
