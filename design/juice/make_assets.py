"""Rebuild homepage images from our real mockups with a simple flat logo (replaces the AI "Fire" shots)."""
from PIL import Image, ImageDraw, ImageFont

MOCK = "G:/prntcz/frontend/public/mockups/classic-tshirt/"
OUT = "G:/prntcz/design/juice/01-home-assets/"
BLACKF = "C:/Windows/Fonts/ariblk.ttf"
BAHN = "C:/Windows/Fonts/bahnschrift.ttf"
ORANGE = (255, 87, 61, 255)
CAL = {"white-front": (0.0973, 0.4996, 0.000998), "black-front": (0.1045, 0.5, 0.001043),
       "white-back": (0.0909, 0.4928, 0.001046)}


def logo(width: int, ink) -> Image.Image:
    """Flat club logo: BRNO / orange bar RUN CLUB / EST. 2021."""
    s = width / 1000
    im = Image.new("RGBA", (width, int(620 * s)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    big = ImageFont.truetype(BLACKF, int(300 * s))
    mid = ImageFont.truetype(BAHN, int(150 * s))
    mid.set_variation_by_name("Bold")
    small = ImageFont.truetype(BAHN, int(70 * s))
    small.set_variation_by_name("SemiBold")
    w = d.textlength("BRNO", font=big)
    d.text(((width - w) / 2, -30 * s), "BRNO", font=big, fill=ink)
    d.rectangle([40 * s, 330 * s, width - 40 * s, 500 * s], fill=ORANGE)
    w = d.textlength("RUN CLUB", font=mid)
    d.text(((width - w) / 2, 335 * s), "RUN CLUB", font=mid, fill=(255, 255, 255, 255))
    w = d.textlength("EST. 2021", font=small)
    d.text(((width - w) / 2, 520 * s), "EST. 2021", font=small, fill=ink)
    return im


def shirt(name: str, size: int, logo_mm: float | None, ink=(17, 17, 17, 255), dx_mm=0.0, top_mm=120.0):
    im = Image.open(MOCK + name + ".webp").convert("RGBA").resize((size, size), Image.LANCZOS)
    top, center, mm = CAL[name]
    mm *= size
    if logo_mm:
        lg = logo(int(logo_mm * mm), ink)
        im.alpha_composite(lg, (int(center * size + dx_mm * mm - lg.width / 2), int(top * size + top_mm * mm)))
    return im, (top, center, mm)


def dashed(img, box, color=(150, 150, 150, 255), dash=14, gap=10, width=3):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    for x in range(int(x0), int(x1), dash + gap):
        d.line([x, y0, min(x + dash, x1), y0], fill=color, width=width)
        d.line([x, y1, min(x + dash, x1), y1], fill=color, width=width)
    for y in range(int(y0), int(y1), dash + gap):
        d.line([x0, y, x0, min(y + dash, y1)], fill=color, width=width)
        d.line([x1, y, x1, min(y + dash, y1)], fill=color, width=width)


def canvas(w, h, im, x, y):
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    c.alpha_composite(im, (x, y))
    return c


# 0: hero cutout 1268x1078
im, _ = shirt("white-front", 1240, 230)
im = im.crop((0, 60, 1240, 1138))
canvas(1268, 1078, im, 14, 0).save(OUT + "0.webp", quality=90)
# 1: product card 938x938
im, _ = shirt("white-front", 938, 230)
im.save(OUT + "1.webp", quality=90)
# 2 / 3: print-area crops 1600x1183 with a dashed print box
for idx, name, mm_logo in ((2, "white-front", 230), (3, "white-back", None)):
    size = 1500
    im, (top, center, mm) = shirt(name, size, mm_logo)
    bw, bh = 300 * mm, 380 * mm  # print area 300x380 mm
    bx, by = center * size - bw / 2, top * size + 70 * mm
    dashed(im, (bx, by, bx + bw, by + bh))
    crop = im.crop((0, 40, size, 40 + 1183))
    canvas(1600, 1183, crop, 50, 0).save(OUT + f"{idx}.webp", quality=90)
# 4: editor, black shirt, small white logo on the left chest (wearer's left = image right)
im, _ = shirt("black-front", 1300, 90, ink=(255, 255, 255, 255), dx_mm=95, top_mm=105)
canvas(1114, 1262, im.crop((93, 40, 1207, 1302)), 0, 0).save(OUT + "4.webp", quality=90)
print("ok")

# Left chest card: small logo inside a dashed 100x100 mm box (wearer's left = image right)
size = 1500
im, (top, center, mm) = shirt("white-front", size, 90, dx_mm=95, top_mm=95)
bx, by = center * size + 95 * mm - 50 * mm, top * size + 75 * mm
dashed(im, (bx, by, bx + 100 * mm, by + 100 * mm))
canvas(1600, 1183, im.crop((0, 40, size, 40 + 1183)), 50, 0).save(OUT + "5.webp", quality=90)

# Copy into the app under descriptive names
import shutil
PUB = "G:/prntcz/frontend/public/home/"
import os
os.makedirs(PUB, exist_ok=True)
for i, n in enumerate(["hero", "product", "area-front", "area-back", "editor", "area-left_chest"]):
    shutil.copy(OUT + f"{i}.webp", PUB + n + ".webp")
print("copied")
