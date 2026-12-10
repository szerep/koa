# Phase 13: Accessory artwork, batch 2

**Status (2026-12-10): Step 0 (this plan) approved by the owner; Step 1 (the daisy) ✅ closed (owner-approved, 2026-11-29) and committed as `feat: complete Phase 13 Step 1 Daisy accessory` (`step-1-daisy.md`): the daisy wired with a dedicated 3× Shop/Wardrobe picture; precache 21 entries, 994,520 bytes after four non-Latin font subsets left the precache (§4). Step 2 (the cocoa scarf) ✅ closed (owner-approved, 2026-12-10; `step-2-knit-scarf.md`): pipeline entry ready; `knit-scarf_v01` (composed from a standalone source) passes every check and is kept for comparison; after the owner's placement reference (not mirrored), `knit-scarf_v02` (recomposed, both drawstrings visible) is not approved (the fringe ends 10 px past the hem seam); next was a v03 source with a 35–40% shorter end (§10); none exists, so an experimental cuff-splice preview was made (§11); the owner then set the placement reference's wide wrap as the target; cutting the scarf out of the reference isn't clean (§12); then `knit-scarf_v04` layers the reference's own scarf on the Master (only the hanging end moved 18 px; both knots visible; §13) and was not approved; `knit-scarf_v05` (§14) was not approved; the final attempt, `knit-scarf_v06` (§15), was not approved. **The owner's Photoshop composition `knit-scarf_manual_v01` was approved as the final artwork, as is (§16–§17), and is wired (2026-12-10) through the new `make_accessory.py extract --exact` (the region widened to y 964–1330 to hold it); precache 23 entries, 1,045,460 bytes, headroom 154,540 (the 112 kB gate passes); unit, art, lint, build and E2E (108 / 108) pass; **the runtime integration is approved by the owner; the Shop card and Wardrobe tile show a dedicated picture from the owner's chosen preview image (`knit-scarf@thumb.webp`, 30,480 bytes; §18): precache 24 entries, 1,075,994 bytes, headroom 124,006 (≥ 112 kB); the picture is approved. Step 2 is closed (2026-12-10).** **Committed, pushed and deployed (2026-12-10, owner-approved):** `255756a`, deployed automatically by Cloudflare Pages on the push to `main`; production is `255756a` at https://koa-5cl.pages.dev, verified in the live app (`step-2-knit-scarf.md` §19). The Cloudflare dashboard build log wasn't inspected; no physical iPhone was tested. **Remaining:** Step 3 (the cap; gate after it 80 kB), Step 4 (the explorer hat; 32 kB), Step 5 (the headphones), Step 6 (the completion review).

Five overlay accessories get approved artwork, one at a time, through the Phase 11 pipeline: the **daisy, cocoa scarf, cap, explorer hat and headphones**, in that order. Each one removes an "Artwork coming soon" from the Shop and the Wardrobe.

**Out of scope:** the honey and blush hoodies (outfits; their recolor method and precache cost are separate decisions), the companion koala, friends, new poses or animation systems, the dark/evening theme, raising the precache budget, unrelated refactors or features.

## 1. Owner decisions (2026-11-18)

1. **Pipeline additions, just in time:** (a) a light-neutral color rule in Step 1 (daisy); (b) several hue ranges per item in Step 3 (cap); (c) a region made of several rectangles in Step 5 (headphones); (d) the export report (bounds, headroom, file sizes) and (e) the combination and overlap report in Step 1.
2. **Explorer hat:** its brim may cover the tops of Koa's ears if that gives the reference-matching result. It isn't squeezed between the ears to avoid them. The 120 px headroom stop and the canvas limits still apply.
3. **Headphones:** the band goes **behind the crown tuft**; the tuft stays visible and unobstructed. Front overlay only, no back layer.
4. **Daisy placement:** Koa's left ear (the viewer's right), upper outer part, placed to keep clear of the hat brims and the headphone band. The overlap report is the evidence. It's never moved later to hide an overlap; a meaningful overlap is a decision point.
5. **Daisy picture:** its small `bounds` make the Shop and Wardrobe picture an enlarged, slightly soft crop. Accepted. The bounds aren't changed to make it look bigger, and there's no new crop or bubble behavior.
6. **Headroom:** **120 canvas px is a hard stop for head items** (`HEADROOM_LIMIT` in `scripts/art/make_accessory.py`; `export` fails above it). Above it, that item stops and the measurement is reported. Step 1 measures a real two-line bubble with the beanie as the baseline.
7. **"Item without artwork" E2E:** the test sets up its save data directly (a 400-coin hoodie owned), an explicit test-only exception to the "earn it" convention. No three real focus sessions.
8. **New art E2E:** one combined Phase 13 art test for the five items (Step 6), not one per item.
9. **Steps:** one accessory per step; stop after the candidate's review sheet is approved, and again after the wired implementation is validated. Step 6 is the completion review.
10. **Review sheets:** `art/review-phase13/` through the existing `--review-dir` option, untracked as in Phase 11.

