#!/usr/bin/env python3
"""GPT Image 2 MCP — wraps OpenAI's gpt-image-2 (released 2026-04-21).

Two tools:
- gpt_image_generate: text → image, saved to disk, returns path
- gpt_image_edit: text + 1+ reference images (+ optional mask) → edited image, saved

API key is loaded from .env file in the plugin directory (so it doesn't have
to live in shell config or be passed via launchd env).
"""
import base64
import os
import tempfile
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from openai import OpenAI

# Load .env from plugin directory (next to this file).
PLUGIN_DIR = Path(__file__).resolve().parent
load_dotenv(PLUGIN_DIR / ".env")

mcp = FastMCP("gpt-image2")

# Default save location — user's workspace AI image folder.
DEFAULT_SAVE_DIR = Path.home() / "Desktop" / "小樹與我" / "小樹做的東西" / "AI 生圖"
DEFAULT_SAVE_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_MODEL = "gpt-image-2"

# OpenAI image edit input limits — auto-resize beyond these for fast/safe upload.
MAX_EDGE_PX = 1024
MAX_FILE_MB = 4


def _client() -> OpenAI:
    """Initialize OpenAI client. Raises if API key is missing."""
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError(
            "OPENAI_API_KEY not found. Make sure .env file exists in plugin directory "
            f"({PLUGIN_DIR}) with OPENAI_API_KEY=sk-proj-..."
        )
    return OpenAI(api_key=key)


def _save_image(b64_data: str, save_to: str | None, size: str, suffix: str = "") -> str:
    """Decode base64 image and save to disk. Returns absolute path."""
    img_bytes = base64.b64decode(b64_data)

    if save_to:
        path = Path(save_to).expanduser().absolute()
        path.parent.mkdir(parents=True, exist_ok=True)
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        tag = f"_{suffix}" if suffix else ""
        path = DEFAULT_SAVE_DIR / f"gpt-image2_{timestamp}{tag}_{size}.png"

    with open(path, "wb") as f:
        f.write(img_bytes)

    return str(path)


def _prepare_image(path: Path) -> tuple[Path, bool]:
    """If image is too big, resize to a temp PNG. Returns (path_to_use, is_temp)."""
    from PIL import Image

    size_mb = path.stat().st_size / (1024 * 1024)
    needs_resize_size = size_mb > MAX_FILE_MB

    needs_resize_dim = False
    with Image.open(path) as img:
        w, h = img.size
        if max(w, h) > MAX_EDGE_PX:
            needs_resize_dim = True

    if not (needs_resize_size or needs_resize_dim):
        return path, False

    img = Image.open(path)
    if img.mode == "P":
        img = img.convert("RGBA")
    img.thumbnail((MAX_EDGE_PX, MAX_EDGE_PX), Image.LANCZOS)

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".png", prefix="gpt_img_in_")
    img.save(tmp.name, "PNG", optimize=True)
    img.close()

    return Path(tmp.name), True


@mcp.tool()
def gpt_image_generate(
    prompt: str,
    size: str = "1024x1024",
    quality: str = "auto",
    save_to: str | None = None,
    model: str = DEFAULT_MODEL,
) -> str:
    """Generate an image with OpenAI's gpt-image-2 (or gpt-image-1) and save to disk.

    Strong points of gpt-image-2: dense text rendering (great for IG covers,
    infographics, posters with text), photorealism, product photography with
    accurate text on labels and packaging.

    Args:
        prompt: Description of the image to generate. Be specific about style,
                composition, lighting, mood. Include text content verbatim if
                you want text rendered (gpt-image-2 is excellent at text).
        size: Image dimensions. Common options:
              - "1024x1024" (square, IG post default)
              - "1024x1536" (portrait, IG story / vertical poster)
              - "1536x1024" (landscape, banner / cover)
              Custom sizes allowed if both edges are multiples of 16,
              max edge 3840px, aspect ratio up to 3:1.
        quality: One of "low", "medium", "high", "auto".
                 - low ≈ $0.006/img (fast, drafts)
                 - medium ≈ $0.04/img (default-quality production)
                 - high ≈ $0.165/img (best detail/text fidelity)
                 - auto = let model pick based on prompt complexity
        save_to: Optional absolute path to save the PNG. If None, saves to
                 ~/Desktop/小樹與我/小樹做的東西/AI 生圖/gpt-image2_<timestamp>.png
        model: OpenAI image model name. Default "gpt-image-2" (best quality,
               great text rendering, requires org verification). Fallback:
               "gpt-image-1" (older but no org verification needed). Could
               also try "dall-e-3" if available.

    Returns:
        Absolute path to the saved PNG on success, or "[Error: ...]" message.
    """
    try:
        client = _client()
        result = client.images.generate(
            model=model,
            prompt=prompt,
            size=size,
            quality=quality,
            n=1,
        )
    except Exception as e:
        return f"[Error: {type(e).__name__}: {e}]"

    if not result.data or not result.data[0].b64_json:
        return "[Error: API returned no image data]"

    try:
        path = _save_image(result.data[0].b64_json, save_to, size)
    except Exception as e:
        return f"[Error saving image: {type(e).__name__}: {e}]"

    return path


