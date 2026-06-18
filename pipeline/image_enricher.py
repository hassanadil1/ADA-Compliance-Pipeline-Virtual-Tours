"""
Image Enricher — AI-powered image analysis for tour data generation.

Reads a list of image links (Google Drive URLs), downloads each image,
sends them to Google Gemini's vision model, and produces an enriched
JSON file matching the pipeline's sample_input.json schema.

Requires:
  - GEMINI_API_KEY in .env file or environment variable
  - Optional: GEMINI_MODEL (default gemini-2.5-flash-lite), GEMINI_MAX_RETRIES
  - pip install google-genai python-dotenv
"""

import json
import os
import re
import time
import random
import base64
import urllib.request
import urllib.error
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from pipeline.image_handler import extract_file_id, build_download_url


# ── Prompt templates ────────────────────────────────────────────────

_USER_PROMPT_TEMPLATE = """\
Analyze these {count} campus images from {institution} and generate a \
complete virtual-tour data JSON.

For EACH image you must determine:
1. The building / location name
2. A kebab-case id  (e.g. "guidry-stadium")
3. A detailed alt_text for screen-reader accessibility \
   (begin with "360-degree panoramic view of …")
4. A one-sentence caption
5. A rich 3-4 sentence description of the location and its significance

Group the stops into logical categories such as:
  Athletics & Recreation, Academic, Housing, Student Life, Campus Grounds, etc.

The images are numbered 1 – {count} in the order provided.

Return ONLY valid JSON matching this exact schema (no markdown fences):
{{
  "tour_title": "{institution} | Accessible Virtual Campus Tour",
  "institution": "{institution}",
  "original_tour_url": "{original_tour_url}",
  "cta_links": {cta_links_json},
  "categories": [
    {{
      "name": "Category Name",
      "id": "category-id",
      "stops": [
        {{
          "name": "Location Name",
          "id": "location-id",
          "image_url": "<original Google Drive URL for this image>",
          "alt_text": "360-degree panoramic view of …",
          "caption": "Brief caption.",
          "description": "Detailed 3-4 sentence description."
        }}
      ]
    }}
  ]
}}"""

_SYSTEM_PROMPT = (
    "You are an expert at analyzing campus images and generating accessible, "
    "ADA-compliant virtual-tour metadata. Always return valid JSON only, with "
    "no markdown formatting or code fences."
)


# ── Helpers ─────────────────────────────────────────────────────────

def load_image_links(links_path: Path) -> dict:
    """Load image_links.json. Accepts a bare list or an object with metadata."""
    with open(links_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, list):
        return {"institution": "Unknown Institution", "image_links": data}

    if "image_links" not in data:
        raise ValueError("image_links.json must contain an 'image_links' array")

    return data


def _download_to_bytes(url: str, timeout: int = 60) -> bytes | None:
    """Download an image from a Google Drive sharing URL; return raw bytes."""
    file_id = extract_file_id(url)
    if not file_id:
        return None

    download_url = build_download_url(file_id)
    try:
        req = urllib.request.Request(
            download_url,
            headers={"User-Agent": "Mozilla/5.0 (ADA Tour Pipeline)"},
        )
        with urllib.request.urlopen(req, timeout=timeout) as response:
            content_type = response.headers.get("Content-Type", "")

            if "text/html" in content_type:
                html = response.read().decode("utf-8", errors="ignore")
                confirm = re.search(
                    r'href="(/uc\?export=download[^"]*confirm=[^"]*)"', html
                )
                if confirm:
                    curl = (
                        "https://drive.google.com"
                        + confirm.group(1).replace("&amp;", "&")
                    )
                    req2 = urllib.request.Request(
                        curl,
                        headers={"User-Agent": "Mozilla/5.0 (ADA Tour Pipeline)"},
                    )
                    with urllib.request.urlopen(req2, timeout=timeout) as r2:
                        return r2.read()
                return None

            return response.read()
    except (urllib.error.HTTPError, urllib.error.URLError, Exception):
        return None


def _encode_b64(image_bytes: bytes) -> str:
    return base64.b64encode(image_bytes).decode("utf-8")


def _retry_delay_seconds(exc: BaseException) -> float | None:
    """Extract suggested wait from Gemini 429/503 responses, if present."""
    msg = getattr(exc, "message", None) or str(exc)
    m = re.search(r"Please retry in ([\d.]+)s", msg, re.I)
    if m:
        return float(m.group(1))

    details = getattr(exc, "details", None)
    if isinstance(details, dict):
        err = details.get("error", details)
        for block in err.get("details", []) or []:
            if isinstance(block, dict) and "retryDelay" in block:
                raw = block["retryDelay"]
                if isinstance(raw, str) and raw.endswith("s"):
                    return float(raw[:-1])
    return None


