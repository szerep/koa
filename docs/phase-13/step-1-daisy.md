# Phase 13 · Step 1: the daisy

**Status (2026-11-29): ✅ Step 1 is complete and closed (owner-approved, 2026-11-29) and committed as `feat: complete Phase 13 Step 1 Daisy accessory`.** `daisy_v01` approved as is (first stop) and wired (§7); its dedicated 3× Shop/Wardrobe picture approved (§8); validation and documentation complete (§9); the budget margin recovered by taking four non-Latin font subsets out of the precache (§10): 21 entries, 994,520 bytes, margin +56,440 bytes against the remaining worst case. Next: Step 2 (the cocoa scarf), not started.

## 1. What the app needs

| | |
|---|---|
| Item | `daisy`, "Daisy", slot `ear`, 80 coins: "A fresh daisy tucked behind one ear." (`src/config/catalog.ts`, unchanged) |
| Kind and layer | `overlay`, `front`; slot `ear` is painted last (`wornItemIds`), so it draws above every other item |
| Poses | `idle` only; the same overlay serves the open-eye and blink frames |
| Files | `public/characters/accessories/daisy@idle.webp` (1024×1536) and `daisy@idle-512.webp` (512×768), only after approval |
| Placement (decision 4) | Koa's left ear (the viewer's right), upper outer part, on the grey fur, clear of the hat brims and the headphone band |
| Picture (decision 5) | its small `bounds` give an enlarged, slightly soft Shop/Wardrobe crop: accepted, bounds measured normally |

## 2. Baseline (2026-11-18, before any daisy art)

**Precache** (`pnpm build`, summed from `dist/sw.js`): **22 entries, 1,035,409 bytes** of 1,200,000; **headroom 164,591 bytes**. The gate after the daisy: at least 148 kB must remain (`plan.md` §4).

**Koa's speech bubble with the beanie on (Home).** Throwaway Playwright probe against `vite preview` (Chromium; WebKit gave the same positions in the first run), a real bubble from tapping Koa, then a real two-line line of Koa's ("All the way to a long break! Amazing.", the cycle line) placed into the same live bubble. "Leaf" is the ring's leaf and its cap at the top of the ring (progress 0).

| Viewport | One line: leaf marker | Two lines: leaf marker | One line: mode chips | Two lines: mode chips |
|---|---|---|---|---|
| 390×844 | 6.3 of 22.9 px covered | fully covered | clear by 37.1 px | clear by 17.1 px |
| 375×667 | fully covered (15.5 px) | fully covered | clear by 15.6 px | **overlaps 4.4 px** |
| 320×568 | fully covered (13.6 px) | fully covered | clear by 10.3 px | **overlaps 9.7 px** |
| 844×390 | 16.2 of 17.1 px covered | fully covered | other column | other column |
| 820×1180 | clear (5.1 px below) | 18.9 of 34.1 px covered | clear by 69.9 px | clear by 45.9 px |
| 1440×900 | clear (3.7 px below) | 17.5 of 30.0 px covered | other column | other column |

- The one-line leaf overlap is the trade-off accepted in Phase 11 (`docs/phase-11/step-1-beanie.md` §6).
- **New finding (existing since Phases 11–12, not caused by Phase 13):** with the beanie, a two-line bubble also reaches the mode chips at 375×667 (4.4 px) and 320×568 (9.7 px). In the Wardrobe (phones, one column) it reaches the header: **1.4 px at 390×844, 9.7 px at 375×667, 15.6 px at 320×568**, where it covers the bottom of the "Wardrobe" title and part of Done (Done still takes taps; the bubble ignores pointer events). One-line bubbles clear the Wardrobe header (18.6, 10.3 and 4.4 px). Two-line lines are the longest ones (celebrations, greetings, idle lines on narrow phones). Not changed: it's outside Phase 13; reported to the owner.
- The daisy is expected to sit at or below the top of Koa's figure (headroom 0), so it doesn't change any of this; `export` reports its real headroom.

## 3. Pipeline changes (`scripts/art/make_accessory.py`)

