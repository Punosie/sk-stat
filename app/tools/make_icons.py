"""Regenerate the SK Stat logo + favicon set from one geometry definition.

Run from app/:  .venv/Scripts/python.exe tools/make_icons.py
Outputs: static/logo.svg, static/icons/*, static/og-image.png

Concept: a deep-forest squircle sticker with three chunky rising bars; the
tallest bar (lime) sprouts a leaf -- "data + growth".
"""
from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "static"
ICONS = STATIC / "icons"

# ---- palette ---------------------------------------------------------------
G_TOP = (0x1F, 0x7A, 0x3F)   # vivid green (top-left)
G_BOT = (0x14, 0x53, 0x2D)   # deep forest (bottom-right)
CREAM = (0xFF, 0xFB, 0xEA)
LIME = (0xB6, 0xF2, 0x4A)
SHADOW = (0x05, 0x2E, 0x16)
BG = (0xF5, 0xF4, 0xEE)

def hx(c):
    return "#%02x%02x%02x" % c

# ---- geometry (viewBox 0 0 64 64) ------------------------------------------
def squircle(inset=0.0):
    """Cubic-bezier squircle; inset shrinks it toward the centre."""
    s = (64 - 2 * inset) / 64
    f = lambda v: round(32 + (v - 32) * s, 2)
    pts = [
        ("M", [(32, 0)]),
        ("C", [(54, 0), (64, 10), (64, 32)]),
        ("C", [(64, 54), (54, 64), (32, 64)]),
        ("C", [(10, 64), (0, 54), (0, 32)]),
        ("C", [(0, 10), (10, 0), (32, 0)]),
        ("Z", []),
    ]
    return [(c, [(f(x), f(y)) for x, y in p]) for c, p in pts]

LEAF = [
    ("M", [(44.5, 29)]),
    ("C", [(44.5, 15), (50, 8), (58, 8)]),
    ("C", [(58, 18), (53, 29), (44.5, 29)]),
    ("Z", []),
]
# (x, y, w, h, r, colour)
BARS = [
    (9, 40, 11, 14, 4.5, CREAM),
    (24, 33, 11, 21, 4.5, CREAM),
    (39, 26, 11, 28, 4.5, LIME),
]
GLOW = (52, 6, 34)          # cx, cy, r
SHADOW_DY = 2
STROKE_INSET = 2.2
STROKE_W = 1.6


def path_d(cmds):
    out = []
    for c, pts in cmds:
        out.append(c + " ".join(f"{x:g} {y:g}" for x, y in pts) if pts else c)
    return "".join(out)


def bezier(cmds, steps=24):
    """Flatten a path into a polygon point list."""
    poly, cur = [], None
    for c, pts in cmds:
        if c == "M":
            cur = pts[0]
            poly.append(cur)
        elif c == "C":
            p0, (p1, p2, p3) = cur, pts
            for i in range(1, steps + 1):
                t = i / steps
                u = 1 - t
                poly.append((
                    u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1],
                ))
            cur = p3
    return poly


# ---- SVG -------------------------------------------------------------------
def build_svg():
    bars = "".join(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{hx(c)}"/>'
        for x, y, w, h, r, c in BARS
    )
    leaf = f'<path d="{path_d(LEAF)}" fill="{hx(LIME)}"/>'
    shadow = "".join(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/>' for x, y, w, h, r, _ in BARS
    ) + f'<path d="{path_d(LEAF)}"/>'
    gx, gy, gr = GLOW
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="SK Stat">\n'
        "  <defs>\n"
        '    <linearGradient id="t" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{hx(G_TOP)}"/><stop offset="1" stop-color="{hx(G_BOT)}"/></linearGradient>\n'
        f'    <radialGradient id="g" cx="{gx}" cy="{gy}" r="{gr}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{hx(LIME)}" stop-opacity=".4"/><stop offset="1" stop-color="{hx(LIME)}" stop-opacity="0"/></radialGradient>\n'
        "  </defs>\n"
        f'  <path d="{path_d(squircle())}" fill="url(#t)"/>\n'
        f'  <path d="{path_d(squircle())}" fill="url(#g)"/>\n'
        f'  <path d="{path_d(squircle(STROKE_INSET))}" fill="none" stroke="#fff" stroke-opacity=".3" stroke-width="{STROKE_W}"/>\n'
        f'  <g transform="translate(0 {SHADOW_DY})" opacity=".3" fill="{hx(SHADOW)}">{shadow}</g>\n'
        f'  {bars}{leaf}\n'
        "</svg>\n"
    )


