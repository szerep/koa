"""Build knit-scarf_v05 (Phase 13 Step 2, docs/phase-13/step-2-knit-scarf.md §14): the approved Koa Master with the
scarf of the owner's placement reference composited on, keeping the reference's own scarf pixels and shading.

The owner's direction (2026-12-10), after v04: simplify; use the reference's scarf pixels as they are, including its
natural contact shadows and the dark gaps between the fringe strands; remove only the reference Koa and its
background; no recolouring or redrawing; the Master's head and muzzle occlude where needed, with minimal local mask
adjustments; both knots visible (a small local adjustment of the hanging end is fine). A natural-looking scarf
matching the reference comes before pixel-perfect preservation around it.

  1. The scarf: the reference's cocoa pixels (hue 10-36, saturation >= 0.45, which includes the dark gaps between the
     fringe strands; the reference's warm shadows on its muzzle and paw are less saturated), holes filled, the
     reference's cream drawstrings and knots left out. Its pixels keep their own colours and the reference's alpha.
  2. Its contact shading: up to SHADE_PX px around the scarf, the reference's own pixels where they are darker than the
     Master at the same place (the scarf's shadow on the reference's hoodie and fur), fading out with distance; the
     reference's and the Master's cords are left out. These are reference pixels, kept for the shading only (the
     owner's call: the look comes first).
  3. The hanging end moves END_SHIFT px right, as in v04 (compose_knit_scarf_v04.move_end: the end slides under the
     middle roll; the lower roll it uncovers widens slightly): the reference drew its right knot ~15 px left of the
     Master's. The wrap stays where the reference has it.
  4. The Master's chin and muzzle are in front (their own cream outline); nothing else is cut.

Usage:  python -I scripts/art/compose_knit_scarf_v05.py [--check]
        --check rebuilds and compares with art/accessories/candidates/knit-scarf_v05.png.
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
V05 = ROOT / "art" / "accessories" / "candidates" / "knit-scarf_v05.png"

HUE = (10, 36)
MIN_SAT = 0.45
MIN_VAL = 0.10
SHADE_PX = 4          # the contact shading's reach (the pipeline's cut keeps changed pixels up to 3 px out)
SHADE_DARKER = 0.90   # reference luminance below this share of the Master's counts as the scarf's shadow
END_SHIFT = 18
BLEND_ROWS = 10      # the lower roll's widening fades in over these rows
TOP_BLEND = 8        # rows under the middle roll's crease where the original pixels fade into the moved end
END_RIGHT_LIMIT = 728  # reference x: the hanging end never reaches past ~712; the wrap's lower right tip starts beyond


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def luminance(a):
    return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]


def scarf_mask(ref, ma, roi):
    h, s = ma.hue_sat(ref[..., :3])
    v = ref[..., :3].max(-1) / 255.0
    x0, y0, x1, y1 = roi
    core = (ref[..., 3] > 200) & (h >= HUE[0]) & (h <= HUE[1]) & (s >= MIN_SAT) & (v >= MIN_VAL)
    box = np.zeros_like(core)
    box[y0:y1, x0:x1] = True
    core &= box
    cord = (ref[..., 3] > 200) & (s < 0.30) & (v > 0.72)
    cord[:1156] = False
    core &= ~ndimage.binary_dilation(cord, iterations=4)
    core[1166:, :567] = False
    core = ndimage.binary_closing(ndimage.binary_opening(core, iterations=1), iterations=2)
    core = ndimage.binary_fill_holes(core)
    labels, n = ndimage.label(core)
    sizes = ndimage.sum(core, labels, range(1, n + 1))
    main = labels == int(np.argmax(sizes)) + 1
    ids = np.unique(labels[ndimage.binary_dilation(main, iterations=3) & core])
    return np.isin(labels, ids[ids > 0]), cord


def shaded_overlay(ref, master, scarf, ref_cord, ma):
    """Premultiplied RGBA: the scarf at the reference's own alpha, plus its fading contact shading."""
    lr = ndimage.gaussian_filter(luminance(ref), 1.0)
    lm = ndimage.gaussian_filter(luminance(master), 1.0)
    h, s = ma.hue_sat(master[..., :3])
    master_cord = (master[..., 3] > 200) & (master[..., :3].max(-1) > 184) & (s < 0.30)
    master_cord[:1090] = False
    dist = ndimage.distance_transform_edt(~scarf)
    shade = ((dist > 0) & (dist <= SHADE_PX) & (lr < lm * SHADE_DARKER) & (ref[..., 3] > 200) & (master[..., 3] > 200)
             & ~ndimage.binary_dilation(ref_cord | master_cord, iterations=3))
    depth = np.clip((1.0 - lr / np.maximum(lm, 1.0)) / 0.25, 0.0, 1.0)
    a_shade = np.where(shade, depth * (1.0 - (dist - 1.0) / SHADE_PX), 0.0)
    a_scarf = ndimage.gaussian_filter(scarf.astype(np.float64), 0.6)
    a_scarf = np.where(scarf, 1.0, a_scarf)
    rim = ndimage.binary_dilation(scarf, iterations=2) & (ref[..., 3] <= 200)   # the reference's soft edge over its background
    a_scarf = np.where(rim, 1.0, a_scarf)                                        # its own alpha does the anti-aliasing
    a = np.maximum(a_scarf, a_shade) * (ref[..., 3] / 255.0) * 255.0
    a[a < 4] = 0.0
    return np.concatenate([ref[..., :3] * (a[..., None] / 255.0), a[..., None]], axis=-1), shade


