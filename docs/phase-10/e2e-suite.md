# Phase 10, Step 1: the Playwright end-to-end suite

Status: implemented 2026-11-04 and committed as `edee6ae` (21 tests). Phase 10 Step 2 (the accessibility pass, approved; summary in `docs/phase-10/step-2-summary.md`) added `accessibility.e2e.ts` and updated `shop.e2e.ts`: now 25 tests.

A committed `@playwright/test` suite that drives Koa's real user journeys in a browser. It complements the Vitest unit tests (635 after the Bug Bash, `src/**/*.test.ts`): the unit tests own the rules and edge cases; the e2e tests check that the screens, stores, wiring (`src/app/connect.ts`) and LocalStorage work together the way a user meets them.

## Running it

| Command | What it does |
|---|---|
| `pnpm exec playwright install chromium webkit` | One-time: download the browser builds that match `@playwright/test` (from Playwright's CDN) |
| `pnpm test:e2e` | Build (`pnpm build`, including the build check), serve `dist/` with `vite preview` on port 4317, run every test in all three projects |
| `pnpm test:e2e --project=iphone-chromium` | One project only (`iphone-chromium`, `iphone-webkit`, `desktop-chromium`) |
| `pnpm test:e2e e2e/shop.e2e.ts` | One file |
| `pnpm test:e2e --ui` / `--headed` / `--debug` | Playwright's UI mode, a visible browser, or the inspector |
| `pnpm exec playwright show-trace test-results/<test>/trace.zip` | Open the trace a failed test leaves behind |

Faster local loop: start `pnpm build && pnpm exec vite preview --port 4317 --strictPort` in another terminal. Locally the config reuses a server already on 4317 instead of building again, so **rebuild after changing app code** or the tests run the old bundle. With `CI` set, the server is always started fresh, retries are 1, `test.only` fails the run, and an HTML report is written to `playwright-report/`.

A cold run of the whole suite (then 63 runs, parallel) took 48 s on the development laptop, including the build.

## Setup

- `playwright.config.ts`: `testDir: e2e`, files named `*.e2e.ts`. Vitest picks up `*.test.ts` **and** `*.spec.ts`, so the e2e files use their own suffix and never run under Vitest (no Vitest config change).
- **Projects:** `iphone-chromium` (390×844, touch, mobile), `iphone-webkit` (Playwright's iPhone 13 descriptor: Safari's engine at 390×844) and `desktop-chromium` (1440×900, the left-rail layout).
- **Against the production build**, the same bundle users get (no React dev-mode differences). The webServer command runs the full `pnpm build`.
- **Isolation:** every test gets a fresh browser context, so LocalStorage starts empty; tests seed nothing and create their progress through the UI. Locale `en-US`, time zone `UTC`.
- **Service workers are blocked** (`serviceWorkers: 'block'`). Offline, updates and install were verified in Phase 9 (manually, against `pnpm preview`); a worker here would only add cache state between runs.
- **No network** beyond `localhost:4317`. No paid services.
- **Type checked:** `tsconfig.e2e.json` (referenced from `tsconfig.json`), so `tsc -b` in `pnpm build` checks the tests too. ESLint covers them through the existing `**/*.{ts,tsx}` rule.
- Failures keep a trace and a screenshot in `test-results/` (git-ignored, like `playwright-report/` and `blob-report/`).
- New dev dependency: `@playwright/test` 1.64.1 (pinned, so the browser builds match).

## Time control (decision)

Koa computes everything from `Date.now()`: the timer's `endsAt`, the local day for rewards, goal and stats. `e2e/support/koa.ts` pins `Date` in every document of the page through an init script, and `advance(page, ms)` moves it forward ("the user waited 25 minutes"). The time travels in a cookie (`koa-e2e-now`; the app never reads cookies), so it survives reloads and `about:blank`. **Real timers, `requestAnimationFrame` and `performance.now()` are untouched**, so the 250 ms tick, React and Motion behave exactly as for a user. Each test starts at 2026-06-15 09:00 UTC.

Why not `page.clock`: it patches `performance.now()` too and continues it across reloads, while the reloaded document's animation timeline starts again at 0. Motion then schedules its animations in the future, so after a reload every tab cross-fade waited roughly as long as the test had been running (measured: about 2 s instead of 0.3 s, growing over the test). That made the longer journeys slow and flaky. Pinning only `Date` removed the delay. The final stable result (189 of 189 runs passed with `--repeat-each=3`) came after that change together with two others: the reset test was simplified (one full check of the fresh state instead of two) and the timeouts were raised for WebKit on Windows (60 s per test, 10 s per assertion).

No test sleeps. Every wait is a web-first assertion (`expect(locator)…`), which retries until the UI catches up.

## Selectors

Roles and accessible names only (`getByRole`, `getByText` for visible copy), the same things a screen reader user meets: the `Main` navigation links, the `Timer mode` radio group, the `Pause`/`Resume`/`Start break` buttons, the steppers' spinbuttons (`Focus`, `Long break after`), the `Focus presets` group, item cards (`article` + heading), the `Koa is wearing` list, the shop's `Wear the daisy` / `Wearing the daisy` buttons (named after their item since Step 2), the `Reset your progress?` group, Stats regions (`Today`, `Current streak`, `All-time focus`). The coin balance is read from the pill's screen-reader text ("90 coins"), which is the actual balance rather than the animated number. There are no test IDs and no CSS class selectors. The one structural selector is `main time` for the clock.

Direct storage reads are limited to two places where the UI makes a promise it can't show: the export file's content, and the existence of the `koa:backup:reset` backup the reset message mentions.

## Coverage (25 tests × 3 projects = 75 runs at the end of Phase 10; 27 tests / 81 runs since Phase 11 Step 2; 35 tests / 105 runs since Phase 12 Step 3; 36 tests / 108 runs since Phase 13 Step 1)

| File | Tests | Journeys |
|---|---|---|
| `app.e2e.ts` | 4 | Loads on Home (25:00, Session 1 of 4, 0 coins, Koa's frame decoded, no console errors); every tab through the nav, the tab kept in the address across a reload and Back, the Stats empty state's "Start focusing"; an unknown address falls back to Home; keyboard: arrow keys in the mode radio group, Enter on a nav link |
| `timer.e2e.ts` | 6 | Start, count down, pause (time doesn't run while paused), resume; a paused session survives a reload; a running session survives a reload and completes once while the app is closed, with no double payout on the next reload; Reset returns to the full length and keeps the cycle; skipping a started focus session asks first (Keep going has focus; Enter keeps the session) and never pays; skipping an unstarted session needs no confirmation |
| `rewards.e2e.ts` | 3 | A completed focus session pays 25 coins, announces it, moves to a waiting short break and shows in Stats (today, streak, all-time); a break pays nothing and leads to Session 2 without auto-starting; a full cycle: 4 × 25 min pays 100 + cycle bonus 30 + daily goal 50 = 180, then the long break ("Cycle complete") starts a new cycle; nothing is paid twice after a reload |
| `settings.e2e.ts` | 3 | Preset, stepper buttons and typing change focus, short break, long break, interval and daily goal; all persist after a reload and apply on Home (50:00, Session 1 of 3, 06:00, 30:00); typed values are clamped ("Adjusted to 120 minutes"), nonsense and Escape revert; a running session keeps its length after a change (the note shows), still pays for its 25 minutes, and the next one uses the new length |
| `shop.e2e.ts` | 2 (4 since Phase 11; see the Phase 11 notes below) | Unaffordable items show "N to go" and no buy button; earning 170 coins through a real 120-minute session, buying the daisy takes two taps (the first spends nothing), equips it, updates the balance and other prices; ownership and outfit survive reloads; taking it off keeps it owned (also after a reload); wearing again is free |
| `data.e2e.ts` | 3 | Coins, outfit, stats, settings and a paused break all survive a reload; Export downloads `koa-data-2026-06-15.json` with the documented envelope; Reset asks with a summary of the user's actual data (90 to spend, 170 earned, 1 item, 2 h), Escape cancels and returns focus to the button, confirming clears coins, cycle, shop and stats, keeps every setting, writes the backup, and stays reset after a reload |
| `wardrobe.e2e.ts` | 6 | (Phase 12) The empty Wardrobe (no Shop entry yet, Home's button, title, no current tab, "Visit the Shop"); buy the beanie → open from the Shop → its tile and artwork, take off (status, Koa's frame gone, coins kept) → reload → wear again → Done goes Home with the beanie on; the Home button hidden in running and paused focus, shown after Reset and during breaks; an item without art (the Honey hoodie since Phase 13 Step 1, its save data written directly; the daisy before: "Artwork coming soon" as its description, the art note, wear/take off saved across reloads, the Shop agrees); a direct `#/wardrobe` load, Done as a new history entry, the back gesture, a nav tab, titles; Done and back return to the Shop |
| `accessory-art.e2e.ts` | 1 | (Phase 13, the single combined art test, extended per item) Earns 560 coins (four real 120-minute sessions, the fourth completing the cycle; 410 in three sessions in Step 1); the cocoa scarf's Shop card and its Neck tile show its dedicated picture `knit-scarf@thumb.webp` (drawn at ≤ 1.1× its pixels), it is bought too, drawn between the glasses and the daisy with both frames' `srcSet`, and shares 0 pixels with each other item (Step 2); the daisy's Shop card shows its dedicated picture `daisy@thumb.webp` (no swatch, no "Artwork coming soon"), drawn at ≤ 1.1× its pixels; buys the daisy, beanie and round glasses with the keyboard; the Wardrobe tile shows the picture and no item waits for art; on Home the layers are base, blink, beanie, glasses, daisy, all on one box and decoded, Koa never shows the picture and its daisy keeps the two frames' `srcSet`; the daisy shares 0 pixels with the beanie and the glasses (counted on the browser's decode) |
| `devtools.e2e.ts` | 1 | (Phase 12) The production build has no Dev Tools: no "Dev tools" button on any tab or the Wardrobe, no `[data-koa-dev-tools]` element, no dev script requested |
| `accessibility.e2e.ts` | 4 (5 since Phase 12) | (Step 2) Every screen has exactly one level-1 heading (Home's is the visually hidden "Timer") and its own page title ("Shop · Koa", "Stats · Koa", "Settings · Koa"; Home stays "Koa"); shop buttons name their item (two owned hats: "Wear the sage beanie", "Wearing the sand cap") and a locked price reads with its unit ("120 coins,"); buying keeps keyboard focus on the card's button (Step 3: "Buy for N?", then "Wearing the …"); no sideways scroll on any tab at 320×568 (small phone), 320×256 (a 1280×1024 desktop at 400% zoom, WCAG 1.4.10) and 568×320 (an old 568-px phone in landscape, which gets the single-column layout); a 667×375 phone in landscape keeps the side rail with no sideways scroll |

Every test also fails on any uncaught page error or console error.

After Step 2 the full 75-run suite has not been run as a whole yet: `accessibility.e2e.ts` passed 12 / 12 after the final CSS change, and `accessibility`, `shop`, `app` and `rewards` passed 37 / 37 before it (details in `docs/phase-10/step-2-summary.md` §5).

### Accessibility coverage (Step 2)

`accessibility.e2e.ts` covers only what needs a real browser: headings and page titles per tab, the shop's item-specific button names and price wording, and reflow. The rules behind them (`pageTitle()`, `coinText()`) are unit-tested, and the static ARIA checks were done by the Step 2 audit (a throwaway script, not committed) and Lighthouse. The reflow viewports pin the phone-landscape layout's `(min-width: 600px)` condition from both sides: 568×320 must get the single-column layout without sideways scroll, and 667×375 must keep the side rail. 195 px wide (a phone at 200% page zoom) stays a known limitation and isn't tested.

**Step 3 (motion tuning, `docs/phase-10/step-3-summary.md`):** the existing `buy()` helper now buys with the keyboard (Enter on the price button, then Enter on "Buy for N?") and checks that focus stays on the card's button through both steps. This guards the fix for the purchase pop, which used to rebuild the card and drop focus; the assertion was confirmed to fail on the old code. No test was added: the suite is still 25 tests × 3 projects = 75 runs. For Step 3 only the `accessibility`, `shop`, `app` and `rewards` specs were run (39 / 39, all three projects); the full 75-run suite was not re-run.

**Step 4 (copy pass, `docs/phase-10/step-4-summary.md`):** no E2E changes. The three changed strings (a Koa cycle line, the shop's not-enough-coins toast, the separator in the running-session tab title) aren't used by any spec or accessible name, so no E2E specs were run for Step 4. Coverage is unchanged: 25 tests × 3 projects = 75 runs.

**Bug Bash (`docs/phase-10/bug-bash-summary.md`):** two confirmed bugs were fixed, and existing tests were extended to guard them (no new E2E test; the suite is still 25 tests × 3 projects = 75 runs). (1) A timer state change could overwrite the current tab's title (a session ending on Shop left "Koa" instead of "Shop · Koa"): the title test in `accessibility.e2e.ts` now also checks the countdown title on Home and Shop, then "Shop · Koa" after the session ends; two `pageTitle` unit tests were added. (2) A double-tap in the shop could skip purchase steps (the price button bought without "Buy for N?", and a double-tapped confirmation took the item straight off): the purchase test in `shop.e2e.ts` now double-taps both buttons. Both updated checks fail on the old code. On the final code every spec passed: **75 / 75** in all three projects, executed in two batches (`timer`, `settings`, `data`, `app`, `accessibility`: 60 / 60; `rewards`, `shop`: 15 / 15), not as one 75-run invocation. Temporary probe specs (deleted afterwards) also checked reduced motion, rapid navigation, reset during a running session, the title through pause, resume and skip, and double-charge protection. PWA updates, offline behavior and the 404 page were **not re-tested**: they were verified in Phase 9 and no related code changed.

### Requested journeys → tests

1. Loads: `app` (first test). 2. Start and pause: `timer` (first two). 3. Session state in the UI: `timer`, `rewards` (mode, clock, button labels, cycle label, locked chips). 4. Completion pays and updates progress: `rewards`, `timer` (completed while away). 5. Breaks and the next session: `rewards`. 6. Settings persist: `settings`. 7. Shop persists: `shop`. 8. Data intact after reload: `data` (first test), plus reload checks throughout. 9. Reset is safe and keeps settings: `data`. 10. Navigation and dialogs with accessible interactions: `app` (nav, keyboard), `timer` (skip confirmation), `data` (reset confirmation, Escape, focus return).

## Not covered (limitations)

- **Not an iPhone.** `iphone-webkit` is Playwright's WebKit build on Windows at iPhone size: no iOS Safari quirks, no Home Screen app, no real safe areas or share sheet. The Phase 9 iPhone checks stay manual and required.
- **Service worker features** (offline, update prompt, install card) are blocked here; they were checked manually in Phase 9. A separate project that allows the worker could cover them later.
- **Browser permission features:** notifications, Keep screen on and Sounds aren't driven here. They depend on permission prompts and device APIs; their rules are unit-tested with injected environments.
- **Share-sheet export** (installed app only) isn't covered; the browser-tab download is.
- **Visuals and motion** aren't asserted: no screenshot comparisons, the coin fly-up and Koa's behaviors aren't checked (only the accessible balance and announcements). Layout checks at the three viewports stay a manual Playwright pass for layout work; only the Step 2 reflow checks (no sideways scroll, the landscape side rail) are automated.
- **Cross-tab sync** (the `storage` event) isn't covered.
- **Real-time UI timeouts** (the shop's 3.5 s buy confirmation and toasts) run on real timers, since only `Date` is pinned; the tests act well within them and don't test the expiry.
- WebKit on Windows is slower (the longest journeys take ~15 s there), hence the 60 s test and 10 s assertion timeouts. **Since Phase 12** (105 runs, 8 local workers) WebKit journeys take 29–55 s in a full parallel run; the Wardrobe journeys are `test.slow()` on WebKit, and under that load a pointer-clicked purchase can miss the Shop's 3.5 s confirmation window (`shop.e2e.ts`, `data.e2e.ts`; `docs/phase-12/wardrobe-plan.md` §7).

**Phase 11 Step 1 (the beanie, `docs/phase-11/step-1-beanie.md` §6):** one test added to `shop.e2e.ts`: the beanie's card shows its artwork (not the swatch; the sand cap keeps its swatch and "Artwork coming soon"), buying it puts it on Koa, and on Home a speech bubble's tail tip sits above the pom-pom. The bubble and the decorative picture have no role or name, so this test uses their classes (`.koa-bubble`, `.accessory-thumb img`). Now 26 tests × 3 projects = 78 runs.

**Phase 11 Step 2 (the round glasses, `docs/phase-11/step-2-round-glasses.md` §11):** one test added to `shop.e2e.ts`: after two paid sessions (290 coins), the Glasses tab's card shows the glasses artwork (no swatch, no "Artwork coming soon"), buying them puts them on Koa, and on Home the glasses frame is decoded, stacked after the base and blink frames, and on exactly their box (all layers measured in one frame, since Koa breathes). Now 27 tests × 3 projects = 81 runs, **81 / 81** passing.

**Phase 12 Step 3 (the Wardrobe, `docs/phase-12/wardrobe-plan.md` §7):** `wardrobe.e2e.ts` (6 tests), one test added to `accessibility.e2e.ts` (the Wardrobe's heading and title, keyboard focus in and back to each opener, tiles toggled with Space and Enter keep focus, no sideways scroll at 320×568, 320×256 and 568×320), and `devtools.e2e.ts` (1 test). New helpers in `support/koa.ts`: `openWardrobe(page, 'Home' | 'Shop')`, `wardrobeHeading(page)`, `closetTile(page, slot, item)` (a tile inside its slot's region, worn or not). The Wardrobe tests buy with the keyboard, like the accessibility spec, because a pointer click waits for the changed button to stop moving and that wait can outlast the 3.5 s confirmation on a loaded WebKit. Now 35 tests × 3 projects = 105 runs: **105 / 105** in three consecutive full runs on the final code; earlier runs had iPhone-WebKit-only failures from that window and the 60 s limit (listed in the Phase 12 doc). Existing specs were not changed.


**Phase 13 Step 1 (the daisy, `docs/phase-13/step-1-daisy.md` §7–§8):** `accessory-art.e2e.ts` added (1 test, the combined Phase 13 art test of `docs/phase-13/plan.md` decision 8, finished in Step 6). `wardrobe.e2e.ts`'s "item without artwork" test moved from the daisy (which now has art) to the Honey hoodie; it writes its save data directly (`seedOwnedHoodie`: 400 coins earned and spent on the hoodie, worn), the owner-approved test-only exception of plan decision 7, instead of three real sessions. Purchases use the keyboard; the WebKit timing tests are unchanged. Now 36 tests × 3 projects = 108 runs, **108 / 108**.

**Phase 13 Step 2 (the cocoa scarf, `docs/phase-13/step-2-knit-scarf.md` §17):** `accessory-art.e2e.ts` extended (no test added): four real 120-minute sessions (560 coins) instead of three, the scarf's Shop card, purchase (keyboard), Neck tile, its place in the layer order and 0 shared pixels with the beanie, glasses and daisy. Still 36 tests × 3 projects = 108 runs, **108 / 108**. Then (§18) the scarf's card and tile checks moved to its dedicated picture: **108 / 108**.