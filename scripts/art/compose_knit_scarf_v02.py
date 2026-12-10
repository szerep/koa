"""Build knit-scarf_v02: the approved Koa Master, byte for byte, with the same scarf source composited on,
NOT mirrored, placed after the owner's placement reference.

Phase 13 Step 2 (docs/phase-13/step-2-knit-scarf.md §9). Same source and method as compose_knit_scarf_v01.py
(which stays unchanged and reproduces v01): the scarf cut from art/accessories/candidates/knit-scarf_source_v01.png
by its own alpha, one premultiplied Lanczos resample, composited over the untouched Master, nothing drawn.
Differences from v01, from the owner's placement reference (art/accessories/candidates/
knit-scarf_placement-reference..png, on the Master's grid: hanging end on the viewer's right, both drawstrings
and knots visible):

  - not mirrored: the hanging end stays on the viewer's right, as in the source;
  - the same size as v01 (353 px wide: the owner keeps the width and thickness, no shrinking), the same top
    (y 996: the region starts at 990, below the smile);
  - moved SHIFT_X px right of Koa's axis: the smallest shift (48 px, plus 2 px margin) that leaves the right
    drawstring's lower part and knot (Master x 558-590, y 1170-1221) uncovered by the hanging end.

What this source can't do at this size (§9.3): its fringe ends at about y 1290, on the hoodie's hem band
(seam at y 1280), because the scarf is 292 px tall and its top can't rise above the region.

Usage:  python -I scripts/art/compose_knit_scarf_v02.py [--out PATH] [--check]
        --check compares the result with the tracked art/accessories/candidates/knit-scarf_v02.png.
"""
import argparse
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / "art" / "accessories" / "candidates" / "knit-scarf_source_v01.png"
V02 = ROOT / "art" / "accessories" / "candidates" / "knit-scarf_v02.png"

SCARF_ALPHA = 128    # as v01: the scarf's own pixels (one piece)
EDGE_GROW = 6        # as v01: source px around the scarf that keep their (antialiased) alpha
SCARF_WIDTH = 353    # as v01: Master px, the scarf piece's width (scale ~0.60)
SCARF_TOP = 996      # as v01: Master px, the top of the scarf piece
AXIS_X = 512         # Koa's axis
SHIFT_X = 50         # Master px right of the axis: the right drawstring and knot stay visible


def load_pipeline():
    spec = importlib.util.spec_from_file_location("make_accessory", HERE / "make_accessory.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def cut_scarf():
    """The scarf cut from the source by its own alpha (not mirrored), cropped: (image, piece box in the crop)."""
    src = np.array(Image.open(SOURCE).convert("RGBA")).astype(np.float64)
    a = src[..., 3]
    labels, n = ndimage.label(a >= SCARF_ALPHA)
    if n == 0:
        sys.exit("no scarf in the source")
    sizes = ndimage.sum(np.ones_like(a), labels, range(1, n + 1))
    piece = labels == int(np.argmax(sizes)) + 1
    near = ndimage.binary_dilation(piece, iterations=EDGE_GROW)
    out = src.copy()
    out[~near, 3] = 0
    out[out[..., 3] == 0] = 0
    ys, xs = np.nonzero(out[..., 3] > 0)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    py, px = np.nonzero(piece)
    piece_box = (px.min() - box[0], py.min() - box[1], px.max() + 1 - box[0], py.max() + 1 - box[1])
    print(f"source scarf: {int(piece.sum())} px in one piece of {n}, {piece_box[2] - piece_box[0]}x"
          f"{piece_box[3] - piece_box[1]} px; not mirrored")
    return Image.fromarray(np.rint(out).astype(np.uint8), "RGBA").crop(box), piece_box


def compose():
    master = np.array(Image.open(load_pipeline().MASTER).convert("RGBA"))
    scarf, (bx0, by0, bx1, by1) = cut_scarf()
    scale = SCARF_WIDTH / (bx1 - bx0)
    size = (max(1, round(scarf.width * scale)), max(1, round(scarf.height * scale)))
    small = scarf.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")
    layer = Image.new("RGBA", (master.shape[1], master.shape[0]), (0, 0, 0, 0))
    x = round(AXIS_X - (bx0 + bx1) / 2 * scale) + SHIFT_X
    y = round(SCARF_TOP - by0 * scale)
    layer.paste(small, (x, y))
    out = Image.alpha_composite(Image.fromarray(master, "RGBA"), layer)
    result = np.array(out)
    lay_a = np.array(layer)[..., 3]
    result[lay_a == 0] = master[lay_a == 0]

    differs = np.any(result != master, axis=-1)
    assert not (differs & (lay_a == 0)).any(), "a pixel outside the scarf differs from the Master"
    ys, xs = np.nonzero(lay_a >= 128)
    print(f"scaled by {scale:.4f} to {size[0]}x{size[1]} px at ({x}, {y}), {SHIFT_X} px right of the axis; "
          f"the scarf spans x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()} (alpha >= 128, Master px)")
    print(f"pixels differing from the Master: {int(differs.sum())}, all under the scarf "
          f"({int((lay_a > 0).sum())} px with coverage)")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=V02)
    parser.add_argument("--check", action="store_true", help="compare the result with the tracked v02")
    args = parser.parse_args()
    result = compose()
    if args.check:
        tracked = np.array(Image.open(V02).convert("RGBA"))
        same = np.array_equal(tracked, result)
        print(f"identical to the tracked v02: {same}")
        sys.exit(0 if same else 1)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(result, "RGBA").save(args.out)
    print(f"written: {args.out}")


if __name__ == "__main__":
    main()