@mcp.tool()
def gpt_image_edit(
    prompt: str,
    image_paths: list[str],
    mask_path: str | None = None,
    size: str = "1024x1024",
    quality: str = "auto",
    save_to: str | None = None,
    model: str = DEFAULT_MODEL,
) -> str:
    """Edit / transform with 1+ reference images.

    Single image: in-place edits, restyling, scene change.
    Multiple images: character-lock / multi-reference style transfer.
    gpt-image-2 handles multi-image best (true character preservation).
    gpt-image-1 multi-image is weak fusion only — useful for style cues
    but not strict identity preservation.

    Big input images (>4MB or longest edge >1024px) are auto-resized to
    a temp PNG before upload to fit OpenAI's input limits.

    Args:
        prompt: Instruction (e.g. "a lifestyle photo of this woman at a
                Tokyo cafe, golden hour, candid, photorealistic"). Be
                specific about scene, lighting, mood, framing.
        image_paths: List of 1+ image paths (absolute or relative). For
                     character-lock pass 2-5 reference images.
        mask_path: Optional PNG mask. Transparent areas edited; opaque
                   preserved. Only meaningful for single-image edits.
        size: Output dimensions. See gpt_image_generate docstring.
        quality: low / medium / high / auto.
        save_to: Optional absolute save path. Defaults to AI 生圖 folder.
        model: gpt-image-2 (best, needs verify) or gpt-image-1 (fallback).

    Returns:
        Absolute path to saved edited PNG, or "[Error: ...]" message.
    """
    if not image_paths:
        return "[Error: image_paths must contain at least one path]"

    # Resolve & prepare each image (resize if needed).
    prepared: list[tuple[Path, bool]] = []
    try:
        for p in image_paths:
            path_obj = Path(p).expanduser().absolute()
            if not path_obj.exists():
                return f"[Error: image not found at {path_obj}]"
            prepared.append(_prepare_image(path_obj))
    except Exception as e:
        return f"[Error preparing images: {type(e).__name__}: {e}]"

    file_handles: list = []
    mask_handle = None
    result = None
    try:
        for path, _is_temp in prepared:
            file_handles.append(open(path, "rb"))

        client = _client()
        kwargs: dict = {
            "model": model,
            "image": file_handles if len(file_handles) > 1 else file_handles[0],
            "prompt": prompt,
            "size": size,
            "quality": quality,
            "n": 1,
        }
        if mask_path:
            mask_obj = Path(mask_path).expanduser().absolute()
            if not mask_obj.exists():
                return f"[Error: mask not found at {mask_obj}]"
            mask_handle = open(mask_obj, "rb")
            kwargs["mask"] = mask_handle

        result = client.images.edit(**kwargs)
    except Exception as e:
        return f"[Error: {type(e).__name__}: {e}]"
    finally:
        for f in file_handles:
            try:
                f.close()
            except Exception:
                pass
        if mask_handle:
            try:
                mask_handle.close()
            except Exception:
                pass
        for path, is_temp in prepared:
            if is_temp:
                try:
                    path.unlink(missing_ok=True)
                except Exception:
                    pass

    if not result or not result.data or not result.data[0].b64_json:
        return "[Error: API returned no image data]"

    try:
        path = _save_image(result.data[0].b64_json, save_to, size, suffix="edit")
    except Exception as e:
        return f"[Error saving image: {type(e).__name__}: {e}]"

    return path


if __name__ == "__main__":
    mcp.run()
