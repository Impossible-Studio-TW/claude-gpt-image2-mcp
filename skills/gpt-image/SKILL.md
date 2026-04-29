---
name: gpt-image
description: Generate images from text using OpenAI's gpt-image-2 (or gpt-image-1 fallback). Triggers when the user types "/gpt-image", says "用 GPT 生圖 / 畫一張", "生圖", "GPT2 / GPT1 畫", "/gpt-image-2 ...", or describes an image they want generated. gpt-image-2 strengths: dense text rendering (great for IG covers, posters with text), photorealism, product photography with accurate text on labels. Default model gpt-image-2 requires OpenAI org verification; falls back to gpt-image-1 (no verification needed) on permission errors.
---

# /gpt-image — generate images with OpenAI gpt-image-2 / gpt-image-1

When the user wants Claude to generate an image, call `mcp__gpt-image2__gpt_image_generate`.

## Invocation patterns

- `/gpt-image 一個橘貓在月球上` → call with that prompt
- "幫我生一張 IG 直幅封面，內容是 X" → call with `size="1024x1536"`
- "用 GPT2 畫 X" → `model="gpt-image-2"`
- "用 GPT1 / 1 代 / 便宜的 畫 X" → `model="gpt-image-1"`
- "高品質 / 漂亮 / 精緻" → `quality="high"`
- "草稿 / 便宜" → `quality="low"`

## Parameters cheat sheet

| Arg | Default | Options |
|---|---|---|
| `prompt` | (required) | English works best; Chinese OK; include text content verbatim if you want text rendered |
| `model` | `gpt-image-2` | `gpt-image-2` (newest, needs org verify), `gpt-image-1` (fallback, no verify) |
| `size` | `1024x1024` | `1024x1024` square / `1024x1536` portrait / `1536x1024` landscape; gpt-image-2 supports custom multiples of 16 up to 3840 |
| `quality` | `auto` | `low` (~$0.006), `medium` (~$0.04), `high` (~$0.165), `auto` (model picks) |
| `save_to` | (auto) | Absolute path; defaults to `~/Pictures/gpt-image2/` or workspace folder |

## Asking the user before defaulting (cost-sensitive)

If the user does NOT specify `model` / `size` / `quality`, **ask first** with options before calling — the price difference between low and high is ~28×. Suggested format:

```
要哪一組？
(A) 草稿 — gpt-image-1 + low + 方形 — ~$0.006
(B) 標準 — gpt-image-1 + medium + 方形 — ~$0.04
(C) 最強 — gpt-image-2 + high + 直幅 — ~$0.165 (requires org verify)
```

Skip asking if user said "draft / 隨便 / 測試" → use cheapest defaults.

## Returning results

Tool returns the absolute path to the saved PNG. Display that path to the user. If you can attach files, attach the PNG. If the response starts with `[`, it's an error — explain in plain language and suggest a fix (often: install missing deps, set OPENAI_API_KEY in .env, or org verify).

## Common errors

| Error | Cause | Fix |
|---|---|---|
| `[Error: PermissionDeniedError 403 ... organization must be verified]` | gpt-image-2 needs org verify | Verify at https://platform.openai.com/settings/organization/general OR use `model="gpt-image-1"` |
| `[Error: AuthenticationError]` | API key missing or invalid | Check `.env` in plugin dir has `OPENAI_API_KEY=...` |
| `[Error: RateLimitError]` | Hit OpenAI quota | Wait, or use a different account |
| `[Error: BadRequestError]` | Prompt violates content policy | Rephrase; no celebrities/copyrighted characters/violence |
| MCP timeout (60s) | High quality + large size takes 60-90s | Image still saves to disk — read from `save_to` location |

## Tips for good prompts

- **Be specific**: subject, action, environment, lighting, mood, framing, style
- **For text rendering** (gpt-image-2 specialty): put the text content in quotes verbatim, e.g. `... a poster with the text "週末特賣 — 全店 5 折"`
- **For consistency**: identity preservation across prompts is weak in pure generate mode; use `gpt_image_edit` with reference images for character work
