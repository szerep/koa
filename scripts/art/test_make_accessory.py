"""Tests for make_accessory.py: the hollow (outline) cut, the unchanged checks, and the Phase 13
additions (the light-color rule, the export report with the headroom stop, the overlap report).

Run:  python -I scripts/art/test_make_accessory.py
      KOA_ART_SLOW=1 python -I scripts/art/test_make_accessory.py   (adds the alignment, the hollow
      end-to-end extracts, the synthetic daisy and scarf end to end, the scarf's alignment, and the
      beanie, round-glasses, daisy and knit-scarf
      regressions, which re-extract beanie_v02, round-glasses_v05, daisy_v01 and knit-scarf_manual_v01
      (the last with --exact) and compare them with the committed overlays; daisy_v01 is also rebuilt
      from its source by compose_daisy_v01.py)
"""
import contextlib
import importlib.util
import io
import os
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("make_accessory", HERE / "make_accessory.py")
ma = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ma)

SLOW = os.environ.get("KOA_ART_SLOW") == "1"
H, W = 1536, 1024
GLASSES = ma.ITEMS["round-glasses"]
BEANIE = ma.ITEMS["beanie"]
DAISY = ma.ITEMS["daisy"]
SCARF = ma.ITEMS["knit-scarf"]
ACCESSORIES = ma.ROOT / "public" / "characters" / "accessories"
LEFT_EYE, RIGHT_EYE = (383, 841), (646, 841)


def ring(cx, cy, r_in, r_out):
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.hypot(xx - cx, yy - cy)
    return (d >= r_in) & (d <= r_out)


def disc(cx, cy, r):
    return ring(cx, cy, -1, r)


def glasses_frame():
    """Two closed round rims around the eyes and a bridge between them (inside the allowed region)."""
    frame = ring(*LEFT_EYE, 80, 92) | ring(*RIGHT_EYE, 80, 92)
    frame[835:847, 475:555] = True  # bridge
    return frame


def cut(cfg, frame):
    """cut_item on a candidate where exactly `frame` changed and is in the item's colors."""
    return ma.cut_item(cfg, frame, frame, np.ones((H, W)))


class HollowCut(unittest.TestCase):
    def test_round_glasses_is_the_only_hollow_item(self):
        self.assertIs(GLASSES.get("hollow"), True)
        self.assertFalse(BEANIE.get("hollow", False))

    def test_closed_frame_does_not_fill_its_lens_interior(self):
        solid, out_a = cut(GLASSES, glasses_frame())
        for cx, cy in (LEFT_EYE, RIGHT_EYE):
            self.assertFalse(solid[disc(cx, cy, 78)].any())
            self.assertTrue(solid[ring(cx, cy, 82, 90)].all())

    def test_pixels_inside_the_lens_opening_are_transparent(self):
        _, out_a = cut(GLASSES, glasses_frame())
        for cx, cy in (LEFT_EYE, RIGHT_EYE):
            # The 0.9 px feather reaches 4 px per axis (5.7 px diagonally): beyond that the opening
            # is exactly 0. extract() zeroes overlay pixels at alpha <= 0.01, which clears the
            # opening from 3 px inside the rim; right at the rim only the faint feather edge remains.
            self.assertEqual(out_a[disc(cx, cy, 73)].max(), 0.0)
            self.assertFalse((out_a[disc(cx, cy, 77)] > 0.01).any())
            self.assertLess(out_a[disc(cx, cy, 79)].max(), 0.5)

    def test_hollow_cut_keeps_only_changed_pixels(self):
        frame = glasses_frame()
        solid, _ = cut(GLASSES, frame)
        self.assertFalse((solid & ~frame).any())

    def test_same_frame_through_the_solid_cut_is_filled(self):
        # The beanie's behavior on the same shape: enclosed regions become item pixels.
        solid, _ = cut(dict(GLASSES, hollow=False), glasses_frame())
        self.assertTrue(solid[disc(*LEFT_EYE, 78)].all())

    def test_overlay_through_the_eye_check_passes_hollow_and_fails_filled(self):
        master, blink = ma.load_rgba(ma.MASTER), ma.load_rgba(ma.MASTER_BLINK)

        def overlay(cfg):
            _, out_a = cut(cfg, glasses_frame())
            ov = np.zeros((H, W, 4))
            ov[..., :3] = GLASSES["swatch"]
            ov[..., 3] = out_a * 255
            return ov

        self.assertEqual(ma.check_overlay("round-glasses", overlay(GLASSES), master, blink), [])
        filled = ma.check_overlay("round-glasses", overlay(dict(GLASSES, hollow=False)), master, blink)
        self.assertTrue(any(f.startswith("eyes:") for f in filled), filled)

    def test_beanie_cut_still_fills_enclosed_regions(self):
        # A closed knit outline with a fur-matching (unchanged) patch inside: filled, as before.
        frame = ring(512, 600, 60, 110)
        solid, out_a = cut(BEANIE, frame)
        self.assertTrue(solid[disc(512, 600, 60)].all())
        self.assertEqual(out_a[disc(512, 600, 55)].min(), 1.0)

    def test_nothing_to_cut_returns_none(self):
        empty = np.zeros((H, W), bool)
        self.assertIsNone(cut(GLASSES, empty))