Also decided:
- **The precache limit stays at exactly 1,200,000 bytes.** After every item, the real precache bytes are measured and the remaining-worst-case gate (section 4) applied. If it fails, stop and report the measured numbers before proposing any budget change.
- The WebKit timing flake (`docs/phase-12/wardrobe-plan.md` §7) is an existing infrastructure limitation: those tests aren't modified in Phase 13.

## 2. Per-item specification

Common to all five:
- **Files:** `public/characters/accessories/<id>@idle.webp` (1024×1536) and `<id>@idle-512.webp` (512×768), WebP with the Koa frames' settings (`quality=88, alpha_quality=95`), on the house grid, already in position.
- **Type:** `overlay`, `layer: 'front'`, idle pose only (the blink frame changes only the eyes).
- **`bounds`:** alpha > 32 in the 1024 export, plus 8 px (`export` prints them); they drive the Shop/Wardrobe picture crop and the speech-bubble lift.
- **Paint order:** `wornItemIds` slot order (head, face, neck, ear, body); later slots draw on top.

| Step | Item | Slot | Check kind | Allowed region (Master px x0, y0, x1, y1) | Colors | Hollow | Pipeline addition |
|---|---|---|---|---|---|---|---|
| 1 | `daisy` | ear (drawn last) | ear: no tuft rule | `620, 480, 1010, 790`: Koa's left ear, upper outer part, clear of the right eye | yellow center (hue 35–65°, saturation ≥ 0.35) + white petals (light rule: value ≥ 0.80, saturation ≤ 0.15) | No | (a), (d), (e) |
| 2 | `knit-scarf` | neck | neck | proposed `200, 990, 830, 1300`: under the muzzle, over the hoodie neckline | cocoa `#8b5e3c` | No | none expected |
| 3 | `cap` | head | hat (tuft ≥ 97%) | proposed `150, 0, 874, 790` (the beanie's) | sand `#e8cf98` + the green stitched leaf | No | (b) |
| 4 | `explorer-hat` | head | hat | wider if the brim covers the ear tops (decision 2), inside the canvas | tan `#d9bf86` + band | No | (b) |
| 5 | `headphones` | head | own kind: the tuft stays visible, the band behind it (decision 3) | several rectangles: band over the crown between the ears, cups at the head sides, clear of the eyes and mouth | cream `#efe4cf` (light rule) + accents | Solid unless the cut traps unchanged fur; then the approved hollow mode, with evidence | (a), (c) |

Regions for Steps 2–5 are proposals, confirmed against the Master in each item's step.

**Headphones need no back layer:** the overlay is cut from a finished edit of the Master, so where Koa (an ear, the tuft) is in front of the band, those pixels simply aren't in the overlay. A real back layer would need a manifest type change (one layer per entry) and two more files.

## 3. Tall items and Koa's speech bubble

The bubble rises by how far worn art reaches above Koa's figure (`bubbleLiftPercent`, from `bounds`); that mechanism stays. The beanie reaches **101** canvas px (the accepted baseline). Limits measured on the current build (canvas px of headroom, `vite preview`, Chromium):

| Viewport | One-line bubble stays below the ring's box top | One-line bubble reaches the mode chips | Hat stays inside the Shop preview card | Hat stays inside the Wardrobe circle |
|---|---|---|---|---|
| 390×844 | ≤ 174 | > 230 | ≤ 172 | ≤ 332 |
| 375×667 | ≤ 99 | > 181 | ≤ 179 | ≤ 332 |
| 320×568 | ≤ 68 | > 161 | ≤ 190 | ≤ 332 |
| 844×390 | ≤ 120 | n/a (side column) | **≤ 120** | ≤ 332 |
| 820×1180 | ≤ 208 | > 264 | **≤ 120** | ≤ 332 |
| 1440×900 | ≤ 206 | n/a | **≤ 120** | ≤ 332 |

So up to 101 a hat behaves like the beanie; 101–120 slightly extends the accepted bubble/ring overlap on short phones (about 2 CSS px per 10 canvas px at 375×667); above 120 a hat leaves the Shop preview card on wide layouts: the hard stop (decision 6). The reference sheet suggests the cap, explorer hat and headphone band reach about the beanie's height. The real two-line baseline is in `step-1-daisy.md` §3.

## 4. Precache budget

Measured (Step 1 baseline, `dist/sw.js`): **22 entries, 1,035,409 bytes; limit 1,200,000; headroom 164,591 bytes.** Approved references: beanie 31,686 bytes (21,718 + 9,968), round glasses 23,328 (14,508 + 8,820).

| Item | Estimate, both files (low / expected / worst) |
|---|---|
| Daisy | 6 / 9 / 12 kB |
| Cocoa scarf | 25 / 30 / 36 kB |
| Cap | 22 / 27 / 32 kB |
| Explorer hat | 32 / 40 / 48 kB |
| Headphones (front only) | 20 / 26 / 32 kB |
| Manifest code in the JS | ~1.3 kB |
| **Total** | **~106 / ~133 / ~161 kB** (remaining ~58 / ~31 / ~3 kB) |

All five should fit; the worst case only just. **Review after Step 1 (2026-11-29, `step-1-daisy.md` §9):** measured 25 entries, 1,051,820 bytes (headroom 148,180) with the daisy's frames and its dedicated 3× picture (7,662 bytes, not in the estimates). The gates below count files only; with the remaining items' manifest code (~1,040 bytes by the estimate above; 110 bytes measured per entry) the remaining worst case is 149,040, 860 bytes more than the headroom. Recommended before Step 2: recover at least 860 bytes, preferably 8,522 (headroom ≥ 156,702). The limit is unchanged; the owner decides. **Recovered (owner-approved, 2026-11-29, `step-1-daisy.md` §10):** the four non-Latin font subsets left the precache (57,300 bytes; still built and served online): **21 entries, 994,520 bytes, headroom 205,480; remaining worst case with manifest code 149,040; margin +56,440.** The per-item gates below are unchanged. **After Step 2 (2026-12-10, `step-2-knit-scarf.md` §17):** 23 entries, 1,045,460 bytes, headroom 154,540; the scarf's two files are 50,816 bytes (over its 36 kB worst case: the composition's soft shadows); the 112 kB gate passes, margin ~42 kB with the remaining manifest code. With the scarf's Shop/Wardrobe picture (§18, 30,480 bytes, sized at 1× to stay within the gate): 24 entries, 1,075,994 bytes, headroom 124,006; margin ~12 kB. **Gate after each item:** the measured remaining headroom must be at least the worst case of the items still to come: **148 kB** after the daisy, **112 kB** after the scarf, **80 kB** after the cap, **32 kB** after the explorer hat. If not, stop and report the measured numbers before proposing anything. The precache ends at 32 entries.

