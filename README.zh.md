# gpt-image2-mcp

Generate and edit images in Claude desktop using OpenAI's `gpt-image-2` (released 2026-04-21) and `gpt-image-1` (fallback). Self-bootstrapping Python MCP server with auto-resize of oversize input images.

## What you get

- `mcp__gpt-image2__gpt_image_generate(prompt, model, size, quality, save_to)` — text → image
- `mcp__gpt-image2__gpt_image_edit(prompt, image_paths, mask_path, model, size, quality, save_to)` — text + 1+ reference images → image
- `/gpt-image` slash skill — quick text-to-image
- `/gpt-image-edit` slash skill — quick edit / multi-reference generate

Default model: `gpt-image-2` (newest, requires OpenAI organization verification). Override per call with `model="gpt-image-1"` to bypass verification.

## Why this plugin?

`gpt-image-2` excels at:

- **Dense text rendering** (small text, multilingual, infographics, posters with text) — its real differentiator vs Imagen / Midjourney / Flux
- **Photorealism** with quality-first architecture
- **Product photography** with accurate text on labels, logos, packaging

If you're building IG content, marketing visuals, or anything with text-in-image, this is the model that finally renders Chinese / mixed-script text correctly.

## Prerequisites

1. **Python 3.10+** — `python3 --version`. macOS: `brew install python@3.12`
2. **OpenAI API key with billing**
   - Sign up at https://platform.openai.com
   - Create a key at https://platform.openai.com/api-keys
   - Add a payment method
3. **(For gpt-image-2 only)** Organization verification at https://platform.openai.com/settings/organization/general — Persona ID + selfie verification, takes ~5 min + up to 1-2 days for review propagation. **Without verification you can still use `gpt-image-1` (older, no text rendering).**

## Install

1. **Cowork**: install the `.plugin` file via Cowork's plugin UI
2. **Manual**: drop the folder under your plugin directory and ensure `claude_desktop_config.json` registers it
3. Set up your API key:

```bash
cd <plugin-dir>
cp .env.example .env
# Edit .env with your real key
echo 'OPENAI_API_KEY=sk-proj-YOUR_KEY' > .env
chmod 600 .env
```

4. Restart Claude.app fully (Cmd+Q, reopen)
5. First MCP call will auto-bootstrap a Python venv inside the plugin folder (~30s delay). Subsequent calls are instant.

## API key & .env handling

The plugin reads `OPENAI_API_KEY` from a `.env` file inside the plugin directory. This is more reliable than shell environment variables because GUI apps on macOS don't inherit shell env. The `.env` file is in `.gitignore` and should never be committed or shared.

## Usage examples

In Claude:

```
用 GPT2 高品質生一張 IG 直幅，內容是「週末市集 — 信義區大坪林」配一杯咖啡與晨光
```

```
/gpt-image 一張極簡海報，黑底白字，文字內容：「保持好奇」（Stay Curious）
```

```
/gpt-image-edit 把這張圖的背景換成沙灘 ~/Pictures/portrait.png
```

```
餵這兩張參考圖 [path1] [path2]，幫我生女主角在咖啡廳的生活照
```

## Pricing reference

| Quality | 1024×1024 | Notes |
|---|---|---|
| low | ~$0.006 | Drafts, fast iteration |
| medium | ~$0.04 | Default-quality production |
| high | ~$0.165 | Best detail / text fidelity |
| auto | varies | Model picks based on prompt complexity |

Edit operations add input image tokens; expect ~$0.02-0.05 extra at low quality. Vision input is processed at high fidelity by default.

## Known caveats

- **First call delay**: ~30s on first run (venv bootstrap). Subsequent calls instant.
- **MCP timeout at 60s**: high-quality generations can take 60-120s. The MCP layer will time out but the image still saves to disk; check `~/Pictures/gpt-image2/` or your custom `save_to`.
- **Multi-image character lock**: gpt-image-1 multi-image is weak fusion — useful for style/composition cues but not strict identity preservation. gpt-image-2 (post-verification) handles this much better. For real character lock, dedicated tools (Dreamina character lock, Midjourney character ref, Flux PuLID, custom LoRAs) outperform.
- **Content policy**: OpenAI rejects prompts featuring real celebrities, copyrighted characters, explicit content, or violence.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Tool not appearing | Plugin not loaded | Restart Claude.app fully (Cmd+Q, reopen) |
| `[Error: AuthenticationError]` | API key missing/invalid | Check `.env` has `OPENAI_API_KEY=sk-proj-...` |
| `[Error: PermissionDeniedError ... organization must be verified]` | gpt-image-2 needs verify | Verify at platform.openai.com OR pass `model="gpt-image-1"` |
| `[Error: RateLimitError]` | Hit OpenAI quota | Wait or upgrade plan |
| `[Error: BadRequestError]` | Prompt violates policy | Rephrase; avoid celebrities/copyright/violence |
| First call hangs ~30s | venv bootstrap | Wait, retry — only happens once |
| Can't find Python 3.10+ | Old Python only | `brew install python@3.12` |

## Files

```
gpt-image2-mcp/
├── .claude-plugin/plugin.json    # Plugin manifest
├── .mcp.json                     # MCP server registration
├── run.sh                        # Self-bootstrapping launcher
├── server.py                     # MCP server (Python, OpenAI SDK)
├── requirements.txt              # mcp, openai, python-dotenv, Pillow
├── .env.example                  # Template — copy to .env
├── README.md                     # This file
├── LICENSE                       # MIT
└── skills/
    ├── gpt-image/SKILL.md        # /gpt-image trigger
    └── gpt-image-edit/SKILL.md   # /gpt-image-edit trigger
```

## License

MIT — see LICENSE.

## Author

Icy / ImPOSSIBLE Studio
