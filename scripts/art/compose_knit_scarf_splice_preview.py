"""EXPERIMENTAL PREVIEW (Phase 13 Step 2, docs/phase-13/step-2-knit-scarf.md §11): a cuff splice of the scarf source.

The owner asked for this as an experiment only (2026-12-09), after confirming that no shortened ImageGen source exists:
the v01 scarf source with its hanging end made shorter by a deterministic splice, then composed onto the untouched Koa
Master exactly like v02. Nothing here is approved; nothing is wired. v01, v02 and every earlier file stay unchanged.

The splice (all in premultiplied RGBA, nothing drawn, no pixel invented):
  1. Keep the scarf down to row CUT_ROW (where the hanging end has just come out below the loops).
  2. Remove REMOVED source rows of rib between the loops and the cuff: the cuff cord and the fringe (source rows from
     LOWER_FROM on, which starts in the cord's shadow strip) move up by REMOVED rows, unchanged and unscaled.
  3. The join sits in the cord's top shadow; the lower part fades in over its first FEATHER rows.
  4. The rib flares downward, so at the cut it is narrower (181 px) than the rib just above the cord (212 px). The last
     STRETCH_ROWS rows of rib above the cut are widened horizontally, gradually (1.00 at the top to the full factor at
     the cut, centred on the end), so the rib meets the cord at its original width. Vertical sizes are never changed.

Then the composition of compose_knit_scarf_v02.py (not mirrored, 353 px wide, top y 996), SHIFT_X px right of
Koa's axis: the smallest shift (re-measured: the raised fringe now hangs at the right knot's height) that leaves
the right knot and the lower cord uncovered, plus 2 px.

Outputs (both untracked, review only):
  art/accessories/candidates/knit-scarf_source_splice-preview.png   the spliced source (1024x1536 RGBA)
  art/accessories/candidates/knit-scarf_splice-preview.png          the composed candidate (the Master + the scarf)

Usage:  python -I scripts/art/compose_knit_scarf_splice_preview.py [--check]
        --check rebuilds both and compares them with the files on disk.
"""
import argparse
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CANDIDATES = ROOT / "art" / "accessories" / "candidates"
SOURCE = CANDIDATES / "knit-scarf_source_v01.png"
SPLICED = CANDIDATES / "knit-scarf_source_splice-preview.png"
CANDIDATE = CANDIDATES / "knit-scarf_splice-preview.png"

LOWER_FROM = 1055     # source row: the lower part (cord shadow strip, cord, fringe) starts here
REMOVED = 79          # source rows of rib removed: the cord and fringe move up this far (~39% of the end below the loops)
CUT_ROW = LOWER_FROM - REMOVED   # 976: the upper part ends here (the end has just left the loops)
FEATHER = 3           # rows over which the lower part fades in at the join
STRETCH_ROWS = 40     # rows of rib above the cut that widen gradually
PROBE_X = 660         # a column inside the hanging end
SHIFT_X = 58          # Koa px right of the axis: 56 (measured over 50-62) + 2 px margin


