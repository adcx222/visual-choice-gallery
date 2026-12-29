#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
visual-choice-gallery — Incrementally append new visual options into a manifest.json
with scalable zero-padded numeric IDs (01..99, 100+) and automatic aspect-ratio cropping.

Supports both remote image URLs (e.g., open-source GitHub raw previews) and local files.

Usage:
  python scripts/add_option.py \
    --manifest examples/manifest.example.json \
    --image https://example.com/preview.png \
    --label "Duotone Print" \
    --group "Bold Print" \
    --summary "High-contrast two-ink poster layout for social reels." \
    --details "Palette: #EFECE3 / #182C6B / #E14B2D" \
    --tags "Print,Bold,Social"
"""

from __future__ import annotations

import argparse
import io
import json
import re
import urllib.request
from pathlib import Path
from typing import List

from PIL import Image


def next_numeric_id(existing_ids: List[str]) -> str:
    """Return next zero-padded numeric ID (01..99, then 100, 101... with no upper bound)."""
    max_num = 0
    for raw in existing_ids:
        m = re.fullmatch(r"0*(\d+)", str(raw).strip())
        if m:
            max_num = max(max_num, int(m.group(1)))
    nxt = max_num + 1
    return f"{nxt:02d}" if nxt < 100 else str(nxt)


def parse_aspect_ratio(spec: str) -> float:
    parts = re.split(r"[:/]", spec.strip())
    if len(parts) == 2:
        w, h = float(parts[0]), float(parts[1])
        if w > 0 and h > 0:
            return w / h
    return 16.0 / 9.0


def load_image(source: str) -> Image.Image:
    if source.startswith("http://") or source.startswith("https://"):
        req = urllib.request.Request(source, headers={"User-Agent": "visual-choice-gallery/1.1"})
        with urllib.request.urlopen(req, timeout=25) as resp:
            return Image.open(io.BytesIO(resp.read()))
    return Image.open(Path(source))


def center_crop_ratio(im: Image.Image, target_ratio: float) -> Image.Image:
    im = im.convert("RGB")
    cur_ratio = im.width / im.height
    if abs(cur_ratio - target_ratio) <= 0.03:
        return im
    if cur_ratio > target_ratio:
        new_w = int(im.height * target_ratio)
        left = (im.width - new_w) // 2
        return im.crop((left, 0, left + new_w, im.height))
    new_h = int(im.width / target_ratio)
    top = (im.height - new_h) // 2
    return im.crop((0, top, im.width, top + new_h))


def slugify(text: str) -> str:
    cleaned = re.sub(r"[^\w\u4e00-\u9fff-]+", "_", text.strip().lower())
    cleaned = re.sub(r"_+", "_", cleaned).strip("_")
    return cleaned or "preset"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Append a new visual option with auto-increment numeric ID (01..99, 100+) into manifest.json."
    )
    parser.add_argument("--manifest", "-m", required=True, help="Target manifest.json path.")
    parser.add_argument("--image", "-i", required=True, help="Local image path or HTTP(S) URL.")
    parser.add_argument("--label", "-l", required=True, help="Short display title for the option.")
    parser.add_argument("--group", "-g", default="General", help="Category group for filtering (e.g. 'Editorial', 'Data').")
    parser.add_argument("--summary", "-s", required=True, help="One-line plain-language overview shown on the grid card.")
    parser.add_argument("--details", "-d", default="", help="Optional technical specs shown on zoom.")
    parser.add_argument("--tags", default="", help="Comma-separated keywords used by --topic smart ranking.")
    parser.add_argument("--presets-dir", default="presets", help="Subdirectory relative to manifest.json to save images.")
    parser.add_argument("--id", default="", help="Optional explicit numeric ID; defaults to auto-increment.")
    parser.add_argument("--no-crop", action="store_true", help="Preserve original image aspect ratio without center cropping.")
    args = parser.parse_args()

    manifest_path = Path(args.manifest).resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    items = manifest.setdefault("items", [])
    existing_ids = [str(it.get("id", "")) for it in items]

    if args.id.strip():
        num = int(args.id.strip())
        item_id = f"{num:02d}" if num < 100 else str(num)
    else:
        item_id = next_numeric_id(existing_ids)

    if item_id in existing_ids:
        raise ValueError(f"Item ID '{item_id}' already exists in {manifest_path.name}.")

    im = load_image(args.image)
    if not args.no_crop:
        ratio = parse_aspect_ratio(manifest.get("aspect_ratio", "16/9"))
        im = center_crop_ratio(im, ratio)
    else:
        im = im.convert("RGB")

    out_dir = (manifest_path.parent / args.presets_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{item_id}_{slugify(args.label)}.png"
    out_img = out_dir / filename
    im.save(out_img, format="PNG", optimize=True)

    rel_img = f"{args.presets_dir.rstrip('/')}/{filename}"
    entry = {
        "id": item_id,
        "label": args.label,
        "group": args.group,
        "image": rel_img,
        "summary": args.summary,
        "details": args.details,
        "tags": [t.strip() for t in re.split(r"[,，、]+", args.tags) if t.strip()],
    }
    items.append(entry)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] Added option [{item_id}] {args.label} ({im.width}x{im.height}) -> {rel_img} (total: {len(items)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
