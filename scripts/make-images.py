#!/usr/bin/env python3
"""
make-images.py — edits the owner's stock photos (images-source/) into site images (src/assets/stock/):
  1. single photos: cropped to 3:2 and 1:1, cool "Gulf Frost" colour grade, gentle contrast + sharpening
  2. collages: 3–4 photos per page family, rounded tiles, white frames, soft shadow, airflow-line decoration
     (transparent PNG → Astro converts to WebP/AVIF). Text is NOT baked in — badges are HTML on top.
  3. og-default.png 1200×630 (social preview): photo tiles + Arabic brand text (Pillow + raqm shaping)

Usage: python3 scripts/make-images.py      (npm run images)
Sources are 240 px tall Adobe Stock previews → max upscale ~1.7×. License full-res files before launch and
drop them into images-source/ with the SAME file names; rerun this script and every image improves.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "images-source"
OUT = ROOT / "src" / "assets" / "stock"
PUB = ROOT / "public"
FONTS = ROOT / "scripts" / "fonts"
OUT.mkdir(parents=True, exist_ok=True)

NAVY = (11, 42, 69); ICE = (191, 227, 245); FROST = (232, 244, 251); SKY = (27, 163, 214); SAND = (224, 181, 102)

# semantic name → Adobe Stock id (file 240_F_<id>_*.jpg). US-style house photos (222709934, 424624303, 484958084) unused.
PHOTOS = {
    "tech-condenser-hardhat": "108906358", "gauges-belt": "201003996", "wiring-outdoor-unit": "2062641425",
    "multimeter-condenser": "281351499", "gauges-split-outdoor": "289084407", "tech-wiring-unit": "304022771",
    "tech-split-outdoor": "306410390", "tech-screwdriver-split": "307568630", "compressor-work": "319928591",
    "clamp-meter-split": "390415592", "gauges-rooftop-units": "420201601", "multimeter-split-panel": "438764448",
    "gloves-control-panel": "443022065", "gauges-dark": "561293750", "gauges-split-closeup": "564486949",
    "rooftop-split-row": "564486980", "multimeter-blue-uniform": "645465287", "indoor-split-cleaning": "660675303",
}


def load(name):
    sid = PHOTOS[name]
    f = next(SRC.glob(f"240_F_{sid}_*.jpg"))
    return Image.open(f).convert("RGB")


def grade(im):
    """Cool, clean grade: slight contrast, a touch less saturation, blue lift in shadows, mild sharpening."""
    im = ImageEnhance.Contrast(im).enhance(1.08)
    im = ImageEnhance.Color(im).enhance(0.94)
    r, g, b = im.split()
    b = b.point(lambda v: min(255, int(v * 1.03 + 6)))
    r = r.point(lambda v: int(v * 0.98))
    im = Image.merge("RGB", (r, g, b))
    return im


def fit(im, w, h, focus=(0.5, 0.5)):
    """Crop to aspect w:h around focus, then resize with LANCZOS + unsharp (upscale stays modest)."""
    iw, ih = im.size
    target = w / h
    if iw / ih > target:
        cw, ch = int(ih * target), ih
    else:
        cw, ch = iw, int(iw / target)
    x = int((iw - cw) * focus[0]); y = int((ih - ch) * focus[1])
    im = im.crop((x, y, x + cw, y + ch)).resize((w, h), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2))


def rounded(im, r):
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), r, fill=255)
    out = im.convert("RGBA"); out.putalpha(mask)
    return out


def tile(canvas, im, box, r=26, border=8):
    """Paste a framed, rounded, shadowed tile into an RGBA canvas. box = (x, y, w, h)."""
    x, y, w, h = box
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((x + 6, y + 14, x + w + 6, y + h + 14), r + border, fill=(11, 42, 69, 70))
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    canvas.alpha_composite(shadow)
    frame = Image.new("RGBA", (w + 2 * border, h + 2 * border), (0, 0, 0, 0))
    ImageDraw.Draw(frame).rounded_rectangle((0, 0, w + 2 * border - 1, h + 2 * border - 1), r + border, fill=(255, 255, 255, 255))
    canvas.alpha_composite(frame, (x - border, y - border))
    canvas.alpha_composite(rounded(im, r), (x, y))


def airflow(canvas, origin, n=4, color=SKY, width=3, spread=26, length=420, alpha=150):
    """Signature element: thin curved 'airflow' lines."""
    d = ImageDraw.Draw(canvas)
    ox, oy = origin
    for i in range(n):
        off = i * spread
        bbox = (ox - length + off, oy - length // 2 + off, ox + length - off, oy + length // 2 + off)
        d.arc(bbox, 200, 320, fill=color + (alpha - i * 25,), width=width)


def dots(canvas, x, y, cols=6, rows=4, gap=18, r=3, color=SAND):
    d = ImageDraw.Draw(canvas)
    for i in range(cols):
        for j in range(rows):
            cx, cy = x + i * gap, y + j * gap
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color + (200,))


# ----------------------------------------------------------------------------- 1. single photos
SINGLE_FOCUS = {"gauges-rooftop-units": (0.85, 0.5), "gloves-control-panel": (0.75, 0.5), "multimeter-blue-uniform": (0.7, 0.5),
                "gauges-dark": (0.55, 0.5), "indoor-split-cleaning": (0.5, 0.3)}
for name in PHOTOS:
    im = grade(load(name))
    fx = SINGLE_FOCUS.get(name, (0.5, 0.5))
    fit(im, 600, 400, fx).save(OUT / f"{name}.jpg", quality=86, optimize=True, progressive=True)
    fit(im, 400, 400, fx).save(OUT / f"{name}-sq.jpg", quality=86, optimize=True, progressive=True)

# ----------------------------------------------------------------------------- 2. collages
def collage_mosaic(names, out, size=(1000, 820)):
    """4-tile staggered mosaic (home hero). RTL reading: the big tile sits top-right."""
    W, H = size
    c = Image.new("RGBA", size, (0, 0, 0, 0))
    airflow(c, (W // 2, H - 60), n=5, length=520, alpha=120)
    dots(c, 40, 30)
    ims = [grade(load(n)) for n in names]
    tile(c, fit(ims[0], 590, 400, SINGLE_FOCUS.get(names[0], (0.5, 0.5))), (380, 40, 590, 400))
    tile(c, fit(ims[1], 320, 320, SINGLE_FOCUS.get(names[1], (0.5, 0.5))), (40, 130, 320, 320))
    tile(c, fit(ims[2], 400, 300, SINGLE_FOCUS.get(names[2], (0.5, 0.5))), (110, 480, 400, 300))
    tile(c, fit(ims[3], 420, 280, SINGLE_FOCUS.get(names[3], (0.5, 0.5))), (540, 470, 420, 280))
    c.save(OUT / out, optimize=True)


def collage_three(names, out, size=(960, 620), layout="row"):
    W, H = size
    c = Image.new("RGBA", size, (0, 0, 0, 0))
    ims = [grade(load(n)) for n in names]
    f = lambda i, w, h: fit(ims[i], w, h, SINGLE_FOCUS.get(names[i], (0.5, 0.5)))
    if layout == "row":       # big right, two stacked left
        airflow(c, (W - 120, H - 40), n=4, length=380)
        tile(c, f(0, 520, 540), (410, 40, 520, 540))
        tile(c, f(1, 330, 250), (40, 40, 330, 250))
        tile(c, f(2, 330, 250), (40, 330, 330, 250))
    elif layout == "steps":   # three overlapping, stepping down right→left
        dots(c, W - 160, H - 100)
        airflow(c, (200, 80), n=4, length=360, color=ICE, alpha=200)
        tile(c, f(0, 420, 300), (500, 30, 420, 300))
        tile(c, f(1, 420, 300), (270, 170, 420, 300))
        tile(c, f(2, 400, 280), (40, 320, 400, 280))
    else:                     # "band": three equal tiles in a strip
        airflow(c, (W // 2, H + 120), n=5, length=600, alpha=110)
        for i, x in enumerate((650, 345, 40)):
            tile(c, f(i, 270, 360), (x, 120 + (i % 2) * 40, 270, 360))
    c.save(OUT / out, optimize=True)


collage_mosaic(["tech-wiring-unit", "indoor-split-cleaning", "gauges-split-closeup", "tech-screwdriver-split"], "collage-home-hero.png")
collage_three(["multimeter-condenser", "indoor-split-cleaning", "gauges-split-outdoor"], "collage-services.png", layout="row")
collage_three(["rooftop-split-row", "gauges-rooftop-units", "compressor-work"], "collage-central.png", layout="steps")
collage_three(["indoor-split-cleaning", "tech-split-outdoor", "gauges-split-closeup"], "collage-cleaning.png", layout="row")
collage_three(["multimeter-split-panel", "clamp-meter-split", "wiring-outdoor-unit"], "collage-problems.png", layout="steps")
collage_three(["tech-condenser-hardhat", "rooftop-split-row", "tech-screwdriver-split"], "collage-areas.png", layout="band")
collage_three(["gauges-dark", "gauges-split-outdoor", "gauges-belt"], "collage-gas.png", layout="band")
collage_three(["gloves-control-panel", "multimeter-blue-uniform", "compressor-work"], "collage-repair.png", layout="steps")

# duotone texture for dark CTA bands (blurred, so low resolution does not matter)
def duotone(name, out, size=(1600, 700)):
    im = ImageOps.grayscale(fit(load(name), *size)).filter(ImageFilter.GaussianBlur(3))
    im = ImageOps.colorize(im, black=NAVY, white=(70, 140, 185))
    im.save(OUT / out, quality=78, optimize=True, progressive=True)


duotone("rooftop-split-row", "band-duotone.jpg")

# ----------------------------------------------------------------------------- 3. OG image (1200×630)
def og():
    W, H = 1200, 630
    c = Image.new("RGBA", (W, H), NAVY + (255,))
    airflow(c, (300, 640), n=6, length=700, color=SKY, alpha=140)
    dots(c, 1070, 40, cols=5, rows=3, color=SAND)
    ims = [grade(load(n)) for n in ("tech-wiring-unit", "indoor-split-cleaning", "gauges-split-closeup")]
    tile(c, fit(ims[0], 300, 240), (60, 70, 300, 240), r=20, border=6)
    tile(c, fit(ims[1], 260, 200), (130, 340, 260, 200), r=20, border=6)
    tile(c, fit(ims[2], 180, 140), (380, 250, 180, 140), r=16, border=6)
    d = ImageDraw.Draw(c)
    big = ImageFont.truetype(str(FONTS / "Alexandria_800ExtraBold.ttf"), 78, layout_engine=ImageFont.Layout.RAQM)
    mid = ImageFont.truetype(str(FONTS / "IBMPlexSansArabic_600SemiBold.ttf"), 38, layout_engine=ImageFont.Layout.RAQM)
    small = ImageFont.truetype(str(FONTS / "Alexandria_600SemiBold.ttf"), 34, layout_engine=ImageFont.Layout.RAQM)
    right = W - 60
    def rtext(y, text, font, fill):
        d.text((right, y), text, font=font, fill=fill, anchor="ra", direction="rtl", language="ar")
    rtext(150, "فني تكييف الكويت", big, (255, 255, 255))
    rtext(270, "تصليح مكيفات · زيارة منزلية · 24 ساعة", mid, ICE)
    rtext(335, "سبليت · مركزي · شباك · وحدات", mid, ICE)
    d.rounded_rectangle((right - 330, 430, right, 500), 35, fill=SAND)
    d.text((right - 165, 465), "+965 9808 2881", font=small, fill=NAVY, anchor="mm")
    d.text((right, 560), "فني-تكييف-الكويت.net", font=small, fill=(255, 255, 255), anchor="ra", direction="rtl", language="ar")
    c.convert("RGB").save(PUB / "og-default.png", optimize=True)


PUB.mkdir(exist_ok=True)
og()
print("images:", len(list(OUT.iterdir())), "files in", OUT.relative_to(ROOT), "+ public/og-default.png")
