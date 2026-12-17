"""Share-preview images (Open Graph, 1200 x 630) drawn per page, so a link to /analyses/rbd in WhatsApp, LinkedIn or
X shows that page's own title instead of one picture for the whole site. Drawn with Pillow in the site's own fonts and
colours, then cached in memory and by the CDN."""
from __future__ import annotations

import io
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
BG = (253, 251, 232)         # --bg
INK = (20, 38, 27)           # --ink
DEEP = (20, 83, 45)          # sticker outline / shadow (#14532d)
PRIMARY = (29, 122, 63)      # --primary
LIME = (182, 242, 74)        # sprout lime
MUTED = (86, 104, 92)
CARD = (255, 255, 255)
SOFT = (225, 241, 222)       # --primary-soft

ROOT = Path(__file__).parent / "static"


def _font(name: str, size: int, weight: str) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(ROOT / "fonts" / name), size)
    f.set_variation_by_name(weight)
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
    for size in (76, 68, 62, 56, 50):
        font = _font("SpaceGrotesk.woff2", size, b"Bold")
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
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # faint field grid, as on the site background
    for x in range(0, W, 40):
        d.line([(x, 0), (x, H)], fill=(244, 241, 214), width=1)
    for y in range(0, H, 40):
        d.line([(0, y), (W, y)], fill=(244, 241, 214), width=1)

    # sticker card: deep-green outline with a hard offset shadow
    x0, y0, x1, y1 = 56, 52, W - 64, H - 70
    d.rounded_rectangle([x0 + 10, y0 + 10, x1 + 10, y1 + 10], radius=28, fill=DEEP)
    d.rounded_rectangle([x0, y0, x1, y1], radius=28, fill=CARD, outline=DEEP, width=4)

    # brand row
    logo = Image.open(ROOT / "icons" / "icon-192.png").convert("RGBA").resize((64, 64), Image.LANCZOS)
    img.paste(logo, (x0 + 44, y0 + 40), logo)
    d.text((x0 + 124, y0 + 50), "SK Stat", font=_font("SpaceGrotesk.woff2", 38, b"Bold"), fill=INK)
    kick_font = _font("InterVariable.woff2", 22, b"Bold")
    kick = kicker.upper()
    kw = d.textlength(kick, font=kick_font)
    d.rounded_rectangle([x1 - 44 - kw - 36, y0 + 46, x1 - 44, y0 + 98], radius=26, fill=SOFT, outline=DEEP, width=2)
    d.text((x1 - 44 - kw - 18, y0 + 59), kick, font=kick_font, fill=PRIMARY)

    # title
    font, lines = _fit_title(d, title, x1 - x0 - 88)
    lh = int(font.size * 1.14)
    ty = y0 + 140 + (3 - len(lines)) * lh // 2
    for i, line in enumerate(lines):
        d.text((x0 + 44, ty + i * lh), line, font=font, fill=INK)

    # footer line inside the card
    foot = _font("InterVariable.woff2", 26, b"SemiBold")
    d.line([(x0 + 44, y1 - 92), (x1 - 44, y1 - 92)], fill=SOFT, width=3)
    d.text((x0 + 44, y1 - 68), "Free · No login · Thesis-ready tables", font=foot, fill=MUTED)
    url = "sk-stat.vercel.app"
    d.text((x1 - 44 - d.textlength(url, font=foot), y1 - 68), url, font=foot, fill=PRIMARY)
    # a lime sprout bar under the card
    d.rounded_rectangle([x0 + 44, H - 40, x0 + 244, H - 30], radius=5, fill=LIME)

    out = io.BytesIO()
    img.save(out, "PNG", optimize=True)
    return out.getvalue()
