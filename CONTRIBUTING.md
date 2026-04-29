# Contributing

Thanks for the interest! This is a personal project shared as-is. Maintenance is best-effort, but issues and PRs are welcome.

## Reporting bugs

Open an [issue](https://github.com/Impossible-Studio-TW/claude-gpt-image2-mcp/issues) with:

- What you ran (prompt + slash command, with reference image sizes if relevant)
- The full output / error message — and whether a file landed in the save folder anyway
- macOS version, Python version (`python3 --version`)
- The model you called (`gpt-image-2` or `gpt-image-1`) and whether your OpenAI org is verified
- A scrubbed copy of `.env` line shape (e.g. `OPENAI_API_KEY=sk-proj-...`) — **do not paste your real key**

If your reference image is suspect, please attach a redacted sample so I can reproduce the auto-resize path.

## Suggesting features

Open an issue first so we can sanity-check scope. Things that fit: better quality heuristics, additional model fallbacks (gpt-image-3 when it ships), refined Chinese / English keyword routing, batch generation, mask helpers, more `save_to` ergonomics. Things that probably don't fit: bypassing OpenAI content policy, adding image hosts that aren't `save_to=...`, alternative non-OpenAI backends (those should be their own MCP).

## Pull-request process

1. Fork the repo.
2. Branch off `main`: `git checkout -b feat/your-thing` (or `fix/...`, `docs/...`).
3. Keep changes focused — one logical change per PR.
4. Update `README.md`, `CHANGELOG.md`, and any affected slash-skill docs in the same PR.
5. Open the PR against `main`. CI is minimal, so describe how you tested locally — include the prompt, image sizes, model, and a sample output path.

## Code style

Python: Black-ish, 4-space indent, type hints on new public functions. Keep `server.py` import-light (it loads on every MCP cold-start). Don't add dependencies that aren't strictly needed — every new wheel slows the venv bootstrap.

## A note on scope

This is a personal project shared as-is. I'll review PRs when I can, but I can't promise turnaround time and I will close PRs that expand scope beyond the gpt-image-2-in-Claude use case. If you want a heavier fork, please go ahead — that's exactly what MIT is for.
