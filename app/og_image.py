"""Share-preview images (Open Graph, 1200 x 630) drawn per page, so a link to /analyses/rbd in WhatsApp, LinkedIn or
X shows that page's own title instead of one picture for the whole site. Drawn with Pillow in the site's own fonts and
colours, then cached in memory and by the CDN."""
from __future__ import annotations

import io
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
PAGE = (238, 243, 240)       # --bg
INK = (19, 37, 29)           # --ink
CANOPY = (13, 59, 42)        # --canopy
ON_CANOPY = (197, 217, 206)
MUTED = (81, 98, 90)
# plot colours, pale straw to deep green, as in the field plan on the home page
PLOTS = [(246, 236, 190), (206, 220, 160), (166, 205, 130), (114, 178, 111), (62, 150, 92), (38, 117, 72), (14, 84, 52)]
FIELD = [[2, 0, 3, 1, 4, 2, 5, 6], [4, 3, 6, 2, 1, 5, 0, 3], [1, 2, 4, 6, 0, 3, 2, 5]]

DISPLAY = (760, 90)        # Anek Latin axes
ROOT = Path(__file__).parent / "static"


def _font(name: str, size: int, *axes: float) -> ImageFont.FreeTypeFont:
    """axes: weight for Source Sans 3; weight and width for Anek Latin, in the order the font file lists them."""
    f = ImageFont.truetype(str(ROOT / "fonts" / name), size)
    f.set_variation_by_axes(list(axes))
    return f


def _wrap(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, width: int) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if draw.textlength(trial, font=font) <= width or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def _fit_title(draw: ImageDraw.ImageDraw, title: str, width: int) -> tuple[ImageFont.FreeTypeFont, list[str]]:
    """The largest size at which the title fits in three lines (shortened with an ellipsis as a last resort)."""
    for size in (92, 82, 74, 66, 58):
        font = _font("AnekLatin.woff2", size, *DISPLAY)
        lines = _wrap(draw, title, font, width)
        if len(lines) <= 3:
            return font, lines
    lines = lines[:3]
    while draw.textlength(lines[2] + "…", font=font) > width and " " in lines[2]:
        lines[2] = lines[2].rsplit(" ", 1)[0]
    lines[2] += "…"
    return font, lines


@lru_cache(maxsize=256)
def render(title: str, kicker: str) -> bytes:
    img = Image.new("RGB", (W, H), PAGE)
    d = ImageDraw.Draw(img)
    # top bar with the brand, as on the site
    d.rectangle([0, 0, W, 104], fill=CANOPY)
    logo = Image.open(ROOT / "icons" / "icon-192.png").convert("RGBA").resize((60, 60), Image.LANCZOS)
    img.paste(logo, (64, 22), logo)
    d.text((142, 52), "SK Stat", font=_font("AnekLatin.woff2", 42, *DISPLAY), fill=(255, 255, 255), anchor="lm")
    d.text((W - 64, 52), kicker, font=_font("SourceSans3.woff2", 28, 600), fill=ON_CANOPY, anchor="rm")
    # title
    font, lines = _fit_title(d, title, W - 128)
    lh = int(font.size * 1.04)
    ty = 104 + (326 - len(lines) * lh) // 2
    for i, line in enumerate(lines):
        d.text((64, ty + i * lh), line, font=font, fill=INK)
    # a strip of field plots, then the address
    pw, ph, gap = 60, 34, 6
    for r, row in enumerate(FIELD):
        for c, k in enumerate(row):
            x, y = W - 64 - (len(row) - c) * (pw + gap) + gap, 452 + r * (ph + gap)
            d.rounded_rectangle([x, y, x + pw, y + ph], radius=3, fill=PLOTS[k])
    d.text((64, 478), "Free statistics for agricultural research", font=_font("SourceSans3.woff2", 30, 400), fill=MUTED)
    d.text((64, 520), "sk-stat.vercel.app", font=_font("SourceSans3.woff2", 30, 600), fill=INK)

    out = io.BytesIO()
    img.save(out, "PNG", optimize=True)
    return out.getvalue()