class ChecksUnchanged(unittest.TestCase):
    """The checks are shared by both cuts; a hollow item gets no exemption."""

    @classmethod
    def setUpClass(cls):
        cls.master, cls.blink = ma.load_rgba(ma.MASTER), ma.load_rgba(ma.MASTER_BLINK)
        cls.eyes = ma.blink_region(cls.master, cls.blink)

    def glasses_overlay(self, extra=None):
        _, out_a = cut(GLASSES, glasses_frame())
        ov = np.zeros((H, W, 4))
        ov[..., :3] = GLASSES["swatch"]
        ov[..., 3] = out_a * 255
        if extra is not None:
            ov[extra] = [*GLASSES["swatch"], 255]
        return ov

    def check(self, ov):
        return ma.check_overlay("round-glasses", ov, self.master, self.blink)

    def test_clean_glasses_pass(self):
        self.assertEqual(self.check(self.glasses_overlay()), [])

    def test_blink_region_is_the_one_from_the_masters(self):
        # The eye check's region: where the blink differs from the Master, grown by 4 px.
        ys, xs = np.nonzero(self.eyes)
        self.assertTrue(self.eyes[LEFT_EYE[1], LEFT_EYE[0]] and self.eyes[RIGHT_EYE[1], RIGHT_EYE[0]])
        self.assertGreater(ys.min(), 740)
        self.assertLess(ys.max(), 940)

    def test_a_genuine_pixel_over_the_eye_still_fails(self):
        one = np.zeros((H, W), bool)
        one[LEFT_EYE[1], LEFT_EYE[0]] = True
        self.assertEqual(self.check(self.glasses_overlay(one)), ["eyes: the overlay covers 1 px of the blink region"])

    def test_a_faint_pixel_over_the_eye_still_fails(self):
        ov = self.glasses_overlay()
        ov[RIGHT_EYE[1], RIGHT_EYE[0]] = [*GLASSES["swatch"], 1]
        self.assertEqual(self.check(ov), ["eyes: the overlay covers 1 px of the blink region"])

    def test_region_check_unchanged(self):
        out = np.zeros((H, W), bool)
        out[700:710, 500:520] = True  # above y 740, in the brows
        self.assertEqual(self.check(self.glasses_overlay(out)), ["region: 200 px outside the allowed region"])

    def test_crop_check_unchanged(self):
        ov = self.glasses_overlay()
        ov[0, 600] = [*GLASSES["swatch"], 255]
        fails = self.check(ov)
        self.assertIn("not cropped: the overlay touches the canvas edge", fails)

    def test_empty_overlay_fails(self):
        self.assertEqual(self.check(np.zeros((H, W, 4)))[0], "the overlay is almost empty")

    def test_colour_report_unchanged(self):
        self.assertEqual(ma.color_report("round-glasses", self.glasses_overlay()),
                         "median rgb(58, 43, 34) vs catalog swatch rgb(58, 43, 34)")

    @unittest.skipUnless(SLOW, "set KOA_ART_SLOW=1")
    def test_alignment_of_the_master_with_itself(self):
        err, scale, dx, dy = ma.align(self.master, self.master, self.master[..., 3] / 255.0)
        self.assertAlmostEqual(scale, 1.0, places=6)
        self.assertEqual((dx, dy), (0, 0))
        self.assertLess(err, 1.0)  # bicubic resampling at identity leaves a fraction of a gray level


class ExactChanges(unittest.TestCase):
    """Hollow items on a Master-preserved candidate: every exact difference from the Master counts."""

    @classmethod
    def setUpClass(cls):
        cls.master = ma.load_rgba(ma.MASTER)

    def test_only_hollow_items_on_an_exactly_placed_candidate(self):
        cand = self.master.copy()
        cand[841, 520, 0] += 1
        self.assertIsNone(ma.exact_changes(BEANIE, cand, self.master, 1.0, 0, 0, False))
        self.assertIsNone(ma.exact_changes(GLASSES, cand, self.master, 1.0, 0, 0, True))     # resized
        self.assertIsNone(ma.exact_changes(GLASSES, cand, self.master, 1.005, 0, 0, False))  # rescaled
        self.assertIsNone(ma.exact_changes(GLASSES, cand, self.master, 1.0, 2, 0, False))    # shifted
        exact = ma.exact_changes(GLASSES, cand, self.master, 1.0, 0, 0, False)
        self.assertEqual(int(exact.sum()), 1)
        self.assertTrue(exact[841, 520])

    def test_a_one_level_difference_counts(self):
        cand = self.master.copy()
        cand[800, 500, 2] -= 1
        cand[801, 500, 3] = 254 if self.master[801, 500, 3] == 255 else 255  # alpha counts too
        exact = ma.exact_changes(GLASSES, cand, self.master, 1.0, 0, 0, False)
        self.assertEqual(int(exact.sum()), 2)

    def test_hollow_feather_stays_on_changed_pixels(self):
        frame = glasses_frame()
        _, out_a = cut(GLASSES, frame)
        self.assertFalse((out_a[~frame] > 0).any())
        # The solid cut still feathers past its pixels, as before.
        _, solid_a = cut(dict(GLASSES, hollow=False), frame)
        self.assertTrue((solid_a[~frame] > 0).any())


FRAME_ON_NOSE = (86, 68, 58)  # a uniform dark frame brown, close to the Master's nose (~87, 74, 70)


def master_preserved_candidate(master, frame):
    """A test candidate: the Master's bytes, with `frame` pixels changed. Where the frame crosses the
    Master's dark nose it is a uniform brown close to the nose's own color (many pixels within the
    28-level threshold); elsewhere it is the catalog brown (well above it). Returns the candidate
    and the frame pixels within 28 levels of the Master (the ones the threshold alone rejects)."""
    cand = master.copy()
    gray = master[..., :3].mean(-1)
    nose = np.zeros(gray.shape, bool)
    nose[760:960, 440:592] = True
    nose &= (gray < 110) & (master[..., 3] > 250)
    cand[frame & nose] = [*FRAME_ON_NOSE, 255]
    cand[frame & ~nose] = [*GLASSES["swatch"], 255]
    diff = np.abs(cand[..., :3] - master[..., :3]).max(-1)
    return cand, frame & (diff <= 28)


