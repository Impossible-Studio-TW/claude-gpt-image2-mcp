# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.1] - 2026-04-29

### Changed
- Default save directory changed to `~/Pictures/gpt-image2/` for better cross-user portability and consistency between English and Chinese READMEs.
- Aligned `server.py`, `README.md`, and `README.zh.md` on the same default path.

## [0.1.0] - 2026-04-29

### Added

- Initial public release.
- MCP tool `gpt_image_generate(prompt, size, quality, save_to, model)` — text → image, returns absolute path to saved PNG.
- MCP tool `gpt_image_edit(prompt, image_paths, mask_path, size, quality, save_to, model)` — 1–5 reference images + optional mask → image, for character / style / scene fusion.
- Slash skills `/gpt-image` and `/gpt-image-edit` with Chinese / English keyword routing.
- Default model `gpt-image-2` (released 2026-04-21); seamless fallback to `gpt-image-1` via `model="gpt-image-1"` for accounts without organization verification.
- Auto-resize on input: oversize references (>4 MB or >1024 px) are converted to a temp 1024 px PNG before upload, avoiding 413 / timeout failures.
- Disk-first save behaviour: image lands on disk before the MCP response returns, so high-quality jobs that exceed the 60 s MCP timeout still produce a usable file.
- `.env`-based key loading (`OPENAI_API_KEY`) — works for macOS GUI Claude, which doesn't inherit shell env.
- Default save folder configurable via `DEFAULT_SAVE_DIR` in `server.py` or per-call `save_to`.
- Cowork plugin manifest (`.claude-plugin/plugin.json`) and `.mcp.json` server registration.
