"""Build the daisy's high-resolution Shop/Wardrobe picture from its original source artwork.

Phase 13 Step 1 (docs/phase-13/step-1-daisy.md §8). The Shop and the Wardrobe show an item's picture as a
crop of its overlay frame, at its manifest `bounds`. The daisy's bounds are only 86x84 canvas px (the
flower is 70 px wide in daisy@idle.webp), so that crop was enlarged about 3x on phones and iPads. This
picture shows exactly the same box at THUMB_SCALE times the canvas resolution, drawn from the 664 px source
(not from the exported 70 px art). The in-game frames (daisy@idle.webp, -512) are not touched.

  1. The flower is cut from the source exactly as compose_daisy_v01.py does (glow removed by alpha).
  2. Its place in house-grid pixels is computed, not measured: compose_daisy_v01.py's placement on the
     Master (DAISY_WIDTH at DAISY_CENTRE), then the idle transform of normalize_export.py (via
     make_accessory.idle_transform), the same mapping that made the in-game frames.
  3. The source is resampled once (premultiplied Lanczos) to that place, times THUMB_SCALE, on a canvas
     that is the daisy's manifest bounds times THUMB_SCALE (258x252), and saved as WebP (WEBP below) to
     public/characters/accessories/daisy@thumb.webp.
  Nothing is drawn; no shadow.

Usage:  python -I scripts/art/make_daisy_thumb.py [--out PATH] [--check]
        --check rebuilds the picture and compares its pixels with the tracked file.
"""
import argparse
import importlib.util
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "public" / "characters" / "accessories" / "daisy@thumb.webp"

# The daisy's manifest bounds (src/features/koala/manifest.ts), house-grid px: the box the Shop shows.
BOUNDS = {"x": 733, "y": 610, "width": 86, "height": 84}
# 258x252. Phones and iPads show this box at up to 270 device px wide (390 px @3x), so the picture is
# drawn at about 1x (x1.05 there, x1.0 at 129 CSS px @2x). 4x (344x336, ~14 kB) would break the Phase 13
# precache gate (plan.md section 4: 148 kB must remain after the daisy).
THUMB_SCALE = 3
# The Koa frames' WebP settings, except a lower color quality (80 instead of 88) to fit the same gate;
# alpha quality as the frames.
WEBP = dict(quality=80, alpha_quality=95, method=6)


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build():
    compose, ma = load("compose_daisy_v01"), load("make_accessory")
    flower, width, _ = compose.cut_flower()
    # Where compose_daisy_v01 put the flower layer on the Master (pixel-edge coordinates).
    scale = compose.DAISY_WIDTH / width
    size = (max(1, round(flower.width * scale)), max(1, round(flower.height * scale)))
    cx, cy = compose.DAISY_CENTRE
    left, top = round(cx - size[0] / 2), round(cy - size[1] / 2)
    # The idle transform (make_accessory.to_house_grid): grid = offset + (master - bbox corner) / r.
    bbox, out_size, offset = ma.idle_transform(ma.load_normalizer())
    rx = (bbox[2] - bbox[0]) / out_size[0]
    ry = (bbox[3] - bbox[1]) / out_size[1]
    gx0 = offset[0] + (left - bbox[0]) / rx
    gy0 = offset[1] + (top - bbox[1]) / ry
    gw, gh = size[0] / rx, size[1] / ry
    # The same place in the picture: relative to the bounds, times THUMB_SCALE.
    k = THUMB_SCALE
    tx, ty = (gx0 - BOUNDS["x"]) * k, (gy0 - BOUNDS["y"]) * k
    tw, th = round(gw * k), round(gh * k)
    art = flower.convert("RGBa").resize((tw, th), Image.LANCZOS).convert("RGBA")
    canvas = Image.new("RGBA", (BOUNDS["width"] * k, BOUNDS["height"] * k), (0, 0, 0, 0))
    canvas.alpha_composite(art, (round(tx), round(ty)))
    a = np.array(canvas)[..., 3]
    ys, xs = np.nonzero(a > 32)
    print(f"picture {canvas.size[0]}x{canvas.size[1]} (bounds x{k}); flower layer {tw}x{th} at ({tx:.1f}, {ty:.1f}); "
          f"artwork (alpha > 32) {xs.max() - xs.min() + 1}x{ys.max() - ys.min() + 1} px")
    if (a[:1].any() or a[-1:].any() or a[:, :1].any() or a[:, -1:].any()):
        sys.exit("the flower touches the picture's edge")
    return canvas, WEBP


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--check", action="store_true", help="compare with the tracked picture")
    args = parser.parse_args()
    canvas, webp = build()
    if args.check:
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp = Path(tmp_dir) / "daisy@thumb.webp"
            canvas.save(tmp, "WEBP", **webp)
            same = np.array_equal(np.array(Image.open(tmp).convert("RGBA")), np.array(Image.open(OUT).convert("RGBA")))
        print(f"identical to the tracked picture: {same}")
        sys.exit(0 if same else 1)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(args.out, "WEBP", **webp)
    print(f"written: {args.out}  {args.out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
