# Changelog

All notable changes to **visual-choice-gallery** are documented in this file.

## [1.1.0] - 2026-12-29

### Added
- **Scalable zero-padded numeric IDs (`01..99, 100+`)**: replaced the 26-letter `A–Z` numbering convention so large libraries (40, 100, or 500+ presets) stay cleanly sorted with zero alphabet ceiling.
- **Topic-aware smart Top-N ranking (`--topic "..." --top 6`)**: dynamically scores presets by `group`, `tags`, `label`, and `summary` with a per-group diversity cap (`max_per_group`) so end users always see the 6 most relevant options first instead of an overwhelming wall of cards.
- **Full-library browse mode (`--include-all`)**: adds a one-click `★ Top N` / `Full Library` switcher, interactive category filter pills (`All` + custom groups), and compact pagination (`page_size`) inside the self-contained HTML widget.
- **One-command incremental library CLI (`scripts/add_option.py`)**: ingest new presets from either remote image URLs (such as GitHub open-source previews) or local files, auto center-crop to match `aspect_ratio`, assign the next sequential numeric ID (`01..99, 100+`), and append to `manifest.json`.

### Changed
- Upgraded `templates/gallery_shell.html` with category filtering, pagination, and zero-CDN offline CSS layout resilience.
- Updated `examples/manifest.example.json` and `examples/presets/` to use clean `01–06` numeric IDs and `group` categories.

## [1.0.0] - 2026-12-29

### Added
- Initial release of `visual-choice-gallery`: self-contained base64 HTML gallery builder (`scripts/build_gallery.py`), responsive grid + click-to-zoom shell (`templates/gallery_shell.html`), `SKILL.md` for AI agents, and bilingual documentation (`README.md` / `README_CN.md`).