@unittest.skipUnless(SLOW, "set KOA_ART_SLOW=1")
class HollowExtractEndToEnd(unittest.TestCase):
    """The real extract() on Master-preserved test candidates (each run takes about 30 s)."""

    @classmethod
    def setUpClass(cls):
        cls.master = ma.load_rgba(ma.MASTER)

    def run_extract(self, cand):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "cand.png"
        Image.fromarray(cand.astype(np.uint8), "RGBA").save(path)
        ma.extract("round-glasses", path, Path(tmp.name) / "art", Path(tmp.name) / "review")
        return np.array(Image.open(Path(tmp.name) / "art" / "round-glasses@idle.master.png")).astype(np.float64)

    def test_faint_frame_over_the_nose_is_kept_and_the_lenses_stay_open(self):
        frame = glasses_frame()
        cand, faint = master_preserved_candidate(self.master, frame)
        diff = np.abs(cand[..., :3] - self.master[..., :3]).max(-1)
        self.assertGreater(int(faint.sum()), 1000)
        self.assertGreater(int((faint & (diff <= 10)).sum()), 300)
        # The threshold alone loses them (the cut before this change):
        a_c = cand[..., 3] / 255
        lo, hi = GLASSES["hue"]
        hue, sat = ma.hue_sat(cand[..., :3])
        in_color = (hue >= lo) & (hue <= hi) & (sat >= GLASSES["min_sat"])
        _, old_a = ma.cut_item(GLASSES, (diff > 28) & (a_c > 0.5), in_color, a_c)
        self.assertLess((old_a[faint] > 0).mean(), 0.5)
        overlay = self.run_extract(cand)
        a = overlay[..., 3]
        # 1. Frame pixels within 28 levels of the Master's nose (some within 1-10 levels) are kept.
        self.assertTrue((a[faint] > 0).all())
        # 2. Frame pixels above the 28-level threshold are kept too.
        strong = frame & ~faint
        self.assertGreater((a[strong] > 0).mean(), 0.97)
        # 3. The lens openings stay transparent.
        for cx, cy in (LEFT_EYE, RIGHT_EYE):
            self.assertEqual(a[disc(cx, cy, 79)].max(), 0)
        # No unchanged Master pixel joins the overlay, and the overlay passes the unchanged checks.
        self.assertFalse((a[~frame] > 0).any())
        self.assertEqual(ma.check_overlay("round-glasses", overlay, self.master, ma.load_rgba(ma.MASTER_BLINK)), [])

    def test_a_faint_frame_over_an_eye_still_fails_the_eye_check(self):
        # 4. A real hollow-accessory pixel over an eye: a small rim right around the left eye, only
        # a few levels off the Master (kept by the exact comparison), must fail the eye check.
        frame = glasses_frame() | ring(*LEFT_EYE, 20, 30)
        cand, _ = master_preserved_candidate(self.master, frame)
        over_eye = ring(*LEFT_EYE, 20, 30)
        cand[over_eye, :3] = np.clip(self.master[over_eye, :3] + [6, 0, -6], 0, 255)
        cand[over_eye, 3] = 255
        with self.assertRaises(SystemExit) as stop:
            self.run_extract(cand)
        self.assertEqual(stop.exception.code, 1)


    def test_an_arm_past_the_allowed_region_still_fails_the_spill_check(self):
        # 6. The spill check is unchanged: an arm running from the rim out past x 230 to the ear.
        frame = glasses_frame()
        frame[835:845, 180:300] = True
        cand, _ = master_preserved_candidate(self.master, frame)
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as stop:
            self.run_extract(cand)
        self.assertEqual(stop.exception.code, 1)
        self.assertIn("FAIL region: the round-glasses continues", out.getvalue())


