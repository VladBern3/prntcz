"""Build web mockups from source shirt photos.

    backend/.venv/Scripts/python scripts/build_mockups.py      (Windows)
    backend/.venv/bin/python scripts/build_mockups.py          (Linux/macOS)

Input : shirtsImages/<color>-<side>.png  (transparent background, square)
Output: frontend/public/mockups/classic-tshirt/<color>-<side>.webp   (920 px, ~2x the canvas)
        frontend/src/designer/mockups.generated.json                 (per-photo calibration)

Calibration is measured from the alpha mask and stored as fractions of the image size, so it
does not depend on the output resolution:
  top     - first opaque row on the center column (top of the collar)
  center  - horizontal center of the torso
  mmPx    - image widths per millimetre, assuming a flat chest width of CHEST_MM
"""

import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "shirtsImages"
OUT_IMG = ROOT / "frontend" / "public" / "mockups" / "classic-tshirt"
OUT_JSON = ROOT / "frontend" / "src" / "designer" / "mockups.generated.json"
CHEST_MM = 520  # flat chest width of a size M/L t-shirt (synthetic assumption)
OUT_SIZE = 920


def calibrate(img: Image.Image) -> dict:
    mask = img.getchannel("A").point(lambda v: 255 if v > 128 else 0)
    w, h = mask.size
    px = mask.load()
    column = [y for y in range(h) if px[w // 2, y]]
    top, hem = column[0], column[-1]
    y = int(top + 0.55 * (hem - top))  # below the sleeves
    xs = [x for x in range(w) if px[x, y]]
    left, right = xs[0], xs[-1]
    return {
        "top": round(top / h, 4),
        "hem": round(hem / h, 4),
        "center": round((left + right) / 2 / w, 4),
        "mmPx": round((right - left) / CHEST_MM / w, 6),
    }


def main() -> None:
    OUT_IMG.mkdir(parents=True, exist_ok=True)
    result: dict[str, dict] = {}
    for path in sorted(SRC.glob("*-*.png")):
        color, side = path.stem.split("-", 1)
        img = Image.open(path).convert("RGBA")
        result.setdefault(color, {})[side] = calibrate(img)
        out = OUT_IMG / f"{color}-{side}.webp"
        img.resize((OUT_SIZE, OUT_SIZE), Image.Resampling.LANCZOS).save(
            out, "WEBP", quality=82, method=6
        )
        print(f"{path.name} -> {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB)")
    OUT_JSON.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"calibration -> {OUT_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