def load_v02():
    spec = importlib.util.spec_from_file_location("compose_knit_scarf_v02", HERE / "compose_knit_scarf_v02.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def end_edges(alpha, y):
    """The hanging end's left and right edge in source row y (alpha >= 128 run through PROBE_X).

    Where the end lies in front of the loops (rows above ~975) its left side has no alpha edge: there the edge
    follows the shadow crease measured in the source, x 581 at row 930 to 576 at row 975."""
    row = alpha[y] >= 128
    x0 = PROBE_X
    while x0 > 0 and row[x0 - 1]:
        x0 -= 1
    x1 = PROBE_X
    while x1 < row.size - 1 and row[x1 + 1]:
        x1 += 1
    if x0 < 560:  # joined with the loops: no alpha edge on the left
        x0 = round(581 - (y - 930) * 5 / 45)
    return x0, x1


def splice():
    src = np.array(Image.open(SOURCE).convert("RGBA")).astype(np.float64)
    a = src[..., 3]
    P = np.concatenate([src[..., :3] * (a[..., None] / 255.0), a[..., None]], axis=-1)  # premultiplied
    H, W = a.shape
    xs = np.arange(W, dtype=np.float64)
    out = P.copy()

    up_l, up_r = end_edges(a, CUT_ROW - 1)
    lo_l, lo_r = end_edges(a, LOWER_FROM)
    factor = (lo_r - lo_l + 1) / (up_r - up_l + 1)

    # 1) the last rib rows above the cut (and the FEATHER rows under the join) widen gradually
    for y in range(CUT_ROW - STRETCH_ROWS, CUT_ROW + FEATHER):
        t = min(1.0, (y - (CUT_ROW - STRETCH_ROWS) + 1) / STRETCH_ROWS)
        s = 1.0 + (factor - 1.0) * t
        l, r = end_edges(a, y)
        c_old = (l + r) / 2
        c_new = c_old + t * ((lo_l + lo_r) / 2 - (up_l + up_r) / 2)
        ramp = np.clip((xs - (l - 2)) / 3.0, 0.0, 1.0)   # the end only, soft at its left (loops stay below)
        layer = P[y] * ramp[:, None]
        src_x = c_old + (xs - c_new) / s
        new = np.stack([np.interp(src_x, xs, layer[:, k], left=0.0, right=0.0) for k in range(4)], axis=-1)
        out[y] = new + out[y] * (1.0 - new[:, 3:4] / 255.0)

    # 2) clear the old end below the join (the loops' last rows, left of the end, stay)
    for y in range(CUT_ROW + FEATHER, H):
        if y <= 984:
            l, _ = end_edges(a, y)
            out[y, l - 3:] = 0.0
        else:
            out[y] = 0.0

    # 3) the cord and fringe, moved up unchanged, fading in over FEATHER rows at the join
    lower = P[LOWER_FROM:].copy()
    k = np.ones(lower.shape[0])
    k[:FEATHER] = (np.arange(FEATHER) + 1) / (FEATHER + 1)
    lower *= k[:, None, None]
    top = LOWER_FROM - REMOVED
    region = out[top:top + lower.shape[0]]
    out[top:top + lower.shape[0]] = lower + region * (1.0 - lower[..., 3:4] / 255.0)

    alpha = np.clip(out[..., 3], 0, 255)
    rgb = np.where(alpha[..., None] > 0, out[..., :3] * 255.0 / np.maximum(alpha[..., None], 1e-9), 0.0)
    result = np.dstack([np.clip(rgb, 0, 255), alpha])
    result = np.rint(result).astype(np.uint8)
    result[result[..., 3] == 0] = 0
    ys = np.nonzero((result[..., 3] >= 128).any(1))[0]
    print(f"splice: cut at source row {CUT_ROW}, cord and fringe from row {LOWER_FROM} moved up {REMOVED} rows; "
          f"rib widened over {STRETCH_ROWS} rows by up to {factor:.3f}x ({up_r - up_l + 1} -> {lo_r - lo_l + 1} px); "
          f"scarf rows {ys.min()}-{ys.max()} (was 696-1188)")
    return result, factor


def compose(spliced_path):
    v02 = load_v02()
    v02.SOURCE = spliced_path
    v02.SHIFT_X = SHIFT_X
    return v02.compose()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="rebuild both and compare with the files on disk")
    args = parser.parse_args()
    spliced, _ = splice()
    if args.check:
        same_src = np.array_equal(np.array(Image.open(SPLICED).convert("RGBA")), spliced)
        result = compose(SPLICED)
        same = np.array_equal(np.array(Image.open(CANDIDATE).convert("RGBA")), result)
        print(f"identical to the files on disk: spliced source {same_src}, candidate {same}")
        sys.exit(0 if same_src and same else 1)
    Image.fromarray(spliced, "RGBA").save(SPLICED)
    print(f"written: {SPLICED}")
    result = compose(SPLICED)
    Image.fromarray(result, "RGBA").save(CANDIDATE)
    print(f"written: {CANDIDATE}")


if __name__ == "__main__":
    main()
