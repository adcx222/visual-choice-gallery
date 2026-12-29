#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
visual-choice-gallery — Build a self-contained, sandbox-safe visual option gallery HTML
from any manifest JSON + local images.

Why base64 embedding?
Sandboxed AI chat embeds (e.g., <agent-embed> / isolated iframes) block relative local image
paths, causing naive galleries to fall back to blank boxes or color swatches. This script
resizes and compresses each option image into a crisp JPEG/PNG data URI inside a single
portable HTML file — zero external image URLs, zero file-path failures, works inline in chat
or standalone in any browser.

Usage:
  # 1. Create a standalone self-contained HTML from a manifest
  python scripts/build_gallery.py --manifest examples/manifest.example.json --out dist/gallery.html

  # 2. Inject into an existing HTML shell (e.g., an agent-created Artifact file preserving metadata)
  python scripts/build_gallery.py --manifest examples/manifest.example.json --target /path/to/artifact.html

  # 3. Filter specific option IDs and customize thumbnail resolution
  python scripts/build_gallery.py --manifest examples/manifest.example.json --out dist/gallery.html --ids A,B,C,D --width 720 --quality 82
"""

from __future__ import annotations

import argparse
import base64
import io
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_TEMPLATE = REPO_ROOT / "templates" / "gallery_shell.html"
PLACEHOLDER_PREFIX = "/*__VISUAL_CHOICE_GALLERY_DATA__*/"


def encode_image_data_uri(
    image_path: Path,
    max_width: int,
    quality: int,
    image_format: str = "jpeg",
) -> str:
    im = Image.open(image_path)
    if image_format.lower() == "png":
        im = im.convert("RGBA")
        if im.width > max_width:
            new_h = max(1, round(max_width * im.height / im.width))
            im = im.resize((max_width, new_h), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="PNG", optimize=True)
        mime = "image/png"
    else:
        if im.mode in ("RGBA", "LA", "P"):
            bg = Image.new("RGB", im.size, (255, 255, 255))
            rgba = im.convert("RGBA")
            bg.paste(rgba, mask=rgba.split()[-1])
            im = bg
        else:
            im = im.convert("RGB")
        if im.width > max_width:
            new_h = max(1, round(max_width * im.height / im.width))
            im = im.resize((max_width, new_h), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=quality, optimize=True)
        mime = "image/jpeg"

    encoded = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def build_payload(
    manifest_path: Path,
    max_width: int,
    quality: int,
    image_format: str,
    selected_ids: Optional[List[str]] = None,
) -> Dict[str, Any]:
    raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    base_dir = manifest_path.parent

    items_out: List[Dict[str, Any]] = []
    for entry in raw.get("items", []):
        item_id = str(entry.get("id", "")).strip()
        if selected_ids and item_id not in selected_ids:
            continue
        img_rel = entry.get("image")
        if not img_rel:
            raise ValueError(f"Item '{item_id}' is missing required 'image' field.")
        img_path = (base_dir / img_rel).resolve()
        if not img_path.exists():
            raise FileNotFoundError(f"Image not found for item '{item_id}': {img_path}")

        uri = encode_image_data_uri(img_path, max_width=max_width, quality=quality, image_format=image_format)
        items_out.append(
            {
                "id": item_id,
                "label": entry.get("label") or entry.get("name") or item_id,
                "summary": entry.get("summary") or entry.get("plain") or "",
                "details": entry.get("details") or entry.get("method") or "",
                "tags": entry.get("tags") or [],
                "uri": uri,
            }
        )

    if not items_out:
        raise ValueError("No items matched the manifest / filter criteria.")

    return {
        "title": raw.get("title", "Visual Choice Gallery"),
        "subtitle": raw.get("subtitle", "Click any card to inspect details"),
        "backLabel": raw.get("back_label", "← Back to Grid"),
        "prevLabel": raw.get("prev_label", "Prev"),
        "nextLabel": raw.get("next_label", "Next"),
        "columns": raw.get("columns", 3),
        "aspectRatio": raw.get("aspect_ratio", "16/9"),
        "items": items_out,
    }


def inject_into_template(template_html: str, payload: Dict[str, Any]) -> str:
    start_idx = template_html.find(PLACEHOLDER_PREFIX)
    if start_idx == -1:
        raise RuntimeError(
            f"Placeholder '{PLACEHOLDER_PREFIX}' not found in target HTML template."
        )
    # Replace everything from PLACEHOLDER_PREFIX up to the semicolon ending `const CONFIG = ...;`
    semi_idx = template_html.find(";\n", start_idx)
    if semi_idx == -1:
        semi_idx = template_html.find(";", start_idx)
    if semi_idx == -1:
        raise RuntimeError("Could not locate terminating semicolon after CONFIG placeholder.")

    json_blob = json.dumps(payload, ensure_ascii=False)
    return (
        template_html[:start_idx]
        + PLACEHOLDER_PREFIX
        + json_blob
        + template_html[semi_idx:]
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build a self-contained base64 visual choice gallery HTML for AI agents and browsers."
    )
    parser.add_argument("--manifest", "-m", required=True, help="Path to manifest JSON file.")
    parser.add_argument(
        "--out",
        "-o",
        default=None,
        help="Output HTML path (copies default template and injects base64 data).",
    )
    parser.add_argument(
        "--target",
        "-t",
        default=None,
        help="Existing HTML shell path to inject in-place (preserves agent artifact metadata).",
    )
    parser.add_argument(
        "--template",
        default=str(DEFAULT_TEMPLATE),
        help="Custom HTML shell template path (used with --out).",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=720,
        help="Max image width in pixels before base64 encoding (default: 720).",
    )
    parser.add_argument(
        "--quality",
        type=int,
        default=80,
        help="JPEG quality 1-95 (default: 80).",
    )
    parser.add_argument(
        "--format",
        choices=["jpeg", "png"],
        default="jpeg",
        help="Embedded image format (default: jpeg for compact inline size).",
    )
    parser.add_argument(
        "--ids",
        default="",
        help="Optional comma-separated subset of item IDs, e.g. 'A,B,C,D'.",
    )
    args = parser.parse_args()

    if not args.out and not args.target:
        parser.error("Provide either --out <file.html> or --target <existing_shell.html>.")

    manifest_path = Path(args.manifest).resolve()
    selected_ids = [x.strip() for x in args.ids.split(",") if x.strip()] or None
    payload = build_payload(
        manifest_path=manifest_path,
        max_width=args.width,
        quality=args.quality,
        image_format=args.format,
        selected_ids=selected_ids,
    )

    if args.target:
        target_path = Path(args.target).resolve()
        source_html = target_path.read_text(encoding="utf-8")
        rendered = inject_into_template(source_html, payload)
        target_path.write_text(rendered, encoding="utf-8")
        dest_path = target_path
    else:
        template_path = Path(args.template).resolve()
        source_html = template_path.read_text(encoding="utf-8")
        rendered = inject_into_template(source_html, payload)
        dest_path = Path(args.out).resolve()
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        dest_path.write_text(rendered, encoding="utf-8")

    size_kb = round(len(rendered.encode("utf-8")) / 1024, 1)
    print(
        f"[OK] Built visual choice gallery ({len(payload['items'])} options, {size_kb} KB) -> {dest_path}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
