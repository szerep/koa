"""Build knit-scarf_v04 (Phase 13 Step 2, docs/phase-13/step-2-knit-scarf.md §13): the approved Koa Master, byte for
byte, with the scarf of the owner's placement reference composited on as one front overlay.

The owner's direction (2026-12-09): match art/accessories/candidates/knit-scarf_placement-reference..png (a wide, flat
wrap; the end on the viewer's right) with its own scarf pixels; none of the reference Koa's pixels or shadows; the
Master's head in front of the scarf's top; the wrap stays where the reference has it; only the hanging end moves, so
both drawstring knots stay visible. One practical preview, no elaborate reconstruction. Nothing drawn.

  1. The scarf is cut out of the reference (it sits on the Master's grid): cocoa colours (hue 10-34, saturation >= 0.45)
     separate it from its warm shadows on the reference's muzzle and paw; in the fringe, brightness >= 0.40 separates
     the strands from the shadowed hoodie between them. Edge pixels take their colour from the nearest scarf pixel
     inside, so no reference hoodie or fur colour remains in the halo.
  2. Only the hanging end moves END_SHIFT px right (the wrap stays centred as in the reference): the reference drew its
     right knot about 15 px left of the Master's. The end slides under the middle roll; the strip of lower roll it
     leaves uncovered is filled by widening that roll's visible part (x STRETCH_FROM to the end) horizontally, a few
     per cent; below the wrap, the Master's hoodie and knot show.
  3. The Master's head is in front: its chin and muzzle (the Master's own cream outline) cover the scarf at the centre,
     and elsewhere the head covers the scarf's top TOP_TUCK px along a smooth line, hiding the reference head's cut
     edge. (The app layers accessories as one front overlay, so "behind the head" means those scarf pixels are left out.)

Usage:  python -I scripts/art/compose_knit_scarf_v04.py [--check]
        --check rebuilds and compares with art/accessories/candidates/knit-scarf_v04.png.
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
REFERENCE = ROOT / "art" / "accessories" / "candidates" / "knit-scarf_placement-reference..png"
V04 = ROOT / "art" / "accessories" / "candidates" / "knit-scarf_v04.png"

HUE = (10, 34)          # degrees: the scarf's cocoa
MIN_SAT = 0.45          # its warm shadows on the reference's muzzle and paw are below this
MIN_VAL = 0.15
FRINGE_TOP = 1212       # reference row where the fringe starts (below the cuff)
FRINGE_MIN_VAL = 0.40   # the strands; the shadowed hoodie between them is darker
END_LEFT_LIMIT = 567    # below KNOT_ROWS_FROM the end starts here (the reference's knot and its shadow are left of it)
KNOT_ROWS_FROM = 1166  # below the lower roll's rounded bottom
ROI = (220, 1000, 810, 1300)   # x0, y0, x1, y1: where the scarf is

END_ROWS = (1095, 1150)        # the end over the lower roll (below 1150 it hangs free)
LOWER_ROLL_BOTTOM = 1149
END_SHIFT = 18                 # see the docstring (step 2); the measured minimum is printed
STRETCH_FROM = 440             # the lower roll widens between here and the end
TOP_TUCK = 6                   # px of the scarf's top edge under the Master's head


def load_pipeline():
    spec = importlib.util.spec_from_file_location("make_accessory", HERE / "make_accessory.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def smooth_line(values, sigma):
    return ndimage.gaussian_filter1d(np.asarray(values, dtype=np.float64), sigma, mode="nearest")


def scarf_mask(ref, ma):
    h, s = ma.hue_sat(ref[..., :3])
    v = ref[..., :3].max(-1) / 255.0
    x0, y0, x1, y1 = ROI
    core = (ref[..., 3] > 200) & (h >= HUE[0]) & (h <= HUE[1]) & (s >= MIN_SAT) & (v >= MIN_VAL)
    keep = np.zeros_like(core)
    keep[y0:y1, x0:x1] = True
    core &= keep
    cord = (ref[..., 3] > 200) & (s < 0.30) & (v > 0.72)          # the reference's cream drawstrings and knots
    cord[:1156] = False                                             # below the lower roll's edge
    core &= ~ndimage.binary_dilation(cord, iterations=4)            # with their brown shadow
    core[KNOT_ROWS_FROM:, :END_LEFT_LIMIT] = False                  # below the wrap, left of the end
    wrap = core.copy()
    wrap[FRINGE_TOP:] = False
    wrap = ndimage.binary_fill_holes(ndimage.binary_closing(ndimage.binary_opening(wrap, iterations=1), iterations=2))
    fringe = core & (v >= FRINGE_MIN_VAL)
    fringe[:FRINGE_TOP] = False
    fringe = ndimage.binary_opening(fringe, iterations=1)
    mask = wrap | fringe
    labels, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, labels, range(1, n + 1))
    main = labels == int(np.argmax(sizes)) + 1
    ids = np.unique(labels[ndimage.binary_dilation(main, iterations=3) & mask])
    return np.isin(labels, ids[ids > 0])


def premultiplied_overlay(ref, mask):
    inner = ndimage.binary_erosion(mask, iterations=1)
    _, (iy, ix) = ndimage.distance_transform_edt(~inner, return_indices=True)
    rgb = ref[..., :3][iy, ix]
    a = ndimage.gaussian_filter(mask.astype(np.float64), 0.7) * 255.0
    a[a < 4] = 0.0
    return np.concatenate([rgb * (a[..., None] / 255.0), a[..., None]], axis=-1)


def end_geometry(ref):
    lum = ndimage.gaussian_filter(0.299 * ref[..., 0] + 0.587 * ref[..., 1] + 0.114 * ref[..., 2], 1.5)
    cols = np.arange(556, 760)
    top = smooth_line([1085 + int(np.argmin(lum[1085:1115, x])) for x in cols], 2.0)   # the middle roll's lower crease
    rows = np.arange(*END_ROWS)
    left = smooth_line([568 + int(np.argmin(lum[y, 568:592])) for y in rows], 2.0)
    right = smooth_line([688 + int(np.argmin(lum[y, 688:716])) for y in rows], 2.0)
    return cols, top, rows, left, right


def end_mask(mask, geometry):
    cols, top, rows, left, right = geometry
    H, W = mask.shape
    yy, xx = np.indices((H, W))
    top_full = np.full(W, np.inf)
    top_full[cols] = top
    end = np.zeros_like(mask)
    for i, y in enumerate(rows):
        x0 = int(np.ceil(left[i]))
        x1 = int(np.floor(right[i])) if y < 1125 else ROI[2]
        end[y, x0:x1 + 1] = True
    end[END_ROWS[1]:KNOT_ROWS_FROM, int(np.ceil(left[-1])):] = True   # beside the lower roll's rounded bottom
    end[KNOT_ROWS_FROM:, 540:] = True                                  # hanging free
    end &= mask & (yy > top_full[None, :]) & (yy >= END_ROWS[0])
    return end, top_full


def move_end(P, mask, shift, ref):
    geometry = end_geometry(ref)
    end, top_full = end_mask(mask, geometry)
    halo = ndimage.binary_dilation(end, iterations=2) & (P[..., 3] > 0)   # its soft edge moves with it
    halo[:END_ROWS[1]] = False
    end |= halo
    _, _, rows, left, _ = geometry
    H, W = mask.shape
    yy = np.indices((H, W))[0]
    base = P.copy()
    base[end] = 0.0
    xs = np.arange(W, dtype=np.float64)
    for i, y in enumerate(rows):
        if y > LOWER_ROLL_BOTTOM:
            break
        l = int(np.ceil(left[i]))
        span = l + shift - STRETCH_FROM
        src = STRETCH_FROM + (xs[STRETCH_FROM:l + shift] - STRETCH_FROM) * (l - STRETCH_FROM) / span
        seg = np.stack([np.interp(src, xs[STRETCH_FROM:l], base[y, STRETCH_FROM:l, k]) for k in range(4)], axis=-1)
        if y >= 1112:   # the lower roll; above, in the middle roll's shadow, the original pixels fill in (below)
            base[y, STRETCH_FROM:l + shift] = seg
    moved = np.zeros_like(P)
    moved[:, shift:] = (P * end[..., None])[:, :W - shift]
    moved[yy <= top_full[None, :]] = 0.0     # the middle roll stays in front
    out = moved + base * (1.0 - moved[..., 3:4] / 255.0)
    gap = (P[..., 3] >= 128) & (out[..., 3] < 128) & (yy <= LOWER_ROLL_BOTTOM)   # slivers the move opened in the wrap
    out[gap] = P[gap]
    return out, int(end.sum())


def head_in_front(P, mask, master, ma):
    h, s = ma.hue_sat(master[..., :3])
    v = master[..., :3].max(-1) / 255.0
    cream = (master[..., 3] > 200) & (s < 0.32) & (v > 0.62) & (h > 10) & (h < 55)
    box = np.zeros_like(cream)
    box[880:1080, 380:650] = True
    labels, _ = ndimage.label(cream & box)
    muzzle = ndimage.binary_fill_holes(labels == labels[990, 512])
    W = mask.shape[1]
    cols = np.nonzero(mask.any(0))[0]
    top = np.array([np.nonzero(mask[:, x])[0].min() for x in cols], dtype=np.float64)
    line = np.full(W, -np.inf)
    line[cols] = smooth_line(top, 4.0) + TOP_TUCK
    yy = np.indices(mask.shape)[0]
    occluder = muzzle | (yy < line[None, :])
    soft = ndimage.gaussian_filter(occluder.astype(np.float64), 0.8)
    return P * (1.0 - soft[..., None]), muzzle


def build(shift=END_SHIFT, verbose=True):
    ma = load_pipeline()
    master = np.array(Image.open(ma.MASTER).convert("RGBA"))
    ref = np.array(Image.open(REFERENCE).convert("RGBA")).astype(np.float64)
    mask = scarf_mask(ref, ma)
    P = premultiplied_overlay(ref, mask)
    P, end_px = move_end(P, mask, shift, ref)
    P, muzzle = head_in_front(P, mask, master.astype(np.float64), ma)
    a = np.clip(P[..., 3], 0, 255)
    rgb = np.where(a[..., None] > 0, P[..., :3] * 255.0 / np.maximum(a[..., None], 1e-9), 0.0)
    layer = np.rint(np.dstack([np.clip(rgb, 0, 255), a])).astype(np.uint8)
    layer[layer[..., 3] == 0] = 0
    out = np.array(Image.alpha_composite(Image.fromarray(master, "RGBA"), Image.fromarray(layer, "RGBA")))
    lay_a = layer[..., 3]
    out[lay_a == 0] = master[lay_a == 0]
    differs = np.any(out != master, axis=-1)
    assert not (differs & (lay_a == 0)).any(), "a pixel outside the scarf differs from the Master"
    if verbose:
        ys, xs = np.nonzero(lay_a >= 128)
        print(f"scarf from the reference: {int(mask.sum())} px; the hanging end ({end_px} px) moved {shift} px right; "
              f"the scarf spans x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()} (alpha >= 128)")
        print(f"pixels differing from the Master: {int(differs.sum())}, all under the scarf; "
              f"muzzle px under the scarf (alpha >= 32): {int(((lay_a >= 32) & muzzle).sum())}")
    return out, lay_a


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="compare the result with the tracked v04")
    args = parser.parse_args()
    result, _ = build()
    if args.check:
        same = np.array_equal(np.array(Image.open(V04).convert("RGBA")), result)
        print(f"identical to the tracked v04: {same}")
        sys.exit(0 if same else 1)
    Image.fromarray(result, "RGBA").save(V04)
    print(f"written: {V04}")


if __name__ == "__main__":
    main()
