"""Turn an ImageGen accessory candidate into an app overlay, check it, export it and build a review sheet.

Phase 11 (docs/phase-11/step-1-beanie.md). An accessory candidate is an EDIT of the approved Koa
Master (the same 1024x1536 image, now wearing the item). This script never draws anything: every
overlay pixel is a candidate pixel. It only cuts the item out, aligns it to the Master and exports it.

  extract  <item> <candidate.png>   ->  art/accessories/<item>@idle.master.png (Master pixel space)
                                        art/review-phase11/<item>_extract.png (debug panels)
  export   <item>                   ->  art/accessories/<item>@idle.normalized.png (house grid)
                                        public/characters/accessories/<item>@idle.webp (+ -512)
  review   <item>                   ->  art/review-phase11/<item>_review.png (for approval)

Phase 13 reviews candidates with `--review-dir art/review-phase13 --public-dir art/review-phase13/public`
(untracked, like art/review-phase11): the build precaches every file in public/characters/accessories/,
so a candidate's WebPs go there only when the item is approved and wired. The review's combination
row finds approved items in the app's folder.

`extract --exact` (Phase 13 Step 2) is for a finished composition prepared by hand on the Master's
canvas (the owner's Photoshop export): there is nothing to cut. The overlay is every pixel where the
candidate differs from the Master, solved so that the Master with the overlay drawn over it gives the
candidate back (see `exact_overlay`). The candidate must be 1024x1536 and sit on the Master exactly.

Every step re-runs the checks; any failure exits non-zero and writes nothing to public/.

Checks (all must pass):
  - eyes: the overlay is fully transparent where the blink frame differs from the Master, so the
    idle and blink frames both show their eyes and the blink stays readable;
  - region: the overlay stays inside the item's allowed region (a hat stays above the eyes);
  - tuft: hats cover the crown tuft (character bible: "Hats must sit over the crown tuft");
  - not cropped: nothing touches the canvas edges;
  - alignment: the candidate's body (which the edit must not change) matches the Master;
  - headroom (export, head items only, Phase 13): the item reaches at most HEADROOM_LIMIT canvas px
    above the top of Koa's figure (the speech bubble rises by that much; above it a hat leaves
    the Shop preview card on wide layouts).

Reports (Phase 13): `export` prints the item's manifest `bounds` (alpha > 32 plus 8 px, measured
from the 1024 export like the beanie's and the glasses'), its headroom and both file sizes;
`review` adds a combination row (the item worn with every exported item of another slot, in the
app's paint order) and prints how many pixels it shares with each of them.

Usage:  python -I scripts/art/make_accessory.py extract beanie art/accessories/candidates/beanie_v01.png
        python -I scripts/art/make_accessory.py extract knit-scarf <composition.png> --exact
        python -I scripts/art/make_accessory.py export beanie
        python -I scripts/art/make_accessory.py review beanie
Options: --art-dir, --public-dir, --review-dir (used to dry-run the pipeline outside the repo).
"""
import argparse
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[2]
MASTER_DIR = ROOT / "art" / "master"
MASTER = MASTER_DIR / "koa_idle_neutral.master.png"
MASTER_BLINK = MASTER_DIR / "koa_idle_blink.master.png"
NORMALIZED = MASTER_DIR / "koa_idle_neutral.normalized.png"
NORMALIZED_BLINK = MASTER_DIR / "koa_idle_blink.normalized.png"
# The app's accessory frames (approved and wired items).
APP_ACCESSORIES = ROOT / "public" / "characters" / "accessories"

CREAM = (249, 238, 225)  # --cream-100
DARK = (52, 44, 40)      # a dark review background (not an app color)

