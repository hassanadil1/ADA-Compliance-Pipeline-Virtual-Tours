"""
ADA-Compliant Virtual Tour Pipeline

Complete pipeline that:
  0. (Optional) Enriches a simple image-links file into full tour metadata via AI
  1. Reads enriched JSON input (Google Drive URLs + metadata)
  2. Downloads/prepares panorama images
  3. Generates a fully WCAG 2.1/2.2 Level AA compliant HTML tour page
  4. Runs a comprehensive ADA audit and generates a report

Usage:
  Full pipeline from image links (AI enrichment → download → generate → audit):
    python -m pipeline.main --links image_links.json --output ./output

  Full pipeline from pre-enriched JSON:
    python -m pipeline.main --input tour_data.json --output ./output

  Skip image download:
    python -m pipeline.main --input tour_data.json --output ./output --skip-download

  Audit existing HTML:
    python -m pipeline.main --audit-only ./output/tour.html
"""

import argparse
import json
import sys
import time
from pathlib import Path

from pipeline.image_enricher import enrich_image_links
from pipeline.image_handler import process_images
from pipeline.tour_generator import generate_tour_html
from pipeline.ada_auditor import run_audit, generate_report


def load_input(input_path: Path) -> dict:
    """Load and validate the input JSON file."""
    if not input_path.exists():
        print(f"ERROR: Input file not found: {input_path}")
        sys.exit(1)

    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    required = ["categories"]
    for field in required:
        if field not in data:
            print(f"ERROR: Missing required field '{field}' in input JSON.")
            sys.exit(1)

    total_stops = sum(len(cat.get("stops", [])) for cat in data["categories"])
    print(f"Loaded input: {len(data['categories'])} categories, {total_stops} tour stops")
    return data


def run_pipeline(input_path: Path, output_dir: Path, skip_download: bool = False,
                 links_path: Path = None):
    """Execute the full pipeline: [enrich] -> download -> generate -> audit."""
    start = time.time()

    output_dir.mkdir(parents=True, exist_ok=True)

    # ── Stage 0 (conditional): Enrich image links via AI ──
    if links_path is not None:
        print("\n" + "=" * 60)
        print("STAGE 0: Enriching Image Links with AI")
        print("=" * 60)
        enriched_path = output_dir / "enriched_input.json"
        enrich_image_links(links_path, enriched_path)
        input_path = enriched_path
        print(f"  Enriched input written to: {enriched_path}")

    # ── Stage 1: Load Input ──
    print("\n" + "=" * 60)
    print("STAGE 1: Loading Input Data")
    print("=" * 60)
    data = load_input(input_path)

    # ── Stage 2: Download/Prepare Images ──
    print("\n" + "=" * 60)
    print("STAGE 2: Downloading & Preparing Images")
    print("=" * 60)
    if skip_download:
        print("  Skipping download (--skip-download flag set)")
        for cat in data.get("categories", []):
            for stop in cat.get("stops", []):
                if "local_image" not in stop:
                    stop["local_image"] = f"tour_images/{stop.get('id', 'unknown')}.jpg"
    else:
        data = process_images(data, output_dir)

    # ── Stage 3: Generate ADA-Compliant HTML ──
    print("\n" + "=" * 60)
    print("STAGE 3: Generating ADA-Compliant Tour Page")
    print("=" * 60)
    html_path = output_dir / "tour.html"
    generate_tour_html(data, html_path)

    # ── Stage 4: Run ADA Audit ──
    print("\n" + "=" * 60)
    print("STAGE 4: Running Comprehensive ADA Audit")
    print("=" * 60)
    report = run_audit(html_path)
    report_path = output_dir / "audit_report"
    md_path = generate_report(report, report_path)

    # ── Summary ──
    elapsed = time.time() - start
    s = report["summary"]

    print("\n" + "=" * 60)
    print("PIPELINE COMPLETE")
    print("=" * 60)
    print(f"  Time: {elapsed:.1f}s")
    print(f"  Tour HTML: {html_path}")
    print(f"  Audit Report: {md_path}")
    print(f"  Audit JSON: {report_path.with_suffix('.json')}")
    print()
    print(f"  Audit Summary:")
    print(f"    Total Checks:   {s['total_checks']}")
    print(f"    PASS:           {s['pass']}")
    print(f"    FAIL:           {s['fail']}")
    print(f"    WARN:           {s['warn']}")
    print(f"    N/A:            {s['na']}")
    print(f"    Manual Review:  {s['manual_review']}")

    applicable = s["total_checks"] - s["na"]
    if applicable > 0:
        score = (s["pass"] / applicable) * 100
        print(f"    Score:          {score:.1f}% ({s['pass']}/{applicable} applicable)")
    print()

    if s["fail"] > 0:
        print("  FAILURES requiring attention:")
        for r in report["results"]:
            if r["status"] == "FAIL":
                print(f"    - {r['sc']} {r['name']}: {r['details'][:120]}")
        print()

    return report


def audit_only(html_path: Path, output_dir: Path = None):
    """Run audit on an existing HTML file."""
    if not html_path.exists():
        print(f"ERROR: HTML file not found: {html_path}")
        sys.exit(1)

    if output_dir is None:
        output_dir = html_path.parent

    print(f"Running audit on: {html_path}")
    report = run_audit(html_path)
    report_path = output_dir / "audit_report"
    generate_report(report, report_path)

    s = report["summary"]
    print(f"\nAudit complete: {s['pass']} pass, {s['fail']} fail, {s['warn']} warn, {s['na']} n/a, {s['manual_review']} manual")
    return report


def main():
    parser = argparse.ArgumentParser(
        description="ADA-Compliant Virtual Tour Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Full pipeline from image links (AI enrichment + download + generate + audit):
    python -m pipeline.main --links image_links.json --output ./output

  Full pipeline from pre-enriched JSON:
    python -m pipeline.main --input tour_data.json --output ./output

  Skip image download:
    python -m pipeline.main --input tour_data.json --output ./output --skip-download

  Audit existing HTML:
    python -m pipeline.main --audit-only existing_tour.html --output ./output
        """
    )
    parser.add_argument("--links", "-l", type=Path,
                        help="Path to image_links.json (triggers AI enrichment stage)")
    parser.add_argument("--input", "-i", type=Path,
                        help="Path to pre-enriched input JSON with tour data")
    parser.add_argument("--output", "-o", type=Path, default=Path("./output"),
                        help="Output directory (default: ./output)")
    parser.add_argument("--skip-download", action="store_true",
                        help="Skip image downloading (use when images already exist)")
    parser.add_argument("--audit-only", type=Path, metavar="HTML_FILE",
                        help="Only run the ADA audit on an existing HTML file")

    args = parser.parse_args()

    if args.audit_only:
        audit_only(args.audit_only, args.output)
    elif args.links:
        input_path = args.input or args.links
        run_pipeline(input_path, args.output, args.skip_download,
                     links_path=args.links)
    elif args.input:
        run_pipeline(args.input, args.output, args.skip_download)
    else:
        parser.print_help()
        print("\nERROR: Provide --links, --input, or --audit-only.")
        sys.exit(1)


if __name__ == "__main__":
    main()
