# visual-choice-gallery

**English** | [简体中文](README_CN.md)

A lightweight, zero-server **Visual Option Gallery** and **AI Agent Skill** that lets end users pick visual themes, color schemes, illustrations, cover layouts, UI styles, or sample video frames by looking at **real images + one-line captions** directly inside an AI chat or browser.

---

## Why This Exists

When collaborating with an AI agent on visual work (video styles, color palettes, covers, posters, UI themes, or generated image samples), two annoying problems happen over and over:

1. **Text-only choices don't work for visuals.** Asking an end user to choose between *"Editorial Newsprint"* and *"Riso Print"* in plain text forces guesswork.
2. **Sandboxed chat embeds block local relative images.** Dropping `<img src="preview.png">` into an isolated HTML widget (`<agent-embed>` / sandboxed iframe) breaks image loading and falls back to useless color blocks.

**`visual-choice-gallery`** solves both with one clean pattern:
- Keeps your curated visual presets in a reusable `manifest.json` (no regenerating sample images on every new project).
- Compresses and embeds real images as self-contained **base64 data URIs** inside a single portable HTML file (`~200–250 KB` for 6 crisp 720px cards) — **zero external image URLs, zero sandbox blocks, works offline**.
- Shows a clean **image + one-line overview** grid, with **click-to-zoom** inspection for full details and tags.

---

## Preview

### Grid Overview (Image + One-Line Summary)
![Visual Choice Gallery Grid View](docs/preview_grid.png)

### Click-to-Zoom Detail Inspection
![Visual Choice Gallery Zoom View](docs/preview_zoom.png)

---

## Extensible Use Cases

The pattern is completely domain-agnostic — swap `manifest.json` and images to support any visual selection task:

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

### 2. Define Your `manifest.json`

```json
{
  "title": "Visual Theme & Layout Picker",
  "subtitle": "Click any preview card to inspect details",
  "columns": 3,
  "aspect_ratio": "16/9",
  "items": [
    {
      "id": "A",
      "label": "Editorial Newsprint",
      "image": "presets/A_editorial_newsprint.png",
      "summary": "Warm paper stock with serif headlines — calm, credible, magazine-like.",
      "details": "Palette: #F3EBE0 / #1B1917 / #B8332A | Best for explainers and editorial covers",
      "tags": ["Editorial", "Print", "Warm"]
    }
  ]
}
```

### 3. Build a Self-Contained HTML Gallery

**Standalone mode** (double-click in any browser, works 100% offline):
```bash
python scripts/build_gallery.py \
  --manifest examples/manifest.example.json \
  --out dist/gallery.html \
  --width 720 --quality 80
```

**In-place injection mode** (for AI agent HTML artifacts that require native tool registration):
```bash
python scripts/build_gallery.py \
  --manifest examples/manifest.example.json \
  --target path/to/agent_artifact_gallery.html \
  --width 720 --quality 80
```

**Optional filtering** (show only a subset of presets):
```bash
python scripts/build_gallery.py \
  --manifest examples/manifest.example.json \
  --out dist/gallery_ab.html \
  --ids A,B,C,D
```

---

## Using as an AI Agent Skill

This repository includes a ready-to-use [`SKILL.md`](SKILL.md) compatible with skill-enabled AI coding agents (Antigravity, Claude Code, Codex, Cursor, etc.):

1. Copy or clone this folder into your agent's skills directory (e.g., `~/.agents/skills/visual-choice-gallery`).
2. When asking an end user to pick a visual direction:
   - Embed the generated self-contained HTML inline (`<agent-embed>`) so the user sees **real previews without opening external PNG files**.
   - Place a native single-select / multi-select prompt (`ask_question` or equivalent) directly beneath the gallery listing the same IDs (`A`, `B`, `C`, ...) for one-click confirmation.

---

## Repository Structure

```text
visual-choice-gallery/
├── README.md                    # English documentation
├── README_CN.md                 # Simplified Chinese documentation
├── SKILL.md                     # Agent Skill instructions
├── LICENSE                      # MIT License
├── requirements.txt             # Minimal Python dependency (Pillow)
├── templates/
│   └── gallery_shell.html       # Responsive, offline-safe HTML/JS gallery template
├── scripts/
│   └── build_gallery.py         # Manifest -> base64 self-contained HTML builder
├── examples/
│   ├── manifest.example.json    # Sample 6-option manifest
│   └── presets/                 # 6 clean showcase preview images
└── docs/
    ├── preview_grid.png         # Grid mode screenshot
    └── preview_zoom.png         # Click-to-zoom mode screenshot
```

---

## License

[MIT](LICENSE)