# ---- raster ----------------------------------------------------------------
def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def diag_gradient(n):
    px = Image.new("RGB", (n, n))
    row = [lerp(G_TOP, G_BOT, i / (2 * n - 2)) for i in range(2 * n - 1)]
    data = [row[x + y] for y in range(n) for x in range(n)]
    px.putdata(data)
    return px


def render(size, simple=False, bleed=False, mark_scale=1.0, ss=4):
    """Render the icon. simple: drop glow/stroke/shadow. bleed: full-square bg."""
    n = size * ss
    k = n / 64
    img = diag_gradient(n).convert("RGBA")

    # tile mask
    mask = Image.new("L", (n, n), 0)
    if bleed:
        mask.paste(255, (0, 0, n, n))
    else:
        ImageDraw.Draw(mask).polygon([(x * k, y * k) for x, y in bezier(squircle())], fill=255)

    if not simple:
        gx, gy, gr = GLOW
        d = int(gr * 2 * k)
        rg = Image.radial_gradient("L").resize((d, d), Image.BICUBIC)
        a = rg.point(lambda v: int(max(0.0, 255 - v * 1.4143) * 0.4))
        glow = Image.new("RGBA", (n, n), LIME + (0,))
        la = Image.new("L", (n, n), 0)
        la.paste(a, (int((gx - gr) * k), int((gy - gr) * k)))
        glow.putalpha(la)
        img = Image.alpha_composite(img, glow)
        if not bleed:
            ring = Image.new("L", (n, n), 0)
            poly = [(x * k, y * k) for x, y in bezier(squircle(STROKE_INSET))]
            ImageDraw.Draw(ring).line(poly + [poly[0]], fill=255, width=max(1, round(STROKE_W * k)), joint="curve")
            ring = ring.point(lambda v: int(v * 0.3))
            img = Image.alpha_composite(img, Image.merge("RGBA", (*Image.new("RGB", (n, n), (255, 255, 255)).split(), ring)))

    # mark transform: scale about bbox centre, move to tile centre
    minx, maxx, miny, maxy = 9, 58, 8, 54
    cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
    tx = lambda x: ((x - cx) * mark_scale + 32) * k if mark_scale != 1.0 else x * k
    ty = lambda y: ((y - cy) * mark_scale + 32) * k if mark_scale != 1.0 else y * k

    def mark_layer(dy, color_override=None):
        lay = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        dr = ImageDraw.Draw(lay)
        for x, y, w, h, r, c in BARS:
            box = [tx(x), ty(y + dy), tx(x + w), ty(y + h + dy)]
            dr.rounded_rectangle(box, radius=r * k * (mark_scale if mark_scale != 1.0 else 1), fill=(color_override or c) + (255,))
        poly = [(tx(x), ty(y + dy)) for x, y in bezier(LEAF)]
        dr.polygon(poly, fill=(color_override or LIME) + (255,))
        return lay

    if not simple:
        sh = mark_layer(SHADOW_DY * (mark_scale if mark_scale != 1.0 else 1), SHADOW)
        sh.putalpha(sh.getchannel("A").point(lambda v: int(v * 0.3)))
        img = Image.alpha_composite(img, sh)
    img = Image.alpha_composite(img, mark_layer(0))

    img.putalpha(ImageChops.multiply(img.getchannel("A"), mask))
    return img.resize((size, size), Image.LANCZOS)


def flat(img, bg):
    base = Image.new("RGBA", img.size, bg + (255,))
    return Image.alpha_composite(base, img).convert("RGB")