# Per item, in Master (source) pixels. Only the items being produced are listed (Phase 11: two;
# Phase 13 adds one per step).
ITEMS = {
    "beanie": {
        "kind": "hat",
        "slot": "head",
        # Allowed region: between the outer ear rims, from the canvas top down to just above the
        # brows. The blink edit starts at y = 795, so a hat can never reach the eyes.
        "region": (150, 0, 874, 790),
        # The item's own color family (hue in degrees, minimum saturation): sage knit.
        "hue": (35, 120),
        "min_sat": 0.14,
        "swatch": (0x8D, 0xA4, 0x7C),  # catalog swatch (src/config/catalog.ts), compared only
    },
    # Phase 11 Step 2 (docs/phase-11/step-2-round-glasses.md §4, approved 2026-11-13).
    "round-glasses": {
        "kind": "glasses",
        "slot": "face",
        # Allowed region: across the face between the cheeks, from below the brows to above the
        # mouth. Rims around the eyes fit inside; arms reaching for the ears or frames climbing
        # into the brows fail the region check instead of being cut.
        "region": (230, 740, 795, 940),
        # The frame's color family: warm dark brown (#3a2b22 is hue 22°, saturation 0.41).
        "hue": (0, 50),
        "min_sat": 0.18,
        "swatch": (0x3A, 0x2B, 0x22),
        # Review close-up on the house grid (y0, y1, x0, x1): the face, eyes at y 821.
        "closeup": (640, 1010, 170, 854),
        # A hollow outline: the lens openings are holes in the frame, not part of the item, so the
        # cut never fills enclosed regions, keeps only changed pixels, and on a Master-preserved
        # candidate counts every exact difference from the Master as changed (see cut_item and
        # exact_changes). Every check is the same as for the beanie.
        "hollow": True,
    },
    # Phase 13 Step 1 (docs/phase-13/step-1-daisy.md): a daisy on the upper outer rim of Koa's left
    # ear (the viewer's right), on the grey fur, away from the hat brims and the headphone band.
    "daisy": {
        "kind": "ear",
        "slot": "ear",
        # Allowed region: the upper outer part of Koa's left ear and a little above it (petals may
        # rise past the ear's top), never below the brows (the blink edit starts at y = 795) and
        # clear of the right eye (x 615-680 at y 800+), to just inside the canvas edge.
        "region": (620, 480, 1010, 790),
        # The yellow center: hue 35-65 degrees, clearly saturated.
        "hue": (35, 65),
        "min_sat": 0.35,
        # The white petals (#f7f1e3: saturation 0.08), which no hue rule can pick: light colors with
        # little saturation. The pink inner ear (#e9c1c1, saturation 0.17) and the grey fur (value
        # 0.74) stay outside it.
        "light": {"min_value": 0.80, "max_sat": 0.15},
        "swatch": (0xF7, 0xF1, 0xE3),
        # Review close-up on the house grid (y0, y1, x0, x1): the left ear and the side of the head.
        "closeup": (420, 880, 500, 1010),
    },
    # Phase 13 Step 2 (docs/phase-13/step-2-knit-scarf.md): a cocoa knit scarf wrapped under the
    # muzzle, over the hoodie neckline, one end hanging in front (the reference sheet's "Scarf").
    "knit-scarf": {
        "kind": "neck",
        "slot": "neck",
        # Allowed region (plan.md §2, confirmed against the Master): from just below the mouth (its
        # line ends at y = 961; the muzzle's lowest point is y = 1044) down to the paws below the
        # hoodie's hem (y = 1280), a little wider than the shoulders (x 232-788). The blink edit
        # ends at y = 892, so the scarf can never reach the eyes. Widened at wiring (2026-12-10) from
        # y 990-1300 to hold the approved manual composition exactly (step-2-knit-scarf.md §17): its
        # soft edge reaches y 965 in the fur under the chin and its shadow y 1324 on the right paw.
        "region": (200, 964, 830, 1330),
        # Cocoa (#8b5e3c is hue 26°, saturation 0.57) and its knit shades (saturation 0.41-0.60).
        # The fur, the muzzle and the shadow under it are warm too (hue 15-30°) but at most about
        # 0.35 saturated, and the hoodie is hue 40° and up: about 0.1% of the Master's pixels in the
        # region fall in this rule.
        "hue": (10, 38),
        "min_sat": 0.40,
        "swatch": (0x8B, 0x5E, 0x3C),
        # Review close-up on the house grid (y0, y1, x0, x1): the muzzle, the neck and the chest.
        "closeup": (872, 1249, 201, 827),
        # The combination row reaches down to the chest (the default stops at the shoulders), so
        # the scarf is seen whole with the head and face items above it.
        "combo_rows": (380, 1260),
        # The extract debug panels show the muzzle down to the hoodie's hem (the default shows the head).
        "panel_rows": (900, 1340),
    },
}
# The app's paint order: Koa wears one item per slot, drawn in this order (`wornItemIds`, Phase 12).
SLOTS = ("head", "face", "neck", "ear", "body")
# Phase 13 (approved 2026-11-18): the most a head item may reach above Koa's figure, canvas px.
HEADROOM_LIMIT = 120
# How the manifest's `bounds` are measured: alpha above this in the 1024 export, plus a margin.
BOUNDS_ALPHA = 32
BOUNDS_PAD = 8
# The review close-up for items without their own: the head (house grid y0, y1, x0, x1).
HEAD_CLOSEUP = (380, 900, 170, 854)
# The review's combination row for items without their own (house grid y0, y1): the head and shoulders.
COMBO_ROWS = (380, 1080)
# The extract debug panels for items without their own (Master px y0, y1): the head.
PANEL_ROWS = (380, 1000)
TUFT_BOX = (420, 530, 620, 640)  # the crown tuft and the top of the crown, Master pixels


# ----------------------------------------------------------------------------------------- helpers

def load_rgba(path):
    return np.array(Image.open(path).convert("RGBA")).astype(np.float64)


def to_image(arr):
    return Image.fromarray(np.clip(np.rint(arr), 0, 255).astype(np.uint8), "RGBA")


def blink_region(neutral, blink, margin=4):
    """Pixels where the blink frame differs from the open-eye frame, grown by a margin."""
    diff = np.any(np.abs(neutral - blink) > 0, axis=-1)
    return ndimage.binary_dilation(diff, iterations=margin)


def hue_sat(rgb):
    r, g, b = (rgb[..., i] / 255.0 for i in range(3))
    mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    delta = mx - mn
    sat = np.where(mx > 0, delta / np.maximum(mx, 1e-9), 0)
    safe = np.maximum(delta, 1e-9)
    hue = np.where(
        mx == r, ((g - b) / safe) % 6, np.where(mx == g, (b - r) / safe + 2, (r - g) / safe + 4)
    ) * 60
    return np.where(delta > 0, hue, 0), sat


def item_color_mask(cfg, rgb):
    """Pixels in the item's colors: its hue range (with a minimum saturation) or, for items with a
    `light` rule (Phase 13: the daisy's white petals), light colors with little saturation."""
    hue, sat = hue_sat(rgb)
    lo, hi = cfg["hue"]
    mask = (hue >= lo) & (hue <= hi) & (sat >= cfg["min_sat"])
    light = cfg.get("light")
    if light:
        value = rgb[..., :3].max(axis=-1) / 255.0
        mask |= (value >= light["min_value"]) & (sat <= light["max_sat"])
    return mask