class ExactOverlay(unittest.TestCase):
    """`extract --exact` (Phase 13 Step 2): a finished composition becomes the overlay that, drawn
    over the Master, gives it back, keeping every changed pixel (shadows included)."""

    @staticmethod
    def back(master, overlay):
        return np.array(Image.alpha_composite(Image.fromarray(master, "RGBA"), Image.fromarray(overlay, "RGBA"))).astype(int)

    def setUp(self):
        rng = np.random.default_rng(7)
        m = np.zeros((40, 40, 4), np.uint8)
        m[..., :3] = rng.integers(60, 200, (40, 40, 3))
        m[..., 3] = 253                       # the Master's body is not quite opaque
        m[:, :6, 3] = rng.integers(20, 200, (40, 6))   # a soft outline
        m[:, :3, 3] = 0                       # and the background
        self.master = m

    def test_unchanged_pixels_stay_transparent(self):
        overlay, changed, lighter = ma.exact_overlay(self.master.copy(), self.master)
        self.assertFalse(changed.any() or lighter.any())
        self.assertFalse(overlay.any())

    def test_an_opaque_item_pixel_is_the_composition_s_own(self):
        cand = self.master.copy()
        cand[10:20, 10:20] = (139, 94, 60, 255)
        overlay, changed, _ = ma.exact_overlay(cand, self.master)
        self.assertTrue((overlay[10:20, 10:20] == (139, 94, 60, 255)).all())
        self.assertEqual(int(changed.sum()), 100)

    def test_a_shadow_keeps_the_master_s_texture_under_a_translucent_dark_layer(self):
        cand = self.master.copy()
        cand[20:30, 10:30, :3] = np.rint(cand[20:30, 10:30, :3] * 0.7).astype(np.uint8)
        overlay, _, _ = ma.exact_overlay(cand, self.master)
        a = overlay[20:30, 10:30, 3]
        self.assertTrue((a > 0).all() and (a < 128).all())
        back = self.back(self.master, overlay)
        self.assertLessEqual(np.abs(back[20:30, 10:30, :3] - cand[20:30, 10:30, :3].astype(int)).max(), 1)

    def test_the_master_with_the_overlay_gives_the_composition_back(self):
        rng = np.random.default_rng(3)
        cand = self.master.copy()
        cand[5:35, 6:30, :3] = rng.integers(0, 256, (30, 24, 3))   # any new colour on the body
        cand[5:35, 0:6] = np.dstack([rng.integers(0, 256, (30, 6, 3)), np.full((30, 6), 255)])  # an item over the outline
        overlay, changed, lighter = ma.exact_overlay(cand, self.master)
        self.assertFalse(lighter.any())
        back, c = self.back(self.master, overlay), cand.astype(int)
        pre = lambda x: x[..., :3] * x[..., 3:4] / 255.0
        # Within 8-bit rounding (the overlay's alpha and colour are each rounded once).
        self.assertLessEqual(np.abs(pre(back) - pre(c)).max(), 1.5)
        self.assertLessEqual(np.abs(back[..., 3] - c[..., 3]).max(), 3)
        # Nothing changes where the overlay is transparent.
        clear = overlay[..., 3] == 0
        self.assertTrue((back[clear] == self.master[clear].astype(int)).all())

    def test_a_new_colour_on_a_translucent_pixel_keeps_its_premultiplied_colour(self):
        # An overlay only adds opacity: recolouring a translucent outline pixel without making it more
        # opaque can't be exact, so the colour (premultiplied) is kept and the alpha rises, never falls.
        cand = self.master.copy()
        cand[10, 4] = (20, 200, 240, self.master[10, 4, 3])
        overlay, _, _ = ma.exact_overlay(cand, self.master)
        back, c = self.back(self.master, overlay)[10, 4], cand[10, 4].astype(int)
        self.assertGreaterEqual(back[3], c[3])
        self.assertLessEqual(np.abs(back[:3] * back[3] - c[:3] * c[3]).max() / 255.0, 1.5)

    def test_a_pixel_made_less_opaque_is_reported(self):
        cand = self.master.copy()
        cand[30, 30, 3] = 100
        _, _, lighter = ma.exact_overlay(cand, self.master)
        self.assertEqual(int(lighter.sum()), 1)

    def test_a_composition_off_the_master_s_canvas_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "small.png"
            Image.new("RGBA", (512, 768)).save(path)
            with self.assertRaises(SystemExit) as stop, contextlib.redirect_stdout(io.StringIO()):
                ma.extract_exact("knit-scarf", path, Path(tmp) / "art", Path(tmp) / "review")
            self.assertIn("1024x1536", str(stop.exception.code))


@unittest.skipUnless(SLOW, "set KOA_ART_SLOW=1")
class KnitScarfRegression(unittest.TestCase):
    """Phase 13 Step 2: the owner's manual composition (approved 2026-12-10), extracted with --exact."""

    SOURCE = ma.ROOT / "art/accessories/candidates/knit-scarf_manual_v01..png"

    def test_the_manual_composition_extracts_to_the_committed_overlay(self):
        before = self.SOURCE.read_bytes()
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()) as out:
            ma.extract_exact("knit-scarf", self.SOURCE, Path(tmp) / "art", Path(tmp) / "review")
            new = np.array(Image.open(Path(tmp) / "art" / "knit-scarf@idle.master.png"))
        committed = np.array(Image.open(ma.ROOT / "art/accessories/knit-scarf@idle.master.png"))
        self.assertTrue(np.array_equal(new, committed))
        self.assertIn("pixels changed outside the overlay: 0", out.getvalue())
        self.assertEqual(self.SOURCE.read_bytes(), before)

    def test_the_master_with_the_overlay_is_the_composition(self):
        master = np.array(Image.open(ma.MASTER).convert("RGBA"))
        cand = np.array(Image.open(self.SOURCE).convert("RGBA")).astype(int)
        overlay = np.array(Image.open(ma.ROOT / "art/accessories/knit-scarf@idle.master.png"))
        back = ExactOverlay.back(master, overlay)
        pre = lambda x: x[..., :3] * x[..., 3:4] / 255.0
        self.assertLessEqual(np.abs(pre(back) - pre(cand)).max(), 1.0)
        clear = overlay[..., 3] == 0
        self.assertTrue((back[clear] == master[clear].astype(int)).all())

    def test_the_scarf_picture_is_rebuilt_from_the_owner_s_preview_image(self):
        # The Shop/Wardrobe picture (step-2-knit-scarf.md §18): the owner's preview image, transparent
        # margin trimmed, scaled uniformly onto the manifest box at 1x; the source and the frames unchanged.
        tspec = importlib.util.spec_from_file_location("make_knit_scarf_thumb", HERE / "make_knit_scarf_thumb.py")
        thumb = importlib.util.module_from_spec(tspec)
        tspec.loader.exec_module(thumb)
        before = thumb.SOURCE.read_bytes()
        with contextlib.redirect_stdout(io.StringIO()):
            canvas = thumb.build()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "knit-scarf@thumb.webp"
            canvas.save(path, "WEBP", **thumb.WEBP)
            rebuilt = np.array(Image.open(path).convert("RGBA"))
        tracked = np.array(Image.open(ACCESSORIES / "knit-scarf@thumb.webp").convert("RGBA"))
        self.assertTrue(np.array_equal(rebuilt, tracked))
        self.assertEqual(tracked.shape[:2], (297, 471))
        self.assertEqual(thumb.BOUNDS, ma.measure_bounds(ma.webp(ACCESSORIES / "knit-scarf@idle.webp")[..., 3]))
        # The whole scarf (alpha above the trim threshold) is on the picture, clear of its edges.
        a = tracked[..., 3] > thumb.TRIM_ALPHA
        self.assertFalse(a[:2].any() or a[-2:].any() or a[:, :2].any() or a[:, -2:].any())
        self.assertEqual(thumb.SOURCE.read_bytes(), before)


