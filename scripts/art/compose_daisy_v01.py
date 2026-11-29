"""Build daisy_v01: the approved Koa Master, byte for byte, with the standalone daisy source composited on.

Phase 13 Step 1 (docs/phase-13/step-1-daisy.md §6). The owner generated the daisy on its own
(art/accessories/source/daisy_source_v01.png, 1536x1024 RGBA: the flower opaque, the black background
transparent, a white glow around it at low alpha). This script makes a Master-preserved candidate from it,
like compose_glasses_v05.py; the extraction pipeline (make_accessory.py) then treats it like any other
candidate. Nothing is drawn: every changed pixel is a resampled source pixel over the Master.

  1. The flower: the source's largest piece with alpha >= FLOWER_ALPHA (one closed shape, no holes).
  2. Glow and background removed by alpha alone: alpha is remapped from GLOW_MAX..OPAQUE_MIN to 0..1, so
     the glow (alpha < GLOW_MAX everywhere) becomes fully transparent, and only pixels within EDGE_GROW px
     of the flower keep any alpha. The source colors are kept as they are.
  3. Scaled (premultiplied Lanczos) so the flower is DAISY_WIDTH px wide, centred at DAISY_CENTRE
     (Master px): the upper outer rim of Koa's left ear (the viewer's right), inside the item's region.
  4. Composited over the Master. Outside the flower every Master byte is unchanged.
  No contact shadow is added: it would be drawn, not taken from a source.

Inputs (tracked): art/master/koa_idle_neutral.master.png, art/accessories/source/daisy_source_v01.png.

Usage:  python -I scripts/art/compose_daisy_v01.py [--out PATH] [--check]
        --check compares the result with the tracked art/accessories/candidates/daisy_v01.png.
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
SOURCE = ROOT / "art" / "accessories" / "source" / "daisy_source_v01.png"
V01 = ROOT / "art" / "accessories" / "candidates" / "daisy_v01.png"

FLOWER_ALPHA = 128   # the flower's own pixels (its edge jumps from ~70 to 160+ alpha)
GLOW_MAX = 120       # the glow never exceeds this alpha
OPAQUE_MIN = 240     # at or above: fully opaque
EDGE_GROW = 3        # source px around the flower that may keep a little alpha
DAISY_WIDTH = 80     # Master px, petal tip to petal tip (the ear is ~330 px wide)
# Master px. Not further out: the ear's outer rim has a light, creamy fur fringe in the Master (e.g.
# rgb(244, 226, 215)) that ivory petals can't be told apart from, so the pipeline's cut loses petals there
# (at (850, 615) it dropped a whole petal). Here, on the grey fur inside the fringe, every petal is cut.
DAISY_CENTRE = (820, 645)


def load_pipeline():
    spec = importlib.util.spec_from_file_location("make_accessory", HERE / "make_accessory.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def cut_flower():
    src = np.array(Image.open(SOURCE).convert("RGBA")).astype(np.float64)
    a = src[..., 3]
    labels, n = ndimage.label(a >= FLOWER_ALPHA)
    if n == 0:
        sys.exit("no flower in the source")
    sizes = ndimage.sum(np.ones_like(a), labels, range(1, n + 1))
    flower = labels == int(np.argmax(sizes)) + 1
    near = ndimage.binary_dilation(flower, iterations=EDGE_GROW)
    new_a = np.clip((a - GLOW_MAX) / (OPAQUE_MIN - GLOW_MAX), 0, 1)
    new_a[~near] = 0
    ys, xs = np.nonzero(new_a > 0)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    out = src.copy()
    out[..., 3] = new_a * 255
    out[new_a == 0] = 0
    fy, fx = np.nonzero(flower)
    width = fx.max() - fx.min() + 1
    print(f"source flower: {int(flower.sum())} px, {width} px wide; glow removed "
          f"({int(((a > 0) & (new_a == 0)).sum())} px with alpha dropped to 0)")
    return Image.fromarray(np.rint(out).astype(np.uint8), "RGBA").crop(box), width, (fx.min() - box[0])


def compose():
    master = np.array(Image.open(load_pipeline().MASTER).convert("RGBA"))
    flower, width, _ = cut_flower()
    scale = DAISY_WIDTH / width
    size = (max(1, round(flower.width * scale)), max(1, round(flower.height * scale)))
    small = flower.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")
    layer = Image.new("RGBA", (master.shape[1], master.shape[0]), (0, 0, 0, 0))
    cx, cy = DAISY_CENTRE
    layer.paste(small, (round(cx - size[0] / 2), round(cy - size[1] / 2)))
    out = Image.alpha_composite(Image.fromarray(master, "RGBA"), layer)
    result = np.array(out)
    lay_a = np.array(layer)[..., 3]
    result[lay_a == 0] = master[lay_a == 0]

    differs = np.any(result != master, axis=-1)
    assert not (differs & (lay_a == 0)).any(), "a pixel outside the flower differs from the Master"
    print(f"scaled by {scale:.4f} to {size[0]}x{size[1]} px, centred at {DAISY_CENTRE}")
    print(f"pixels differing from the Master: {int(differs.sum())}, all under the flower "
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