- **(a) Light-neutral color rule:** `item_color_mask(cfg, rgb)` = the hue rule (unchanged) **or**, for items with `light`, value ≥ `min_value` and saturation ≤ `max_sat`. The daisy's white petals (`#f7f1e3`, saturation 0.08) can't be picked by any hue rule. Items without `light` (the beanie, the glasses) get exactly the old mask (tested on the whole Master).
- **The daisy's item entry:** kind `ear` (no tuft rule), slot `ear`, region `(620, 480, 1010, 790)` (Master px; clear of the eyes, tested), yellow center hue 35–65° with saturation ≥ 0.35, `light` value ≥ 0.80 and saturation ≤ 0.15 (the pink inner ear, 0.17, and the grey fur, value 0.74, stay out), close-up window on the left ear. Every item now has a `slot`.
- **(d) Export report and headroom stop:** `export` prints the manifest `bounds` (`measure_bounds`: alpha > 32 plus 8 px, which reproduces the beanie's and the glasses' manifest entries exactly), the headroom above Koa's figure (`figure_top()` = 557, as in the manifest) and both file sizes in bytes. **Head items above 120 px fail** (`HEADROOM_LIMIT`, `headroom_failure`) and nothing is written.
- **(e) Combinations and overlap:** `review` adds a row with the item worn with every exported item of another slot, then with all of them, in the app's paint order (`SLOTS`, `paint_order`), each labeled with the shared pixels, and prints the shared pixel count per item (`overlap_report`). Partners come from the review folder or, for approved items, the app's own folder (`exported_frame`), so candidates are reviewed outside `public/` (the build precaches that folder).
- Not changed: the checks (eyes, region, spill, tuft, crop, alignment), the cut, the hollow mode, the export transform and WebP settings.

**Tests** (`scripts/art/test_make_accessory.py`, 24 → 41; `KOA_ART_SLOW=1` for the slow ones):
- light rule: petals, shaded petals and the yellow center are daisy colors; fur, pink inner ear and hoodie aren't; items without the rule are unchanged; a synthetic daisy is cut with the rule and not at all without it;
- the daisy entry: slots, the region clear of the eyes and inside the canvas, no tuft rule;
- export report: bounds equal the beanie's and the glasses' manifest entries, figure top 557, headroom 101 and 0, the 120 px stop for head items only;
- overlap: paint order, partners, the beanie and glasses share 0 px (as recorded in Phase 11), a shared pixel is counted, a candidate in a review folder is combined with the approved items;
- **regressions (slow):** `beanie_v02` and `round-glasses_v05` still extract to the committed overlays, byte for byte;
- **synthetic daisy end to end (slow):** extract, export (bounds, headroom 0, file sizes) and review (0 px shared with the beanie and the glasses) on a Master-preserved test candidate.

Result: **41 / 41** (`KOA_ART_SLOW=1`), and `compose_glasses_v05.py --check` still matches the tracked v05. A synthetic daisy (a 76 px disc, test only, never in `public/`) exported to 7,242 bytes for both files.

## 4. Your part: generate `daisy_v01.png`

1. In ChatGPT, attach **image 1:** `art/master/koa_idle_neutral.master.png` (the Master, 1024×1536) and **image 2:** `art/reference/koala-design-sheet.png` (its "Accessory Examples" row shows the "Flower").
2. If you can, use the **select-area edit** on image 1 and select the upper outer part of the ear on the **right side of the picture** (the top of that ear and its outer rim). Otherwise send the prompt as is.
3. Paste the prompt below.
4. Download with the **download button** (not a screenshot), save it as `art/accessories/candidates/daisy_v01.png` (`v02`, … for later tries), and tell me.

### Prompt (daisy v01)