# ---- OG card ---------------------------------------------------------------
def font(names, size):
    for nm in names:
        for d in ("C:/Windows/Fonts/", "/usr/share/fonts/truetype/dejavu/", ""):
            try:
                return ImageFont.truetype(d + nm, size)
            except OSError:
                pass
    return ImageFont.load_default()


def og_card(path):
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), BG)
    dr = ImageDraw.Draw(img)
    # decorative lime/green blobs
    blobs = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(blobs)
    bd.ellipse((820, -220, 1360, 320), fill=LIME + (70,))
    bd.ellipse((900, 330, 1300, 730), fill=G_TOP + (40,))
    img = Image.alpha_composite(img.convert("RGBA"), blobs).convert("RGB")
    dr = ImageDraw.Draw(img)

    logo = render(280)
    # soft sticker shadow
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon([(84 + x * 280 / 64, 112 + y * 280 / 64) for x, y in bezier(squircle())], fill=SHADOW + (50,))
    img = Image.alpha_composite(img.convert("RGBA"), sh).convert("RGB")
    img.paste(logo, (80, 100), logo)
    dr = ImageDraw.Draw(img)

    bold = ["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]
    semi = ["seguisb.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]
    dr.text((400, 90), "SK Stat", font=font(bold, 150), fill=G_BOT)
    tag = font(semi, 38)
    lines = ["Free statistics for agricultural research —",
             "ANOVA, C.D., Tukey, breeding & graphs"]
    y = 290
    for ln in lines:
        dr.text((404, y), ln, font=tag, fill=(0x2B, 0x3A, 0x2F))
        y += 54
    # url pill
    uf = font(semi, 34)
    txt = "sk-stat.vercel.app"
    tw = dr.textlength(txt, font=uf)
    dr.rounded_rectangle((404, 440, 404 + tw + 64, 440 + 68), 34, fill=G_BOT)
    dr.ellipse((404 + 24, 440 + 27, 404 + 38, 440 + 41), fill=LIME)
    dr.text((404 + 50, 440 + 10), txt, font=uf, fill=CREAM)
    img.save(path, optimize=True)


# ---- main ------------------------------------------------------------------
def main():
    ICONS.mkdir(parents=True, exist_ok=True)
    (STATIC / "logo.svg").write_text(build_svg(), encoding="utf-8", newline="\n")

    ico16 = render(16, simple=True)
    ico32 = render(32)
    ico48 = render(48)
    ico48.save(ICONS / "favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48)],
               append_images=[ico16, ico32])
    ico32.save(ICONS / "favicon-32.png", optimize=True)
    flat(render(180, bleed=True, mark_scale=0.84), G_TOP).save(ICONS / "apple-touch-icon.png", optimize=True)
    for s in (192, 512):
        flat(render(s, bleed=True, mark_scale=0.8), G_TOP).save(ICONS / f"icon-{s}.png", optimize=True)
    og_card(STATIC / "og-image.png")

    prev = os.environ.get("LOGO_PREVIEW")
    if prev:
        p = Path(prev)
        p.mkdir(parents=True, exist_ok=True)
        for s in (16, 32, 64, 180, 512):
            render(s, simple=(s <= 16)).save(p / f"logo-{s}.png")
        sheet = Image.new("RGB", (1100, 700), BG)
        dk = Image.new("RGB", (1100, 350), (0x14, 0x1A, 0x16))
        sheet.paste(dk, (0, 350))
        x = 30
        for s in (16, 32, 64, 128):
            for row, bgc in ((0, BG), (350, (0x14, 0x1A, 0x16))):
                ic = render(s, simple=(s <= 16))
                sheet.paste(ic, (x, row + 40), ic)
                big = ic.resize((s * 4, s * 4), Image.NEAREST) if s <= 32 else None
                if big:
                    sheet.paste(big, (x, row + 200 if s == 16 else row + 170), big)
            x += s + 60 if s < 64 else s + 120
        for row, bgc in ((0, BG), (350, (0x14, 0x1A, 0x16))):
            ic = render(300)
            sheet.paste(ic, (760, row + 25), ic)
        sheet.save(p / "sheet.png")


if __name__ == "__main__":
    main()
