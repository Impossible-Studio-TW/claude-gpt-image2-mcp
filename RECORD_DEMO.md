# Demo Recording SOP

A short how-to for recording the README demo GIF. Goal: a 30 s clip that shows `/gpt-image` rendering Chinese poster text, then `/gpt-image-edit` fusing two reference photos.

## Tools needed

- macOS **Cmd+Shift+5** — built-in screen recorder, "Record Selected Portion" mode.
- **ffmpeg** for converting `.mov` → `.gif`: `brew install ffmpeg`
- Or, no-CLI option: drag the `.mov` into <https://ezgif.com/video-to-gif>.

## Pre-flight checklist

1. New Cowork conversation (no chat history visible — keeps the GIF clean).
2. Window sized to roughly 1280×800 so the recorded crop is manageable.
3. Light background, no notification banners (toggle Do Not Disturb in Control Center).
4. Two reference images ready on the Desktop, e.g. `~/Desktop/ref-girl.jpg` and `~/Desktop/ref-cafe.jpg`.
5. `OPENAI_API_KEY` already set up in the plugin's `.env`, plugin restarted, one warm-up call already done so the venv-bootstrap delay doesn't show in the recording.

## Script

### Demo 1 (15 s) — Chinese poster text

1. Cmd+Shift+5 → "Record Selected Portion" → drag the box around the Cowork chat area.
2. Click **Record**.
3. In Cowork, type and send:
   > /gpt-image 一張極簡海報，黑底白字「保持好奇」
4. Wait for the image to render. Once it appears, hold for ~2 s so viewers can read the text.
5. Stop recording (Cmd+Ctrl+Esc).

This is the headline demo — the Chinese characters need to land cleanly. If they're garbled, regenerate before stopping.

### Demo 2 (15 s) — Multi-reference edit

1. Start a fresh recording.
2. Drag both reference images into the Cowork composer (`ref-girl.jpg` first, then `ref-cafe.jpg`).
3. Type and send:
   > 用這兩張生女主角在咖啡廳的照片
4. Wait for the result. Hold for ~2 s. Stop recording.

## Convert `.mov` → `.gif`

```bash
# 720 px wide, 10 fps, infinite loop — usually lands at <2 MB
ffmpeg -i demo.mov -vf "fps=10,scale=720:-1:flags=lanczos" -loop 0 demo.gif
```

If the GIF is too big for GitHub (>10 MB hard limit, soft target <5 MB), drop fps to 8 or scale to 600.

For image-heavy demos you may want a higher-fidelity GIF. Try:

```bash
# Two-pass with palette = sharper colours, slightly bigger file
ffmpeg -i demo.mov -vf "fps=10,scale=720:-1:flags=lanczos,palettegen" palette.png
ffmpeg -i demo.mov -i palette.png -lavfi "fps=10,scale=720:-1:flags=lanczos[x];[x][1:v]paletteuse" -loop 0 demo.gif
```

## Add to README

Replace the `Demo coming soon` block with:

```markdown
## Demo

![Demo](./demo.gif)
```

Commit `demo.gif` to the repo and push. The GIF will render in the README on GitHub.

## Optional: combine the two clips

```bash
ffmpeg -f concat -safe 0 -i <(printf "file '%s'\n" demo1.mov demo2.mov) -c copy combined.mov
ffmpeg -i combined.mov -vf "fps=10,scale=720:-1:flags=lanczos" -loop 0 demo.gif
```