def candidate_alpha(cand):
    """True alpha if the candidate has it; otherwise key out a flat background (gate 0 §5)."""
    alpha = cand[..., 3]
    if (alpha < 250).mean() > 0.05:
        return alpha / 255.0, "alpha channel"
    h, w = alpha.shape
    corners = np.concatenate([
        cand[:32, :32, :3].reshape(-1, 3), cand[:32, w - 32:, :3].reshape(-1, 3),
        cand[h - 32:, :32, :3].reshape(-1, 3), cand[h - 32:, w - 32:, :3].reshape(-1, 3),
    ])
    bg = np.median(corners, axis=0)
    dist = np.max(np.abs(cand[..., :3] - bg), axis=-1)
    keyed = np.clip((dist - 8) / 22.0, 0, 1)
    # Only background connected to the border is removed (a cream pom-pom must survive).
    outside = ndimage.label(keyed < 0.5)[0]
    border_labels = set(np.unique(np.concatenate([outside[0], outside[-1], outside[:, 0], outside[:, -1]]))) - {0}
    is_bg = np.isin(outside, list(border_labels))
    return np.where(is_bg, keyed, 1.0), f"keyed background rgb{tuple(int(v) for v in bg)}"


def affine(img_arr, scale, dx, dy, center=(512, 1400)):
    """Resample so that out(p) = in(center + (p - center) * scale - (dx, dy))."""
    cx, cy = center
    coeffs = (scale, 0, cx - cx * scale - dx, 0, scale, cy - cy * scale - dy)
    img = to_image(img_arr)
    out = img.transform(img.size, Image.AFFINE, coeffs, resample=Image.BICUBIC, fillcolor=(0, 0, 0, 0))
    return np.array(out).astype(np.float64)


def flat_gray(arr, alpha):
    gray = arr[..., :3].mean(axis=-1)
    return gray * alpha + 128 * (1 - alpha)


