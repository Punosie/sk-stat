"""Regenerate the SK Stat raster icon set from the logo SVGs.

Setup (not an app runtime dependency; do not add to requirements):
    pip install resvg-py pillow
Run from the repo root in any venv:
    python app/tools/make_icons.py

Inputs : static/logo.svg (full mascot), static/icons/logo-16.svg (simplified for 16 px)
Outputs: static/icons/favicon.ico, favicon-32.png, apple-touch-icon.png,
         icon-192.png, icon-512.png (maskable), static/og-image.png
"""
from __future__ import annotations

import io
import re
from pathlib import Path

import resvg_py
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "static"
ICONS = STATIC / "icons"

BG = (0xF5, 0xF4, 0xEE)
FOREST = (0x14, 0x53, 0x2D)
TILE = (0x1C, 0x6E, 0x3B)      # mid of the squircle gradient (#238a49 -> #14532d)
LIME = (0xB6, 0xF2, 0x4A)
GREEN = (0x23, 0x8A, 0x49)
CREAM = (0xFD, 0xFB, 0xE8)

LOGO = (STATIC / "logo.svg").read_text(encoding="utf-8")
LOGO16 = (ICONS / "logo-16.svg").read_text(encoding="utf-8")
# Mascot without its squircle tile (for full-bleed / maskable backgrounds)
MASCOT = re.sub(r'<rect width="64" height="64" rx="18" fill="url\(#t\)"/>', "", LOGO, count=1)
assert MASCOT != LOGO, "squircle rect not found in logo.svg"


def raster(svg: str, size: int) -> Image.Image:
    b = resvg_py.svg_to_bytes(svg_string=svg, width=size, height=size)
    return Image.open(io.BytesIO(bytes(b))).convert("RGBA")


def full_bleed(size: int, scale: float) -> Image.Image:
    """Opaque solid tile with the mascot scaled into the central `scale` zone."""
    base = Image.new("RGBA", (size, size), TILE + (255,))
    m = int(round(size * scale))
    mascot = raster(MASCOT, m)
    off = (size - m) // 2
    base.alpha_composite(mascot, (off, off))
    return base.convert("RGB")


def font(names, size):
    for nm in names:
        for d in ("C:/Windows/Fonts/", "/usr/share/fonts/truetype/dejavu/", ""):
            try:
                return ImageFont.truetype(d + nm, size)
            except OSError:
                pass
    return ImageFont.load_default()


def og_card(path: Path) -> None:
    W, H = 1200, 630
    img = Image.new("RGBA", (W, H), BG + (255,))
    blobs = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(blobs)
    bd.ellipse((820, -220, 1360, 320), fill=LIME + (70,))
    bd.ellipse((900, 330, 1300, 730), fill=GREEN + (40,))
    img = Image.alpha_composite(img, blobs)
    logo = raster(LOGO, 300)
    img.alpha_composite(logo, (70, 165))
    img = img.convert("RGB")
    dr = ImageDraw.Draw(img)
    bold = ["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]
    semi = ["seguisb.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]
    dr.text((410, 90), "SK Stat", font=font(bold, 150), fill=FOREST)
    tag = font(semi, 38)
    y = 290
    for ln in ("Free statistics for agricultural research —",
               "ANOVA, C.D., Tukey, breeding & graphs"):
        dr.text((414, y), ln, font=tag, fill=(0x2B, 0x3A, 0x2F))
        y += 54
    uf = font(semi, 34)
    txt = "sk-stat.vercel.app"
    tw = dr.textlength(txt, font=uf)
    dr.rounded_rectangle((414, 440, 414 + tw + 76, 508), 34, fill=FOREST)
    dr.ellipse((414 + 24, 440 + 27, 414 + 38, 440 + 41), fill=LIME)
    dr.text((414 + 52, 440 + 10), txt, font=uf, fill=CREAM)
    img.save(path, optimize=True)


def main() -> None:
    ICONS.mkdir(parents=True, exist_ok=True)
    i16, i32, i48 = raster(LOGO16, 16), raster(LOGO, 32), raster(LOGO, 48)
    i48.save(ICONS / "favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48)],
             append_images=[i16, i32])
    i32.save(ICONS / "favicon-32.png", optimize=True)
    full_bleed(180, 0.84).save(ICONS / "apple-touch-icon.png", optimize=True)
    for s in (192, 512):
        full_bleed(s, 0.8).save(ICONS / f"icon-{s}.png", optimize=True)
    og_card(STATIC / "og-image.png")


if __name__ == "__main__":
    main()
