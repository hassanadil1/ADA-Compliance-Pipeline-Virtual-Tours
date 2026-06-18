"""
Google Drive Image Handler
Downloads panorama images from Google Drive sharing links and saves them locally.
"""

import os
import re
import sys
import json
import hashlib
import urllib.request
import urllib.error
from pathlib import Path


def extract_file_id(url: str) -> str | None:
    """Extract Google Drive file ID from various URL formats."""
    patterns = [
        r"/file/d/([a-zA-Z0-9_-]+)",
        r"[?&]id=([a-zA-Z0-9_-]+)",
        r"/open\?id=([a-zA-Z0-9_-]+)",
        r"^([a-zA-Z0-9_-]{20,})$",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def build_download_url(file_id: str) -> str:
    return f"https://drive.google.com/uc?export=download&id={file_id}"


def sanitize_filename(name: str) -> str:
    """Create a filesystem-safe filename from a tour stop name."""
    safe = re.sub(r"[^\w\s-]", "", name.lower())
    safe = re.sub(r"[\s]+", "_", safe.strip())
    return safe


def download_image(url: str, dest_path: Path, timeout: int = 60) -> bool:
    """Download a single image from Google Drive. Returns True on success."""
    file_id = extract_file_id(url)
    if not file_id:
        print(f"  [ERROR] Could not extract file ID from: {url}")
        return False

    download_url = build_download_url(file_id)
    print(f"  Downloading from file ID: {file_id}")

    try:
        req = urllib.request.Request(download_url, headers={
            "User-Agent": "Mozilla/5.0 (ADA Tour Pipeline)"
        })
        with urllib.request.urlopen(req, timeout=timeout) as response:
            content_type = response.headers.get("Content-Type", "")

            if "text/html" in content_type:
                html = response.read().decode("utf-8", errors="ignore")
                confirm_match = re.search(
                    r'href="(/uc\?export=download[^"]*confirm=[^"]*)"', html
                )
                if confirm_match:
                    confirm_url = "https://drive.google.com" + confirm_match.group(1).replace("&amp;", "&")
                    req2 = urllib.request.Request(confirm_url, headers={
                        "User-Agent": "Mozilla/5.0 (ADA Tour Pipeline)"
                    })
                    with urllib.request.urlopen(req2, timeout=timeout) as resp2:
                        dest_path.parent.mkdir(parents=True, exist_ok=True)
                        with open(dest_path, "wb") as f:
                            f.write(resp2.read())
                        print(f"  Saved: {dest_path}")
                        return True
                else:
                    print(f"  [ERROR] Google Drive returned HTML (file may require sign-in or not exist)")
                    return False

            dest_path.parent.mkdir(parents=True, exist_ok=True)
            with open(dest_path, "wb") as f:
                f.write(response.read())
            print(f"  Saved: {dest_path}")
            return True

    except urllib.error.HTTPError as e:
        print(f"  [ERROR] HTTP {e.code}: {e.reason}")
        return False
    except urllib.error.URLError as e:
        print(f"  [ERROR] Network error: {e.reason}")
        return False
    except Exception as e:
        print(f"  [ERROR] Unexpected error: {e}")
        return False


def create_placeholder_image(dest_path: Path, stop_name: str) -> None:
    """Create a minimal SVG placeholder when download fails."""
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="500" viewBox="0 0 1200 500">
  <rect width="1200" height="500" fill="#e8e8e8"/>
  <text x="600" y="240" text-anchor="middle" font-family="Arial,sans-serif" font-size="24" fill="#555">
    Panorama Image Placeholder
  </text>
  <text x="600" y="280" text-anchor="middle" font-family="Arial,sans-serif" font-size="18" fill="#888">
    {stop_name}
  </text>
</svg>"""
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    svg_path = dest_path.with_suffix(".svg")
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"  Created placeholder: {svg_path}")


def process_images(input_data: dict, output_dir: Path) -> dict:
    """
    Download all images from the input JSON data.
    Returns updated data with local image paths.
    """
    images_dir = output_dir / "tour_images"
    images_dir.mkdir(parents=True, exist_ok=True)

    stats = {"total": 0, "downloaded": 0, "failed": 0, "placeholders": 0}

    for category in input_data.get("categories", []):
        for stop in category.get("stops", []):
            stats["total"] += 1
            stop_id = stop.get("id", sanitize_filename(stop["name"]))
            filename = f"{stop_id}.jpg"
            dest_path = images_dir / filename

            print(f"\n[{stats['total']}] {stop['name']}")

            if dest_path.exists():
                print(f"  Already exists: {dest_path}")
                stop["local_image"] = str(dest_path.relative_to(output_dir))
                stats["downloaded"] += 1
                continue

            image_url = stop.get("image_url", "")
            if image_url and "EXAMPLE" not in image_url:
                success = download_image(image_url, dest_path)
                if success:
                    stop["local_image"] = str(dest_path.relative_to(output_dir))
                    stats["downloaded"] += 1
                    continue

            stats["failed"] += 1
            stats["placeholders"] += 1
            create_placeholder_image(dest_path, stop["name"])
            stop["local_image"] = str((dest_path.with_suffix(".svg")).relative_to(output_dir))
            print(f"  [WARN] Using placeholder for {stop['name']}")

    print(f"\n{'='*50}")
    print(f"Image Processing Summary:")
    print(f"  Total: {stats['total']}")
    print(f"  Downloaded: {stats['downloaded']}")
    print(f"  Failed/Placeholder: {stats['failed']}")
    print(f"{'='*50}")

    return input_data
