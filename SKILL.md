---
name: visual-choice-gallery
description: Present real visual options (video styles, color themes, cover layouts, UI themes, generated sample frames, or image references) directly inside an AI agent chat as a self-contained base64 image gallery with one-line captions, topic-based Top-N recommendation, category filtering, and click-to-zoom inspection. Use whenever an end user needs to pick between visual options without opening external PNG files or guessing from plain text descriptions.
---

# Visual Choice Gallery

Stop asking end users to pick visual styles, color schemes, cover layouts, or sample renders from plain-text lists or broken color swatches.

This skill gives any AI agent a reusable, scalable, sandbox-safe **visual option picker**:
1. **Show real images directly in chat** (no opening external PNGs, no broken relative image paths inside sandboxed iframes).
2. **Use scalable numeric IDs (`01..99, 100+`)** instead of `A–Z` letters so libraries can grow from 6 to 40, 100, or 500+ presets cleanly.
3. **Recommend the best Top-N options by topic (`--topic "..." --top 6`)** while letting the user switch to **Full Library** with category filter pills and pagination (`--include-all`).
4. **Grow the library incrementally** with `scripts/add_option.py` from remote URLs or local files — never regenerate existing presets from scratch.
5. **Close the selection loop** by placing a native multiple-choice prompt (`ask_question` or equivalent) directly below the gallery.

## Quick Workflow

### Step 1: Grow or Reuse Your `manifest.json`

Use `scripts/add_option.py` to append any new visual preset (local image or remote URL) with auto-increment numeric ID (`01..99, 100+`) and aspect-ratio standardization:

```bash
python scripts/add_option.py \
  --manifest path/to/manifest.json \
  --image https://example.com/preview.png \
  --label "Riso Contrast Print" \
  --group "Bold Print" \
  --summary "Bold duotone poster look — high contrast, instant scroll-stopper." \
  --details "Palette: #EFECE3 / #182C6B / #E14B2D" \
  --tags "Riso,Bold,Poster,Social"
```

### Step 2: Build a Topic-Matched Self-Contained Gallery HTML

**Option A — Standalone HTML (any agent or browser, 100% offline):**
```bash
python scripts/build_gallery.py \
  --manifest path/to/manifest.json \
  --topic "product launch data walkthrough" \
  --top 6 \
  --include-all \
  --out path/to/visual_gallery.html \
  --width 720 --quality 80
```

**Option B — Agent Inline Embed (`<agent-embed>` with Artifact Metadata):**
1. First create the target HTML shell in your artifact directory using your agent's native file-write tool (copying `templates/gallery_shell.html`) so artifact metadata is properly registered.
2. Run the injector in-place to embed real base64 images (avoiding sandbox relative-path blocks and avoiding echoing large base64 strings in LLM output):
   ```bash
   python scripts/build_gallery.py \
     --manifest path/to/manifest.json \
     --topic "<user's task or theme>" \
     --top 6 \
     --include-all \
     --target /path/to/artifact/visual_gallery.html \
     --width 680 --quality 78
   ```
3. Embed the artifact inline in chat (`<agent-embed src="file:///..."></agent-embed>`) and follow immediately with a native single-select / multi-select prompt listing the recommended numeric IDs (`01`, `02`, `03`, ...).

## Best Practices

- **Prefer numeric IDs (`01`, `02`, ..., `40`, `100`)** over letters (`A–Z`) so ordering never breaks as the catalog grows.
- **Avoid overwhelming walls of cards**: for libraries with > 8 presets, always pass `--topic "<theme>" --top 6 --include-all` so the user sees the 6 best matches first and can browse the rest by category/page on demand.
- **Never fall back to flat color blocks** when showing layout or style options — always embed real rendered previews.
- **No private data in shared manifests**: always keep image paths relative inside `manifest.json`.
