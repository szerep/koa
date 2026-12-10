"""Build the cocoa scarf's dedicated Shop/Wardrobe picture from the owner's approved preview image.

Phase 13 Step 2 (docs/phase-13/step-2-knit-scarf.md §18). The Shop card and the Wardrobe tile show an
item's picture as a crop of its overlay frame at its manifest `bounds`. The scarf's overlay holds the
owner's composition with its surrounding pixels (hoodie, fur, drawstring, soft edges), which float
when shown without Koa, so the owner chose a separate presentation image:
art/accessories/candidates/knit-scarf_preview.png (approved 2026-12-10; never modified). Like the
daisy's picture it is the manifest `thumb`; Koa never draws it, and the overlay frames are not touched.

  1. Trim only transparent margin: the box of the pixels with alpha > TRIM_ALPHA (the pipeline's
     threshold for near-invisible pixels, normalize_export.clean_alpha), plus MARGIN px. Nothing of the
     scarf is cut.
  2. Scale that box uniformly (premultiplied Lanczos, as the daisy's picture) to fit THUMB_SIZE, the
     scarf's manifest bounds at 1x (471 x 297: the box the card shows the picture in), and centre it on
     a transparent canvas of that size. Proportions kept; nothing drawn or recoloured.
  3. Save as WebP with the daisy picture's settings.

Size (the daisy's convention: a picture sized for display, ~1x): the Shop shows this box at most
~381 device px wide (844x390 @3x), so 471 px is never enlarged. At the source's own resolution the
picture would be 687x433 and 44,486 bytes, leaving ~110 kB of precache headroom: below the 112 kB
Phase 13 gate after the scarf (plan.md section 4).

Usage:  python -I scripts/art/make_knit_scarf_thumb.py [--out PATH] [--check]
        --check rebuilds the picture and compares its pixels with the tracked file.
"""
import argparse
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / "art" / "accessories" / "candidates" / "knit-scarf_preview.png"
OUT = ROOT / "public" / "characters" / "accessories" / "knit-scarf@thumb.webp"

# The scarf's manifest bounds (src/features/koala/manifest.ts): the shape of the Shop picture.
BOUNDS = {"x": 278, "y": 935, "width": 471, "height": 297}
THUMB_SIZE = (BOUNDS["width"], BOUNDS["height"])
TRIM_ALPHA = 8
MARGIN = 8
# The daisy picture's settings (make_daisy_thumb.py).
WEBP = dict(quality=80, alpha_quality=95, method=6)


def build():
    src = Image.open(SOURCE).convert("RGBA")
    a = np.array(src)[..., 3]
    ys, xs = np.nonzero(a > TRIM_ALPHA)
    x0, x1 = int(xs.min()) - MARGIN, int(xs.max()) + 1 + MARGIN
    y0, y1 = int(ys.min()) - MARGIN, int(ys.max()) + 1 + MARGIN
    w, h = x1 - x0, y1 - y0
    cw, ch = THUMB_SIZE
    scale = min(cw / w, ch / h)
    sw, sh = round(w * scale), round(h * scale)
    art = src.crop((x0, y0, x1, y1)).convert("RGBa").resize((sw, sh), Image.LANCZOS).convert("RGBA")
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    canvas.alpha_composite(art, ((cw - sw) // 2, (ch - sh) // 2))
    dropped = a.copy()
    dropped[y0:y1, x0:x1] = 0
    print(f"source {src.size[0]}x{src.size[1]}; scarf (alpha > {TRIM_ALPHA}) x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()}; "
          f"kept {w}x{h} (+{MARGIN} px margin), scaled x{scale:.4f} to {sw}x{sh} on a {cw}x{ch} canvas; "
          f"left out: {int((dropped > 0).sum())} px, alpha at most {int(dropped.max())}")
    return canvas


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--check", action="store_true", help="compare with the tracked picture")
    args = parser.parse_args()
    canvas = build()
    if args.check:
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp = Path(tmp_dir) / "knit-scarf@thumb.webp"
            canvas.save(tmp, "WEBP", **WEBP)
            same = np.array_equal(np.array(Image.open(tmp).convert("RGBA")), np.array(Image.open(OUT).convert("RGBA")))
        print(f"identical to the tracked picture: {same}")
        sys.exit(0 if same else 1)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(args.out, "WEBP", **WEBP)
    print(f"written: {args.out}  {canvas.size[0]}x{canvas.size[1]}, {args.out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
