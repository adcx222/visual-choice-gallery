---
name: visual-choice-gallery
description: Present real visual options (video styles, color themes, cover layouts, UI themes, generated sample frames, or image references) directly inside an AI agent chat as a self-contained base64 image gallery with one-line captions and click-to-zoom inspection, paired with a native choice prompt. Use whenever an end user needs to pick between visual options without opening external PNG files or guessing from plain text descriptions.
---

# Visual Choice Gallery

Stop asking end users to pick visual styles, color schemes, cover layouts, or sample renders from plain-text lists or broken color swatches.

This skill gives any AI agent a reusable, sandbox-safe **visual option picker**:
1. **Show real images directly in chat** (no opening external PNGs, no broken relative image paths inside sandboxed iframes).
2. **Pair each image with a crisp one-line summary** (plus optional technical details on click-to-zoom).
3. **Reuse a persistent preset library** across projects so you never regenerate the same sample cards from scratch.
4. **Close the selection loop** by placing a native multiple-choice prompt (`ask_question` or equivalent) directly below the gallery.

## Extensible Use Cases

- **Video & motion design**: let users pick between 4–6 rendered style frames (editorial, documentary, Swiss grid, Riso poster, footage overlay, product UI).
- **Color palettes & UI themes**: display real rendered page mockups instead of raw hex codes.
- **Thumbnails, covers & illustrations**: compare 4–6 real layout compositions side by side.
- **AI image / sample review**: inspect generated candidate images with concise captions before committing to batch production.

## Quick Workflow

### Step 1: Prepare or Reuse a `manifest.json`

Maintain a persistent library folder with a `manifest.json` (see `examples/manifest.example.json`):

```json
{
  "title": "Choose a Visual Direction",
  "subtitle": "Click any card to inspect full preview and specs",
  "columns": 3,
  "aspect_ratio": "16/9",
  "items": [
    {
      "id": "A",
      "label": "Editorial Newsprint",
      "image": "presets/A_editorial_newsprint.png",
      "summary": "Warm paper texture with serif typography — calm, credible, magazine-like.",
      "details": "Layout: 2-column print grid | Fonts: Serif + Sans | Accent: Vermilion + Highlighter",
      "tags": ["Editorial", "Explainer", "Print"]
    }
  ]
}
```

- Supported `aspect_ratio`: `"16/9"`, `"9/16"`, `"4/3"`, `"1/1"`, or any CSS aspect ratio.
- Supported `columns`: `2` or `3`.

### Step 2: Build the Self-Contained Gallery HTML

**Option A — Standalone HTML (any agent or browser):**
```bash
python scripts/build_gallery.py \
  --manifest path/to/manifest.json \
  --out path/to/visual_gallery.html \
  --width 720 --quality 80
```

**Option B — Agent Inline Embed (`<agent-embed>` with Artifact Metadata):**
1. First create the target HTML shell in your artifact directory using your agent's native file-write tool (copying `templates/gallery_shell.html`) so artifact metadata is properly registered.
2. Run the injector in-place to embed real base64 images (avoiding sandbox relative-path blocks and avoiding echoing large base64 strings in LLM output):
   ```bash
   python scripts/build_gallery.py \
     --manifest path/to/manifest.json \
     --target /path/to/artifact/visual_gallery.html \
     --width 720 --quality 80
   ```
3. Embed the artifact inline in chat (`<agent-embed src="file:///..."></agent-embed>`) and follow immediately with your native single-select / multi-select prompt listing the same option IDs (`A`, `B`, `C`, ...).

## Best Practices

- **Never fall back to flat color blocks** when showing layout or style options — always embed real rendered previews.
- **Keep thumbnails lightweight**: `--width 720 --quality 80` keeps 6 full-16:9 cards around ~200–260 KB total, crisp even when zoomed in.
- **Grow your library incrementally**: append new visual styles to `manifest.json` instead of regenerating existing templates for every new project.
- **No private data in shared manifests**: always use relative image paths inside `manifest.json`.