> Keep the character, pose, framing, scale, position, lighting and everything else in image 1 exactly identical, pixel for pixel. Do not move, resize, redraw or restyle the koala. Change only the following:
>
> Tuck one small, fresh daisy into the fur of the koala's ear on the right side of the picture (the koala's own left ear), like the "Flower" in the accessory row of image 2.
> - **Placement:** on the grey fur of that ear's **upper outer rim**, near the top of the ear and toward the outside edge. Not on the pale pink-and-cream inside of the ear, not on the head, not near the face. It may peek slightly above the ear's top edge, but most of it sits on the ear.
> - **Size:** small and delicate: the whole flower about one fifth as wide as that ear.
> - **Design:** a simple daisy seen from the front: 12 to 14 slim, rounded white petals around a round, soft golden-yellow center. Its stem is hidden in the fur: no visible stem, no leaves.
> - **Color:** warm soft white petals (not blue-white, not grey, not cream-yellow) and a warm golden-yellow center (not orange, not brown).
> - **Material and light:** the same soft 3D plush-toy look as the koala: matte, felt-like petals with gentle shading, warm key light from the upper left, a soft contact shadow where it touches the fur. No outlines, no gloss.
> - **Unchanged:** both ears keep exactly their shape, size, color and fur; the face, eyes, eyebrows, nose, mouth, cheeks, crown tuft, hoodie, body and feet stay exactly as in image 1.
> - **Background:** keep it fully transparent (a real alpha channel, not a checkerboard pattern). If transparency isn't possible, use a flat, uniform, solid dark charcoal #303030 background with no gradient or shadow (not cream: the white petals are too close to cream).
>
> Avoid: a second flower, a flower crown, flowers on the other ear or on the head; leaves or a long stem; covering the inside of the ear; any change to the ears, face or fur; shadows on the floor; text or watermark.

**If a fix is needed**, follow the Gate 0 phrasebook (`docs/phase-2/gate-0-koa-master.md` §3): the lock sentence first, then only the change. For example: "Move the daisy onto the grey outer rim of the ear, near its top." · "Make the daisy smaller: about one fifth of the ear's width." · "Petals: soft warm white, not blue-white." · "Keep both ears exactly as in image 1."