# ── Core enrichment via Gemini ──────────────────────────────────────

def _call_gemini(image_items: list[dict], institution: str,
                 original_tour_url: str, cta_links: list) -> dict:
    """Build a Gemini request with vision and return parsed JSON."""
    try:
        from google import genai
        from google.genai import types
        from google.genai.errors import ClientError, ServerError
    except ImportError:
        raise ImportError(
            "The 'google-genai' package is required for image enrichment. "
            "Install it with:  pip install google-genai"
        )

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "GEMINI_API_KEY environment variable is not set. "
            "Get a key at https://aistudio.google.com/apikey"
        )

    model = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash-lite").strip()
    max_retries = int(os.environ.get("GEMINI_MAX_RETRIES", "12"))

    client = genai.Client(api_key=api_key)

    user_text = _USER_PROMPT_TEMPLATE.format(
        count=len(image_items),
        institution=institution,
        original_tour_url=original_tour_url,
        cta_links_json=json.dumps(cta_links or [], indent=2),
    )

    contents: list = [user_text]

    for item in image_items:
        if item["base64"]:
            image_part = types.Part.from_bytes(
                data=base64.b64decode(item["base64"]),
                mime_type="image/jpeg",
            )
            contents.append(image_part)
            contents.append(f"Image {item['index']}: {item['url']}")
        else:
            contents.append(
                f"Image {item['index']}: {item['url']}  "
                "(could not download — generate reasonable placeholder "
                "metadata based on the institution)"
            )

    last_err: BaseException | None = None
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=model,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=_SYSTEM_PROMPT,
                    temperature=0.3,
                    max_output_tokens=4096,
                    response_mime_type="application/json",
                ),
            )
            return json.loads(response.text)
        except (ClientError, ServerError) as e:
            last_err = e
            code = getattr(e, "code", None)
            if code not in (429, 500, 503) or attempt >= max_retries - 1:
                raise
            hint = _retry_delay_seconds(e)
            base = hint if hint is not None else min(2 ** (attempt + 1), 90)
            jitter = random.uniform(0.5, 2.5)
            wait = min(base + jitter, 120)
            print(
                f"  Gemini rate limit or overload (HTTP {code}); "
                f"waiting {wait:.1f}s before retry {attempt + 2}/{max_retries} "
                f"(model={model}) …"
            )
            time.sleep(wait)

    assert last_err is not None
    raise last_err


# ── Public entry point ──────────────────────────────────────────────

def enrich_image_links(links_path: Path, output_path: Path) -> Path:
    """
    Read image links, analyse with AI vision, and write enriched tour JSON.

    Returns the path to the generated enriched JSON file.
    """
    print(f"  Loading image links from: {links_path}")
    data = load_image_links(links_path)

    institution = data.get("institution", "Unknown Institution")
    original_tour_url = data.get("original_tour_url", "")
    cta_links = data.get("cta_links", [])
    links = data["image_links"]

    print(f"  Institution: {institution}")
    print(f"  Found {len(links)} image link(s)")

    image_items: list[dict] = []
    for i, url in enumerate(links, 1):
        print(f"\n  [{i}/{len(links)}] {url}")

        if "DUMMY" in url or "EXAMPLE" in url:
            print("    Placeholder link — skipping download")
            image_items.append({"url": url, "base64": None, "index": i})
            continue

        img_bytes = _download_to_bytes(url)
        if img_bytes:
            print(f"    Downloaded ({len(img_bytes):,} bytes)")
            image_items.append({
                "url": url,
                "base64": _encode_b64(img_bytes),
                "index": i,
            })
        else:
            print("    Download failed — AI will infer from context")
            image_items.append({"url": url, "base64": None, "index": i})

    print(f"\n  Sending {len(image_items)} image(s) to Gemini for analysis …")
    enriched = _call_gemini(image_items, institution, original_tour_url, cta_links)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(enriched, f, indent=2, ensure_ascii=False)

    total_stops = sum(
        len(cat.get("stops", [])) for cat in enriched.get("categories", [])
    )
    print(f"\n  Enriched JSON saved: {output_path}")
    print(f"  Generated: {len(enriched.get('categories', []))} categories, "
          f"{total_stops} stop(s)")

    return output_path
