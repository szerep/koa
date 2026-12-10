import { expect, test, type Page } from '@playwright/test'
import {
  closetTile,
  expectCoins,
  expectNoErrors,
  goTo,
  openKoa,
  openWardrobe,
  runSession,
  typeSetting,
} from './support/koa.ts'

/**
 * Phase 13: the combined accessory-art journey (docs/phase-13/plan.md, decision 8). One test for the
 * batch-2 items, extended as each one is wired (Step 1: the daisy; Step 2: the cocoa scarf). Each item shows its own art in
 * the Shop and the Wardrobe, and Koa wears it with the approved beanie and round glasses: stacked on
 * the same box in the app's paint order (head, face, neck, ear, body), sharing no pixels.
 */

test.afterEach(({ page }) => expectNoErrors(page))

const ACCESSORIES = '/characters/accessories'
const frameOf = (id: string) => `${ACCESSORIES}/${id}@idle.webp`
/** The daisy's dedicated Shop/Wardrobe picture: its manifest box at 3x (258x252). */
const DAISY_PICTURE = `${ACCESSORIES}/daisy@thumb.webp`
/** The cocoa scarf's Shop/Wardrobe picture: the owner's preview image on its manifest box (471x297). */
const SCARF_PICTURE = `${ACCESSORIES}/knit-scarf@thumb.webp`

const koa = (page: Page) => page.getByRole('button', { name: 'Koa the koala. Tap to say hi.' })
const status = (page: Page, text: string) => page.getByRole('status').filter({ hasText: text })
const itemCard = (page: Page, name: string) =>
  page.getByRole('article').filter({ has: page.getByRole('heading', { name, exact: true }) })

async function openCategory(page: Page, category: string) {
  const option = page.getByRole('radiogroup', { name: 'Item category' }).getByRole('radio', { name: category })
  await option.click()
  await expect(option).toHaveAttribute('aria-checked', 'true')
}

/**
 * Earns 560 coins the way a user would: four 120-minute focus sessions (480) with their short
 * breaks, the first one also meeting the daily goal (+50), the fourth completing the cycle (the
 * cycle bonus, capped at +30).
 */
async function earn560(page: Page) {
  await goTo(page, 'Settings')
  await typeSetting(page, 'Focus', 120)
  await goTo(page, 'Home')
  await runSession(page, 120)
  await runSession(page, 5)
  await runSession(page, 120)
  await runSession(page, 5)
  await runSession(page, 120)
  await runSession(page, 5)
  await runSession(page, 120)
  await expectCoins(page, 560)
}

/**
 * Buys an item with the two-step flow, using the keyboard like the Wardrobe spec: a pointer click
 * can outlast the Shop's 3.5 s confirmation window in a loaded WebKit run (docs/phase-12/wardrobe-plan.md §7).
 */
async function buy(page: Page, category: string, name: string, price: number) {
  await goTo(page, 'Shop')
  await openCategory(page, category)
  const card = itemCard(page, name)
  await card.getByRole('button', { name: `Buy ${name} for ${price} coins` }).press('Enter')
  await expect(card.getByRole('button', { name: `Buy for ${price}?` })).toBeFocused()
  await page.keyboard.press('Enter')
  await expect(status(page, `${name} is yours. Koa is wearing it now.`)).toBeVisible()
}

/** Pixels (alpha > 0) that two decoded accessory frames both cover, counted in the page. */
async function sharedPixels(page: Page, a: string, b: string): Promise<number> {
  return page.evaluate(
    async ([srcA, srcB]) => {
      const alpha = async (src: string) => {
        const img = new Image()
        img.src = src
        await img.decode()
        const canvas = document.createElement('canvas')
        canvas.width = img.naturalWidth
        canvas.height = img.naturalHeight
        const ctx = canvas.getContext('2d')
        if (!ctx) throw new Error('no 2d context')
        ctx.drawImage(img, 0, 0)
        return ctx.getImageData(0, 0, canvas.width, canvas.height).data
      }
      const [pa, pb] = await Promise.all([alpha(srcA), alpha(srcB)])
      let shared = 0
      for (let i = 3; i < pa.length; i += 4) if (pa[i] > 0 && pb[i] > 0) shared++
      return shared
    },
    [a, b],
  )
}