@unittest.skipUnless(SLOW, "set KOA_ART_SLOW=1")
class BeanieRegression(unittest.TestCase):
    def test_beanie_v02_extracts_to_the_committed_overlay(self):
        with tempfile.TemporaryDirectory() as tmp:
            ma.extract("beanie", ma.ROOT / "art/accessories/candidates/beanie_v02.png", Path(tmp) / "art", Path(tmp) / "review")
            new = np.array(Image.open(Path(tmp) / "art" / "beanie@idle.master.png"))
        committed = np.array(Image.open(ma.ROOT / "art/accessories/beanie@idle.master.png"))
        self.assertTrue(np.array_equal(new, committed))


@unittest.skipUnless(SLOW, "set KOA_ART_SLOW=1")
class RoundGlassesRegression(unittest.TestCase):
    """Phase 13: the color-rule refactor must not change the approved glasses either."""

    def test_round_glasses_v05_extracts_to_the_committed_overlay(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            ma.extract("round-glasses", ma.ROOT / "art/accessories/candidates/round-glasses_v05.png",
                       Path(tmp) / "art", Path(tmp) / "review")
            new = np.array(Image.open(Path(tmp) / "art" / "round-glasses@idle.master.png"))
        committed = np.array(Image.open(ma.ROOT / "art/accessories/round-glasses@idle.master.png"))
        self.assertTrue(np.array_equal(new, committed))


@unittest.skipUnless(SLOW, "set KOA_ART_SLOW=1")
class DaisyRegression(unittest.TestCase):
    """Phase 13 Step 1: the approved daisy_v01 (composed from the standalone source, approved 2026-11-29)."""

    def test_daisy_v01_extracts_to_the_committed_overlay(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            ma.extract("daisy", ma.ROOT / "art/accessories/candidates/daisy_v01.png", Path(tmp) / "art", Path(tmp) / "review")
            new = np.array(Image.open(Path(tmp) / "art" / "daisy@idle.master.png"))
        committed = np.array(Image.open(ma.ROOT / "art/accessories/daisy@idle.master.png"))
        self.assertTrue(np.array_equal(new, committed))

    def test_daisy_v01_is_rebuilt_from_its_source(self):
        cspec = importlib.util.spec_from_file_location("compose_daisy_v01", HERE / "compose_daisy_v01.py")
        compose = importlib.util.module_from_spec(cspec)
        cspec.loader.exec_module(compose)
        with contextlib.redirect_stdout(io.StringIO()):
            rebuilt = compose.compose()
        tracked = np.array(Image.open(compose.V01).convert("RGBA"))
        self.assertTrue(np.array_equal(rebuilt, tracked))
        # Master preserved: outside the flower, every byte is the Master's.
        master = np.array(Image.open(ma.MASTER).convert("RGBA"))
        differs = np.any(tracked != master, axis=-1)
        ys, xs = np.nonzero(differs)
        x0, y0, x1, y1 = DAISY["region"]
        self.assertTrue(x0 <= xs.min() and xs.max() < x1 and y0 <= ys.min() and ys.max() < y1)

    def test_daisy_picture_is_rebuilt_from_its_source_at_3x_its_box(self):
        # The Shop/Wardrobe picture (docs/phase-13/step-1-daisy.md §8): the manifest box at 3x, drawn
        # from the 664 px source; the in-game frames are separate and unchanged.
        tspec = importlib.util.spec_from_file_location("make_daisy_thumb", HERE / "make_daisy_thumb.py")
        thumb = importlib.util.module_from_spec(tspec)
        tspec.loader.exec_module(thumb)
        with contextlib.redirect_stdout(io.StringIO()):
            canvas, webp = thumb.build()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "daisy@thumb.webp"
            canvas.save(path, "WEBP", **webp)
            rebuilt = np.array(Image.open(path).convert("RGBA"))
        tracked = np.array(Image.open(ACCESSORIES / "daisy@thumb.webp").convert("RGBA"))
        self.assertTrue(np.array_equal(rebuilt, tracked))
        self.assertEqual(tracked.shape[:2], (252, 258))
        self.assertEqual(thumb.BOUNDS, ma.measure_bounds(ma.webp(ACCESSORIES / "daisy@idle.webp")[..., 3]))
        ys, xs = np.nonzero(tracked[..., 3] > 32)
        self.assertEqual((xs.max() - xs.min() + 1, ys.max() - ys.min() + 1), (206, 206))


# --------------------------------------------------------------------------------- Phase 13 Step 1

PETAL, PETAL_SHADE, DAISY_CENTER = (247, 241, 227), (226, 219, 204), (242, 193, 78)
FUR, INNER_EAR_PINK, HOODIE = (182, 187, 188), (233, 193, 193), (122, 148, 96)
DAISY_AT = (850, 640)  # Master px: the upper outer rim of Koa's left ear (the viewer's right)


def colors(*rgbs):
    return np.array([rgbs], float)


def daisy_shape():
    """A synthetic daisy: a white flower head (radius 38) with a yellow center (radius 12)."""
    return disc(*DAISY_AT, 38), disc(*DAISY_AT, 12)


class LightNeutralColor(unittest.TestCase):
    """Addition (a): the daisy's white petals are item colors; Koa's own colors around them aren't."""

    def test_petals_and_center_are_daisy_colors(self):
        self.assertTrue(ma.item_color_mask(DAISY, colors(PETAL, PETAL_SHADE, DAISY_CENTER)).all())

    def test_fur_pink_inner_ear_and_hoodie_are_not(self):
        self.assertFalse(ma.item_color_mask(DAISY, colors(FUR, INNER_EAR_PINK, HOODIE)).any())

    def test_items_without_a_light_rule_are_unchanged(self):
        master = ma.load_rgba(ma.MASTER)[..., :3]
        hue, sat = ma.hue_sat(master)
        for cfg in (BEANIE, GLASSES):
            lo, hi = cfg["hue"]
            old = (hue >= lo) & (hue <= hi) & (sat >= cfg["min_sat"])
            self.assertTrue(np.array_equal(ma.item_color_mask(cfg, master), old))
        self.assertFalse(ma.item_color_mask(BEANIE, colors(PETAL)).any())

    def test_the_petals_are_cut_only_with_the_light_rule(self):
        head, center = daisy_shape()
        cand = np.zeros((H, W, 3))
        cand[head] = PETAL
        cand[center] = DAISY_CENTER
        solid, _ = ma.cut_item(DAISY, head, ma.item_color_mask(DAISY, cand), np.ones((H, W)))
        self.assertGreater(solid[head].mean(), 0.97)
        # Without it only the small yellow center is in the item's colors: too small to be kept,
        # so the cut keeps nothing at all.
        no_light = dict(DAISY, light=None)
        kept, _ = ma.cut_item(no_light, head, ma.item_color_mask(no_light, cand), np.ones((H, W)))
        self.assertFalse(kept.any())


class DaisyItem(unittest.TestCase):
    def test_slots_follow_the_app(self):
        self.assertEqual(ma.SLOTS, ("head", "face", "neck", "ear", "body"))
        self.assertEqual({k: v["slot"] for k, v in ma.ITEMS.items()},
                         {"beanie": "head", "round-glasses": "face", "daisy": "ear", "knit-scarf": "neck"})

    def test_region_keeps_clear_of_the_eyes_and_inside_the_canvas(self):
        master, blink = ma.load_rgba(ma.MASTER), ma.load_rgba(ma.MASTER_BLINK)
        eyes = ma.blink_region(master, blink)
        region = ma.region_mask(DAISY, eyes.shape)
        self.assertFalse((region & eyes).any())
        x0, y0, x1, y1 = DAISY["region"]
        self.assertTrue(0 < x0 < x1 < W - 2 and 0 < y0 < y1 < H)
        self.assertTrue(region[DAISY_AT[1], DAISY_AT[0]])

    def test_no_tuft_rule_for_the_daisy(self):
        self.assertNotEqual(DAISY["kind"], "hat")


class ExportReport(unittest.TestCase):
    """Addition (d): the figures the wiring step needs, measured like the existing manifest entries."""

    def test_bounds_reproduce_the_manifest_entries(self):
        beanie = ma.webp(ACCESSORIES / "beanie@idle.webp")[..., 3]
        glasses = ma.webp(ACCESSORIES / "round-glasses@idle.webp")[..., 3]
        # src/features/koala/manifest.ts
        self.assertEqual(ma.measure_bounds(beanie), {"x": 289, "y": 456, "width": 443, "height": 320})
        self.assertEqual(ma.measure_bounds(glasses), {"x": 321, "y": 739, "width": 382, "height": 158})
        daisy = ma.webp(ACCESSORIES / "daisy@idle.webp")[..., 3]
        self.assertEqual(ma.measure_bounds(daisy), {"x": 733, "y": 610, "width": 86, "height": 84})
        scarf = ma.webp(ACCESSORIES / "knit-scarf@idle.webp")[..., 3]
        self.assertEqual(ma.measure_bounds(scarf), {"x": 278, "y": 935, "width": 471, "height": 297})
        self.assertIsNone(ma.measure_bounds(np.zeros((H, W))))

    def test_figure_top_and_headroom_match_the_app(self):
        top = ma.figure_top()
        self.assertEqual(top, 557)  # koalaPoses.idle.figure.y
        self.assertEqual(ma.headroom({"y": 456}, top), 101)  # headroomAbove(['beanie'])
        self.assertEqual(ma.headroom({"y": 739}, top), 0)
        self.assertEqual(ma.headroom(None, top), 0)

    def test_head_items_stop_above_120_px(self):
        self.assertEqual(ma.HEADROOM_LIMIT, 120)
        self.assertIsNone(ma.headroom_failure(BEANIE, 101))
        self.assertIsNone(ma.headroom_failure(BEANIE, 120))
        self.assertIn("121 px above Koa's head (limit 120)", ma.headroom_failure(BEANIE, 121))
        # Only head items stop: the daisy and the glasses are reported, never stopped.
        self.assertIsNone(ma.headroom_failure(DAISY, 300))
        self.assertIsNone(ma.headroom_failure(GLASSES, 300))


class OverlapReport(unittest.TestCase):
    """Addition (e): items worn together, in the app's paint order, and the pixels they share."""

    def test_paint_order_is_the_slot_order(self):
        self.assertEqual(ma.paint_order(["daisy", "round-glasses", "beanie"]), ["beanie", "round-glasses", "daisy"])

    def test_partners_are_exported_items_of_other_slots(self):
        self.assertEqual(ma.combination_partners("beanie", ACCESSORIES), ["round-glasses", "knit-scarf", "daisy"])
        self.assertEqual(ma.combination_partners("round-glasses", ACCESSORIES), ["beanie", "knit-scarf", "daisy"])
        self.assertEqual(ma.combination_partners("daisy", ACCESSORIES), ["beanie", "round-glasses", "knit-scarf"])
        self.assertEqual(ma.combination_partners("knit-scarf", ACCESSORIES), ["beanie", "round-glasses", "daisy"])

    def test_the_beanie_and_the_glasses_share_no_pixels(self):
        # Recorded in Phase 11 (manifest.ts): "Shares no pixels with the beanie."
        self.assertEqual(ma.overlap_report("beanie", ACCESSORIES), {"round-glasses": 0, "knit-scarf": 0, "daisy": 0})

    def test_the_wired_daisy_shares_no_pixels_with_the_beanie_or_the_glasses(self):
        # Phase 13 Step 1 (approved daisy_v01, wired): the review's 0 px, on the app's own files.
        self.assertEqual(ma.overlap_report("daisy", ACCESSORIES), {"beanie": 0, "round-glasses": 0, "knit-scarf": 0})

    def test_the_wired_scarf_shares_no_pixels_with_the_other_items(self):
        # Phase 13 Step 2 (the owner's manual composition, wired): shadows included, on the app's files.
        self.assertEqual(ma.overlap_report("knit-scarf", ACCESSORIES), {"beanie": 0, "round-glasses": 0, "daisy": 0})

    def test_a_shared_pixel_is_counted(self):
        with tempfile.TemporaryDirectory() as tmp:
            pub = Path(tmp)
            a = np.zeros((H, W, 4), np.uint8)
            b = np.zeros((H, W, 4), np.uint8)
            a[600:610, 800:810] = 255
            b[605:615, 805:815] = 255
            Image.fromarray(a, "RGBA").save(pub / "daisy@idle.webp", lossless=True)
            Image.fromarray(b, "RGBA").save(pub / "beanie@idle.webp", lossless=True)
            # A file in the review folder wins over the app's own (the glasses come from the app's folder).
            self.assertEqual(ma.overlap_report("daisy", pub), {"beanie": 25, "round-glasses": 0, "knit-scarf": 0})

    def test_a_candidate_under_review_is_combined_with_the_approved_items(self):
        # Phase 13 reviews candidates outside public/ (the build precaches that folder): the
        # approved items are found in the app's folder.
        with tempfile.TemporaryDirectory() as tmp:
            pub = Path(tmp)
            Image.fromarray(np.zeros((H, W, 4), np.uint8), "RGBA").save(pub / "daisy@idle.webp", lossless=True)
            self.assertEqual(ma.combination_partners("daisy", pub), ["beanie", "round-glasses", "knit-scarf"])
            self.assertEqual(ma.exported_frame("beanie", pub), ACCESSORIES / "beanie@idle.webp")
            self.assertEqual(ma.overlap_report("daisy", pub), {"beanie": 0, "round-glasses": 0, "knit-scarf": 0})


@unittest.skipUnless(SLOW, "set KOA_ART_SLOW=1")
class DaisyEndToEnd(unittest.TestCase):
    """A synthetic Master-preserved daisy candidate through extract, export and review (about 40 s)."""

    def test_synthetic_daisy(self):
        master = ma.load_rgba(ma.MASTER)
        head, center = daisy_shape()
        cand = master.copy()
        cand[head] = [*PETAL, 255]
        cand[center] = [*DAISY_CENTER, 255]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "daisy_test.png"
            Image.fromarray(cand.astype(np.uint8), "RGBA").save(path)
            pub = root / "public"  # like art/review-phase13/public: the approved items stay in the app's folder
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                ma.extract("daisy", path, root / "art", root / "review")
                overlay = ma.load_rgba(root / "art" / "daisy@idle.master.png")
                ma.export("daisy", root / "art", pub)
                ma.review("daisy", pub, root / "review")
            log = out.getvalue()
            # The petals and the center are kept; nothing else of the Master joins the overlay.
            self.assertGreater((overlay[..., 3][head] > 0).mean(), 0.97)
            self.assertFalse((overlay[..., 3][~ndimage.binary_dilation(head, iterations=3)] > 0).any())
            self.assertEqual(ma.check_overlay("daisy", overlay, master, ma.load_rgba(ma.MASTER_BLINK)), [])
            self.assertTrue((pub / "daisy@idle.webp").exists() and (pub / "daisy@idle-512.webp").exists())
            self.assertIn("[daisy] bounds (manifest): {'x':", log)
            self.assertIn("[daisy] headroom above Koa's figure: 0 px", log)
            self.assertIn("[daisy] both files:", log)
            self.assertIn("[daisy] shares 0 px with beanie", log)
            self.assertIn("[daisy] shares 0 px with round-glasses", log)
            self.assertTrue((root / "review" / "daisy_review.png").exists())


# --------------------------------------------------------------------------------- Phase 13 Step 2

COCOA = SCARF["swatch"]
COCOA_SHADES = ((60, 38, 24), (110, 72, 46), (150, 105, 70), (190, 140, 100), (205, 160, 120))
# Koa's own colors under and around the scarf, sampled from the Master: grey fur (warm in the file),
# the cream muzzle, the brownish shadow under it, the hoodie and its dark crevice, the drawstrings.
MASTER_NEIGHBOURS = ((157, 134, 120), (228, 200, 179), (110, 92, 79), (127, 123, 86), (47, 40, 25),
                     (226, 214, 190))


def scarf_shape():
    """A synthetic scarf: a thick band under the muzzle and one end hanging on the viewer's left."""
    yy, xx = np.mgrid[0:H, 0:W]
    wrap = (np.abs(yy - (1062 + 0.00045 * (xx - 512) ** 2)) <= 34) & (xx >= 268) & (xx <= 756)
    tail = (yy >= 1070) & (yy <= 1250) & (np.abs(xx - (372 + (yy - 1070) * 0.08)) <= 42)
    return wrap | tail


def scarf_candidate(master):
    """The Master with the synthetic scarf in cocoa shades (a fixed knit-like noise)."""
    shape = scarf_shape()
    shade = np.random.default_rng(13).uniform(0.7, 1.25, (H, W))
    cand = master.copy()
    cand[shape, :3] = np.clip(np.array(COCOA, float) * shade[shape][:, None], 0, 255)
    cand[shape, 3] = 255
    return cand, shape


class KnitScarfItem(unittest.TestCase):
    def test_cocoa_and_its_knit_shades_are_scarf_colors(self):
        self.assertTrue(ma.item_color_mask(SCARF, colors(COCOA, *COCOA_SHADES)).all())

    def test_koas_own_colors_around_the_neck_are_not(self):
        self.assertFalse(ma.item_color_mask(SCARF, colors(*MASTER_NEIGHBOURS)).any())

    def test_almost_none_of_the_masters_region_is_in_the_scarfs_colors(self):
        master = ma.load_rgba(ma.MASTER)
        region = ma.region_mask(SCARF, master.shape[:2]) & (master[..., 3] > 200)
        share = ma.item_color_mask(SCARF, master[..., :3])[region].mean()
        self.assertLess(share, 0.005)

    def test_region_keeps_clear_of_the_eyes_and_the_mouth_and_inside_the_canvas(self):
        master, blink = ma.load_rgba(ma.MASTER), ma.load_rgba(ma.MASTER_BLINK)
        eyes = ma.blink_region(master, blink)
        self.assertFalse((ma.region_mask(SCARF, eyes.shape) & eyes).any())
        x0, y0, x1, y1 = SCARF["region"]
        self.assertTrue(0 < x0 < x1 < W - 2 and 0 < y0 < y1 < H)
        # The mouth's dark line ends at y = 961 (widened at wiring from y 990 to hold the approved
        # manual composition, whose soft edge starts at y 965); nothing in the region is that mouth.
        self.assertGreater(y0, 961)
        # The synthetic scarf (under the muzzle, one end in front) fits inside it.
        self.assertFalse((scarf_shape() & ~ma.region_mask(SCARF, eyes.shape)).any())

    def test_a_neck_item_has_no_tuft_rule_and_no_headroom_stop(self):
        self.assertEqual(SCARF["kind"], "neck")
        self.assertIsNone(ma.headroom_failure(SCARF, 300))

    def test_drawn_after_the_head_and_face_items_and_before_the_ear(self):
        self.assertEqual(ma.paint_order(["daisy", "knit-scarf", "round-glasses", "beanie"]),
                         ["beanie", "round-glasses", "knit-scarf", "daisy"])

    def test_only_the_scarfs_review_crops_reach_the_chest(self):
        # The other items' review sheets keep the head-and-shoulders crop they were approved with.
        self.assertEqual(ma.COMBO_ROWS, (380, 1080))
        self.assertEqual({k for k, v in ma.ITEMS.items() if "combo_rows" in v}, {"knit-scarf"})
        y0, y1 = SCARF["combo_rows"]
        self.assertTrue(y0 == 380 and y1 <= H)
        # Likewise the extract debug panels: only the scarf's reach below the head.
        self.assertEqual(ma.PANEL_ROWS, (380, 1000))
        self.assertEqual({k for k, v in ma.ITEMS.items() if "panel_rows" in v}, {"knit-scarf"})
        y0, y1 = SCARF["panel_rows"]
        self.assertTrue(y0 <= SCARF["region"][1] and SCARF["region"][3] <= y1 <= H)

    def test_the_cut_keeps_the_whole_scarf(self):
        shape = scarf_shape()
        solid, _ = cut(SCARF, shape)
        self.assertGreater(solid[shape].mean(), 0.99)

    @unittest.skipUnless(SLOW, "set KOA_ART_SLOW=1")
    def test_the_scarf_doesnt_disturb_the_body_alignment(self):
        # The scarf is the first item that edits the alignment rows (980-1500): a shifted, rescaled
        # candidate still aligns exactly like the same transform of the plain Master.
        master = ma.load_rgba(ma.MASTER)
        cand, _ = scarf_candidate(master)
        moved_plain, moved_scarf = ma.affine(master, 1.012, 6, -4), ma.affine(cand, 1.012, 6, -4)
        plain = ma.align(master, moved_plain, moved_plain[..., 3] / 255.0)
        scarf = ma.align(master, moved_scarf, moved_scarf[..., 3] / 255.0)
        self.assertEqual(scarf[1:], plain[1:])
        self.assertLess(scarf[0], 14)  # extract's "doesn't match the Master" warning


@unittest.skipUnless(SLOW, "set KOA_ART_SLOW=1")
class KnitScarfEndToEnd(unittest.TestCase):
    """A synthetic Master-preserved scarf candidate through extract, export and review (about 40 s)."""

    def test_synthetic_scarf(self):
        master = ma.load_rgba(ma.MASTER)
        cand, shape = scarf_candidate(master)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "knit-scarf_test.png"
            Image.fromarray(cand.astype(np.uint8), "RGBA").save(path)
            pub = root / "public"  # like art/review-phase13/public: the approved items stay in the app's folder
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                ma.extract("knit-scarf", path, root / "art", root / "review")
                overlay = ma.load_rgba(root / "art" / "knit-scarf@idle.master.png")
                ma.export("knit-scarf", root / "art", pub)
                ma.review("knit-scarf", pub, root / "review")
            log = out.getvalue()
            self.assertGreater((overlay[..., 3][shape] > 0).mean(), 0.99)
            # Unlike the daisy's disc, the scarf has concave notches (where the hanging end meets the
            # wrap); the solid cut's closing and feather may reach a few px into them. Those pixels
            # carry the Master's own colors, so nothing visible is added outside the scarf.
            beyond = (overlay[..., 3] > 0) & ~ndimage.binary_dilation(shape, iterations=3)
            self.assertLess(int(beyond.sum()), 100)
            self.assertLessEqual(np.abs(overlay[beyond][:, :3] - master[beyond][:, :3]).max(initial=0), 2)
            self.assertEqual(ma.check_overlay("knit-scarf", overlay, master, ma.load_rgba(ma.MASTER_BLINK)), [])
            self.assertTrue((pub / "knit-scarf@idle.webp").exists() and (pub / "knit-scarf@idle-512.webp").exists())
            self.assertIn("[knit-scarf] headroom above Koa's figure: 0 px", log)
            for other in ("beanie", "round-glasses", "daisy"):
                self.assertIn(f"[knit-scarf] shares 0 px with {other}", log)
            self.assertTrue((root / "review" / "knit-scarf_review.png").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
