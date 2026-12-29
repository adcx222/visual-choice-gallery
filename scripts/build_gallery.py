#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
visual-choice-gallery — Build a self-contained, sandbox-safe visual option gallery HTML
from any manifest JSON + local images.

Key capabilities (v1.1+):
- Scalable numeric ID ordering (01..99, 100+ — no 26-letter A-Z cap).
- Topic-based smart Top-N selection (--topic "..." --top 6) with group diversity guard.
- Optional full-library browse tab (--include-all) with category filter pills & pagination.
- Zero external image requests: all images are embedded as compact base64 data URIs.
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_TEMPLATE = REPO_ROOT / "templates" / "gallery_shell.html"
PLACEHOLDER_PREFIX = "/*__VISUAL_CHOICE_GALLERY_DATA__*/"


def natural_id_key(raw_id: str) -> Tuple[int, int, str]:
    """Sort pure numeric IDs (01, 02, ..., 99, 100) numerically before any custom IDs."""
    s = str(raw_id).strip()
    m = re.fullmatch(r"0*(\d+)", s)
    if m:
        return (0, int(m.group(1)), s)
    return (1, 0, s.lower())


def score_item_for_topic(entry: Dict[str, Any], topic: str) -> Tuple[int, List[str]]:
    """Transparent group + tag + summary relevance scorer (scales automatically to 100+ items)."""
    q = topic.lower().strip()
    if not q:
        return (0, [])

    score = 0
    matched: List[str] = []
    tokens = [tok for tok in re.split(r"[\s,，/、;；|&+]+", q) if len(tok) >= 2]

    for tag in entry.get("tags", []):
        tl = str(tag).lower()
        if tl and (tl in q or any(tok in tl for tok in tokens)):
            score += 6
            matched.append(str(tag))

    group = str(entry.get("group", "")).lower()
    label = str(entry.get("label") or entry.get("name") or "").lower()
    summary = str(entry.get("summary") or entry.get("plain") or "").lower()
    details = str(entry.get("details") or entry.get("method") or "").lower()

    for tok in tokens:
        if tok in group:
            score += 5
        if tok in label:
            score += 4
        if tok in summary:
            score += 2
        if tok in details:
            score += 1

    return (score, matched[:4])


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
    topic: str = "",
    top_n: Optional[int] = None,
    include_all: bool = False,
    max_per_group: int = 3,
) -> Dict[str, Any]:
    raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    base_dir = manifest_path.parent
    raw_items = sorted(raw.get("items", []), key=lambda x: natural_id_key(x.get("id", "")))

    if not raw_items:
        raise ValueError("Manifest contains no items.")

    # Select recommended / primary subset
    if selected_ids:
        norm_lookup = {s.lstrip("0") or "0": idx for idx, s in enumerate(selected_ids)}
        primary_raw = []
        for entry in raw_items:
            eid = str(entry.get("id", "")).strip()
            key = eid.lstrip("0") or "0"
            if eid in selected_ids or key in norm_lookup:
                primary_raw.append(entry)
        primary_raw.sort(
            key=lambda e: norm_lookup.get(
                str(e.get("id", "")).strip().lstrip("0") or "0", 9999
            )
        )
    elif topic.strip():
        limit = top_n or min(6, len(raw_items))
        scored = [
            (score_item_for_topic(entry, topic)[0], -idx, entry)
            for idx, entry in enumerate(raw_items)
        ]
        scored.sort(reverse=True)
        picked: List[Dict[str, Any]] = []
        group_counts: Dict[str, int] = {}
        for _sc, _ord, entry in scored:
            grp = str(entry.get("group", "")).strip()
            if grp and group_counts.get(grp, 0) >= max_per_group and len(scored) > limit:
                continue
            picked.append(entry)
            if grp:
                group_counts[grp] = group_counts.get(grp, 0) + 1
            if len(picked) >= limit:
                break
        primary_raw = picked
    elif top_n:
        primary_raw = raw_items[:top_n]
    else:
        primary_raw = raw_items

    if not primary_raw:
        raise ValueError("No items matched the manifest / filter criteria.")

    def pack(entry: Dict[str, Any], thumb_w: int, thumb_q: int) -> Dict[str, Any]:
        item_id = str(entry.get("id", "")).strip()
        img_rel = entry.get("image")
        if not img_rel:
            raise ValueError(f"Item '{item_id}' is missing required 'image' field.")
        img_path = (base_dir / img_rel).resolve()
        if not img_path.exists():
            raise FileNotFoundError(f"Image not found for item '{item_id}': {img_path}")
        uri = encode_image_data_uri(
            img_path, max_width=thumb_w, quality=thumb_q, image_format=image_format
        )
        return {
            "id": item_id,
            "label": entry.get("label") or entry.get("name") or item_id,
            "group": entry.get("group") or entry.get("category") or "",
            "summary": entry.get("summary") or entry.get("plain") or "",
            "details": entry.get("details") or entry.get("method") or "",
            "tags": entry.get("tags") or [],
            "uri": uri,
        }

    primary_packed = [pack(e, max_width, quality) for e in primary_raw]
    all_packed = (
        [pack(e, min(max_width, 400), min(quality, 70)) for e in raw_items]
        if include_all and len(raw_items) > len(primary_raw)
        else []
    )

    groups_order: List[str] = []
    for e in raw_items:
        g = str(e.get("group") or e.get("category") or "").strip()
        if g and g not in groups_order:
            groups_order.append(g)

    return {
        "title": raw.get("title", "Visual Choice Gallery"),
        "subtitle": raw.get("subtitle", "Click any card to inspect details"),
        "backLabel": raw.get("back_label", "← Back to Grid"),
        "prevLabel": raw.get("prev_label", "Prev"),
        "nextLabel": raw.get("next_label", "Next"),
        "allGroupLabel": raw.get("all_group_label", "All"),
        "columns": raw.get("columns", 3),
        "pageSize": raw.get("page_size", 8),
        "aspectRatio": raw.get("aspect_ratio", "16/9"),
        "topic": topic,
        "groups": groups_order,
        "items": primary_packed,
        "allItems": all_packed,
    }


