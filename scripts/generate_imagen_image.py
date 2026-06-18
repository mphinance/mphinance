#!/usr/bin/env python3
"""
generate_imagen_image.py — Generate illustrative images via Google Imagen.

Use for: hero banners, carousel slides, and any non-data illustrative image
where the matplotlib/Bloomberg infographic style would be the wrong fit. For
data charts, keep using generate_infographic.py at repo root.

PORTED FROM: @claudiafaith's "I Made 5 Carousel Images for Substack in 10
Minutes" (2026-02-04) — https://levelupwithai.substack.com/p/i-made-5-carousel-images-for-substack
Her script lives in her post verbatim. This is a near-direct port with mph's
secrets.env convention swapped in (Claudia uses a per-folder .env).

SETUP:
    pip install --user --break-system-packages google-genai
    Add GEMINI_API_KEY=... to secrets.env at repo root

USAGE:
    python3 scripts/generate_imagen_image.py "<prompt>" "<output-path>" [aspect]

    Aspect ratios accepted by Imagen 4 Ultra:
      "1:1"   — square (carousel slides, social posts)
      "16:9"  — landscape (Substack hero banners)
      "9:16"  — portrait (Instagram Reels, Stories)
      "4:3"   — classic landscape
      "3:4"   — classic portrait

EXAMPLES:
    python3 scripts/generate_imagen_image.py \\
      "Hand-drawn sketch on lined notebook paper. Stick figure at laptop." \\
      "docs/articles/my-post/hero.png" "16:9"
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def load_api_key() -> str | None:
    """Read GEMINI_API_KEY from environment, then secrets.env at repo root."""
    if k := os.environ.get("GEMINI_API_KEY"):
        return k
    env_path = REPO / "secrets.env"
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if line.startswith("GEMINI_API_KEY="):
                return line.split("=", 1)[1].strip('"').strip("'")
    return None


def generate_image(prompt: str, output_path: str, aspect_ratio: str = "1:1") -> str:
    try:
        from google import genai
    except ImportError:
        sys.exit("ERR: google-genai not installed. Run: pip install --user --break-system-packages google-genai")

    api_key = load_api_key()
    if not api_key:
        sys.exit("ERR: GEMINI_API_KEY not set in env or secrets.env")

    client = genai.Client(api_key=api_key)
    print(f"Generating image: {output_path} ({aspect_ratio})...")
    response = client.models.generate_images(
        model="imagen-4.0-ultra-generate-001",
        prompt=prompt,
        config={"number_of_images": 1, "aspect_ratio": aspect_ratio},
    )
    for img in response.generated_images:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "wb") as f:
            f.write(img.image.image_bytes)
        print(f"OK: {output_path}")
        return output_path
    sys.exit("ERR: no image generated")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit('Usage: python3 generate_imagen_image.py "<prompt>" "<output-path>" [aspect-ratio]')
    aspect = sys.argv[3] if len(sys.argv) > 3 else "1:1"
    generate_image(sys.argv[1], sys.argv[2], aspect)
