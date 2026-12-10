"""Build knit-scarf_v06 (Phase 13 Step 2, docs/phase-13/step-2-knit-scarf.md §15): the final layered composition of
the placement reference's scarf on the approved Koa Master.

The owner's direction (2026-12-10), the final attempt: the placement reference is the source of truth for the scarf;
extract the scarf with its own pixels, texture, depth and edges; extract its contact shadows on the reference's
hoodie and paw separately and transfer them to the Master as a darkening layer (the Master's own hoodie texture
stays; no reference hoodie pixels); align the two on the neck, shoulders, hoodie and drawstrings; the Master's chin
and muzzle in front of the scarf's top; both knots visible, minimal local adjustments.

Layers, bottom to top, over the untouched Master:
  1. The contact shadow: black at a varying opacity, i.e. the Master's own pixels darkened. Where the reference is
     darker than the Master within SHADOW_REACH px of the scarf (both smoothed over the knit and fleece texture, the
     two renders' overall exposure matched), that ratio is the shadow. The alignment of the two bodies, measured on the
     neck and shoulders, the hoodie, drawstrings and pocket, and the head, is the identity (at most 1 px), so the map
     is taken in place. Left out: anything above the scarf's top edge (light comes from above: that is the reference's
     own chin), both images' cords and knots with a margin, and the reference Koa wherever it isn't next to the scarf.
  2. The scarf: compose_knit_scarf_v05's extraction (the reference's own cocoa pixels and alpha, its soft rim
     against the background, the dark gaps between the fringe strands), without v05's band of reference pixels.
  3. The hanging end and its shadow move END_SHIFT px right (v05's move): the reference drew its right knot ~15 px
     left of the Master's.
  4. The Master's chin and muzzle in front of the scarf's top.

Usage:  python -I scripts/art/compose_knit_scarf_v06.py [--check] [--layer PATH]
        --check rebuilds and compares with art/accessories/candidates/knit-scarf_v06.png.
        --layer also writes the overlay layer itself (RGBA, on the Master's canvas).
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
V06 = ROOT / "art" / "accessories" / "candidates" / "knit-scarf_v06.png"

SHADOW_REACH = 30       # px from the scarf where its contact shadow is measured
SHADOW_SMOOTH = 3.0     # px: smoothing over the knit and fleece texture before the ratio
SHADOW_MAX = 0.70       # the darkest a shadow pixel gets (share of light removed)
SHADOW_FLOOR = 0.03     # below this the difference is rendering noise, not shadow
CORD_MARGIN = 8         # px around both images' drawstrings and knots
END_SHIFT = 18
EDGE_SIGMA = 0.9       # px: the scarf's edge inside Koa, softened across the boundary
EDGE_GAP = 3           # px next to the scarf not sampled: there the reference mixes scarf and hoodie (its edge)


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def luminance(a):
    return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]


def weighted_blur(x, w, sigma):
    return ndimage.gaussian_filter(x * w, sigma) / np.maximum(ndimage.gaussian_filter(w.astype(np.float64), sigma), 1e-6)


def scarf_layer(ref, scarf):
    """Premultiplied RGBA: the reference's scarf at its own colours and alpha (v05 without the shading band).

    Its edge inside Koa is softened across the boundary (EDGE_SIGMA) and the edge pixels outside the scarf take the
    nearest scarf pixel's colour, so no reference hoodie or fur pixel comes along (the contact shadow is the darkening
    layer). Against the reference's transparent background its own soft rim and alpha stay."""
    _, (iy, ix) = ndimage.distance_transform_edt(~scarf, return_indices=True)
    rgb = np.where(scarf[..., None], ref[..., :3], ref[..., :3][iy, ix])
    g = ndimage.gaussian_filter(scarf.astype(np.float64), EDGE_SIGMA)
    a = np.clip((g - 0.2) / 0.6, 0.0, 1.0)
    rim = ndimage.binary_dilation(scarf, iterations=2) & (ref[..., 3] <= 200)
    rgb = np.where(rim[..., None], ref[..., :3], rgb)
    a = np.where(rim, 1.0, a) * (ref[..., 3] / 255.0) * 255.0
    a[a < 4] = 0.0
    return np.concatenate([rgb * (a[..., None] / 255.0), a[..., None]], axis=-1)