def move_end(v4, P, mask, shift, ref):
    """v04's hanging-end move (compose_knit_scarf_v04.move_end) with two local fixes: the lower roll's widening fades
    in over BLEND_ROWS rows (v04 starts it on one row, a visible line), and the moved end fills any spot where the wrap
    leaves nothing in front of it (v04 left a small notch at the end's top right); just under the middle roll's
    crease the original pixels fade into the moved end over TOP_BLEND rows, so the crease meets the end without a step."""
    geometry = v4.end_geometry(ref)
    end, top_full = v4.end_mask(mask, geometry)
    end[:, END_RIGHT_LIMIT:] = False     # the end only: v04's region also took the wrap's lower right tip along
    halo = ndimage.binary_dilation(end, iterations=2) & (P[..., 3] > 0)
    halo[:v4.END_ROWS[1]] = False
    end |= halo
    _, _, rows, left, _ = geometry
    H, W = mask.shape
    yy = np.indices((H, W))[0]
    base = P.copy()
    base[end] = 0.0
    xs = np.arange(W, dtype=np.float64)
    first = 1112
    for i, y in enumerate(rows):
        if y > v4.LOWER_ROLL_BOTTOM:
            break
        if y < first:
            continue
        l = int(np.ceil(left[i]))
        span = l + shift - v4.STRETCH_FROM
        src = v4.STRETCH_FROM + (xs[v4.STRETCH_FROM:l + shift] - v4.STRETCH_FROM) * (l - v4.STRETCH_FROM) / span
        seg = np.stack([np.interp(src, xs[v4.STRETCH_FROM:l], base[y, v4.STRETCH_FROM:l, k]) for k in range(4)], axis=-1)
        w = min(1.0, (y - first + 1) / BLEND_ROWS)
        cur = base[y, v4.STRETCH_FROM:l + shift].copy()
        empty = cur[:, 3] == 0
        mixed = w * seg + (1.0 - w) * cur
        mixed[empty] = seg[empty]
        base[y, v4.STRETCH_FROM:l + shift] = mixed
    shifted = np.zeros_like(P)
    shifted[:, shift:] = (P * end[..., None])[:, :W - shift]
    behind = (yy <= top_full[None, :]) & (base[..., 3] >= 128)     # only where the middle roll is really in front
    moved = np.where(behind[..., None], 0.0, shifted)
    out = moved + base * (1.0 - moved[..., 3:4] / 255.0)
    gap = (P[..., 3] >= 128) & (out[..., 3] < 128) & (yy <= v4.LOWER_ROLL_BOTTOM)
    out[gap] = P[gap]
    # Just under the middle roll's crease, the original pixels (which meet the crease) fade into the moved end.
    below = yy - top_full[None, :]
    w = np.clip(below / TOP_BLEND, 0.0, 1.0)
    span = (below > 0) & (below <= TOP_BLEND) & (P[..., 3] >= 128) & (out[..., 3] >= 128)
    out[span] = (w[span][:, None] * out[span] + (1.0 - w[span][:, None]) * P[span])
    return out, int(end.sum())


def build(verbose=True):
    ma = load("make_accessory")
    v4 = load("compose_knit_scarf_v04")
    master = np.array(Image.open(ma.MASTER).convert("RGBA"))
    ref = np.array(Image.open(v4.REFERENCE).convert("RGBA")).astype(np.float64)
    scarf, ref_cord = scarf_mask(ref, ma, v4.ROI)
    P, shade = shaded_overlay(ref, master.astype(np.float64), scarf, ref_cord, ma)
    P, end_px = move_end(v4, P, scarf | shade, END_SHIFT, ref)
    # the Master's chin and muzzle in front
    h, s = ma.hue_sat(master[..., :3].astype(np.float64))
    v = master[..., :3].max(-1) / 255.0
    cream = (master[..., 3] > 200) & (s < 0.32) & (v > 0.62) & (h > 10) & (h < 55)
    box = np.zeros_like(cream)
    box[880:1080, 380:650] = True
    labels, _ = ndimage.label(cream & box)
    muzzle = ndimage.binary_fill_holes(labels == labels[990, 512])
    P *= 1.0 - ndimage.gaussian_filter(muzzle.astype(np.float64), 0.8)[..., None]

    a = np.clip(P[..., 3], 0, 255)
    rgb = np.where(a[..., None] > 0, P[..., :3] * 255.0 / np.maximum(a[..., None], 1e-9), 0.0)
    layer = np.rint(np.dstack([np.clip(rgb, 0, 255), a])).astype(np.uint8)
    layer[layer[..., 3] == 0] = 0
    out = np.array(Image.alpha_composite(Image.fromarray(master, "RGBA"), Image.fromarray(layer, "RGBA")))
    lay_a = layer[..., 3]
    out[lay_a == 0] = master[lay_a == 0]
    differs = np.any(out != master, axis=-1)
    assert not (differs & (lay_a == 0)).any(), "a pixel outside the scarf layer differs from the Master"
    if verbose:
        ys, xs = np.nonzero(lay_a >= 128)
        print(f"scarf from the reference: {int(scarf.sum())} px, its contact shading {int(shade.sum())} px; "
              f"the hanging end ({end_px} px) moved {END_SHIFT} px right; the layer spans x {xs.min()}-{xs.max()}, "
              f"y {ys.min()}-{ys.max()} (alpha >= 128)")
        print(f"pixels differing from the Master: {int(differs.sum())}, all under the layer; "
              f"muzzle px under it (alpha >= 32): {int(((lay_a >= 32) & muzzle).sum())}")
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="compare the result with the tracked v05")
    args = parser.parse_args()
    result = build()
    if args.check:
        same = np.array_equal(np.array(Image.open(V05).convert("RGBA")), result)
        print(f"identical to the tracked v05: {same}")
        sys.exit(0 if same else 1)
    Image.fromarray(result, "RGBA").save(V05)
    print(f"written: {V05}")


if __name__ == "__main__":
    main()