## 5. Validation after each item

- **Art:** `extract`, `export` and `review` pass every check; `python -I scripts/art/test_make_accessory.py` with `KOA_ART_SLOW=1` (including a regression test for the approved candidate, like `beanie_v02` and `round-glasses_v05`); the combination and overlap report.
- **Unit:** `pnpm test`: the manifest entry and `bounds`, headroom, the picture crop, `PRECACHE_FIXED`, and the "no artwork" examples (`Koala.test.tsx`, `manifest.test.ts`) moved to the hoodies when their item gets art.
- **Lint and build:** `pnpm lint`; `pnpm build` with `check-build: OK`, two more entries, measured bytes, the gate.
- **Rendering (throwaway probe):** the Shop card picture (fully visible; zoom reported), the Wardrobe tile, Koa's layer order alone and with every approved item, no "Artwork coming soon" for the item.
- **Responsive:** 390×844, 375×667, 320×568, 844×390, 820×1180, 1440×900, with real bubbles: the ring, chips and Wardrobe header, the Shop card and Wardrobe circle, the Home wardrobe button, no horizontal overflow.
- **Offline:** a fresh context with the service worker on; the new files cached and decoded offline at 1× and 3×.
- **E2E:** the full suite; only the required updates (the daisy's "no artwork" Wardrobe test and `shop.e2e.ts`'s Sand cap swatch check move to a hoodie), plus the combined art test in Step 6.

## 6. Steps

| Step | Item | Stops |
|---|---|---|
| 0 | This plan | Approved 2026-11-18 |
| 1 | Daisy (+ additions (a), (d), (e); the production wording fix) | candidate review sheet; wired and validated |
| 2 | Cocoa scarf | same |
| 3 | Cap (+ addition (b); `shop.e2e.ts` Sand cap check moves to a hoodie) | same |
| 4 | Explorer hat (headroom stop) | same |
| 5 | Headphones (+ addition (c); the headroom stop) | same |
| 6 | Completion review: the combined art test, full validation, documentation | owner approval |

**Workflow per item:** the owner generates the candidate in ChatGPT ImageGen (an edit of the Master, the prompt in the step doc) and saves it as `art/accessories/candidates/<id>_vNN.png`. Then:

```
python -I scripts/art/make_accessory.py extract <id> art/accessories/candidates/<id>_vNN.png --review-dir art/review-phase13
python -I scripts/art/make_accessory.py export <id> --public-dir art/review-phase13/public
python -I scripts/art/make_accessory.py review <id> --public-dir art/review-phase13/public --review-dir art/review-phase13
```

The candidate's WebPs stay in `art/review-phase13/public` (untracked) until the item is approved: the build precaches every file in `public/characters/accessories/`, and an unlisted file fails `check-build`. Wiring then exports to the app's folder, adds the manifest entry and `PRECACHE_FIXED` entries, and runs the validation above.

## 7. Documentation per step

The step doc (`step-N-<id>.md`); `docs/phase-6/accessory-assets.md`; `docs/character-bible.md` §3 and §5 when an item is wired; the roadmap; `CLAUDE.md`; `docs/architecture.md` (precache count); `docs/phase-10/e2e-suite.md` when E2E changes; `README.md` at the end.