Why a charcoal fallback: `extract` keys out a flat background only where it touches the image border, by its distance from the corner color. Petals rising above the ear against a cream (#F9EEE1) background would be within a few levels of it and be keyed away; against charcoal they can't be.

## 5. My part, once the candidate exists

```
python -I scripts/art/make_accessory.py extract daisy art/accessories/candidates/daisy_v01.png --review-dir art/review-phase13
python -I scripts/art/make_accessory.py export daisy --public-dir art/review-phase13/public
python -I scripts/art/make_accessory.py review daisy --public-dir art/review-phase13/public --review-dir art/review-phase13
```

I report the checks, the alignment, the color, the bounds, the headroom, both file sizes (against the 148 kB gate), the shared pixels with the beanie and the glasses, and show you `art/review-phase13/daisy_review.png`. **First stop:** your approval of the review sheet. Only then the wiring (manifest entry, `PRECACHE_FIXED`, tests, the E2E updates of `plan.md` §5 with the hoodie save-data exception, validation): **second stop.**

## 6. Candidate `daisy_v01` (2026-11-29): composed from a standalone source; approved as is

**Method changed by the owner:** instead of an ImageGen edit of the Master, the owner generated the daisy on its own (`art/accessories/source/daisy_source_v01.png`, 1536×1024 RGBA: the flower opaque, the background transparent black, a white glow around it at alpha < ~120). `scripts/art/compose_daisy_v01.py` (new, deterministic, like `compose_glasses_v05.py`) turns it into a Master-preserved candidate, `art/accessories/candidates/daisy_v01.png`; the unchanged pipeline then extracts it like any candidate. `--check` rebuilds it and compares it with the tracked file.

- **Glow and background:** removed by alpha alone (alpha remapped from 120–240 to 0–1, only within 3 source px of the flower; 176,720 glow px dropped). Source colors kept as they are; nothing drawn, no contact shadow.
- **Size and place:** the flower (664 px wide, 12 petals) scaled to **80 px** (premultiplied Lanczos; the ear is ~330 px wide), centred at **(820, 645)** Master px: the grey fur of the upper outer part of Koa's left ear, above the pink inner ear. 4,779 px differ from the Master, all under the flower.
- **Why not further out:** the first placement, (850, 615) on the outer rim, lost a whole petal and most of another in `extract`. The rim has a light, creamy fur fringe in the Master (e.g. rgb(244, 226, 215)) that ivory petals differ from by less than the 28-level threshold. Inside the fringe, every petal is cut (about 30 strong edge px lost to the feather).

**Pipeline result** (`extract`, `export`, `review` with the Phase 13 dirs): alignment scale 1.000, shift (0, 0), body mismatch 0.3; every check passes (eyes, region, spill, cropping); median rgb(241, 221, 207) vs swatch rgb(247, 241, 227); overlay 5,822 px; **bounds `{ x: 733, y: 610, width: 86, height: 84 }`; headroom 0 px; files 5,736 + 2,440 = 8,176 bytes** (estimate 6 / 9 / 12 kB; after wiring the 148 kB gate is expected to hold: 164,591 − 8,176 ≈ 156 kB, to be measured); **0 px shared with the beanie and with the round glasses.** Review sheet: `art/review-phase13/daisy_review.png` (untracked). **Approved by the owner as is (2026-11-29):** size, position and extraction unchanged, no contact shadow.

## 7. Wired (2026-11-29): the approved `daisy_v01`; awaiting the owner's review (second stop)

**Assets** (exported by `make_accessory.py export daisy` into the app's folder; byte for byte the files reviewed in `art/review-phase13/public`): `public/characters/accessories/daisy@idle.webp` **5,736 bytes** (1024×1536) and `daisy@idle-512.webp` **2,440 bytes** (512×768): **8,176 bytes** together (estimate 6 / 9 / 12 kB).

**Code:**
- `src/features/koala/manifest.ts`: `accessoryArt.daisy` = `overlay`, `front`, `frames.idle = accessoryFrame('daisy', 'idle')`, **`bounds: { x: 733, y: 610, width: 86, height: 84 }`** (opaque x 741–810, y 618–685, plus 8 px). Slot `ear` (catalog, unchanged), so `wornItemIds` paints it last; paint order unchanged. Headroom 0: the speech bubble doesn't move.
- `scripts/check-build.mjs`: `PRECACHE_FIXED` + the two daisy files (13 fixed entries).
- No Shop, Wardrobe, `Koala.tsx` or store change: the Shop card and Wardrobe tile show the art through the existing `accessoryPreview`/`AccessoryThumb`, and "Artwork coming soon" disappears for the daisy by itself.

**Tests:**
- Unit (`pnpm test`): **708 / 708**. `manifest.test.ts`: the daisy entry, slot, bounds on the left ear and above the glasses, the Shop crop, headroom 0 alone and with the beanie and the glasses; the "no artwork" list now excludes the daisy. `Koala.test.tsx`: the daisy over the base and blink frames (both sizes, decorative), and drawn last with the beanie and the glasses. `check-build.test.ts`: 13 fixed entries, the daisy files listed.
- Art (`KOA_ART_SLOW=1 python -I scripts/art/test_make_accessory.py`): **44 / 44** (41 → 44). New: `daisy_v01` re-extracts to the committed overlay byte for byte; `compose_daisy_v01.py` rebuilds the tracked candidate exactly, Master bytes unchanged outside the daisy region; the wired daisy shares 0 px with the beanie and the glasses (on the app's files). Updated because the daisy is now an exported item: the beanie's and the glasses' combination partners include it, and the bounds test checks its manifest entry. `compose_glasses_v05.py --check` and `compose_daisy_v01.py --check` both match.
- `pnpm lint`: clean. `pnpm build`: `check-build: OK`.
- E2E (`pnpm test:e2e`): **108 / 108** (36 tests × 3 projects; 35 before). Required updates only:
  - `e2e/wardrobe.e2e.ts`: "an item without artwork…" now uses the **Honey hoodie**, with its save data set up directly (`seedOwnedHoodie`: 400 coins earned in one session today and spent on the hoodie, worn), the approved test-only exception of `plan.md` decision 7. Same assertions as before (Body section, "Artwork coming soon", no art on Koa, take off/wear, reloads, the Shop agrees), balance 0.
  - New `e2e/accessory-art.e2e.ts`, **the single combined Phase 13 art test** (decision 8; extended per item, finished in Step 6): earns 410 coins the real way (three 120-minute sessions), checks the daisy's Shop picture (its own art, no swatch, no "Artwork coming soon"), buys the daisy, beanie and round glasses with the keyboard (the WebKit-safe pattern; the timing-flake tests are untouched), checks the Wardrobe tile and that no item waits for artwork, then on Home: the layer order base, blink, beanie, glasses, daisy, all on the same box, decoded; and **0 shared pixels** between the daisy and the beanie and the glasses, counted on the browser's own decode.
  - The first full run had 3 failures, all in the new test (an assertion of `naturalWidth` 1024, wrong because `srcSet` gives density-corrected widths; now `> 0`, like the glasses test). Not an app defect.

**Precache before §8** (`pnpm build`, summed from `dist/sw.js`; final figures in §8): **24 entries, 1,043,695 bytes** of 1,200,000 (was 22 entries, 1,035,409; +8,286 = the two files + 110 bytes of manifest code). **Headroom 156,305 bytes ≥ the 148 kB gate**: passes. Remaining items' worst case: 148 kB.

**With the beanie and the round glasses:** 0 px shared with each (pipeline report, art test on the app's files, and the E2E pixel count); drawn above both; no headroom change (101 with the beanie, from the beanie).

**Remaining plan §5 and §7 items:** done later in this step: the rendering, responsive and offline checks and the documentation (§9).

## 8. The daisy's dedicated Shop/Wardrobe picture (2026-11-29, owner's decision)

**Why.** At the second stop the owner noticed that the daisy looked pixelated in the Shop. Measured cause: the Shop and the Wardrobe show an item as a crop of its overlay frame at its `bounds`, stretched to a fixed share of the card. The daisy's box is 86×84 canvas px and the flower is only **70×68 px** in `daisy@idle.webp` (**35×34** in the 512 file), so the crop was enlarged **×3.14** at 390×844 @3× and **×3.00** at 820×1180 @2× and 1440×900 @2× (×1.50 at 1440×900 @1×). The browser already picked the 1024 file. The beanie (×0.58–0.61) and the glasses (×0.68–0.71) are shown below their resolution. Not caused by the review sheet, `srcSet` or CSS. The owner chose a dedicated picture made from the source artwork and **rejected a minimum crop width** (it would shrink the daisy in the card and still enlarge it).

**The picture.** `public/characters/accessories/daisy@thumb.webp`: **258×252 px, 7,662 bytes**, the flower **206×206 px**. It's exactly the daisy's manifest box (86×84) at **3×**, drawn by `scripts/art/make_daisy_thumb.py` from the 664 px source (`daisy_source_v01.png`), never from the exported 70 px art: the same glow removal as `compose_daisy_v01.py`, the same placement mapped through the house-grid idle transform, one premultiplied Lanczos resample, nothing drawn, no shadow. `--check` rebuilds it and compares the pixels.
- **Why 3× and not ~280 px of flower (4×, 344×336):** 4× is 14.1–14.7 kB and would leave about 141 kB of precache headroom, under the 148 kB gate (`plan.md` §4). 3× still renders at about 1× on phones and iPads (below). WebP `quality=80` (the frames use 88) and `alpha_quality=95` (as the frames), also for the gate: 3× at quality 88 is about 9.9 kB and also fails it.
- **The in-game frames are unchanged:** `daisy@idle.webp` and `daisy@idle-512.webp` are byte for byte the approved files (SHA-256 checked against the reviewed copies). Position, size, extraction and `bounds` are unchanged.

**Code (the smallest change):**
- `manifest.ts`: an optional `thumb?: string` on overlay entries ("a dedicated Shop/Wardrobe picture of exactly `bounds`"), set only on the daisy. `accessoryPreview()` also returns `thumb` when present (unchanged result for the beanie and the glasses).
- `AccessoryThumb.tsx`: with `thumb`, renders that picture whole in the same box (`--thumb-aspect` from `bounds`, a new `.accessory-thumb__picture` class filling it); without it, the crop path is untouched (a unit test checks the markup is identical). `ShopScreen.tsx` and `WardrobeScreen.tsx` pass `thumb={preview.thumb}`.
- `Koala.tsx` is untouched: it reads only `frames`, so the picture is never drawn on Koa.
- `check-build.mjs`: `PRECACHE_FIXED` + `daisy@thumb.webp` (14 fixed entries); the existing `characters/accessories/*.webp` glob precaches it.

**Measured** (production build, `pnpm preview`, Chromium; WebKit at 390×844 identical). "Scale" = device pixels on screen per pixel of the artwork in the file shown.

| Viewport | Shop daisy (CSS px) | Scale (old) | Wardrobe daisy | Beanie / glasses in the Shop (unchanged) |
|---|---|---|---|---|
| 390×844 @3 | 89.9×87.8 | **×1.05** (×3.14) | ×0.82 | ×0.61 / ×0.71 |
| 375×667 @2 | 85.3×83.3 | ×0.66 | ×0.52 | ×0.77 / ×0.89 |
| 320×568 @2 | 73.2×71.5 | ×0.57 | ×0.74 | ×0.66 / ×0.77 |
| 844×390 @3 | 126.5×123.5 | **×1.47** (~×4.4 computed) | ×1.01 | ×0.86 / ×0.99 |
| 820×1180 @2 | 129×126 | **×1.00** (×3.00) | ×0.55 | ×0.58 / ×0.68 |
| 1440×900 @1 | 129×126 | ×0.50 (×1.50) | ×0.30 | ×0.58 / ×0.68 |
| 1440×900 @2 | 129×126 | **×1.00** (×3.00) | ×0.61 | ×0.58 / ×0.68 |

The landscape phone (844×390 @3×, not in the first investigation) is the one view above 1×: ×1.47, against about ×4.4 with the old crop. Koa's layers use `daisy@idle.webp` / `daisy@idle-512.webp` in every view; no horizontal overflow in the Shop or the Wardrobe.

**Offline** (fresh contexts, service worker on, 390×844 @3× and 1440×900 @1×): all three daisy files are in the precache; offline, Koa's daisy frame, the Shop picture and the Wardrobe picture decode.

**Precache (final):** **25 entries, 1,051,820 bytes** of 1,200,000; **headroom 148,180 bytes**: the 148 kB gate passes by 180 bytes. The scarf, cap, explorer hat and headphones now have no slack beyond their worst-case estimates.

**Tests:** unit **712 / 712** (`AccessoryThumb.test.tsx`: the daisy shows its picture whole, no frame or `srcSet`, the box's aspect, decorative; the beanie's markup is identical with or without `thumb`. `manifest.test.ts`: the `thumb` field, `accessoryPreview('daisy')`, only the daisy has one. `Koala.test.tsx`: Koa never draws `daisy@thumb`. `check-build.test.ts`: 14 fixed entries). Art **45 / 45** (`KOA_ART_SLOW=1`; new: the picture rebuilds identically, is 258×252, matches the frame's measured bounds, flower 206×206). `pnpm lint` clean; `pnpm build` `check-build: OK`. E2E **108 / 108** (`accessory-art.e2e.ts` now checks the Shop and Wardrobe show `daisy@thumb.webp`, the Shop draws it at ≤ 1.1×, Koa never shows it, and Koa's daisy keeps its `srcSet` of the two frames).

## 9. Budget review and the remaining Step 1 validation (2026-11-29)

The owner approved the 3× picture as is (258×252, 206×206 daisy, 7,662 bytes, quality 80) and asked, before closing Step 1, whether the remaining budget is genuinely conservative. Nothing about the daisy changed in this review.

### Budget (all bytes; kB = 1,000 bytes, as in `check-build`)

| | Bytes |
|---|---|
| Hard limit (unchanged) | 1,200,000 |
| Precache now (25 entries, summed from `dist/sw.js`) | 1,051,820 |
| **Remaining** | **148,180** |
| Worst case of the remaining items, both files each (`plan.md` §4): scarf 36,000 + cap 32,000 + explorer hat 48,000 + headphones 32,000 | 148,000 |
| Their manifest code, by the plan's own estimate (~1.3 kB for five items, so ~1,040 for four) | 1,040 |
| **Remaining worst case, complete** | **149,040** |
| **Safety margin** | **−860** |

What the estimates include:
- **Both exported idle files:** yes (`plan.md` §4: "Estimate, both files").
- **Manifest code:** **no.** The plan lists it (~1.3 kB) in the total row but the gate (148 kB after the daisy) is only the files' sum. Measured: the daisy's manifest entry added **110 bytes** to the precached JS (1,035,409 → 1,043,695 with 8,176 bytes of files); the picture's one-time code (the `thumb` field, the `AccessoryThumb` branch and its CSS) added **463 bytes** (→ 1,051,820 with 7,662 bytes of file). At the measured 110 bytes per entry the four items need ~440 bytes and the margin is −260; by the plan's estimate it is −860. Either way the 180 bytes don't cover it.
- **Thumbnail pictures:** **no**, and none is expected: the Shop picture stays at or below 1× on portrait phones while an item's art is at least ~270 px wide in the 1024 frame (~380 px for the landscape-phone card). The cap and the explorer hat are expected at about the beanie's width (427 px), the scarf and the headphones wider. A dedicated picture costs ~7.7 kB (the daisy's) and would only be considered if an item turned out small.
- **Other build or precache overhead:** none expected. Each item adds exactly two precache entries (files) plus its manifest entry in the main JS; the precache list itself lives in `sw.js`, which isn't precached; pipeline changes (Steps 3 and 5) are Python and the E2E changes are tests, neither ships. No new app code is planned for Steps 2–5 (the headphones stay a front overlay, `plan.md` §2).
- **Estimate accuracy:** the worst cases are extrapolated from two references (beanie 31,686 bytes, glasses 23,328). The daisy's frames came in under their worst case (8,176 vs 12,000), but Step 1 also showed an unplanned cost of 7,662 bytes (the picture).

**Conclusion: the 148 kB remaining estimate is not genuinely conservative.** Recommended before Step 2 (the 1,200,000-byte limit stays):
- **Minimum: recover 860 bytes**, so the headroom covers the remaining worst case including the manifest code (149,040).
- **Recommended: recover 8,522 bytes** (860 + 7,662, i.e. room for one more unforeseen cost the size of Step 1's), so the headroom is at least **156,702 bytes** (precache at most 1,043,298 bytes) before Step 2 starts.
- Where it could come from is an owner decision and isn't changed here. Current precache by type: JS 488,139 (`index` 482,486 + `workbox-window` 5,653), Koa frames 292,220, fonts 150,592, accessories 70,852, CSS 41,561, shell 8,456. The budget counts stored bytes, not gzip transfer.

### Responsive and browser checks (plan §5), production build

`pnpm preview`, fresh contexts, Chromium at 390×844 @3, 375×667 @2, 320×568 @2, 844×390 @3, 820×1180 @2, 1440×900 @1, and WebKit at 390×844 @3; once with the daisy alone and once with the beanie, the glasses and the daisy; a real speech bubble from tapping Koa (settled before measuring):
- **Home:** the layers are base, blink, (beanie, glasses,) daisy. The daisy is 12.0–30.1 CSS px wide. The bubble never touches it: clear by 7.6 (320×568) to 19.0 px (820×1180) with the daisy alone, and 34.9–76.7 px with the beanie (the bubble rises above the pom-pom). The Home "Open the wardrobe" button never overlaps it.
- **Wardrobe:** the daisy stays inside the stage circle and clear of the header in every view.
- **Shop:** the picture lies fully inside its card; no "Artwork coming soon" on the daisy's card. Scales as in §8.
- No horizontal overflow on Home, the Shop or the Wardrobe; no page or console errors.
- The daisy adds no headroom, so the bubble's positions relative to the ring and the mode chips are the §2 baseline, unchanged.

### Offline

On the current build (no code change since): fresh contexts with the service worker on, 390×844 @3× and 1440×900 @1×: `daisy@idle.webp`, `daisy@idle-512.webp` and `daisy@thumb.webp` are in the precache; with the network off, Koa's daisy frame (the 1024 or 512 file per density), the Shop picture and the Wardrobe picture decode.

### Final state of the daisy (unchanged in this review)

`daisy@idle.webp` 5,736 bytes and `daisy@idle-512.webp` 2,440 bytes (SHA-256 equal to the approved review copies), `bounds` `{ x: 733, y: 610, width: 86, height: 84 }`, headroom 0, 0 px shared with the beanie and the glasses; `daisy@thumb.webp` 258×252, 7,662 bytes (`make_daisy_thumb.py --check` matches).

### Documentation updated for Step 1

`docs/phase-6/accessory-assets.md` (status, the daisy, the `thumb` exception and its rule of thumb, the precache count and checklist), `docs/character-bible.md` (§3 Gate 3 "as built", including how the daisy was made; §5), `docs/roadmap.md` (status, decisions log), `docs/architecture.md` (accessories, `thumb`, the precache count), `docs/phase-10/e2e-suite.md` (coverage counts, the Wardrobe row, the `accessory-art.e2e.ts` row and notes), `docs/phase-13/plan.md` (§4 note), this file, `CLAUDE.md` (status).

## 10. Budget recovery: four font subsets leave the precache (2026-11-29, owner-approved)

**Investigation** (no files changed; the owner asked for at least 8,522 bytes without touching approved artwork or raising the limit). Ranked candidates: (1) stop precaching the four non-Latin font subsets, 57,300 bytes, lossless; (1a) only Fredoka Hebrew, 8,852; (2) drop them from the build too, +1,106 bytes of CSS, needs hand-written font rules; (3) also the Latin-ext subsets, 32,484, kept because they cover letters like ő and ű; (4) re-encoding the Koa, beanie and glasses frames at alpha quality 90, 1,672, lossy on approved art; (5) at quality 88 → 85, 47,466, lossy on Koa's own frames; (6) JS and CSS: no small, safe saving; (7) duplicates: none. Re-encoding the frames with their own settings reproduces them byte for byte, so no lossless image saving exists. **The owner approved (1)** and declined tightening the per-item budgets instead.

**Evidence the four subsets are never used:** no character in their unicode ranges appears in the shipped HTML, JS, CSS or manifest (the only escaped matches are regex ranges in the bundle, not text); in Chromium and WebKit, a walk through Home (with Koa's speech), every Shop category, Stats, Settings with the reset summary, the Wardrobe and a running session requested only the Latin subsets; dates are formatted in `en-US`, and the coin count's locale formatting produces none of their characters in about 80 locales.

**Change:**
- `vite.config.ts`: `injectManifest.globIgnores` + the four subsets (`assets/nunito-sans-cyrillic-ext-wght-normal-*.woff2`, `…-cyrillic-…`, `…-vietnamese-…`, `assets/fredoka-hebrew-wght-normal-*.woff2`).
- `scripts/check-build.mjs`: `ONLINE_ONLY_FONTS` (exported); `checkPrecache` no longer expects them and rejects them in the precache ("an online-only font subset: Koa never shows its characters"); new `checkOnlineOnlyFonts(files, cssSources)`, run on every build, requires each of them built in `assets/` and declared in the CSS. The Latin and Latin-ext subsets are still required in the precache.
- `scripts/check-build.test.ts`: the build fixture has the four subsets (not precached); new tests: the exact list, accepted when absent from the precache, rejected when present, Latin-ext still required, and `checkOnlineOnlyFonts` (passes, a subset missing, Cyrillic-ext not mistaken for Cyrillic, a subset not declared in the CSS). 67 tests in the file.
- Nothing else: the CSS, the font package, the app code and every asset are unchanged.

**Measured** (`pnpm build`, summed from `dist/sw.js`): **21 entries, 994,520 bytes**, the fonts precached being Fredoka and Nunito Sans Latin and Latin-ext. **Headroom 205,480 bytes; remaining Phase 13 worst case including manifest code 149,040; safety margin +56,440** (48,778 beyond the recommended 8,522). The 1,200,000-byte limit and the per-item gates (`plan.md` §4) are unchanged.

**The four subsets still ship:** `dist/assets/` holds `nunito-sans-cyrillic-ext-…` (21,752 bytes), `nunito-sans-cyrillic-…` (16,388), `nunito-sans-vietnamese-…` (10,308) and `fredoka-hebrew-…` (8,852), each referenced by the built CSS and absent from `sw.js`; with `pnpm preview` each is served with HTTP 200.

**Offline** (`pnpm preview`, fresh contexts with the service worker on; Chromium 390×844 @3× and 1440×900 @1×, WebKit 390×844 @3×): the cache holds exactly the four Latin and Latin-ext fonts; offline, Home (Koa's speech bubble, the worn beanie, glasses and daisy all decoded), every Shop category, Stats, Settings with the reset summary, the Wardrobe (all pictures decoded) and starting and pausing a session all work; the text loads Fredoka and Nunito Sans Latin from the cache (no failed font faces), with no failed requests and no page or console errors.

**Validation:** unit **720 / 720**; art **45 / 45** (`KOA_ART_SLOW=1`; `make_daisy_thumb.py --check` and `compose_daisy_v01.py --check` match); `pnpm lint` clean; `pnpm build` `check-build: OK`; E2E **108 / 108**.