def shadow_map(ref, master, scarf, ma):
    """The scarf's contact shadow on the reference, as a darkening share 0..SHADOW_MAX on the Master's canvas."""
    H, W = scarf.shape
    yy = np.indices((H, W))[0]
    _, sr = ma.hue_sat(ref[..., :3])
    _, sm = ma.hue_sat(master[..., :3])
    cords = (((sr < 0.30) & (ref[..., :3].max(-1) > 184)) | ((sm < 0.30) & (master[..., :3].max(-1) > 184))) & (yy > 1090)
    valid = ((master[..., 3] > 220) & (ref[..., 3] > 220)
             & ~ndimage.binary_dilation(cords, iterations=CORD_MARGIN) & ~ndimage.binary_dilation(scarf, iterations=EDGE_GAP))
    lr = weighted_blur(luminance(ref), valid, SHADOW_SMOOTH)
    lm = weighted_blur(luminance(master), valid, SHADOW_SMOOTH)
    dist = ndimage.distance_transform_edt(~scarf)
    far = valid & (dist > 35) & (dist < 70) & (yy > 1000)
    gain = float(np.median(lr[far] / np.maximum(lm[far], 1.0)))      # the two renders' overall exposure
    dark = np.clip(1.0 - lr / np.maximum(lm * gain, 1.0), 0.0, SHADOW_MAX)
    cols = np.nonzero(scarf.any(0))[0]
    top = np.full(W, H, dtype=np.float64)
    top[cols] = [np.nonzero(scarf[:, x])[0].min() for x in cols]
    keep = valid & (dist > 0) & (dist <= SHADOW_REACH) & (yy > top[None, :])
    dark = np.where(keep, dark, 0.0)
    dark = np.where(dark >= SHADOW_FLOOR, dark - SHADOW_FLOOR, 0.0)
    dark = ndimage.gaussian_filter(dark, 1.5)                          # soft, no texture of its own
    fade = np.clip((SHADOW_REACH - dist) / 10.0, 0.0, 1.0)              # fades out over the last 10 px
    return dark * fade * (master[..., 3] / 255.0), gain                 # only on Koa, never on the background


def build(verbose=True):
    ma = load("make_accessory")
    v4 = load("compose_knit_scarf_v04")
    v5 = load("compose_knit_scarf_v05")
    master = np.array(Image.open(ma.MASTER).convert("RGBA"))
    m = master.astype(np.float64)
    ref = np.array(Image.open(v4.REFERENCE).convert("RGBA")).astype(np.float64)
    H, W = master.shape[:2]

    scarf, _ = v5.scarf_mask(ref, ma, v4.ROI)
    P = scarf_layer(ref, scarf)
    dark, gain = shadow_map(ref, m, scarf, ma)

    # the hanging end, and the shadow it casts, move together
    geometry = v4.end_geometry(ref)
    end, _ = v4.end_mask(scarf, geometry)
    end[:, v5.END_RIGHT_LIMIT:] = False
    _, (iy, ix) = ndimage.distance_transform_edt(~scarf, return_indices=True)
    from_end = end[iy, ix] & (dark > 0)
    moved_dark = np.zeros_like(dark)
    moved_dark[:, END_SHIFT:] = np.where(from_end, dark, 0.0)[:, :W - END_SHIFT]
    dark = np.maximum(np.where(from_end, 0.0, dark), moved_dark)
    P, end_px = v5.move_end(v4, P, scarf, END_SHIFT, ref)
    dark = np.where(P[..., 3] >= 250, 0.0, dark)                       # never under the scarf itself

    # the scarf over its shadow (black at `dark` opacity), as one premultiplied layer
    a_s = P[..., 3:4] / 255.0
    a_d = dark[..., None]
    layer = np.concatenate([P[..., :3], (a_s + a_d * (1.0 - a_s)) * 255.0], axis=-1)

    # the Master's chin and muzzle in front
    h, s = ma.hue_sat(m[..., :3])
    v = m[..., :3].max(-1) / 255.0
    cream = (m[..., 3] > 200) & (s < 0.32) & (v > 0.62) & (h > 10) & (h < 55)
    box = np.zeros_like(cream)
    box[880:1080, 380:650] = True
    labels, _ = ndimage.label(cream & box)
    muzzle = ndimage.binary_fill_holes(labels == labels[990, 512])
    layer *= 1.0 - ndimage.gaussian_filter(muzzle.astype(np.float64), 0.8)[..., None]

    a = np.clip(layer[..., 3], 0, 255)
    rgb = np.where(a[..., None] > 0, layer[..., :3] * 255.0 / np.maximum(a[..., None], 1e-9), 0.0)
    lay = np.rint(np.dstack([np.clip(rgb, 0, 255), a])).astype(np.uint8)
    lay[lay[..., 3] == 0] = 0
    out = np.array(Image.alpha_composite(Image.fromarray(master, "RGBA"), Image.fromarray(lay, "RGBA")))
    out[lay[..., 3] == 0] = master[lay[..., 3] == 0]
    differs = np.any(out != master, axis=-1)
    assert not (differs & (lay[..., 3] == 0)).any(), "a pixel outside the layer differs from the Master"
    if verbose:
        sh = (dark > 0.02) & (P[..., 3] < 128)
        print(f"scarf from the reference: {int(scarf.sum())} px; the hanging end ({end_px} px) and its shadow moved "
              f"{END_SHIFT} px right")
        print(f"contact shadow: {int(sh.sum())} px darkened, up to {dark.max():.2f} (median {np.median(dark[sh]):.2f}); "
              f"exposure ratio of the two renders {gain:.3f}")
        print(f"pixels differing from the Master: {int(differs.sum())}, all under the layer")
    return out, lay


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="compare the result with the tracked v06")
    parser.add_argument("--layer", type=Path, help="also write the overlay layer (RGBA, the Master's canvas)")
    args = parser.parse_args()
    result, lay = build()
    if args.layer:
        args.layer.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(lay, "RGBA").save(args.layer)
        print(f"layer written: {args.layer}")
    if args.check:
        same = np.array_equal(np.array(Image.open(V06).convert("RGBA")), result)
        print(f"identical to the tracked v06: {same}")
        sys.exit(0 if same else 1)
    Image.fromarray(result, "RGBA").save(V06)
    print(f"written: {V06}")


if __name__ == "__main__":
    main()
