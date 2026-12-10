"""Build knit-scarf_v01: the approved Koa Master, byte for byte, with the standalone scarf source composited on.

Phase 13 Step 2 (docs/phase-13/step-2-knit-scarf.md §7). The owner generated the scarf on its own
(art/accessories/candidates/knit-scarf_source_v01.png, 1024x1536 RGBA: the scarf opaque, the background
transparent, its edge antialiased over ~4 px; under alpha 0 the generator left a brown color bleed that
alpha hides). This script makes a Master-preserved candidate from it, like compose_daisy_v01.py; the
extraction pipeline (make_accessory.py) then treats it like any other candidate. Nothing is drawn: every
changed pixel is a resampled source pixel over the Master.

  1. The scarf: the source's largest piece with alpha >= SCARF_ALPHA (one piece). Its own alpha is the
     cutout: pixels within EDGE_GROW px of it keep their alpha unchanged (the antialiased edge), everything
     else becomes fully transparent, and fully transparent pixels lose their hidden color.
  2. Mirrored left to right: the source hangs its end on the viewer's right; Step 2 puts it on the
     viewer's left (Koa's own right). The source's light is symmetric (left and right halves of the loops
     within ~2% in brightness), so the flip doesn't put the light on the wrong side.
  3. Scaled (premultiplied Lanczos, one resample) so the scarf is SCARF_WIDTH px wide, its top at SCARF_TOP
     and centred on Koa's axis (Master px). The scale is the largest that keeps the whole scarf inside the
     item's region (make_accessory.py, 200, 990, 830, 1300) with a few px for the extraction feather; the
     top sits below the smile (it ends above y = 960), over the bottom of the chin.
  4. Composited over the Master. Outside the scarf every Master byte is unchanged.
  No contact shadow is added: it would be drawn, not taken from a source.

Inputs (tracked): art/master/koa_idle_neutral.master.png, art/accessories/candidates/knit-scarf_source_v01.png.

Usage:  python -I scripts/art/compose_knit_scarf_v01.py [--out PATH] [--check]
        --check compares the result with the tracked art/accessories/candidates/knit-scarf_v01.png.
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
V01 = ROOT / "art" / "accessories" / "candidates" / "knit-scarf_v01.png"

SCARF_ALPHA = 128    # the scarf's own pixels (one piece; its edge falls from ~220 to 0 within ~4 px)
EDGE_GROW = 6        # source px around the scarf that keep their (antialiased) alpha
MIRROR = True        # the hanging end goes to the viewer's left
SCARF_WIDTH = 353    # Master px, the scarf piece's width (source 589 px: scale ~0.60)
SCARF_TOP = 996      # Master px, the top of the scarf piece: the region starts at 990, the smile ends above 960
AXIS_X = 512         # Koa's axis (house grid and Master)


def load_pipeline():
    spec = importlib.util.spec_from_file_location("make_accessory", HERE / "make_accessory.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def cut_scarf():
    """The scarf cut from the source by its own alpha, mirrored, cropped: (image, piece box in the crop)."""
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
    if MIRROR:
        out, piece = out[:, ::-1], piece[:, ::-1]
    ys, xs = np.nonzero(out[..., 3] > 0)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    py, px = np.nonzero(piece)
    piece_box = (px.min() - box[0], py.min() - box[1], px.max() + 1 - box[0], py.max() + 1 - box[1])
    dropped = int(((a > 0) & ~near).sum())
    print(f"source scarf: {int(piece.sum())} px in one piece of {n}, {piece_box[2] - piece_box[0]}x"
          f"{piece_box[3] - piece_box[1]} px; {dropped} faint px (alpha <= {int(a[(a > 0) & ~near].max(initial=0))}) "
          f"farther than {EDGE_GROW} px dropped; mirrored: {MIRROR}")
    return Image.fromarray(np.rint(out).astype(np.uint8), "RGBA").crop(box), piece_box


def compose():
    master = np.array(Image.open(load_pipeline().MASTER).convert("RGBA"))
    scarf, (bx0, by0, bx1, by1) = cut_scarf()
    scale = SCARF_WIDTH / (bx1 - bx0)
    size = (max(1, round(scarf.width * scale)), max(1, round(scarf.height * scale)))
    small = scarf.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")
    layer = Image.new("RGBA", (master.shape[1], master.shape[0]), (0, 0, 0, 0))
    x = round(AXIS_X - (bx0 + bx1) / 2 * scale)
    y = round(SCARF_TOP - by0 * scale)
    layer.paste(small, (x, y))
    out = Image.alpha_composite(Image.fromarray(master, "RGBA"), layer)
    result = np.array(out)
    lay_a = np.array(layer)[..., 3]
    result[lay_a == 0] = master[lay_a == 0]

    differs = np.any(result != master, axis=-1)
    assert not (differs & (lay_a == 0)).any(), "a pixel outside the scarf differs from the Master"
    ys, xs = np.nonzero(lay_a >= 128)
    print(f"scaled by {scale:.4f} to {size[0]}x{size[1]} px at ({x}, {y}); the scarf spans "
          f"x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()} (alpha >= 128, Master px)")
    print(f"pixels differing from the Master: {int(differs.sum())}, all under the scarf "
          f"({int((lay_a > 0).sum())} px with coverage)")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=V01)
    parser.add_argument("--check", action="store_true", help="compare the result with the tracked v01")
    args = parser.parse_args()
    result = compose()
    if args.check:
        tracked = np.array(Image.open(V01).convert("RGBA"))
        same = np.array_equal(tracked, result)
        print(f"identical to the tracked v01: {same}")
        sys.exit(0 if same else 1)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(result, "RGBA").save(args.out)
    print(f"written: {args.out}")


if __name__ == "__main__":
    main()
