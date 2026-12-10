# Phase 13 · Step 2: the cocoa scarf

**Status (2026-12-10): ✅ approved by the owner; Step 2 is closed.** The runtime artwork is the owner's Photoshop composition `knit-scarf_manual_v01` (as is, contact shadows and the shifted right drawstring included), turned into the overlay by `make_accessory.py extract --exact` with the allowed region widened to y 964–1330 (§17). The Shop card and the Wardrobe tile show a dedicated picture made from the owner's chosen `knit-scarf_preview.png` (471×297, §18). Final precache: 24 entries, 1,075,994 bytes, headroom 124,006 (≥ the 112 kB gate). v01–v06 and the earlier sources are kept unchanged as history; the PSD (reference only) is not committed. **Committed, pushed and deployed (2026-12-10, owner-approved):** `255756a`, deployed automatically by Cloudflare Pages on the push to `main`; production is `255756a` at https://koa-5cl.pages.dev, verified in the live app (§19). The Cloudflare dashboard build log wasn't inspected; no physical iPhone was tested. Next: Step 3, the cap (`plan.md`).

## 1. What the app needs

| | |
|---|---|
| Item | `knit-scarf`, "Cocoa scarf", slot `neck`, 140 coins: "A long, cozy knit scarf in warm cocoa brown." Swatch `#8b5e3c` (`src/config/catalog.ts`, unchanged) |
| Kind and layer | `overlay`, `front`. Slot `neck` is painted after the head and face items and before the ear (`wornItemIds`): above the beanie and the glasses, below the daisy |
| Poses | `idle` only; the same overlay serves the open-eye and blink frames |
| Files | `public/characters/accessories/knit-scarf@idle.webp` (1024×1536) and `knit-scarf@idle-512.webp` (512×768), only after approval |
| Reference | the design sheet's "Accessory Examples" row, "Scarf": a chunky brown knit wrapped under the muzzle, one end hanging in front with a short fringe |
| Headroom | a neck item: 0 (the speech bubble doesn't move). The 120 px stop applies to head items only |

## 2. Baseline (2026-12-09, `8581f9e`, before any scarf art)

**Repository:** `main` = `origin/main` = `8581f9e`, working tree clean before this step.

**Precache** (`pnpm build`, summed from `dist/sw.js`): **21 entries, 994,520 bytes** of 1,200,000; **headroom 205,480 bytes** (unchanged since Step 1 §10).

| | Bytes |
|---|---|
| Remaining worst case before the scarf (scarf 36 + cap 32 + explorer hat 48 + headphones 32 kB) | 148,000 |
| + the four items' manifest code (`plan.md` §4 estimate) | 1,040 |
| = remaining worst case | 149,040 |
| **Margin** | **+56,440** |
| Gate after the scarf (`plan.md` §4): headroom at least | 112,000 |
| So the scarf's two files may take at most (205,480 − 112,000 − ~110 bytes of manifest code) | **~93,370** |

The scarf's own estimate is 25 / 30 / 36 kB (`plan.md` §4); the gate leaves a lot of room beyond its worst case.

## 3. Region and colors, confirmed against the Master

Measured on `art/master/koa_idle_neutral.master.png` (Master px). The region is the plan's proposal, unchanged: **`200, 990, 830, 1300`**. Preview: `art/review-phase13/knit-scarf_region.png` (untracked).

- **Top, y 990:** the mouth's dark line ends above y 960 and the blink edit (the eyes) ends at y 892, so a scarf inside the region can't touch the smile or the eyes. The cream muzzle reaches y 1044 at the center (y 1011 at x 420 and 610), so the scarf may sit just under the chin and overlap the bottom of the muzzle, as in the reference.
- **Sides, x 200–830:** the hoodie spans x 232–788 (widest at the sleeves, y ~1200); the region leaves about 30 px on each side for a chunky scarf at the shoulders.
- **Bottom, y 1300:** the hoodie ends at about y 1280. (Corrected 2026-12-09: the paws don't start below it; they rest on the hoodie's sides from y ~1210, x 277–411 on the viewer's left and 623–756 on the right. The drawstrings run x 445–465 and 565–585 from y ~1100 to their knots at ~1180–1215; the pocket's top is at about y 1150.)
- **Colors:** cocoa `#8b5e3c` is hue 26°, saturation 0.57; plausible knit shades (shadow to highlight) are hue 21–28°, saturation 0.41–0.60. The Master is warmer than it looks: in the region the fur, the muzzle and the shadow under it are hue 15–30° too, but at most about 0.35 saturated (99.9th percentile 0.44), and the hoodie is hue 40° and up. Rule: **hue 10–38°, saturation ≥ 0.40**: about 0.1% of the Master's opaque pixels in the region fall in it (scattered hoodie crevices; they matter only if the edit changes them too).

## 4. Pipeline changes (`scripts/art/make_accessory.py`)

The plan expected no pipeline addition for the scarf, and none of the checks, the cut, the alignment, the export or the WebP settings changed. Three additions:
- **The item entry** `knit-scarf`: kind `neck` (no tuft rule, no headroom stop), slot `neck`, the region and color rule above, the catalog swatch for the color report, and a close-up of the muzzle, neck and chest.
- **A per-item combination crop** (`combo_rows`, review sheet only): the combination row used house-grid rows 380–1080 for every item (the head and shoulders), which cut the scarf off at its top edge. The scarf's row reaches down to the chest (380–1260). Every other item keeps the default (`COMBO_ROWS`), so their sheets are unchanged.
- **A per-item extract debug crop** (`panel_rows`, debug image only; added with the v01 candidate): `extract`'s panels showed Master rows 380–1000 (the head) for every item; the scarf's show 900–1340. Default `PANEL_ROWS` for the others.

**Alignment checked:** `align()` matches a candidate to the Master on rows 980–1500 (the body), and the scarf is the first item to edit those rows. With a synthetic scarf (45,505 px) on candidates moved by known transforms, it finds exactly the same scale and shift as for the plain Master (identity; scale 1.012 with shift (6, −4); scale 0.985 with shift (−8, 10)), with a body mismatch of 2.9–4.5 gray levels (extract warns at 14). No alignment change needed.

**Tests** (`scripts/art/test_make_accessory.py`, 45 → 55; `KOA_ART_SLOW=1` for the slow ones):
- cocoa and five knit shades are scarf colors; Koa's own colors around the neck (fur, muzzle, the shadow under it, the hoodie and its dark crevices, the drawstrings, sampled from the Master) aren't; under 0.5% of the Master's region is in the rule;
- the region keeps clear of the eyes and the mouth and inside the canvas, and holds the synthetic scarf; no tuft rule and no headroom stop for a neck item; paint order beanie, glasses, scarf, daisy; only the scarf has its own combination crop;
- the cut keeps the whole synthetic scarf;
- **slow:** the scarf doesn't disturb the body alignment (above); a synthetic Master-preserved scarf through `extract`, `export` and `review` (all checks pass, headroom 0, 0 px shared with the beanie, the glasses and the daisy, the review sheet written);
- the beanie, round-glasses and daisy regressions still re-extract the committed overlays byte for byte.

Result: **55 / 55** (`KOA_ART_SLOW=1`); `compose_glasses_v05.py --check` and `compose_daisy_v01.py --check` still match. One test was corrected on its first run: the synthetic end-to-end asserted, like the daisy's, that nothing outside the shape (+3 px) joins the overlay. The scarf has concave notches (where the hanging end meets the wrap), and the solid cut's closing and feather reach 16 px into them, all within 1 level of the Master's own colors, so invisible. The test now allows fewer than 100 such pixels, only in the Master's colors (within 2 levels). The cut itself is unchanged.

**Dry run (scratchpad only, not artwork, never in the repo or `public/`):** the synthetic shape, textured with the Master's own fleece pattern recolored to cocoa, through the real commands: alignment (1.000, 0, 0), every check passes, bounds `{ x: 293, y: 973, width: 438, height: 209 }`, headroom 0, files 12,698 + 6,210 = 18,908 bytes, 0 px shared with each approved item. A real knit (ribs, fringe, deeper shading) will be larger; the 25–36 kB estimate stands.

## 5. Your part: generate `knit-scarf_v01.png`

1. In ChatGPT, attach **image 1:** `art/master/koa_idle_neutral.master.png` (the Master, 1024×1536) and **image 2:** `art/reference/koala-design-sheet.png` (its "Accessory Examples" row shows the "Scarf").
2. If you can, use the **select-area edit** on image 1 and select the neck and the upper chest: from just under the smile down to the hoodie pocket, the width of the hoodie. Otherwise send the prompt as is.
3. Paste the prompt below.
4. Download with the **download button** (not a screenshot), save it as `art/accessories/candidates/knit-scarf_v01.png` (`v02`, … for later tries), and tell me.

### Prompt (knit scarf v01)

> Keep the character, pose, framing, scale, position, lighting and everything else in image 1 exactly identical, pixel for pixel. Do not move, resize, redraw or restyle the koala. Change only the following:
>
> Wrap one cozy, chunky knit scarf around the koala's neck, like the "Scarf" in the accessory row of image 2.
> - **Placement:** wrapped once around the neck, resting on the hoodie's neckline and hood edge, just under the koala's chin. Its top edge may touch the bottom of the cream muzzle but never rises higher: the smile and the whole muzzle above it stay fully visible. One end hangs down in front on the **left side of the picture** (the koala's own right side), over the hoodie's chest, ending above the hoodie pocket. The other end is tucked away out of sight.
> - **Size:** a soft, chunky scarf, no wider than the hoodie's shoulders. The hanging end is about as wide as the koala's paw.
> - **Design:** a simple ribbed knit (vertical knit ribs), with a short, soft fringe at the hanging end. One solid color, no stripes, no pattern, no logo.
> - **Color:** warm cocoa brown, like #8B5E3C. Highlights stay a warm, clearly brown tone (not beige, not tan, not grey); shadows stay warm dark brown (not black). Not reddish, not orange, not dark chocolate.
> - **Material and light:** the same soft 3D plush-toy look as the koala: matte, felted yarn with gentle shading, warm key light from the upper left, only a very soft contact shadow where it rests on the hoodie. No outlines, no gloss.
> - **Unchanged:** the face, eyes, eyebrows, nose, mouth, cheeks, muzzle, ears, crown tuft and fur stay exactly as in image 1; the hoodie keeps its color and shape wherever the scarf doesn't cover it; both drawstrings stay visible below the scarf; the arms, paws, body and feet stay exactly as in image 1.
> - **Background:** keep it fully transparent (a real alpha channel, not a checkerboard pattern). If transparency isn't possible, use a flat, uniform, solid cream #F9EEE1 background with no gradient or shadow.
>
> Avoid: a second scarf or a scarf over the mouth or chin; a hood pulled up; the scarf covering the paws or the pocket; changing the hoodie's color; any change to the face, ears or fur; shadows on the floor; text or watermark.

**If a fix is needed**, follow the Gate 0 phrasebook (`docs/phase-2/gate-0-koa-master.md` §3): the lock sentence first, then only the change. For example: "Move the scarf down so the whole smile and muzzle are visible." · "Make the hanging end shorter: it ends above the pocket." · "Scarf color: warm cocoa brown #8B5E3C, highlights brown, not beige." · "Keep the face and the hoodie exactly as in image 1."

**Why these constraints:** the cut keeps pixels that changed and are cocoa (hue 10–38°, saturation ≥ 0.40), so beige highlights would be dropped and leave holes at the scarf's edges; anything above y 990 (the chin) or past the hoodie's width fails the region check instead of being cut. Cream is the safer fallback background here (charcoal is close to the scarf's darkest shadows; the daisy needed the opposite).

## 6. My part, once the candidate exists

```
python -I scripts/art/make_accessory.py extract knit-scarf art/accessories/candidates/knit-scarf_v01.png --review-dir art/review-phase13
python -I scripts/art/make_accessory.py export knit-scarf --public-dir art/review-phase13/public
python -I scripts/art/make_accessory.py review knit-scarf --public-dir art/review-phase13/public --review-dir art/review-phase13
```

I report the checks, the alignment, the color, the dimensions, the bounds, the headroom, both file sizes (against the 112 kB gate), the shared pixels with the beanie, the glasses and the daisy, and show you `art/review-phase13/knit-scarf_review.png` (plus the extract panels, `knit-scarf_extract.png`). **First stop:** your approval of the review sheet. Only then the wiring (manifest entry, `PRECACHE_FIXED`, unit and E2E updates of `plan.md` §5, the combined art test extended, validation): **second stop.**

## 7. Candidate `knit-scarf_v01` (2026-12-09): composed from a standalone source; awaiting approval

**Method changed by the owner** (as for the daisy): instead of an ImageGen edit of the Master, the owner generated the scarf on its own: `art/accessories/candidates/knit-scarf_source_v01.png` (1024×1536 RGBA; byte-identical to the downloaded "Cukorbarna fonott kötött sál.png"; two chunky cocoa knit loops and one ribbed, fringed end on the viewer's right). `scripts/art/compose_knit_scarf_v01.py` (new, deterministic) composes it onto the untouched Master as `art/accessories/candidates/knit-scarf_v01.png`; `--check` rebuilds it and compares it with the tracked file (identical, two runs).

### 7.1 The source, inspected

- **Not a cream background:** the owner expected a uniform `#F9EEE1` background; the file has a real alpha channel instead. 1,379,967 px (88%) are fully transparent, 177,887 opaque, ~15,000 form the edge. No pixel is within 12 levels of cream. So the background is removed by the source's own alpha, not by a cream key (none would apply).
- **Edge:** alpha falls from ~219 (within 2 px of the opaque scarf) to ~80 (2–4 px) and ~4 (4–8 px); beyond 8 px at most 3. The edge pixels are scarf-colored (mean rgb(146, 89, 58)): no light halo.
- **Hidden color:** under alpha 0 the generator left a brown color bleed (up to rgb(156, 100, 68), fading out over ~200 px): invisible wherever alpha is respected (some viewers show it as a glow). The composer clears it.
- **One piece:** 183,075 px at alpha ≥ 128, no stray fragments; loops in source rows 698–983 (589 px wide), the hanging end below them to row 1186 (188–259 px wide, widening downward), fringe at the bottom.
- **Colors:** every opaque pixel but a few near-black crevices is in the scarf's color rule (hue 10–38°, saturation ≥ 0.40); median rgb(145, 80, 48), hue 20°: a little warmer and redder than the catalog swatch `#8b5e3c` (hue 26°).
- **Light:** symmetric (the loops' left and right halves within ~2% in brightness; the Master's fur and hoodie within 1%), so mirroring doesn't light it from the wrong side.

### 7.2 The composition

- Cut by the source's own alpha: the largest piece at alpha ≥ 128, its antialiased edge kept unchanged within 6 px (1,568 faint px, alpha ≤ 2, farther out dropped), hidden color cleared.
- **Mirrored** left to right: the hanging end on the viewer's left (Koa's own right), as Step 2 requires.
- One premultiplied Lanczos resample, **scale 0.5993** (the scarf 353 px wide), centred on Koa's axis (x = 512), its top at **y 996** (below the smile, which ends above y 960; over the bottom of the chin, which reaches y 1044 at the center). The scarf spans **x 335–688, y 996–1290** (alpha ≥ 128). The scale is the largest that keeps it inside the region (y ≤ 1300) with a few px for the extraction feather.
- Composited over the Master: **68,459 px differ from the Master, all under the scarf**; every other Master byte is unchanged (asserted). Nothing drawn, no contact shadow.

### 7.3 Placement: two deviations from §5 (superseded by §8.1)

The source's proportions (total height 0.83 × its width; the loops alone 0.47 ×) can't meet all of §5 at a uniform scale. With the top at the region's top, the bottom lands at about 995 + 488 × scale:

| Ends above | Largest scale | Scarf width |
|---|---|---|
| the pocket (y ~1150), as §5 asks | 0.32 | ~186 px (much narrower than the neck) |
| the paws (y ~1210) | 0.44 | ~258 px |
| the region's bottom (y 1300) | 0.61 | ~361 px |

v01 takes the last row (0.60, 353 px wide; at 0.72 and 0.82 the scarf runs onto the feet and fails the region check). Shortening the hanging end (removing a band of its rows) was rejected: it widens steadily, so any cut leaves a visible step in its outline, and ending above the paws would mean removing the whole ribbed part. Non-uniform scaling would distort the knit. So in v01:
1. **The hanging end reaches the hoodie's hem** (y 1290) instead of ending above the pocket, and lies over the inner part of Koa's left paw (the viewer's left): 4,015 of its 10,937 fur px.
2. **The left drawstring is hidden** under the hanging end (2,944 of the 3,984 drawstring px are covered, down to y 1212); the right one shows from its middle down to its knot. §5 asked for both to stay visible below the scarf.

Everything else in §5 holds: below the smile, over the neckline, mirrored to the viewer's left, one solid cocoa color, matte knit, ribbed end with a short fringe.

### 7.4 Pipeline result (`extract`, `export`, `review` with the Phase 13 dirs)

- **Alignment:** scale 1.000, shift (0, 0), body mismatch 5.3 gray levels (the scarf lies on the alignment rows; extract warns at 14).
- **Checks:** every check passes (eyes, region, spill, cropping).
- **Color:** median rgb(145, 80, 48) vs swatch rgb(139, 94, 60).
- **Cut:** overlay 72,101 px (Master space); **99.3% of the visibly changed pixels (66,451) kept at alpha ≥ 128**, the other 443 on the outline (the feather); 945 overlay px lie on unchanged Master pixels, all within 1 level of the Master (invisible). The cut mask is one solid shape, no holes.
- **Dimensions:** `knit-scarf@idle.webp` 1024×1536, `knit-scarf@idle-512.webp` 512×768 (RGBA).
- **Bounds (manifest):** `{ x: 351, y: 945, width: 321, height: 271 }` (house grid). **Headroom 0 px** (the speech bubble doesn't move).
- **Files:** 24,666 + 10,536 = **35,202 bytes** (estimate 25 / 30 / 36 kB: near the worst case, inside it).
- **Overlap:** **0 px shared with the beanie, the round glasses and the daisy**; drawn above the beanie and the glasses, below the daisy.
- **Budget (projected; measured when wired):** 994,520 + 35,202 + ~110 bytes of manifest code ≈ **1,029,832 bytes, headroom ≈ 170,168 ≥ the 112 kB gate** (by ~58 kB). Remaining worst case after the scarf (cap 32 + explorer hat 48 + headphones 32 kB + ~780 bytes of manifest code) ≈ 112,780: **margin ≈ +57,400**.
- **Review sheet:** `art/review-phase13/knit-scarf_review.png` (4558×3412; idle and blink on cream and dark at 1024 and 512, the 1:1 close-up of the neck, the combinations with the beanie, the glasses, the daisy and all three). Debug panels: `art/review-phase13/knit-scarf_extract.png`. Region preview: `art/review-phase13/knit-scarf_region.png`. All untracked.

Files written by the pipeline, untracked until approval: `art/accessories/knit-scarf@idle.master.png` and `knit-scarf@idle.normalized.png` (as for the daisy), the two WebPs in `art/review-phase13/public/`. Nothing in `public/`.

**First stop:** the owner's visual approval of v01, including the two deviations in §7.3, or a decision among: accept v01 as is; a smaller scarf (e.g. 0.44, ending above the paws but narrower than the neck); a new source with a shorter hanging end (ending just below the loops) for v02.

## 8. Revised requirements and the v02 source (2026-12-09)

### 8.1 The owner's revised requirements

The owner likes v01's overall look on Koa. Revised:
- a slight overlap with the inner part of the paw is acceptable;
- **the hanging end must not reach or cover the hoodie's bottom hem;**
- keep the scarf's current overall width, chunky loops and knit texture; don't scale the whole scarf down to avoid the paw;
- keep both drawstrings visible if possible;
- visual direction: the full-Koa scarf image from the owner's feedback. Taken to be `Álmos koala kötött sállal.png` (generated 2026-12-09, 11:11): a wrap under the chin, the end hanging on the viewer's left near the wrap's outer end, ending well above the hem, slightly over the inner paw, both drawstrings visible. (The other image of the same time hangs the end on the viewer's right.)
- keep v01 for comparison.

**Master landmarks (measured):** the hoodie's hem is a ribbed band from its seam at **y 1280** to y 1316; the pocket's top seam is at about y 1190; the left drawstring runs **x 445–465** from y ~1100 to its knot at ~1180–1215; the left paw rests on the hoodie from y ~1210, x 277–411.

**v01 against them:** the fringe ends at y 1290, on the hem band; the hanging end spans x 339–495 and covers the left drawstring. Both fail.

### 8.2 Why the current source can't be fixed (all tried, measured)

- **Moving the scarf up:** the region starts at y 990 (below the smile); v01's top is at 996, so 6 px at most. The end must rise ~40 px.
- **Scaling the whole scarf down:** excluded by the owner.
- **Cutting a band out of the visible ribbing:** the ribs fan out as the end widens (188 → 259 px over 160 source rows), so no seam matches: the best of 760 seam positions (rows 866–905, bands of 58–76 rows) differs by 25.6 levels across the join, against 7.6 between neighbouring rows and 28.6 for unrelated rows. The seam would show, and the outline would step.
- **Squashing the end vertically:** distorts the knit.
- **Sliding the end up under the top loop** (the join hidden at the crease where it emerges; only the top loop is in front of the end, and the end widens downward, so no hidden loop pixel is uncovered): tried with a traced outline. It reaches the target height (fringe at y 1250), but the end becomes a wide, flat-sided bell under the top loop, its left edge cuts the lower-left loop with a straight vertical line, and it still covers the left drawstring. Rejected as an awkward cut. Not kept in the repository; shown for comparison in `art/review-phase13/knit-scarf_v02_brief.png` (untracked; v01 and the attempt on Koa, with the hem seam, the y 1250 target and the left drawstring marked).
- **Showing the left drawstring:** needs the end ~50 Master px further out (toward the wrap's outer end). Moving it sideways in the source would uncover loop pixels nobody drew. Only a new source can do it.

### 8.3 Your part: generate `knit-scarf_source_v02.png` (superseded by §9: no new artwork; the direction is not mirrored)

An ImageGen **edit of the current source**, so the loops stay as they are (the size, width and texture you liked) and only the hanging end changes.

1. In ChatGPT, attach **image 1:** `art/accessories/candidates/knit-scarf_source_v01.png` (the current scarf, 1024×1536, transparent background) and **image 2:** `Álmos koala kötött sállal.png` (the direction: where the end hangs and how far).
2. Paste the prompt below.
3. Download with the **download button**, save it as `art/accessories/candidates/knit-scarf_source_v02.png`, and tell me.

#### Prompt (scarf source v02)

> Keep image 1 exactly identical: the same canvas, framing and transparent background, and the two chunky knit loops exactly as they are, pixel for pixel: the same size, position, shape, cocoa color, knit texture and lighting. Do not move, resize or redraw the loops. Change only the ribbed hanging end:
>
> - **Shorter:** the hanging end, fringe included, hangs only about **two thirds** as far below the bottom of the loops as it does now. In image 1 its fringe tips are about 200 px below the loops; make it about 130 px (fringe tips no lower than about y 1120 of the 1536 px canvas).
> - **Further out:** it hangs from the **right end** of the loops, as in image 2 (mirrored there): its right edge roughly in line with the loops' right end, its left edge no further left than about x 640 (now it starts at about x 560).
> - **The same end otherwise:** the same width, the same vertical ribs, the same cuff band and short fringe, the same cocoa color and soft plush-toy look. It still comes out from under the top loop and hangs in front of the lower loop.
> - **Background:** keep it fully transparent (a real alpha channel), with no glow, shadow or color around the scarf. If transparency isn't possible, use a flat, uniform, solid cream #F9EEE1 background.
>
> Avoid: changing the loops; a second hanging end; a longer end; a koala or any other object; text or watermark.

**If the loops come back changed** (a bigger or reshaped wrap), that's fine as long as they keep the same chunky look; the composition is then re-measured, but the width stays as in v01 (353 Master px).

### 8.4 My part, once the source exists

The v02 candidate is composed exactly like v01 (`compose_knit_scarf_v01.py`'s method, extended to v02: cut by alpha, mirrored, one resample at the same width and top, nothing drawn; v01 stays reproducible with `--check`), then extract, export and review. **Targets, checked and reported:** the fringe ends at **y ≤ 1250** (≥ 30 px above the hem seam); the hanging end's inner edge at **x ≤ ~435** (the left drawstring visible); the paw overlap reported (slight is fine); width, top and loops as in v01; every pipeline check, bounds, headroom, file sizes, overlap with the beanie, the glasses and the daisy; a review sheet with v01 and v02 side by side.

## 9. Candidate `knit-scarf_v02` (2026-12-09): recomposed after the placement reference

### 9.1 The reference and the owner's rules

`art/accessories/candidates/knit-scarf_placement-reference..png` (the owner named `art/review-phase13/knit-scarf_placement-reference.png`; the file is in the candidates folder with a double dot and was left there). Byte-identical to `Kakaósálas, sapkás koala plüssfigura.png`, so the §8.1 guess (the other image, mirrored) was wrong: **the hanging end stays on the viewer's right; the source is not mirrored.** The reference is a re-rendered Koa on the Master's grid (best alignment: identity; Koa's pixels differ by ~7.8 levels on average, so only its arrangement is used, never its pixels). Its scarf: a **wide, thin wrap** x 260–759 (~500 px), y ~1015–1160; the hanging end x ~573–700 from under the wrap's right part to **y 1267** (13 px above the hem seam at y 1280, the same row as the Master's); both drawstrings and knots visible (it re-rendered the right one ~15 px left of the Master's); 28% of the right paw covered.

Owner's rules: keep the source and the Master unchanged; recompose (no new artwork); not mirrored; two chunky loops; the end on the viewer's right; both drawstrings and knots visible; the fringe clearly above the hem; slight paw overlap fine; keep the color, texture, width and thickness; no shrinking or distortion; no artificial cut, no hiding the end under the top loop; v01 untouched; a separate v02 script with a check.

### 9.2 The composition (`scripts/art/compose_knit_scarf_v02.py`)

v01's method unchanged (cut by the source's own alpha, one premultiplied Lanczos resample, composited over the untouched Master, nothing drawn) with three settings: **not mirrored; the same size and top as v01** (353 px wide, scale 0.5993, top y 996); **50 px right of Koa's axis**: the smallest shift that leaves the right drawstring's lower cord and knot uncovered is 48 px (measured over 0–60 px), plus 2 px margin. The scarf spans x 385–738, y 996–1290 (alpha ≥ 128); 68,455 Master px changed, all under the scarf (asserted). `--check` reproduces the candidate exactly (two runs). `compose_knit_scarf_v01.py`, `knit-scarf_v01.png` and every v01 pipeline output are byte-identical to before (hashes checked); v02's pipeline outputs are in `art/review-phase13/knit-scarf_v02/` (untracked).

### 9.3 Against the reference (measured on the Master's pixels)

| | Reference | v02 |
|---|---|---|
| Hanging end side | viewer's right | **viewer's right** ✓ |
| Loops | a wide, thin wrap (~500 × ~145 px), centred | two chunky loops, 353 × 171 px (v01's size), **centre x 561, 50 px right of the axis**; the neckline left of x ~385 uncovered |
| Left drawstring and knot | visible | **visible** ✓ (rows 1150–1212; knot and lower cord 0 of 831 px covered) |
| Right drawstring and knot | visible | **visible** ✓ (rows 1166–1213; knot and lower cord 0 of 876 px covered); both cords' upper parts are under the loops, as in the reference |
| Fringe vs the hem (seam y 1280) | ends at y 1267, 13 px above | **ends at y 1290-1291: 10 px past the seam**; covers 455 of the hem band's 9,391 px (x 579–624, rows 1276–1290); elsewhere the fringe lies over the paw |
| Right paw | 28% covered | **62%** (7,038 of 11,427 px); left paw 0% |

**The exact limitation.** At v01's size this source's scarf is 292 px tall (the loops 171, the hanging end 123 below them): the source's loops are 0.47 × its width tall and its end hangs 0.34 × its width below them, where the reference's wrap is ~0.29 × and its end ~0.21 ×. With the top at the region's limit (y 996; the region starts at 990, below the smile), the fringe can't end above y ~1288. Clearing the hem like the reference needs one of:
1. **The scarf 24 px higher** (top y 972, fringe y 1266, 14 px above the seam): the region's top moves from 990 to ~965; the loops' high points then sit at y 972 over the lower muzzle's left corner (x ~428–468; the smile, which ends above y ~960 and starts at x ~445, stays clear) and on the right cheek fur (x ~651–692). A design change: owner's decision. (Preview, not a candidate: the third option of the comparison below.)
2. **A ~7% smaller scarf** (≤ scale 0.557, 328 px wide): excluded by the owner (no shrinking); stated only as the exact figure.
3. **A source with the reference's proportions** (a wider, thinner wrap, a shorter end): new artwork, excluded for now.

The 50 px offset follows from the same proportions: the reference's end hangs from the outer part of a ~500 px wrap; this source's end starts at 55% of its 353 px loops, so keeping the right knot visible pushes the whole scarf right.

### 9.4 Pipeline result (`extract`, `export`, `review` into `art/review-phase13/knit-scarf_v02/`)

- **Alignment** scale 1.000, shift (0, 0), body mismatch 5.6; **every check passes** (eyes, region, spill, cropping).
- **Color** median rgb(145, 80, 48) vs swatch rgb(139, 94, 60) (same source as v01).
- **Cut:** overlay 72,135 px; 99.3% of the 66,483 visibly changed px kept at alpha ≥ 128; 957 overlay px on unchanged Master px, all within 1 level (invisible).
- **Dimensions** 1024×1536 and 512×768. **Bounds (manifest)** `{ x: 394, y: 944, width: 321, height: 272 }` (house grid). **Headroom 0.**
- **Files** 24,686 + 10,584 = **35,270 bytes** (projected precache after wiring ≈ 1,029,900, headroom ≈ 170,100 ≥ the 112 kB gate).
- **Overlap** 0 px with the beanie, the round glasses and the daisy.
- **Images:** `art/review-phase13/knit-scarf_v02_vs_reference.png` (full Koa: the reference, v02, the raised preview of §9.3 option 1 (not a candidate, not saved as a file elsewhere), v01; the hem seam marked); `art/review-phase13/knit-scarf_v02/knit-scarf_review.png` (the review sheet) and `knit-scarf_extract.png`.

**First stop:** the owner's visual approval of v02, or a decision on §9.3 (raise the scarf with a region change, or keep v02's hem contact).

## 10. v03: a source with a shorter hanging end (2026-12-09)

### 10.1 The owner's requirements

v02 is not approved; the hanging end is too long. Keep the chunky two-loop scarf, its cocoa color, knit texture, thickness, width and size (no shrinking), the end on the viewer's right (no mirroring), both drawstrings and knots fully visible. **Change only the hanging end: 35–40% shorter**, with its natural width, ribbing, cuff and fringe (no squashing, cropping, cut-and-rejoin or distortion), still attached naturally to the outer part of the loops; **the fringe ends at y ≤ 1250** (≥ 30 px above the hem seam at y 1280). Up to 50% paw coverage is fine; the hem and the drawstrings come first. v01 and v02 unchanged; v03 composed onto the untouched Master and run through the pipeline.

### 10.2 Targets in the source's pixels

Composed like v02 (scale 0.5993, top y 996, not mirrored, ~50 px right of the axis), a source row y maps to Koa's y = 996 + (y − 698) × 0.5993. In `knit-scarf_source_v01.png` the loops end at row 983 and the fringe tips at row 1186 (203 px below the loops):

| | Source row of the fringe tips | Koa y | Above the hem seam |
|---|---|---|---|
| now (v01/v02) | 1186 | 1288–1290 | −10 (past it) |
| 35% shorter | 1115 | 1246 | 34 px |
| 40% shorter | 1105 | 1240 | 40 px |
| hard limit (y 1250) | 1121 | 1250 | 30 px |

**The inner edge:** the end flares toward the fringe (its inner edge reaches x ≈ 539 there). Shortened, that flare rises to the right knot's height (Koa y 1170–1221 = source rows ~989–1074). At ~50 px right of the axis, the right knot stays visible only if the end's **inner (left) edge is at x ≥ ~560 in every row, fringe included**; otherwise the whole scarf would have to sit further off-centre. So the end keeps its width but hangs a little further out: its outer edge may reach ~x 815 (the loops end at 804).

Guide (for review, not for ImageGen; lines would be copied into the picture): `art/review-phase13/knit-scarf_source_v03_targets.png` (untracked): the current source with the loops' bottom, the current fringe, the 35%/40% targets, the hard limit and the inner-edge line.

### 10.3 Your part: generate `knit-scarf_source_v03.png`

An ImageGen **edit of `knit-scarf_source_v01.png`**, so the loops stay as they are.

1. In ChatGPT, attach **image 1:** `art/accessories/candidates/knit-scarf_source_v01.png`.
2. Paste the prompt below.
3. Download with the **download button**, save as `art/accessories/candidates/knit-scarf_source_v03.png`, and tell me.

#### Prompt (scarf source v03)

> Keep image 1 exactly identical: the same 1024×1536 canvas, framing and transparent background, and the two chunky knit loops exactly as they are, pixel for pixel: the same size, position, shape, cocoa color, knit texture and lighting. Do not mirror, move, resize or redraw the loops. Change only the ribbed hanging end on the right:
>
> - **Shorter:** make the hanging end about **40% shorter** below the loops. Now its fringe tips are about 200 px below the bottom of the loops (at about y 1186); make them about 120 px below the loops, ending at about **y 1105–1115** of the 1536 px canvas, and never lower than y 1120. The ribbed part between the loops and the cuff band becomes short; the cuff band and the fringe keep their own size.
> - **The same end otherwise:** the same natural width (it still widens slightly toward the fringe), the same vertical ribs, the same cuff band, the same short fringe, the same cocoa color and soft plush-toy look. Not squashed: the knit stitches keep their size and shape. It still comes out from under the top loop at the right and hangs in front of the lower loop, naturally attached to the outer part of the loops.
> - **Position:** it hangs on the right as now, or slightly further right: its left edge never further left than about x 560 anywhere, fringe included; its right edge may reach about x 815.
> - **Background:** keep it fully transparent (a real alpha channel), with no glow, shadow or color around the scarf. If transparency isn't possible, use a flat, uniform, solid cream #F9EEE1 background.
>
> Avoid: changing the loops; mirroring; a second hanging end; a longer end; a squashed or cropped end; a koala or any other object; text or watermark.

**If the loops come back changed** (ImageGen often redraws the whole image), that's acceptable only if they keep the same chunky two-loop look and width; I measure them, keep the composed width at 353 px, and report any difference against v02.

### 10.4 My part, once the source exists

Inspect its pixels (alpha or cream, the piece, the loops' width, the end's length and inner edge), then `scripts/art/compose_knit_scarf_v03.py` (v02's method and settings: not mirrored, 353 px wide, top y 996; the shift right re-measured as the smallest that keeps the right knot visible; `--check`), `extract`/`export`/`review` into `art/review-phase13/knit-scarf_v03/`, and report: the fringe's y and hem clearance (target ≤ 1250), both drawstrings and knots, paw coverage (≤ 50% fine), bounds, file sizes, the overlap with the beanie, the glasses and the daisy, the remaining precache budget, the deterministic rebuilds; a full-Koa comparison with v02 and the reference, and the review sheet. If the new source can't meet the targets naturally, I report the exact limitation instead of compromising.

## 11. Experimental preview: a cuff splice of the v01 source (2026-12-09)

### 11.1 Why

`knit-scarf_source_v03.png` (saved 2026-12-09 22:41) is byte-identical to the owner's `knit-scarf_source_v01_transparent.png`: the v01 scarf with the same alpha (same piece, fringe at row 1188), its colors slightly re-encoded (mean 7, max 33 levels on the scarf) and the RGB under alpha 0 cleared. It isn't shorter; composed like v02 it gives v02 again. No image generation is available on this side, and code can shorten the end only by squashing, sliding it under the loops (hidden pixels missing) or cutting and rejoining. The owner chose (2026-12-09) **a cuff splice as an experimental preview only**, with a minimal local width adjustment allowed.

### 11.2 The splice (`scripts/art/compose_knit_scarf_splice_preview.py`, deterministic, `--check`)

From `knit-scarf_source_v01.png`, in premultiplied RGBA, nothing drawn:
- the scarf is kept down to **source row 976**, where the hanging end has just come out below the loops (rows 975–981 still show the gap between the loops and the end);
- **79 rows of rib removed** (~39% of the end below the loops): the cuff cord and the fringe, from row 1055 (the cord's top shadow strip), move up 79 rows, unchanged and unscaled; they fade in over 3 rows, so **the join lies in the cord's shadow**;
- **width:** the rib flares downward, so at the cut it is 181 px wide against 212 px just above the cord; the last 40 rib rows above the cut (936–976) widen horizontally, gradually, from 1.00 to **1.17× at the join** (centred on the end; its left edge in front of the loops follows the measured shadow crease, x 581→576). No vertical size changes; the loops and the rest of the scarf are untouched (rows 0–935: visible pixels identical to v01, only the hidden RGB under alpha 0 cleared).
- Spliced source: `art/accessories/candidates/knit-scarf_source_splice-preview.png`, 1024×1536 RGBA, real alpha (one piece, no holes, RGB 0 under alpha 0), scarf rows 696–1109 (was 696–1188).

Composition: v02's (`compose_knit_scarf_v02.py`, unchanged, called with this source): not mirrored, 353 px wide (scale 0.5993), top y 996, **58 px right of the axis** (the raised fringe hangs at the right knot's height: 56 px is the smallest shift, measured over 50–62, that leaves the knot uncovered; +2). Candidate `art/accessories/candidates/knit-scarf_splice-preview.png`; every pixel outside the scarf layer equals the Master (asserted). `--check` reproduces both files exactly (two runs). v01, v02, `knit-scarf_source_v03.png` and their scripts: hashes unchanged.

### 11.3 Result (pipeline into `art/review-phase13/knit-scarf_splice-preview/`)

| | v02 | splice preview |
|---|---|---|
| Fringe bottom | y 1290 (10 px past the hem seam) | **y 1244: 36 px above the hem seam** (≤ 1250 ✓); 0 px of the hem band covered |
| Left drawstring and knot | visible | visible: rows 1146–1212; knot and lower cord 0 of 831 px covered |
| Right drawstring and knot | visible | visible: rows 1167–1213; knot and lower cord 0 of 876 px covered (upper parts under the loops, as before) |
| Right / left paw | 62% / 0% | **20%** / 0% |
| Position | centre x 561 (+50) | centre x 569.5 (+58): further off-centre; the neckline left of x ~393 uncovered |
| Bounds (manifest) | `{394, 944, 321, 272}` | `{ x: 401, y: 944, width: 321, height: 232 }`, headroom 0 |
| Files | 35,270 bytes | **22,630 + 9,700 = 32,330 bytes** |

Every check passes (alignment 1.000, (0, 0), mismatch 5.1; eyes, region, spill, cropping); median rgb(143, 78, 47); 99.3% of the visible change kept; 0 px shared with the beanie, the round glasses and the daisy. 565 candidate px outside the extracted overlay differ from the Master by ≤ 2 levels (the faint haze the cut drops, as for v01/v02). Precache if wired: 994,520 + 32,330 = 1,026,850 bytes, headroom 173,150 (≥ the 112 kB gate). Art tests: fast suite passes.

**Splice artifacts (visible at close zoom):** the rib widens a little faster in its last ~15 rows before the cord (a slight bell, most visible on the right edge; stitches up to 17% wider at the join); the cord now sits right under the loops' lower edge on the left, with almost no free rib below them. No horizontal seam line is visible: the join is in the cord's shadow. At app size (≤ 512 px) neither is noticeable.

Images: `art/review-phase13/knit-scarf_splice-preview/splice-preview_vs_v02_full.png` (the reference, v02, the preview; hem seam and y 1250 marked), `splice-preview_closeup_koa.png` (2×: neckline, join, knots, hem, paws), `splice-preview_cuff_transition.png` (source, 2×: v01 vs spliced), `knit-scarf_review.png` (the review sheet), `knit-scarf_extract.png`.

**First stop:** the owner's visual decision on the preview. Nothing is approved or wired.

### 11.4 Against the placement reference (2026-12-09)

The owner approved the reference's look and placement (it isn't the Master and replaces no Koa pixels) and accepted the splice preview as a candidate if it visually matches. Measured on the same grid (scarf pixels: cocoa colors that differ from the Master):

| | Reference | Splice preview |
|---|---|---|
| Hanging end | viewer's right, x 564–706 below y 1170 | viewer's right ✓, x 587–742 |
| Both drawstrings and knots | visible | visible ✓ (0 knot px covered) |
| Fringe | y 1267, 13 px above the hem seam | y 1243–1244, 36 px above ✓ |
| Right paw | 28% | 20% ✓ |
| Color and texture | cocoa, chunky knit | cocoa, chunky knit ✓ |
| Wrap | **wide and flat**: x 260–759 (500 px), centred (x 510), from y 1015, on the shoulders | **compact and taller**: x 393–745 (353 px), centre x 569 (57 px right), from y 996; the left neckline shows |

The arrangement matches; the wrap's silhouette doesn't (the source's loops are a compact bundle). A wider wrap from this source would need a larger scarf (it would cover the chin) or a horizontal stretch (distortion). A scratch test cut the reference's own scarf pixels onto the Master: its right end covers the Master's right knot unless moved ≥ 20 px right, its colour-cut edges are ragged where the scarf is shadowed, and its top overlaps the Master's lower muzzle; not pursued. Image: `art/review-phase13/knit-scarf_splice-preview/splice-preview_vs_reference_closeup.png` (the reference, the preview, the preview with the reference scarf's outline).

## 12. Assessment: the scarf cut out of the placement reference (2026-12-09)

### 12.1 The owner's direction

The placement reference is the exact look wanted; stop adapting the compact v01 scarf. Investigate extracting the reference's scarf (not its Koa) as an RGBA overlay on the untouched Master: properly masked, correct layering and occlusion, the muzzle uncovered, both drawstrings and knots visible, the fringe above the hem. Assess first; one preview only if it can be done cleanly, otherwise explain the obstacle and stop.

### 12.2 Result: not clean (scratch prototype only; nothing in `art/accessories/`)

**The scarf pixels themselves separate well.** On the reference (same grid as the Master: the head aligns at identity), saturation separates the scarf (≥ 0.49) from its warm shadow on the muzzle (~0.30) and on the paw (0.16–0.39); brightness separates the fringe strands (0.47–0.67) from the gaps between them (0.21–0.34); edge colours can be taken from inside the scarf, so no green or grey halo remains. Mask: 67,038 px, x 250–768, y 1016–1266.

**Placing it on the Master is what fails:** the reference scarf was drawn around a slightly different Koa, and its edges and shading belong to that Koa.

1. **The right knot.** The reference drew its right drawstring and knot at x 548–571; the Master's are at x 558–590. As drawn, the hanging end covers **543 of the Master's 876 knot and lower-cord px (62%)**. Clearing it takes moving the whole scarf **≥ 20 px right** (22 with margin; measured over 0–30 px). Then the wrap spans x 272–790 against the Master's shoulders at ~263–759: **~44 px past the right shoulder, ~5 px on the left** (the reference: ~25 px on both sides).
2. **Occlusion follows the reference's body.** The reference's head covers the tops of the wrap's outer loops, and its chin rests on the scarf; the scarf's top edge is cut along those contours. The Master's chin hangs lower (bottom y 1059 at the centre against the scarf's top at ~1050): the scarf would cover **633 muzzle px** unless the chin is put in front (possible: a Master mask). After the 22 px shift, the right loop's top comes out from behind the head **with the reference head's cut edge, against the background**; completing it means inventing pixels.
3. **The shading is the reference Koa's.** The dark gaps between fringe strands and the shadow under the wrap are the reference's hoodie and paw in shadow (hue 21–28, value 0.21–0.34). Excluded, as required, the fringe reads as thin strands with bright hoodie between them, and the wrap's lower edge is hard and flat. A shadow derived from the reference (only its darkening, none of its colours) lands in the wrong places, through the 22 px shift and the re-render's differences: dark patches past the right shoulder and under the wrap. The pipeline's cut would also drop shadow pixels, as they aren't scarf-coloured.

Evidence (assessment, not a candidate): `art/review-phase13/knit-scarf_reference-extraction_assessment.png` (untracked): the reference; A: the cut-out scarf on the Master as drawn (right knot covered); B: moved 22 px (knots clear; right loop's cut top past the shoulder; thin fringe; flat lower edge); C: B with the derived shadow.

### 12.3 Recommended: an ImageGen edit of the Master (the Phase 11 route)

The way to get the reference's look on the Master's own geometry is the route the beanie took: ImageGen **edits the Master itself**, with the reference attached as the guide. The scarf is then drawn around the Master's own knots, chin and shoulders, with its own shading, and `make_accessory.py extract` cuts it out and runs every check (eyes, region, spill, cropping; the scarf entry is ready and tested).

1. In ChatGPT, attach **image 1:** `art/master/koa_idle_neutral.master.png` and **image 2:** `art/accessories/candidates/knit-scarf_placement-reference..png`.
2. Paste the prompt below; download with the download button; save as `art/accessories/candidates/knit-scarf_v04.png`.

#### Prompt (scarf, Master edit)

> Edit image 1. Keep the koala in image 1 exactly identical: the same canvas size and framing, pose, head, face, eyes, smile, fur, ears, colours, green hoodie, both cream drawstrings and both knots (in exactly their current places), paws and background. Do not redraw or restyle the koala.
>
> Add only a scarf, matching image 2: a chunky, cocoa-brown knit scarf with a braided cable texture, wrapped wide and flat around the neck in thick rolls resting on both shoulders, and one ribbed end with a knitted cuff and short fringe hanging in front on the viewer's RIGHT.
>
> - The scarf sits under the chin: the muzzle, the smile and the chin stay fully visible.
> - The hanging end hangs to the right of the right drawstring: both drawstrings and both knots stay fully visible.
> - The fringe ends clearly above the bottom hem of the hoodie.
> - Same soft plush-toy rendering and lighting as the koala.
>
> Avoid: changing the koala in any way; moving the drawstrings; a second hanging end; mirroring; text or watermark.

Then: `extract`, `export`, `review` (§6) into `art/review-phase13/`, a comparison with the reference, and a stop for visual approval.

## 13. Candidate `knit-scarf_v04`: the reference's scarf, layered on the Master (2026-12-10)

### 13.1 The owner's direction

A practical compositing solution, one preview, no new artwork and no endless iteration: the scarf pixels of the placement reference (none of its Koa's pixels or shadows), in depth layers (the Master's head in front of the scarf's top, the scarf in front of the hoodie), the wrap where the reference has it (no 22 px shift of the whole scarf), only the hanging end adjusted locally for the knots (a tiny overlap acceptable), a contact shadow optional. Approval at normal app size.

### 13.2 The composition (`scripts/art/compose_knit_scarf_v04.py`, deterministic, `--check`)

1. **The scarf cut out of the reference** (same grid as the Master): cocoa hue 10–34°, saturation ≥ 0.45 (its warm shadows on the reference's muzzle and paw are below); in the fringe, brightness ≥ 0.40 (the shadowed hoodie between the strands is darker); the reference's cream drawstrings and knots, with a 4 px margin for their shadow, excluded below the wrap. Edge pixels take their colour from the nearest scarf pixel inside: no reference hoodie or fur colour in the halo. 69,125 px.
2. **Only the hanging end moves, 18 px right** (the wrap stays as in the reference, centred at x 509): the reference drew its right knot ~15 px left of the Master's. The end (20,091 px, from under the middle roll's crease down to the fringe) slides under the middle roll; the strip of lower roll it uncovers is filled by widening that roll's visible part (x 440 to the end, rows 1112–1149) by ~13% horizontally; in the middle roll's shadow (rows above 1112) the original pixels fill the sliver. Measured: 14 px leaves 54 knot px covered, 16 px 15, 17 px 4, **18 px 1**.
3. **The Master's head in front.** The Master's own chin and muzzle (its cream outline) cover the scarf at the centre; elsewhere the head covers the scarf's top 6 px along a smooth line, hiding the reference head's ragged cut. The whole Master head silhouette can't be the occluder: it runs down into the V-neck fur (y 1113), and the Master's lower head is fuller than the reference's (15–35 px below the scarf's top at the sides), so it would hide most of the top roll. The app has one front overlay per item, so "behind the head" means those scarf pixels are left out.
4. **No contact shadow** (optional; a shadow derived from the reference landed in the wrong places, §12.2, and the pipeline's cut drops non-scarf-coloured pixels).

Every pixel outside the scarf equals the Master (asserted); `--check` reproduces `art/accessories/candidates/knit-scarf_v04.png` exactly (two runs). v01, v02, `knit-scarf_source_v03.png` and the splice preview: hashes unchanged.

### 13.3 Result (pipeline into `art/review-phase13/knit-scarf_v04/`)

| | Reference | v04 |
|---|---|---|
| Wrap | wide, flat, x 260–759, centred (x 510) | **the same pixels**, x 249–769, centre x 509 |
| Hanging end | viewer's right | viewer's right, 18 px further right than drawn |
| Muzzle and chin | chin over the scarf | **chin in front; 0 muzzle px changed** |
| Left drawstring and knot | visible | visible: rows 1165–1212; knot and lower cord 0 of 831 px covered |
| Right drawstring and knot | visible | visible: rows 1150–1213; knot and lower cord 0 of 876 px covered (with soft edges, 1 px at alpha ≥ 32) |
| Fringe | y 1267 | **y 1267: 13 px above the hem seam**; 0 hem px covered |
| Right / left paw | 28% / 0% | **32%** / 0% |

- **Every check passes:** alignment 1.000, (0, 0), mismatch 4.4; eyes, region, spill, cropping. Median rgb(129, 81, 54) vs swatch rgb(139, 94, 60).
- **Cut:** overlay 74,655 px; 98.1% of the visible change kept; the 163 px it drops are the outermost anti-aliased edge where the wrap's ends pass Koa's outline over the transparent background (the pipeline's own feathered edge replaces them).
- **Bounds (manifest)** `{ x: 279, y: 968, width: 461, height: 227 }` (house grid); headroom 0. **Files** 21,192 + 10,278 = **31,470 bytes**; precache if wired 994,520 + 31,470 = 1,025,990, headroom 174,010 (≥ the 112 kB gate). **Overlap** 0 px with the beanie, the round glasses and the daisy. Art tests (fast) pass.
- **Visible differences from the reference:** the fringe reads as thinner strands with lit hoodie between them (the reference's dark gaps were its hoodie in shadow); no contact shadow under the wrap; the right loop's top meets the background past the shoulder as in the reference. Any of the hole-fills is invisible at app size.
- Images: `v04_vs_reference_full.png` (full Koa), `v04_vs_reference_closeup.png` (2×; the hem seam marked), `v04_app_size.png` (the exported 512 frames at phone size), `knit-scarf_review.png` (the review sheet), `knit-scarf_extract.png`.

**First stop:** the owner's visual approval at app size; if approved, wiring (Step 2's second stop).

## 14. Candidate `knit-scarf_v05`: the reference's scarf with its own shading (2026-12-10)

### 14.1 The owner's direction

v04 not approved: its edges were partly cut off and its fringe looked too bright and thin. Simplify: keep the reference's scarf pixels as they are, including its natural contact shadows and the dark gaps between the fringe strands; remove only the reference Koa and background; no recolouring or redrawing; the Master's head and muzzle occlude where needed, with minimal local mask adjustments; both knots visible (a small local adjustment of the hanging end is fine). A natural-looking scarf matching the reference comes before pixel-perfect preservation around it. One preview.

### 14.2 The composition (`scripts/art/compose_knit_scarf_v05.py`, deterministic, `--check`)

1. **The scarf:** the reference's cocoa pixels (hue 10–36°, saturation ≥ 0.45; this includes the dark gaps between the fringe strands, which are dark brown), holes filled, the reference's cords and knots left out; **its own colours, no recolouring**, at the reference's own alpha. Where it meets the reference's (transparent) background, the reference's soft rim is kept and its own alpha anti-aliases the edge. 70,981 px.
2. **Its contact shading:** up to 4 px around the scarf, the reference's own pixels where they are darker than the Master at the same place (the scarf's shadow on the reference's hoodie and fur), fading out with distance; cords left out. 3,931 px. These are reference pixels kept for the shading only (the owner's call). The pipeline keeps changed pixels up to 3 px out, so they survive the cut.
3. **The hanging end moves 18 px right** (v04's move, with four local fixes): the end's region is limited to the end (v04's also carried the wrap's lower right tip along: a detached triangle and a cut in the wrap; probably part of the "cut-off edges"); the lower roll's widening fades in over 10 rows (v04's started on one row: a faint line); the moved end fills any spot where the wrap leaves nothing in front (v04's notch at the end's top right); just under the middle roll's crease, the original pixels fade into the moved end over 8 rows (no step).
4. **Occlusion:** only the Master's chin and muzzle, with their own outline (no 6 px tuck at the top as in v04).

Every pixel outside the layer equals the Master (asserted); `--check` reproduces `art/accessories/candidates/knit-scarf_v05.png` exactly (two runs). v01, v02, the v03 file, the splice preview and v04 (its own `--check` still passes): unchanged.

### 14.3 Result (pipeline into `art/review-phase13/knit-scarf_v05/`; measured on the Master + the exported overlay)

| | Reference | v05 |
|---|---|---|
| Wrap | wide, flat, centred | the reference's pixels and shading, x 249–770, centre x 509.5 |
| Fringe | dense, dark gaps, y 1267 | **the same pixels and gaps, y 1267: 13 px above the hem seam**; 0 hem px changed |
| Muzzle | chin over the scarf | the Master's chin in front (its outermost edge pixels blend with the scarf) |
| Left drawstring and knot | visible | visible: rows 1165–1212; knot and lower cord 0 of 831 px changed |
| Right drawstring and knot | visible | visible: rows 1150–1213; knot and lower cord 0 of 876 px changed |
| Right / left paw | 28% / 0% | 36% / 0% |

- **Every check passes:** alignment 1.000, (0, 0), mismatch 5.2; eyes, region, spill, cropping. Median rgb(127, 79, 52).
- **Cut:** overlay 80,626 px; Master + exported overlay vs the candidate: mean difference 1.0 level over the changed pixels; the 739 px over 24 levels are the wrap's two outer ends against the background, where the pipeline's feathered edge replaces the reference's own rim (still smooth).
- **Bounds (manifest)** `{ x: 278, y: 961, width: 463, height: 238 }`; headroom 0. **Files** 22,644 + 10,976 = **33,620 bytes**; precache if wired 994,520 + 33,620 = 1,028,140, headroom 171,860 (≥ the 112 kB gate). **Overlap** 0 px with the beanie, the round glasses and the daisy. Art tests (fast) pass.
- **Remaining, at 3× only:** a slightly soft band just under the middle roll's crease and a tiny corner at the end's top left; the lower roll ~13% wider beside the end. Not visible at app size.
- Images: `v05_vs_reference_full.png`, `v05_vs_reference_closeup.png` (2×; the hem seam marked), `v05_app_size.png` (the exported 512 frames at phone size), `knit-scarf_review.png`, `knit-scarf_extract.png`.

**First stop:** the owner's visual approval; if approved, wiring (Step 2's second stop).

## 15. Candidate `knit-scarf_v06`: the final layered composition (2026-12-10)

### 15.1 The owner's direction

v05 not approved ("solving the wrong problem"). One final attempt, no new or redesigned artwork: the placement reference is the source of truth for the scarf. Extract the scarf with its own pixels, texture, depth, shading and edges; extract its contact shadows on the reference's hoodie and paw separately and transfer them to the Master as a darkening layer that keeps the Master's own hoodie texture (no reference hoodie pixels); align on stable landmarks (neck, hoodie, drawstrings, shoulders); the Master's chin and muzzle in front of the scarf's top; both knots visible with minimal local adjustments; the reference's depth and soft transitions kept. One final comparison (full character, neckline close-up, app size). If it can't be convincing, report the exact limitation instead of iterating.

### 15.2 The composition (`scripts/art/compose_knit_scarf_v06.py`, deterministic, `--check`; reuses v05's extraction and end move)

- **Alignment:** a gradient search (±8 px) on the neck and shoulders, the hoodie, drawstrings and pocket, and the head (the scarf masked out) gives the identity (the hoodie zone 1 px at most, not significant). Overall exposure of the two renders: ratio 1.006. So the shadow map is taken in place.
- **Layer 1, the contact shadow:** where the reference (luminance, smoothed 3 px over the knit and fleece texture) is darker than the Master within 30 px of the scarf, that ratio is the darkening (up to 0.61, median 0.16; fading out over the last 10 px), applied as black at that opacity: **the Master's own pixels, darkened**. Left out: anything above the scarf's top edge (the reference's chin), both images' cords and knots (8 px margin), the 3 px next to the scarf (there the reference mixes scarf and hoodie: sampled, they gave a hard dark outline), and the background (only on Koa). The Master's texture under it stays: detail correlation 0.71 at the same contrast (ratio 1.01).
- **Layer 2, the scarf:** v05's extraction, without v05's band of reference pixels: the reference's own cocoa pixels and alpha, the dark gaps between the fringe strands, its own soft rim against the background; inside Koa its edge is softened across the boundary (0.9 px) with the nearest scarf pixel's colour, so no reference hoodie or fur pixel comes along.
- **The hanging end and its shadow move 18 px right** (v05's move and local fixes), so both knots stay uncovered.
- **Occlusion:** the Master's chin and muzzle in front.
- Every pixel outside the layer equals the Master (asserted); `--check` reproduces `art/accessories/candidates/knit-scarf_v06.png` exactly (two runs); `--layer` writes the overlay layer itself. v01, v02, the v03 file, the splice preview, v04 and v05 unchanged (hashes; the v04 and v05 `--check`s pass).

### 15.3 The pipeline: `extract` can't carry the shadow

`extract` keeps changed pixels only up to 3 px past the scarf's colours, and a 0.16 darkening differs from the Master by less than its 28-level threshold: cut by `extract`, the transferred shadow is lost (v05 kept only ≤ 3 px of shading for this reason). For this preview the overlay is the composition's own layer (`--layer`), checked with the pipeline's `check_overlay` (eyes, region, cropping: all pass) and colour report (median rgb(128, 79, 52)); `export` and `review` then ran unchanged. **Wiring v06 needs one pipeline addition, to be approved:** `extract` taking a ready layer (running its checks, writing the overlay as is) instead of cutting it out of a candidate.

### 15.4 Result (into `art/review-phase13/knit-scarf_v06/`; measured on the Master + the layer)

| | Reference | v06 |
|---|---|---|
| Scarf | wide, flat wrap, dense fringe with dark gaps | the reference's pixels, centre x 509 |
| Contact shadow | soft, under the wrap, the end and the fringe | transferred as darkening of the Master's hoodie and paw; 5,539 px over 10% |
| Fringe | y 1267 | **y 1267, 13 px above the hem seam**; only its shadow reaches the hem band (489 px darkened, none covered) |
| Chin | over the scarf | the Master's chin and muzzle in front |
| Left / right drawstring and knot | visible | visible: rows 1165–1212 / 1150–1213; knots and lower cords 0 of 831 / 0 of 876 px changed |
| Right / left paw (scarf) | 28% / 0% | 33% / 0% |

- **Bounds (manifest)** `{ x: 278, y: 961, width: 463, height: 255 }` (the shadow below the fringe adds 17 px); headroom 0. **Files** 24,506 + 11,132 = **35,638 bytes**; precache if wired 994,520 + 35,638 = 1,030,158, headroom 169,842 (≥ the 112 kB gate). **Overlap** 0 px with the beanie, the round glasses and the daisy.
- **Limits, at 3× and more only:** the lower roll ~13% wider beside the end and a slightly soft band under the middle roll's crease (both from the 18 px end move, which the knots need: the reference drew its right knot ~15 px left of the Master's); the Master's own shoulder outline shows by 1–2 px where the wrap's left end meets it. Not visible at app size.
- Images: `v06_vs_reference_full.png`, `v06_vs_reference_closeup.png` (2×; the hem seam marked), `v06_app_size.png` (the exported 512 frames), `knit-scarf_review.png`.

**First stop:** the owner's visual approval; if approved, the `extract` addition (§15.3) and wiring (Step 2's second stop).

## 16. The owner's Photoshop composition `knit-scarf_manual_v01` (2026-12-10): inspection, stopped

The owner supplied `art/accessories/candidates/knit-scarf_manual_v01..png` (double dot in the file name; kept as is) and its PSD (reference only, not opened) and asked for a standalone overlay from the PNG, previewed on the untouched Master, with no reference Koa pixels, both knots visible, the chin uncovered and the fringe above the hem; if clean isolation wasn't possible, stop and explain.

**Inspection (the PNG, the PSD and the Master unchanged; hashes checked):**

- 1024×1536, RGBA, sRGB, real transparency (905,370 px at alpha 0). It is **the full Koa**, on the Master's canvas exactly: the same bounding box; outside the box x 241–787, y 983–1312 every pixel equals the Master (colour and alpha). Inside it, 95,497 px differ by more than 8 levels; 2,269 px (the wrap's two ends) reach past the Master's outline.
- **The changed area is the placement reference pasted in with a soft mask:** 95.8% of the changed pixels are within 8 levels of the reference (87,353 within 2); the remaining 3,983 are an exact mix of the reference and the Master (residual < 1 level): the mask's feathered edge. The scarf is the reference's scarf at the reference's position.
- **Reference Koa pixels in it (~23,700 px):** the hoodie and fur around the scarf, including its contact shadows (detail correlation with the reference 0.86, with the Master 0.28); the lower chin and muzzle (3,055 px, x 410–647, y 994–1059, within 1 level of the reference); the reference's own right drawstring and knot (858 of the 866 cream cord pixels visible there are the reference's, x 547–571; 173 coincide with the Master's) and part of the left cord.
- Scarf fringe bottom y 1268 (12 px above the hem seam).

**Why it stops:** the scarf itself separates cleanly (its colours), but then it is exactly the reference's scarf in the reference's place, and **the Master's right knot and lower cord are 62% covered** (541 of 876 px; §12): the visible right knot in the PNG is the reference's. Keeping it, or the contact shadows (which here are reference hoodie and fur pixels, not a separate shading), means including reference Koa pixels; leaving them out loses the shadows and covers the Master's knot; moving the end is the local change the owner ruled out. No overlay or preview was made.

**For a repeatable manual workflow:** export from Photoshop only the accessory's own layers on a transparent 1024×1536 canvas with the Master hidden (any contact shadow as its own layer, e.g. black at an opacity or a multiply layer flattened to black with alpha), drawn against the Master (its right knot at x 558–590), not the reference. Such a file can be checked (`check_overlay`) and exported as is.

## 17. Wired: the owner's composition `knit-scarf_manual_v01` (2026-12-10)

### 17.1 The owner's decision

The PNG `art/accessories/candidates/knit-scarf_manual_v01..png` (the file name has a double dot; used as is, never renamed) is the approved final artwork, **as is**: the scarf with the surrounding details of the manual composite, its contact shadows and the slightly shifted right drawstring (intentional; not to be corrected; there are no duplicated drawstrings). No surrounding pixel is removed, nothing is split into scarf and shadow assets, the Master isn't masked or changed. Integration only, through the existing pipeline; a failing technical validation is explained before any visual change. The PSD (`knit-scarf_manual_v01.psd`) is reference only and wasn't opened.

### 17.2 Pipeline (`scripts/art/make_accessory.py`)

- **`extract --exact` (new):** the standard cut keeps only the scarf's colours plus 3 px, which would drop the shadows and the drawstring. For a finished composition on the Master's canvas, `extract --exact` keeps **every pixel that differs from the Master** (the alpha differs, or the colour where the composition is visible): 135,220 px. Each overlay pixel is solved (`exact_overlay`) as the least-opaque pixel that, drawn over the Master, gives the composition back (premultiplied "over"): where the composition is opaque it is the composition's own pixel; a shadow over the hoodie becomes a translucent dark pixel, the Master's texture under it kept. Taking the composition's pixels as they are would have been up to 33 levels off over the cream at the Master's soft outline (414 px), where the wrap's ends reach past it. It requires 1024×1536 and an exact placement (the alignment check: scale 1.000, shift (0, 0)); a pixel the composition makes less opaque than the Master (none here) fails. The checks run as usual (eyes, region, cropping) plus the round trip: **the Master with the overlay vs the composition: premultiplied colour within 1.0 level, alpha within 5 (32 px over 2 levels over the cream, at most 4.9; never outside the overlay); 0 pixels changed outside the overlay.**
- **One existing validation failed, the allowed region:** 6,482 changed pixels lay outside `knit-scarf`'s region (x 200–830, y 990–1300): y 965–989 (3,563 px, at most 10 levels: the composite's soft top edge in the fur under the chin; under the mouth itself the first change is at y 979, at most 4 levels) and y 1300–1324 (2,919 px, at most 22 levels: the shadow on the right paw under the fringe). Clipping would have cut the shadow with a hard edge at y 1300 (a visual change), so instead **the region was widened to y 964–1330** (no artwork change). It still starts below the mouth (its line ends at y 961) and stays far from the eyes (the blink edit ends at y 892); the art test's mouth margin now checks `y0 > 961` (was ≥ 980).
- `export` and `review` unchanged. `export` resamples to the house grid and drops pixels at alpha ≤ 8 (`clean_alpha`, as for every Koa frame): invisible (≤ a few levels).

### 17.3 Result

- **Files** (`export`, into the app's folder; byte for byte the files reviewed in `art/review-phase13/knit-scarf_manual_v01/public`): `public/characters/accessories/knit-scarf@idle.webp` **35,774 bytes** (1024×1536) and `knit-scarf@idle-512.webp` **15,042 bytes** (512×768): **50,816 bytes**, over the plan's 36 kB worst case for the scarf (the composition's shadows and soft edges are many low-alpha pixels).
- **Bounds (manifest)** `{ x: 278, y: 935, width: 471, height: 297 }` (opaque x 286–740, y 943–1223, plus 8 px); headroom 0. **0 px shared** with the beanie, the round glasses and the daisy (pipeline report, art test on the app's files, E2E on the browser's decode).
- **On the untouched Master:** outside the overlay the app's Koa is pixel-identical to the plain Koa frame. Against the composition put through the same house-grid transform (over the cream): mean 4.1 levels inside the overlay, the WebP encoding's error (the Koa frame itself is up to 23 levels off its Master there). Both drawstrings and knots, the chin and the hem are exactly as in the approved composition (the right drawstring is the composition's own, slightly shifted; fringe at y 1268 in Master pixels, above the hem seam at y 1280).
- **Source files:** the PNG, the PSD and the Master are byte for byte unchanged (SHA-256 checked before and after; the slow art test also checks the PNG's bytes).
- Images: `art/review-phase13/knit-scarf_manual_v01/final_full.png`, `final_closeup.png` (2×), `final_phone.png`, `knit-scarf_review.png`, `knit-scarf_extract.png`.

### 17.4 Wiring

- `src/features/koala/manifest.ts`: `accessoryArt['knit-scarf']` = `overlay`, `front`, `frames.idle = accessoryFrame('knit-scarf', 'idle')`, the bounds above; no `thumb` at this point (the box is 471 px wide: cropped sharply; a `thumb` was added in §18). Slot `neck` (catalog, unchanged): painted after the head and face items, before the daisy.
- `scripts/check-build.mjs`: `PRECACHE_FIXED` + the two scarf files (16 fixed entries).
- No Shop, Wardrobe, `Koala.tsx` or store change.

### 17.5 Validation

- **Unit** (`pnpm test`): **725 / 725**. `manifest.test.ts`: the entry, slot, bounds (around the neck, below the glasses, about the axis), the Shop crop, headroom 0 alone and with every item; the "no artwork" list excludes the scarf. `Koala.test.tsx`: the scarf over the base and blink frames (both sizes, decorative) and in slot order with the other three; the "no artwork" example moved to the hoodies (plan §5). `check-build.test.ts`: 16 fixed entries; the "not approved" example is now the cap.
- **Art** (`python -I scripts/art/test_make_accessory.py`): fast 65 run (14 slow skipped), OK; with `KOA_ART_SLOW=1`: **65 / 65**. New: `ExactOverlay` (7 tests: unchanged pixels transparent, opaque pixels kept, a shadow as a translucent dark layer, the round trip, the alpha rising instead of the colour changing on a translucent pixel, a lighter pixel reported, a wrong canvas refused) and `KnitScarfRegression` (the composition re-extracts to the committed overlay byte for byte, the PNG's bytes unchanged; the Master with the overlay is the composition). Updated because the scarf is now an exported item: the combination partners and overlap reports include it; the bounds test checks its manifest entry.
- `pnpm lint`: clean. `pnpm build`: `check-build: OK`.
- **Precache** (`dist/sw.js`): **23 entries, 1,045,460 bytes** of 1,200,000 (was 21, 994,520; +50,940 = the two files + 124 bytes of manifest code). **Headroom 154,540 bytes ≥ the 112 kB gate after the scarf: passes** (with the remaining items' manifest code, ~372 bytes at the measured rate, the margin is ~42,168 bytes).
- **E2E** (`pnpm test:e2e`): **108 / 108** (36 tests × 3 projects; no test added). `e2e/accessory-art.e2e.ts`, the combined Phase 13 art test, extended: earns 560 coins (four real 120-minute sessions: the fourth completes the cycle), the scarf's Shop card shows the crop of its frame (no swatch, no "Artwork coming soon"), buys the scarf too (40 coins left), its Neck tile in the Wardrobe shows the art, on Home the layers are base, blink, beanie, glasses, scarf, daisy on one box, the scarf keeps both frames' `srcSet`, and it shares 0 pixels with each other item.
- **Rendering and responsive probe** (production build, `pnpm preview`; Chromium at 390×844 @3, 375×667 @2, 320×568 @2, 844×390 @3, 820×1180 @2, 1440×900 @1 and WebKit at 390×844 @3; the scarf alone and with all four items; a real speech bubble): layers in order and decoded; the Home wardrobe button never overlaps the scarf; the bubble stays 62–213 CSS px above it; the Shop picture lies inside its card at 0.36–0.81× (never enlarged), no "Artwork coming soon"; the scarf stays inside the Wardrobe's stage circle and its Neck tile shows the art; no horizontal overflow; no page or console errors.
- **Offline:** fresh contexts with the service worker on (390×844 @3, 1440×900 @1): both scarf files are precached, and with the network off Koa's scarf frame (the 1024 or 512 file per density) decodes.

### 17.6 For the owner's review (resolved in §18)

- **The Shop card and the Wardrobe tile** show a crop of the overlay alone (as for every item). Because the overlay holds the composition's surrounding pixels, that picture shows them without Koa under them: hoodie patches and the shifted right drawstring around the scarf, a strip of paw fur under the fringe and the faint soft edge above it. On Koa (Home, the Wardrobe stage, the Shop preview) the overlay sits on the Master and they read as intended. Not changed: a dedicated `thumb` picture (like the daisy's) would need an owner decision.
- **Size:** 50,816 bytes vs the plan's 36 kB worst case for the scarf; the gate after the scarf still passes (above).

## 18. The dedicated Shop/Wardrobe picture (2026-12-10)

### 18.1 The owner's decision

The runtime integration (§17) is approved: the composition, its overlay and Koa's rendering stay exactly as they are. The previous Shop card and Wardrobe tile (a crop of the overlay alone, with the composition's surrounding pixels floating) were not approved. The owner chose a separate presentation image, `art/accessories/candidates/knit-scarf_preview.png`: their own renamed copy of `knit-scarf_source_splice-preview.png` (the compact scarf of §11), chosen deliberately. It is used as is (never modified); only its transparent margin may be trimmed and the scarf fitted, whole, onto a transparent canvas of the card's 1.59 : 1 shape. Same registration as the daisy's picture.

### 18.2 The picture (`scripts/art/make_knit_scarf_thumb.py`, deterministic, `--check`)

1. Trim only transparent margin: the box of the pixels with alpha > 8 (the pipeline's near-invisible threshold, `normalize_export.clean_alpha`), plus 8 px: 610×433 of the 1024×1536 source. Left outside: 111 px of haze at alpha ≤ 1. Nothing of the scarf is cut.
2. Scale uniformly (premultiplied Lanczos, as the daisy's picture) onto the scarf's manifest box at 1×, **471×297** (the scarf 418×297, centred on transparency). Proportions kept; nothing drawn or recoloured.
3. WebP with the daisy picture's settings (quality 80, alpha 95): `public/characters/accessories/knit-scarf@thumb.webp`, **30,480 bytes**.

Why 1× and not the source's own resolution: unscaled, the picture would be 687×433 and 44,486 bytes, and the precache headroom would fall to ~110 kB, below the 112 kB Phase 13 gate after the scarf (plan §4). The daisy's picture was sized for display for the same reason (§8 of `step-1-daisy.md`). The card shows the box at most 379 device px wide (844×390 @3×), so 471 px is never enlarged.

### 18.3 Wiring

- `src/features/koala/manifest.ts`: `accessoryArt['knit-scarf'].thumb = '/characters/accessories/knit-scarf@thumb.webp'` (the `thumb` doc comment now names both reasons for a picture). `accessoryPreview()` passes it on; `AccessoryThumb` shows it whole in the Shop card and the Wardrobe tile; `Koala.tsx` reads only `frames`, so Koa never draws it.
- `scripts/check-build.mjs`: `PRECACHE_FIXED` + the picture (17 fixed entries).
- **Unchanged:** the composition, the overlay (`art/accessories/knit-scarf@idle.master.png`), both runtime frames, the Master (SHA-256 checked before and after), and the preview source.

### 18.4 Validation

- **Unit** (`pnpm test`): **727 / 727**: the manifest entry and preview carry the `thumb`; only the daisy and the scarf have one; `AccessoryThumb` shows the scarf's picture whole in the 471 / 297 box, never the overlay; Koa never draws `knit-scarf@thumb`; `check-build.test.ts` lists 17 fixed entries.
- **Art:** fast 66 run (15 slow skipped), OK; `KOA_ART_SLOW=1` **66 / 66**, including the new rebuild test (the picture rebuilt byte for byte from the preview, 471×297, the scarf clear of the edges, the source's bytes unchanged). `make_knit_scarf_thumb.py --check` matches.
- `pnpm lint` clean; `pnpm build`: `check-build: OK`.
- **Precache** (`dist/sw.js`): **24 entries, 1,075,994 bytes; headroom 124,006 ≥ the 112 kB gate** (margin ~12 kB, ~11.6 kB with the remaining items' manifest code).
- **E2E** (`pnpm test:e2e`): **108 / 108**. `accessory-art.e2e.ts`: the scarf's Shop card and its Neck tile show `knit-scarf@thumb.webp` (471 px, drawn at ≤ 1.1× its pixels); Koa still wears the frames and never the picture.
- **In the running app** (production build, Chromium at 390×844 @3, 375×667 @2, 320×568 @2, 844×390 @3, 820×1180 @2, 1440×900 @1, WebKit at 390×844 @3): the Shop card and the Wardrobe tile both show the picture (inside the card and the tile; 78–379 device px wide, never enlarged; no "Artwork coming soon"); Koa on Home, in the Shop's preview and on the Wardrobe stage wears `knit-scarf@idle.webp`, never the picture; no horizontal overflow; no errors. Screenshots: `art/review-phase13/knit-scarf_manual_v01/thumb_shop_wardrobe.png`.

**Approved:** the owner approved Step 2 in full (2026-12-10), the picture as presented at 1× included. Step 2 is closed. **Committed, pushed and deployed (2026-12-10, owner-approved):** `255756a`, deployed automatically by Cloudflare Pages on the push to `main`; production is `255756a` at https://koa-5cl.pages.dev, verified in the live app (§19). The Cloudflare dashboard build log wasn't inspected; no physical iPhone was tested.

## 19. Deployed (2026-12-10)

With the owner's approval, Step 2 was committed, pushed and deployed through the sequence commit → verify → push → verify → deploy → verify.

- **Commit:** `255756a` "feat: complete Phase 13 Step 2 cocoa scarf accessory" (42 files, on `8581f9e`, Step 1). Checks before the commit: unit 727 / 727, art 66 fast run (15 slow skipped) and 66 / 66 slow, lint clean, build `check-build: OK`, E2E 108 / 108; unit, lint, build and the fast art tests again on the committed tree. The PSD (`knit-scarf_manual_v01.psd`, reference only, 11.9 MB) is not committed.
- **Push:** a normal fast-forward push to `main` (`8581f9e..255756a`); local, `origin/main` and the remote ref matched.
- **Deployment:** automatic, by Cloudflare Pages' GitHub integration on the push to `main` (no settings changed). Live at **https://koa-5cl.pages.dev** about a minute after the push: the served entry bundle (`index-B0lswT63.js`) is the local build's, and Settings shows `Koa 0.0.0 (255756a)`. **The Cloudflare dashboard build log was not inspected** (no dashboard or `gh` access in this environment); the deployment was confirmed from the live site.
- **Headers:** `/` and `sw.js` `no-cache`; a missing `/assets/` file is a real 404 (`no-store`); the three scarf files are served (200, `image/webp`).
- **Precache** (production `sw.js`, every entry fetched, none failed): **24 files, 1,075,994 bytes; 124,006 bytes of headroom** (≥ the 112 kB gate for the cap, the explorer hat and the headphones).
- **Live app** (Playwright, fresh browser contexts with a seeded save owning and wearing the beanie, round glasses, scarf and daisy; Chromium 390×844 @3, WebKit 390×844 @3, Chromium 1440×900 @1): Koa wears the four items in slot order on Home and in the Shop's preview, all decoded; the Shop's scarf card and the Wardrobe's Neck tile show `knit-scarf@thumb.webp` (471×297; no "Artwork coming soon"), and the daisy's tile its own picture; the picture is never drawn on Koa; the timer starts (25:00 → 24:59), pauses and resets to 25:00; no console errors, failed requests or HTTP errors; no horizontal overflow.
- **Offline** (Chromium 390×844 @3, service worker on): the 24 entries were cached, the three scarf files among them; offline, a reload shows Koa wearing all four items and the Shop's scarf picture decodes.
- **Not tested:** a physical iPhone (WebKit in Playwright is only an approximation; Phase 9's "Installs on iPhone" stays open).
- Screenshots: `art/review-phase13/knit-scarf_manual_v01/production_255756a.png` (local; review images are not committed).

The documentation-only commit that records this deployment redeploys production with the same app code; its served version names that commit.