def align(master, cand, cand_a, body_rows=(980, 1500)):
    """Find the scale and shift that best map the candidate's body onto the Master's body."""
    y0, y1 = body_rows
    m_gray = flat_gray(master, master[..., 3] / 255.0)[y0:y1:2, ::2]
    rgba = cand.copy()
    rgba[..., 3] = cand_a * 255
    best = (np.inf, 1.0, 0, 0)
    for scale in np.arange(0.97, 1.0301, 0.005):
        scaled = affine(rgba, scale, 0, 0)
        c_gray = flat_gray(scaled, scaled[..., 3] / 255.0)[::2, ::2]
        for sy in range(-12, 13):
            rows = c_gray[(y0 // 2) - sy:(y1 // 2) - sy]
            for sx in range(-12, 13):
                err = np.abs(np.roll(rows, sx, axis=1) - m_gray).mean()
                if err < best[0]:
                    best = (err, scale, sx * 2, sy * 2)
    _, scale, dx, dy = best
    # Refine the shift at full resolution.
    m_full = flat_gray(master, master[..., 3] / 255.0)[y0:y1]
    for ddy in range(-2, 3):
        for ddx in range(-2, 3):
            moved = affine(rgba, scale, dx + ddx, dy + ddy)
            err = np.abs(flat_gray(moved, moved[..., 3] / 255.0)[y0:y1] - m_full).mean()
            if err < best[0]:
                best = (err, scale, dx + ddx, dy + ddy)
    return best


def checker(h, w, size=24):
    yy, xx = np.mgrid[0:h, 0:w]
    tile = ((yy // size + xx // size) % 2).astype(np.float64)
    g = 200 + 40 * tile
    return np.dstack([g, g, g, np.full((h, w), 255.0)])


def over(top, bottom):
    """Alpha-composite two float RGBA arrays (0..255)."""
    return np.array(Image.alpha_composite(to_image(bottom), to_image(top))).astype(np.float64)


def flat(color, h, w):
    return np.dstack([np.full((h, w), float(c)) for c in color] + [np.full((h, w), 255.0)])


# ------------------------------------------------------------------------------------------ checks

def check_overlay(item, overlay, neutral, blink, transform=None):
    """Return a list of failures for an overlay in the pixel space of `neutral`/`blink`."""
    cfg = ITEMS[item]
    alpha = overlay[..., 3] / 255.0
    failures = []
    h, w = alpha.shape
    if (alpha > 0).sum() < 2000:
        failures.append("the overlay is almost empty")
    eyes = blink_region(neutral, blink)
    if (alpha[eyes] > 0).any():
        failures.append(f"eyes: the overlay covers {(alpha[eyes] > 0).sum()} px of the blink region")
    x0, y0, x1, y1 = cfg["region"]
    if transform:
        x0, y0, x1, y1 = transform(x0, y0, x1, y1)
    allowed = np.zeros_like(alpha, bool)
    allowed[max(0, int(y0)):int(y1), max(0, int(x0)):int(x1)] = True
    if (alpha[~allowed] > 0).any():
        failures.append(f"region: {(alpha[~allowed] > 0).sum()} px outside the allowed region")
    edge = np.concatenate([alpha[:2].ravel(), alpha[-2:].ravel(), alpha[:, :2].ravel(), alpha[:, -2:].ravel()])
    if (edge > 0).any():
        failures.append("not cropped: the overlay touches the canvas edge")
    if cfg["kind"] == "hat":
        tx0, ty0, tx1, ty1 = transform(*TUFT_BOX) if transform else TUFT_BOX
        box = (slice(int(ty0), int(ty1)), slice(int(tx0), int(tx1)))
        fur = neutral[box][..., 3] > 128
        covered = alpha[box][fur] >= 0.95
        share = covered.mean() if fur.any() else 1.0
        if share < 0.97:
            failures.append(f"tuft: only {share:.0%} of the crown tuft is covered (needs 97%)")
    return failures


def color_report(item, overlay):
    alpha = overlay[..., 3]
    px = overlay[alpha > 250][:, :3]
    med = np.median(px, axis=0) if len(px) else np.zeros(3)
    sw = np.array(ITEMS[item]["swatch"], float)
    return f"median rgb{tuple(int(v) for v in med)} vs catalog swatch rgb{tuple(int(v) for v in sw)}"


# ------------------------------------------------------------------------------------------ extract

def region_mask(cfg, shape):
    x0, y0, x1, y1 = cfg["region"]
    region = np.zeros(shape, bool)
    region[y0:y1, x0:x1] = True
    return region


def exact_changes(cfg, cand, master, scale, dx, dy, resized):
    """Hollow items only: pixels where a Master-preserved candidate differs from the Master at all.

    A frame crossing a part of the Master in its own colors (the glasses' bridge over the dark nose)
    can differ by less than the 28-level threshold. When the candidate sits on the Master exactly
    (same size, alignment scale 1 and no shift), the raw candidate is compared with the Master byte
    for byte (RGBA), so any genuine edit counts. Comparing the resampled candidate instead would
    count resampling noise. Returns None (threshold only) for solid items or any other alignment.
    """
    if not cfg.get("hollow", False) or resized or scale != 1.0 or dx != 0 or dy != 0:
        return None
    return np.any(cand != master, axis=-1)


def cut_item(cfg, changed, item_color, a_c):
    """Cut the item out of the aligned candidate: returns (solid mask, overlay alpha 0..1), or None.

    `changed` marks pixels that differ from the Master, `item_color` pixels in the item's colors,
    `a_c` is the candidate's alpha. A solid item (the beanie) has its enclosed regions filled, so
    knit texture that happens to match the fur can't punch holes in it. A hollow item
    (`"hollow": True`, the round glasses) is an outline: enclosed regions (the lens openings) are
    left alone and only changed pixels are kept, so the Master shows through the openings; its
    edge feather stays on those pixels, so no unchanged Master pixel joins the overlay.
    """
    hollow = cfg.get("hollow", False)
    fill = (lambda m: m) if hollow else ndimage.binary_fill_holes
    region = region_mask(cfg, changed.shape)
    core = changed & item_color & region
    core = ndimage.binary_opening(core, iterations=2)
    core = ndimage.binary_closing(core, iterations=6)
    labels, n = ndimage.label(core)
    if n == 0:
        return None
    sizes = ndimage.sum(core, labels, range(1, n + 1))
    keep = [i + 1 for i, s in enumerate(sizes) if s >= max(800, 0.02 * sizes.max())]
    solid = fill(np.isin(labels, keep))
    # Grow a little into the changed, non-fur edge pixels (knit shading, the brim's dark rim).
    grown = ndimage.binary_dilation(solid, iterations=3) & changed & region
    solid = fill(solid | grown) & region & (a_c > 0.02)
    if hollow:
        # Only pixels the edit actually changed: the closing never bridges unchanged Master pixels in.
        solid &= changed
    soft = ndimage.gaussian_filter(solid.astype(np.float64), 0.9)
    soft = np.where(ndimage.binary_erosion(solid, iterations=2), 1.0, soft)
    out_a = np.clip(soft, 0, 1) * a_c
    out_a[~region] = 0
    if hollow:
        out_a[~solid] = 0
    # The eye region is never cleared here: an item over the eyes must fail the check, not get a hole.
    return solid, out_a


def exact_overlay(cand, master):
    """The overlay of a finished composition (`extract --exact`): drawn over the Master, it gives the
    candidate back. Returns (overlay RGBA uint8, changed mask, pixels the candidate makes less opaque).

    Changed = the alpha differs, or the colour differs where the candidate is visible. For each
    changed pixel the overlay takes the least alpha that reproduces both the candidate's alpha and its
    colour ("over", premultiplied: A = a + A_m (1 - a), C = c a + C_m A_m (1 - a)), so a shadow over
    the hoodie becomes a translucent dark layer and the Master's texture under it stays. Where the
    candidate is fully opaque the overlay is the candidate's own pixel. An overlay can only add
    opacity: a pixel the candidate makes less opaque than the Master can't be reproduced and is
    returned for the caller to report. Unchanged pixels are fully transparent.
    """
    p, m = cand.astype(np.float64), master.astype(np.float64)
    a_p, a_m = p[..., 3] / 255.0, m[..., 3] / 255.0
    changed = (p[..., 3] != m[..., 3]) | (np.any(p[..., :3] != m[..., :3], axis=-1) & (p[..., 3] > 0))
    lighter = changed & (p[..., 3] < m[..., 3])
    target = p[..., :3] * a_p[..., None]          # premultiplied candidate
    under = m[..., :3] * a_m[..., None]           # premultiplied Master
    d = target - under
    with np.errstate(divide="ignore", invalid="ignore"):
        need_alpha = np.where(a_m < 1.0, (a_p - a_m) / (1.0 - a_m), 0.0)
        need_dark = np.where(d < 0, -d / np.maximum(under, 1e-9), 0.0).max(-1)
        need_light = np.where(d > 0, d / np.maximum(255.0 - under, 1e-9), 0.0).max(-1)
    a = np.clip(np.maximum(np.maximum(need_alpha, need_dark), need_light), 0.0, 1.0)
    a = np.ceil(np.round(a * 255.0, 6)) / 255.0   # 8-bit alpha, rounded up so the colour stays in range
    a = np.where(changed, a, 0.0)
    with np.errstate(divide="ignore", invalid="ignore"):
        rgb = np.where(a[..., None] > 0, (target - under * (1.0 - a[..., None])) / a[..., None], 0.0)
    out = np.dstack([np.clip(np.rint(rgb), 0, 255), np.rint(a * 255.0)]).astype(np.uint8)
    out[out[..., 3] == 0] = 0
    return out, changed, lighter


def extract_exact(item, candidate_path, art_dir, review_dir):
    """`extract --exact`: a finished composition on the Master's canvas becomes its overlay as is."""
    master = load_rgba(MASTER)
    blink = load_rgba(MASTER_BLINK)
    cand_img = Image.open(candidate_path).convert("RGBA")
    if cand_img.size != (1024, 1536):
        sys.exit(f"[{item}] --exact needs a 1024x1536 composition on the Master's canvas; this one is {cand_img.size}")
    cand = np.array(cand_img)
    err, scale, dx, dy = align(master, cand.astype(np.float64), cand[..., 3] / 255.0)
    print(f"[{item}] exact composition: alignment scale {scale:.3f}, shift ({dx}, {dy}) px, body mismatch {err:.1f} gray levels")
    if scale != 1.0 or dx != 0 or dy != 0:
        sys.exit(f"[{item}] --exact needs the composition to sit on the Master exactly (scale 1, no shift)")
    overlay, changed, lighter = exact_overlay(cand, master.astype(np.uint8))
    print(f"[{item}] {int(changed.sum())} px differ from the Master; the overlay keeps all of them (no cut, no feather)")
    failures = check_overlay(item, overlay.astype(np.float64), master, blink)
    if lighter.any():
        failures.append(f"exact: {int(lighter.sum())} px are less opaque than the Master; an overlay can't reproduce them")
    back = np.array(Image.alpha_composite(Image.fromarray(master.astype(np.uint8), "RGBA"),
                                          Image.fromarray(overlay, "RGBA"))).astype(int)
    c = cand.astype(int)
    # Straight colour means nothing where a pixel is almost transparent: compare premultiplied, and as
    # seen over the app's cream.
    rgb_err = np.abs(back[..., :3] * back[..., 3:4] - c[..., :3] * c[..., 3:4]).max(-1).max(initial=0) / 255.0
    alpha_err = int(np.abs(back[..., 3] - c[..., 3]).max(initial=0))
    cream = np.array(CREAM, float)
    seen = [x[..., :3] * x[..., 3:4] / 255.0 + cream * (1 - x[..., 3:4] / 255.0) for x in (back, c)]
    cream_err = np.abs(seen[0] - seen[1]).max(-1)
    outside = np.any(back != master.astype(int), axis=-1) & (overlay[..., 3] == 0)
    print(f"[{item}] the Master with the overlay vs the composition: premultiplied colour within {rgb_err:.1f}, "
          f"alpha within {alpha_err} levels; over cream within {cream_err.max():.1f} ({int((cream_err > 2).sum())} px over 2); "
          f"pixels changed outside the overlay: {int(outside.sum())}")
    if outside.any():
        failures.append(f"exact: {int(outside.sum())} px outside the overlay differ from the Master")
    print(f"[{item}] {color_report(item, overlay.astype(np.float64))}")

    review_dir.mkdir(parents=True, exist_ok=True)
    h, w = master.shape[:2]
    mask_view = flat((0, 0, 0), h, w)
    mask_view[changed] = [141, 164, 124, 255]
    ov = overlay.astype(np.float64)
    panels = [over(cand.astype(np.float64), checker(h, w)), mask_view, over(ov, checker(h, w)),
              over(ov, over(master, flat(CREAM, h, w)))]
    y0, y1 = ITEMS[item].get("panel_rows", PANEL_ROWS)
    to_image(np.concatenate([p[y0:y1] for p in panels], axis=1)).convert("RGB").save(review_dir / f"{item}_extract.png")
    print(f"[{item}] debug panels: {review_dir / f'{item}_extract.png'} (composition | changed | overlay | over the Master)")
    if failures:
        for f in failures:
            print(f"  FAIL {f}")
        sys.exit(1)
    art_dir.mkdir(parents=True, exist_ok=True)
    out = art_dir / f"{item}@idle.master.png"
    Image.fromarray(overlay, "RGBA").save(out)
    print(f"[{item}] overlay written: {out}  ({int((overlay[..., 3] > 0).sum())} px)")


def extract(item, candidate_path, art_dir, review_dir):
    cfg = ITEMS[item]
    master = load_rgba(MASTER)
    blink = load_rgba(MASTER_BLINK)
    cand_img = Image.open(candidate_path).convert("RGBA")
    resized = cand_img.size != (1024, 1536)
    if resized:
        ratio = cand_img.size[0] / cand_img.size[1]
        if abs(ratio - 1024 / 1536) > 0.005:
            sys.exit(f"candidate is {cand_img.size}; it must be a 2:3 portrait edit of the Master")
        cand_img = cand_img.resize((1024, 1536), Image.LANCZOS)
    cand = np.array(cand_img).astype(np.float64)
    cand_a, alpha_source = candidate_alpha(cand)

    err, scale, dx, dy = align(master, cand, cand_a)
    print(f"[{item}] candidate alpha: {alpha_source}")
    print(f"[{item}] alignment: scale {scale:.3f}, shift ({dx}, {dy}) px, body mismatch {err:.1f} gray levels")
    if err > 14:
        print("  WARNING: the body doesn't match the Master well; the edit may have redrawn the whole koala.")

    rgba = cand.copy()
    rgba[..., 3] = cand_a * 255
    aligned = affine(rgba, scale, dx, dy)
    a_c = aligned[..., 3] / 255.0
    a_m = master[..., 3] / 255.0

    def is_item_color(rgb):
        return item_color_mask(cfg, rgb)

    item_color = is_item_color(aligned[..., :3])
    # Changed = clearly different from the Master, or newly in the item's colors (sage can be
    # within a few levels of the warm grey fur per channel while its hue is entirely different).
    diff = np.max(np.abs(aligned[..., :3] - master[..., :3]), axis=-1)
    newly_item = item_color & ~(is_item_color(master[..., :3]) & (a_m > 0.5))
    changed = (((diff > 28) | newly_item) & (a_c > 0.5)) | ((a_c > 0.5) & (a_m < 0.5))
    # Hollow items on a Master-preserved candidate: the pixels that actually differ from the Master
    # replace the thresholded (resampled) comparison. Every pixel over the threshold differs exactly
    # too, and no unchanged Master pixel can be picked by resampling noise. The spill check below
    # keeps using `changed` exactly as before.
    picked = changed
    exact = exact_changes(cfg, cand, master, scale, dx, dy, resized)
    if exact is not None:
        picked = exact & (a_c > 0.5)
        print(f"[{item}] exact Master comparison: {int(exact.sum())} px differ from the Master "
              f"({int((picked & ~changed).sum())} of them not picked by the 28-level threshold)")
    elif cfg.get("hollow", False):
        print(f"[{item}] exact Master comparison: not available (the candidate doesn't sit on the "
              f"Master exactly); the 28-level threshold applies")

    region = region_mask(cfg, changed.shape)
    cut = cut_item(cfg, picked, item_color, a_c)
    if cut is None:
        sys.exit(f"[{item}] no {item} pixels found in the candidate (is it an edit of the Master?)")
    solid, out_a = cut

    overlay = aligned.copy()
    overlay[..., 3] = out_a * 255
    overlay[out_a <= 0.01] = 0

    failures = check_overlay(item, overlay, master, blink)
    # The region only limits the cut; it must never hide an item that runs past it (over the eyes).
    whole = ndimage.binary_opening(changed & item_color, iterations=2)
    whole_labels, _ = ndimage.label(whole)
    touching = np.unique(whole_labels[solid & whole])
    spill = np.isin(whole_labels, touching[touching > 0]) & ~region
    if spill.sum() > 200:
        ys, xs = np.nonzero(spill)
        failures.append(f"region: the {item} continues {spill.sum()} px past its allowed region "
                        f"(x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()})")
    print(f"[{item}] {color_report(item, overlay)}")

    review_dir.mkdir(parents=True, exist_ok=True)
    h, w = master.shape[:2]
    mask_view = flat((0, 0, 0), h, w)
    mask_view[picked] = [90, 90, 90, 255]
    mask_view[solid] = [141, 164, 124, 255]
    panels = [
        over(aligned, checker(h, w)),
        mask_view,
        over(overlay, checker(h, w)),
        over(overlay, over(master, flat(CREAM, h, w))),
    ]
    y0, y1 = cfg.get("panel_rows", PANEL_ROWS)
    sheet = np.concatenate([p[y0:y1] for p in panels], axis=1)
    to_image(sheet).convert("RGB").save(review_dir / f"{item}_extract.png")
    print(f"[{item}] debug panels: {review_dir / f'{item}_extract.png'} (aligned candidate | changed + kept | overlay | over the Master)")

    if failures:
        for f in failures:
            print(f"  FAIL {f}")
        sys.exit(1)
    art_dir.mkdir(parents=True, exist_ok=True)
    out = art_dir / f"{item}@idle.master.png"
    to_image(overlay).save(out)
    print(f"[{item}] overlay written: {out}  ({int((out_a > 0).sum())} px)")


# ------------------------------------------------------------------------------------------- export

def load_normalizer():
    spec = importlib.util.spec_from_file_location("normalize_export", Path(__file__).with_name("normalize_export.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def idle_transform(norm):
    """The exact idle transform of normalize_export.py: bbox, output size and offset."""
    cfg = norm.POSES["idle"]
    master = norm.clean_alpha(Image.open(norm.ART / cfg["master"]))
    bbox = master.getbbox()
    scale = norm.HEAD_WIDTH_TARGET / cfg["head_width_px"]
    bw, bh = bbox[2] - bbox[0], bbox[3] - bbox[1]
    size = (round(bw * scale), round(bh * scale))
    offset = (norm.AXIS_X - size[0] // 2, norm.GROUND_Y - size[1])
    return bbox, size, offset


def to_house_grid(norm, overlay_img, pad_out=420):
    """Apply the idle transform to a Master-space layer without cropping to the Koa bbox.

    normalize_export crops the Master to its bbox and resizes it. An accessory can reach outside
    that bbox (a pom-pom above the head), so the same per-axis scale is applied to a box extended
    by `pad_out` output pixels on every side. Pixel centers line up with the Koa frames exactly.
    """
    bbox, size, offset = idle_transform(norm)
    bw, bh = bbox[2] - bbox[0], bbox[3] - bbox[1]
    rx, ry = bw / size[0], bh / size[1]
    pad_src = int(np.ceil(pad_out * max(rx, ry))) + 4
    w, h = overlay_img.size
    padded = Image.new("RGBA", (w + 2 * pad_src, h + 2 * pad_src), (0, 0, 0, 0))
    padded.paste(overlay_img, (pad_src, pad_src))
    box = (
        bbox[0] + pad_src - pad_out * rx, bbox[1] + pad_src - pad_out * ry,
        bbox[2] + pad_src + pad_out * rx, bbox[3] + pad_src + pad_out * ry,
    )
    out_size = (size[0] + 2 * pad_out, size[1] + 2 * pad_out)
    body = padded.resize(out_size, Image.LANCZOS, box=box)
    # `body` starts pad_out pixels up and left of the Koa bbox's corner, so it goes at `offset` on a
    # canvas padded by pad_out on every side, which is then cropped back to the house grid.
    big =Image.new("RGBA", (norm.CANVAS[0] + 2 * pad_out, norm.CANVAS[1] + 2 * pad_out), (0, 0, 0, 0))
    big.alpha_composite(body, (offset[0], offset[1]))
    return norm.clean_alpha(big.crop((pad_out, pad_out, pad_out + norm.CANVAS[0], pad_out + norm.CANVAS[1])))


def grid_box(norm):
    """Maps a Master-space box to house-grid pixels (for the checks)."""
    bbox, size, offset = idle_transform(norm)
    sx, sy = size[0] / (bbox[2] - bbox[0]), size[1] / (bbox[3] - bbox[1])

    def tf(x0, y0, x1, y1):
        return (offset[0] + (x0 - bbox[0]) * sx, offset[1] + (y0 - bbox[1]) * sy,
                offset[0] + (x1 - bbox[0]) * sx, offset[1] + (y1 - bbox[1]) * sy)
    return tf


def measure_bounds(alpha):
    """The manifest `bounds` of an overlay: pixels with alpha > BOUNDS_ALPHA, plus BOUNDS_PAD on
    every side (canvas px, inclusive). The same measurement as the beanie's and the glasses'."""
    ys, xs = np.nonzero(alpha > BOUNDS_ALPHA)
    if len(xs) == 0:
        return None
    return {
        "x": int(xs.min()) - BOUNDS_PAD,
        "y": int(ys.min()) - BOUNDS_PAD,
        "width": int(xs.max() - xs.min()) + 1 + 2 * BOUNDS_PAD,
        "height": int(ys.max() - ys.min()) + 1 + 2 * BOUNDS_PAD,
    }


def figure_top():
    """The top of Koa's idle figure on the house grid (manifest `koalaPoses.idle.figure.y`)."""
    alpha = load_rgba(NORMALIZED)[..., 3]
    return int(np.nonzero(alpha.max(axis=1) > 0)[0].min())


def headroom(bounds, top):
    """How far the item reaches above Koa's figure (the app's `headroomAbove`), canvas px."""
    return max(0, top - bounds["y"]) if bounds else 0


def headroom_failure(cfg, room):
    """Head items may reach at most HEADROOM_LIMIT px above the figure (Phase 13 hard stop)."""
    if cfg.get("slot") == "head" and room > HEADROOM_LIMIT:
        return f"headroom: the {cfg['kind']} reaches {room} px above Koa's head (limit {HEADROOM_LIMIT}); stop and report"
    return None


def export(item, art_dir, public_dir):
    norm = load_normalizer()
    src = art_dir / f"{item}@idle.master.png"
    if not src.exists():
        sys.exit(f"missing {src}: run extract first")
    grid = to_house_grid(norm, Image.open(src).convert("RGBA"))
    neutral, blink = load_rgba(NORMALIZED), load_rgba(NORMALIZED_BLINK)
    grid_arr = np.array(grid).astype(np.float64)
    failures = check_overlay(item, grid_arr, neutral, blink, transform=grid_box(norm))
    bounds = measure_bounds(grid_arr[..., 3])
    room = headroom(bounds, figure_top())
    stop = headroom_failure(ITEMS[item], room)
    if stop:
        failures.append(stop)
    if failures:
        for f in failures:
            print(f"  FAIL {f}")
        sys.exit(1)
    normalized = art_dir / f"{item}@idle.normalized.png"
    grid.save(normalized)
    print(f"[{item}] {normalized}")
    public_dir.mkdir(parents=True, exist_ok=True)
    total = 0
    for w in norm.EXPORT_WIDTHS:
        img = grid if w == norm.CANVAS[0] else grid.resize((w, round(norm.CANVAS[1] * w / norm.CANVAS[0])), Image.LANCZOS)
        suffix = "" if w == norm.CANVAS[0] else f"-{w}"
        path = public_dir / f"{item}@idle{suffix}.webp"
        img.save(path, "WEBP", **norm.WEBP)
        total += path.stat().st_size
        print(f"  {path}  {img.size}  {path.stat().st_size} bytes ({path.stat().st_size / 1000:.1f} kB)")
    # The figures the wiring step needs: measured from the written 1024 export, like the manifest's.
    written = np.array(Image.open(public_dir / f"{item}@idle.webp").convert("RGBA")).astype(np.float64)
    bounds = measure_bounds(written[..., 3])
    room = headroom(bounds, figure_top())
    print(f"[{item}] bounds (manifest): {bounds}")
    print(f"[{item}] headroom above Koa's figure: {room} px"
          + (f" (head items: limit {HEADROOM_LIMIT})" if ITEMS[item].get("slot") == "head" else ""))
    print(f"[{item}] both files: {total} bytes, added to the precache when wired")


# ------------------------------------------------------------------------------------------- review

def label(img, text):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, img.width, 34), fill=(255, 255, 255))
    d.text((10, 10), text, fill=(40, 40, 40))
    return img


def webp(path):
    return np.array(Image.open(path).convert("RGBA")).astype(np.float64)


def exported_frame(item, public_dir):
    """An item's 1024 export: in `public_dir` (a candidate under review), else in the app's own
    accessory folder (the approved, wired items). None when it has no export yet."""
    for folder in (public_dir, APP_ACCESSORIES):
        path = folder / f"{item}@idle.webp"
        if path.exists():
            return path
    return None


def combination_partners(item, public_dir):
    """Exported items Koa can wear together with `item` (another slot), in the app's paint order."""
    slot = ITEMS[item]["slot"]
    found = [other for other, cfg in ITEMS.items()
             if other != item and cfg["slot"] != slot and exported_frame(other, public_dir)]
    return sorted(found, key=lambda other: SLOTS.index(ITEMS[other]["slot"]))


def overlap_report(item, public_dir):
    """Pixels the item shares with each partner in the 1024 exports (both alphas above zero)."""
    mine = webp(public_dir / f"{item}@idle.webp")[..., 3] > 0
    return {other: int((mine & (webp(exported_frame(other, public_dir))[..., 3] > 0)).sum())
            for other in combination_partners(item, public_dir)}


def paint_order(items):
    """The app's stacking order for worn items (`wornItemIds`): by slot."""
    return sorted(items, key=lambda i: SLOTS.index(ITEMS[i]["slot"]))


def review(item, public_dir, review_dir):
    """Review sheet built from the exported WebP files (exactly what the app stacks)."""

    chars = ROOT / "public" / "characters"
    rows = []
    for suffix, scale_note in (("", "1024 export"), ("-512", "512 export (shown at 2x)")):
        neutral = webp(chars / f"koa_idle_neutral{suffix}.webp")
        blink = webp(chars / f"koa_idle_blink{suffix}.webp")
        acc = webp(public_dir / f"{item}@idle{suffix}.webp")
        h, w = neutral.shape[:2]
        cells = []
        for bg_name, bg in (("cream", CREAM), ("dark", DARK)):
            for frame_name, frame in (("idle", neutral), ("blink", blink)):
                stacked = over(acc, over(frame, flat(bg, h, w)))
                cells.append((f"{item} + {frame_name} on {bg_name} ({scale_note})", stacked))
        before = over(neutral, flat(CREAM, h, w))
        cells.insert(0, (f"Master without {item} ({scale_note})", before))
        crop = (slice(int(h * 0.26), int(h * 0.93)), slice(int(w * 0.06), int(w * 0.94)))
        imgs = []
        for text, arr in cells:
            im = to_image(arr[crop]).convert("RGB")
            if suffix == "-512":
                im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
            imgs.append(label(im, text))
        row = Image.new("RGB", (sum(i.width for i in imgs) + 12 * (len(imgs) - 1), imgs[0].height), (255, 255, 255))
        x = 0
        for im in imgs:
            row.paste(im, (x, 0))
            x += im.width + 12
        rows.append(row)
    # Close-up at 1:1 of the 1024 export (the head, or the item's own window): Master vs with the item vs blink with the item.
    neutral = webp(chars / "koa_idle_neutral.webp")
    blink = webp(chars / "koa_idle_blink.webp")
    acc = webp(public_dir / f"{item}@idle.webp")
    h, w = neutral.shape[:2]
    y0, y1, x0, x1 = ITEMS[item].get("closeup", HEAD_CLOSEUP)
    head = (slice(y0, y1), slice(x0, x1))
    close = [
        label(to_image(over(neutral, flat(CREAM, h, w))[head]).convert("RGB"), "close-up: Master"),
        label(to_image(over(acc, over(neutral, flat(CREAM, h, w)))[head]).convert("RGB"), f"close-up: {item} + idle"),
        label(to_image(over(acc, over(blink, flat(CREAM, h, w)))[head]).convert("RGB"), f"close-up: {item} + blink"),
    ]
    row = Image.new("RGB", (sum(i.width for i in close) + 24, close[0].height), (255, 255, 255))
    x = 0
    for im in close:
        row.paste(im, (x, 0))
        x += im.width + 12
    rows.append(row)
    # Phase 13: the item worn with every exported item of another slot, then with all of them, in
    # the app's paint order (1024 exports on cream, the head and shoulders), with the shared pixels.
    overlaps = overlap_report(item, public_dir)
    partners = list(overlaps)
    if partners:
        combos = [[item, other] for other in partners] + ([[item, *partners]] if len(partners) > 1 else [])
        crop = (slice(*ITEMS[item].get("combo_rows", COMBO_ROWS)), slice(80, 944))
        cells = []
        for combo in combos:
            stacked = over(neutral, flat(CREAM, h, w))
            for worn in paint_order(combo):
                stacked = over(webp(exported_frame(worn, public_dir)), stacked)
            shared = ", ".join(f"{o} {overlaps[o]} px" for o in combo if o != item)
            cells.append(label(to_image(stacked[crop]).convert("RGB"), f"{' + '.join(paint_order(combo))} (shared: {shared})"))
        row = Image.new("RGB", (sum(i.width for i in cells) + 12 * (len(cells) - 1), cells[0].height), (255, 255, 255))
        x = 0
        for im in cells:
            row.paste(im, (x, 0))
            x += im.width + 12
        rows.append(row)
    for other, px in overlaps.items():
        print(f"[{item}] shares {px} px with {other} (worn together; {item} drawn "
              f"{'above' if SLOTS.index(ITEMS[item]['slot']) > SLOTS.index(ITEMS[other]['slot']) else 'below'})")
    if not overlaps:
        print(f"[{item}] no exported items of other slots to combine with")
    width = max(r.width for r in rows)
    sheet = Image.new("RGB", (width, sum(r.height for r in rows) + 24 * len(rows)), (255, 255, 255))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height + 24
    review_dir.mkdir(parents=True, exist_ok=True)
    out = review_dir / f"{item}_review.png"
    sheet.save(out)
    print(f"[{item}] review sheet: {out}  {sheet.size}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("extract", "export", "review"))
    parser.add_argument("item", choices=sorted(ITEMS))
    parser.add_argument("candidate", nargs="?")
    parser.add_argument("--art-dir", type=Path, default=ROOT / "art" / "accessories")
    parser.add_argument("--public-dir", type=Path, default=ROOT / "public" / "characters" / "accessories")
    parser.add_argument("--review-dir", type=Path, default=ROOT / "art" / "review-phase11")
    parser.add_argument("--exact", action="store_true",
                        help="extract: the candidate is a finished composition on the Master's canvas; keep every changed pixel")
    args = parser.parse_args()
    if args.exact and args.step != "extract":
        parser.error("--exact is an extract option")
    if args.step == "extract":
        if not args.candidate:
            parser.error("extract needs the candidate PNG")
        (extract_exact if args.exact else extract)(args.item, Path(args.candidate), args.art_dir, args.review_dir)
    elif args.step == "export":
        export(args.item, args.art_dir, args.public_dir)
    else:
        review(args.item, args.public_dir, args.review_dir)


if __name__ == "__main__":
    main()
