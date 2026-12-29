# visual-choice-gallery

**English** | [简体中文](README_CN.md) | [Changelog](CHANGELOG.md)

A lightweight, zero-server **Visual Option Gallery** and **AI Agent Skill** that lets end users pick visual themes, color schemes, illustrations, cover layouts, UI styles, or sample video frames by looking at **real images + one-line captions** directly inside an AI chat or browser.

---

## Why This Exists

When collaborating with an AI agent on visual work (video styles, color palettes, covers, posters, UI themes, or generated sample frames), three recurring problems slow everyone down:

1. **Text-only choices don't work for visuals.** Asking an end user to pick between *"Dark Desk Collage"* and *"Riso Print"* in plain text forces guesswork.
2. **Sandboxed chat embeds block local relative images.** Dropping `<img src="preview.png">` into an isolated HTML widget (`<agent-embed>` / sandboxed iframe) breaks image loading and falls back to useless color blocks.
3. **Lettered IDs (`A–Z`) and giant grids don't scale.** Once your preset library grows past 26 items (e.g., 40 or 100+ styles), `A–Z` breaks down and dumping every card at once overwhelms the user.

**`visual-choice-gallery`** solves all three cleanly:
- **Scalable numeric IDs (`01..99, 100+`)** grouped by visual categories — easy to sort, speak aloud, and grow indefinitely without hitting a 26-letter wall.
- **Topic-aware smart Top-N selection (`--topic "..." --top 6`)** with a per-group diversity guard, paired with a one-click **`Full Library`** switcher featuring **category filter pills** and **pagination** (`--include-all`).
- **Self-contained base64 real images** inside one portable HTML file (`~200–260 KB` for 6 crisp 720px cards) — **zero external image URLs, zero sandbox blocks, works 100% offline**.
- **One-command library expansion (`scripts/add_option.py`)** from remote image URLs or local files so you never regenerate existing presets from scratch.

---

## Preview

### Grid Overview (`01–06` Numeric IDs + One-Line Summary)
![Visual Choice Gallery Grid View](docs/preview_grid.png)

### Topic Top-N Mode + Full-Library Category Filter Bar
![Visual Choice Gallery Filter and Library View](docs/preview_library.png)

### Click-to-Zoom Detail Inspection
![Visual Choice Gallery Zoom View](docs/preview_zoom.png)

---

## Extensible Use Cases

Completely domain-agnostic — swap `manifest.json` and images to power any visual picking workflow:

| Scenario | Recommended `aspect_ratio` | What Each Card Shows |
| :--- | :---: | :--- |
| **Video & Motion Themes** | `16/9` or `9/16` | Real rendered style frames + plain-language vibe + tech specs |
| **Color Palettes & UI Themes** | `16/9` or `4/3` | Real rendered page/component mockups instead of raw hex codes |
| **Covers, Posters & Illustrations** | `16/9`, `3/4`, `1/1` | Candidate compositions side by side with concise rationale |
| **Generated Sample / Variant Picking** | Any | Batch AI-generated candidates so the user picks winners before scaling |

---

## Quick Start

### 1. Install Dependency

Only Python 3.9+ and `Pillow` are required:

```bash
pip install -r requirements.txt
```

### 2. Define or Grow Your `manifest.json`

Use scalable numeric IDs (`01`, `02`, ..., `40`, `100`) and optional `group` categories:

```json
{
  "title": "Visual Theme & Layout Picker",
  "subtitle": "Click any preview card to inspect details",
  "columns": 3,
  "page_size": 8,
  "aspect_ratio": "16/9",
  "items": [
    {
      "id": "01",
      "label": "Dark Desk Collage",
      "group": "Documentary",
      "image": "presets/01_dark_desk_collage.png",
      "summary": "Charcoal studio tabletop with layered paper cards — cinematic storytelling feel.",
      "details": "Palette: #171512 / #F3ECE1 / #E9C46A | Best for: documentaries and case studies",
      "tags": ["Documentary", "Layered", "Dark", "Storytelling"]
    }
  ]
}
```

Append new presets anytime from a **remote image URL** or **local file** (auto center-crops to `aspect_ratio` and assigns the next numeric ID):

```bash
python scripts/add_option.py \
  --manifest examples/manifest.example.json \
  --image https://example.com/new_style.png \
  --label "Monochrome Blueprint" \
  --group "Data & Business" \
  --summary "Technical blueprint linework with crisp architectural dimensions." \
  --details "Palette: #0F2A4A / #F4F7FA | Best for: architecture and hardware demos" \
  --tags "Blueprint,Technical,Hardware"
```

### 3. Build a Self-Contained HTML Gallery

**Standard full-grid mode** (double-click in any browser, 100% offline):
```bash
python scripts/build_gallery.py \
  --manifest examples/manifest.example.json \
  --out dist/gallery.html \
  --width 720 --quality 80
```

**Smart Top-N + Full-Library Browse mode** (ideal once your library grows to 20–100+ presets):
```bash
python scripts/build_gallery.py \
  --manifest examples/manifest.example.json \
  --topic "data analytics workflow tutorial" \
  --top 4 \
  --include-all \
  --out dist/gallery_smart.html \
  --width 720 --quality 80
```

**In-place injection mode** (for AI agent HTML artifacts that require native file-tool registration):
```bash
python scripts/build_gallery.py \
  --manifest examples/manifest.example.json \
  --topic "documentary storytelling" \
  --top 6 \
  --include-all \
  --target path/to/agent_artifact_gallery.html \
  --width 680 --quality 78
```

**Manual ID subset filter**:
```bash
python scripts/build_gallery.py \
  --manifest examples/manifest.example.json \
  --out dist/gallery_subset.html \
  --ids 01,03,04,05
```

---

## Using as an AI Agent Skill

This repository includes a ready-to-use [`SKILL.md`](SKILL.md) compatible with skill-enabled AI coding agents (Antigravity, Claude Code, Codex, Cursor, etc.):

1. Copy or clone this folder into your agent's skills directory (e.g., `~/.agents/skills/visual-choice-gallery`).
2. When asking an end user to pick a visual direction:
   - Run `build_gallery.py --topic "<theme>" --top 6 --include-all` and embed the self-contained HTML inline (`<agent-embed>`) so the user sees **real previews without opening external PNG files**.
   - Place a native single-select / multi-select prompt (`ask_question` or equivalent) directly beneath the gallery listing the recommended numeric IDs (`01`, `02`, `03`, ...) for one-click confirmation.

---

## Repository Structure

```text
visual-choice-gallery/
├── README.md                    # English documentation
├── README_CN.md                 # Simplified Chinese documentation
├── CHANGELOG.md                 # Release notes
├── SKILL.md                     # Agent Skill instructions
├── LICENSE                      # MIT License
├── requirements.txt             # Minimal Python dependency (Pillow)
├── templates/
│   └── gallery_shell.html       # Responsive, offline-safe HTML/JS template (Top-N, group pills, pagination, zoom)
├── scripts/
│   ├── build_gallery.py         # Manifest -> base64 self-contained HTML builder with --topic Top-N ranking
│   └── add_option.py            # Incremental CLI to append new URL/local presets with auto numeric IDs
├── examples/
│   ├── manifest.example.json    # Sample 6-option numeric manifest (01–06)
│   └── presets/                 # 6 clean showcase preview images (01–06)
└── docs/
    ├── preview_grid.png         # Standard grid mode screenshot
    ├── preview_library.png      # Top-N + Full-Library category filter screenshot
    └── preview_zoom.png         # Click-to-zoom inspection screenshot
```

---

## License

[MIT](LICENSE)