test.describe('accessory art (Phase 13)', () => {
  // Four real focus sessions and four purchases: like the Wardrobe journeys, WebKit gets the
  // slow-test allowance in a full parallel run. Nothing waits on a timer.
  test.slow(({ browserName }) => browserName === 'webkit', 'WebKit is slow in a full parallel run')

  test('the daisy and the cocoa scarf show their own art and Koa wears them with the beanie and the round glasses, in paint order, sharing no pixels', async ({
    page,
  }) => {
    await openKoa(page)
    await earn560(page)

    // The Shop card shows the daisy's dedicated picture (its box is too small to crop the frame
    // sharply; docs/phase-13/step-1-daisy.md §8), not the swatch.
    await goTo(page, 'Shop')
    await openCategory(page, 'Extras')
    const daisyCard = itemCard(page, 'Daisy')
    const picture = daisyCard.locator('.accessory-thumb img')
    await expect(picture).toHaveAttribute('src', DAISY_PICTURE)
    await expect(picture).toHaveJSProperty('complete', true)
    expect(await picture.evaluate((i: HTMLImageElement) => i.naturalWidth)).toBe(258)
    // Drawn at about 1x or smaller: never enlarged beyond the picture's own pixels (+10% tolerance).
    const shown = await picture.evaluate((i) => i.getBoundingClientRect().width * window.devicePixelRatio)
    expect(shown).toBeLessThanOrEqual(258 * 1.1)
    await expect(daisyCard.locator('.item-card__swatch')).toHaveCount(0)
    await expect(daisyCard).not.toContainText('Artwork coming soon')

    // The scarf's card shows its dedicated picture (the owner's preview image; its overlay holds the
    // composition's surrounding pixels), not the overlay and not the swatch.
    await openCategory(page, 'Scarves')
    const scarfCard = itemCard(page, 'Cocoa scarf')
    const scarfPicture = scarfCard.locator('.accessory-thumb img')
    await expect(scarfPicture).toHaveAttribute('src', SCARF_PICTURE)
    await expect(scarfPicture).toHaveJSProperty('complete', true)
    expect(await scarfPicture.evaluate((i: HTMLImageElement) => i.naturalWidth)).toBe(471)
    const scarfShown = await scarfPicture.evaluate((i) => i.getBoundingClientRect().width * window.devicePixelRatio)
    expect(scarfShown).toBeLessThanOrEqual(471 * 1.1)
    await expect(scarfCard.locator('.item-card__swatch')).toHaveCount(0)
    await expect(scarfCard).not.toContainText('Artwork coming soon')

    await buy(page, 'Extras', 'Daisy', 80)
    await buy(page, 'Hats', 'Sage beanie', 120)
    await buy(page, 'Glasses', 'Round glasses', 180)
    await buy(page, 'Scarves', 'Cocoa scarf', 140)
    await expectCoins(page, 40)

    // The Wardrobe tile shows the art too, and no item is waiting for artwork.
    await openWardrobe(page, 'Shop')
    const tile = closetTile(page, 'Ear', 'Daisy')
    await expect(tile).toHaveAttribute('aria-pressed', 'true')
    await expect(tile).not.toContainText('Artwork coming soon')
    await expect(tile.locator('img')).toHaveAttribute('src', DAISY_PICTURE)
    const scarfTile = closetTile(page, 'Neck', 'Cocoa scarf')
    await expect(scarfTile).toHaveAttribute('aria-pressed', 'true')
    await expect(scarfTile).not.toContainText('Artwork coming soon')
    await expect(scarfTile.locator('img')).toHaveAttribute('src', SCARF_PICTURE)
    await expect(page.getByText('Artwork for some items is still being made.', { exact: false })).toHaveCount(0)

    // On Home: base, blink, then the items in paint order (head, face, neck, ear), all on one box.
    await goTo(page, 'Home')
    const worn = ['beanie', 'round-glasses', 'knit-scarf', 'daisy'].map(frameOf)
    for (const src of worn) {
      const img = koa(page).locator(`img[src="${src}"]`)
      await expect(img).toHaveJSProperty('complete', true)
      // Decoded (srcSet picks the 512 or 1024 file, and naturalWidth is density-corrected).
      expect(await img.evaluate((i: HTMLImageElement) => i.naturalWidth)).toBeGreaterThan(0)
    }
    // Koa breathes (the frames share one animated container), so all layers are measured in the same frame.
    const layers = await koa(page)
      .locator('img')
      .evaluateAll((imgs) =>
        imgs.map((i) => {
          const r = i.getBoundingClientRect()
          return { src: i.getAttribute('src'), x: r.x, y: r.y, width: r.width, height: r.height }
        }),
      )
    expect(layers.map((l) => l.src)).toEqual(['/characters/koa_idle_neutral.webp', '/characters/koa_idle_blink.webp', ...worn])
    // Koa wears the daisy's frames, never its Shop/Wardrobe picture.
    await expect(koa(page).locator('img[src*="@thumb"]')).toHaveCount(0)
    const daisyLayer = koa(page).locator(`img[src="${frameOf('daisy')}"]`)
    await expect(daisyLayer).toHaveAttribute('srcset', `${ACCESSORIES}/daisy@idle-512.webp 512w, ${ACCESSORIES}/daisy@idle.webp 1024w`)
    const scarfLayer = koa(page).locator(`img[src="${frameOf('knit-scarf')}"]`)
    await expect(scarfLayer).toHaveAttribute(
      'srcset',
      `${ACCESSORIES}/knit-scarf@idle-512.webp 512w, ${ACCESSORIES}/knit-scarf@idle.webp 1024w`,
    )
    const base = layers[0]
    for (const layer of layers.slice(1)) {
      expect(Math.abs(layer.x - base.x)).toBeLessThan(0.5)
      expect(Math.abs(layer.y - base.y)).toBeLessThan(0.5)
      expect(Math.abs(layer.width - base.width)).toBeLessThan(0.5)
      expect(Math.abs(layer.height - base.height)).toBeLessThan(0.5)
    }

    // The daisy covers nothing of the beanie or the glasses (the review's 0 px, in the browser's decode).
    expect(await sharedPixels(page, frameOf('daisy'), frameOf('beanie'))).toBe(0)
    expect(await sharedPixels(page, frameOf('daisy'), frameOf('round-glasses'))).toBe(0)
    // Nor does the scarf, its contact shadows included.
    for (const other of ['beanie', 'round-glasses', 'daisy']) {
      expect(await sharedPixels(page, frameOf('knit-scarf'), frameOf(other))).toBe(0)
    }
  })
})