def inject_into_template(template_html: str, payload: Dict[str, Any]) -> str:
    start_idx = template_html.find(PLACEHOLDER_PREFIX)
    if start_idx == -1:
        raise RuntimeError(
            f"Placeholder '{PLACEHOLDER_PREFIX}' not found in target HTML template."
        )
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
    parser.add_argument("--out", "-o", default=None, help="Output standalone HTML path.")
    parser.add_argument("--target", "-t", default=None, help="Existing HTML shell path to inject in-place.")
    parser.add_argument("--template", default=str(DEFAULT_TEMPLATE), help="Custom HTML shell template path.")
    parser.add_argument("--topic", default="", help="Topic query to smart-rank and pick Top-N matching options.")
    parser.add_argument("--top", type=int, default=None, help="Limit primary view to Top-N options (e.g. 6).")
    parser.add_argument(
        "--include-all",
        action="store_true",
        help="Also embed compact thumbnails for the full library with category filters and pagination.",
    )
    parser.add_argument("--width", type=int, default=720, help="Max image width in px (default: 720).")
    parser.add_argument("--quality", type=int, default=80, help="JPEG quality 1-95 (default: 80).")
    parser.add_argument("--format", choices=["jpeg", "png"], default="jpeg", help="Embedded image format.")
    parser.add_argument("--ids", default="", help="Optional comma-separated item IDs, e.g. '01,02,04,06'.")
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
        topic=args.topic,
        top_n=args.top,
        include_all=args.include_all,
    )

    if args.target:
        target_path = Path(args.target).resolve()
        rendered = inject_into_template(target_path.read_text(encoding="utf-8"), payload)
        target_path.write_text(rendered, encoding="utf-8")
        dest_path = target_path
    else:
        template_path = Path(args.template).resolve()
        rendered = inject_into_template(template_path.read_text(encoding="utf-8"), payload)
        dest_path = Path(args.out).resolve()
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        dest_path.write_text(rendered, encoding="utf-8")

    size_kb = round(len(rendered.encode("utf-8")) / 1024, 1)
    picked_ids = ",".join(x["id"] for x in payload["items"])
    extra = f" + {len(payload['allItems'])} full-library browse" if payload["allItems"] else ""
    print(f"[OK] Built visual choice gallery ({len(payload['items'])} primary [{picked_ids}]{extra}, {size_kb} KB) -> {dest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
