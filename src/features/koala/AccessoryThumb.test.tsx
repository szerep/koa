import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import { AccessoryThumb } from './AccessoryThumb'
import { accessoryPreview } from './manifest'

describe('AccessoryThumb (Shop picture)', () => {
  const preview = accessoryPreview('beanie')
  if (!preview) throw new Error('the beanie has no preview')
  const html = renderToStaticMarkup(<AccessoryThumb frame={preview.frame} box={preview.box} sizes="(min-width: 600px) 18vw, 24vw" />)

  it('reuses the approved beanie frames (no separate thumbnail asset)', () => {
    expect(html).toContain('src="/characters/accessories/beanie@idle.webp"')
    expect(html).toContain('/characters/accessories/beanie@idle-512.webp 512w, /characters/accessories/beanie@idle.webp 1024w')
  })

  it('crops the frame to the beanie box', () => {
    expect(html).toContain('--thumb-aspect:443 / 320')
    expect(html).toContain(`--thumb-img-w:${(1024 / 443) * 100}%`)
    expect(html).toContain(`--thumb-img-left:${(-289 / 443) * 100}%`)
    expect(html).toContain(`--thumb-img-top:${(-456 / 320) * 100}%`)
  })

  it('scales the sizes hint to the whole frame', () => {
    expect(html).toContain('sizes="(min-width: 600px) 42vw, 55vw"')
  })

  it('is decorative: the card names the item', () => {
    expect(html).toMatch(/^<span class="accessory-thumb"[^>]*aria-hidden="true"/)
    expect(html).toContain('alt=""')
  })
})

describe('AccessoryThumb for the round glasses', () => {
  const preview = accessoryPreview('round-glasses')
  if (!preview) throw new Error('the round glasses have no preview')
  const html = renderToStaticMarkup(<AccessoryThumb frame={preview.frame} box={preview.box} sizes="(min-width: 600px) 18vw, 24vw" />)

  it('reuses the approved round-glasses frames and crops them to the glasses box', () => {
    expect(html).toContain('src="/characters/accessories/round-glasses@idle.webp"')
    expect(html).toContain('--thumb-aspect:382 / 158')
    expect(html).toContain(`--thumb-img-left:${(-321 / 382) * 100}%`)
    expect(html).toContain(`--thumb-img-top:${(-739 / 158) * 100}%`)
  })
})

describe('AccessoryThumb for the daisy (dedicated picture, Phase 13)', () => {
  const preview = accessoryPreview('daisy')
  if (!preview) throw new Error('the daisy has no preview')
  const html = renderToStaticMarkup(
    <AccessoryThumb frame={preview.frame} box={preview.box} thumb={preview.thumb} sizes="(min-width: 600px) 18vw, 24vw" />,
  )

  it('shows the dedicated picture whole, not a crop of the frame Koa wears', () => {
    expect(html).toContain('src="/characters/accessories/daisy@thumb.webp"')
    expect(html).toContain('class="accessory-thumb__picture"')
    expect(html).not.toContain('daisy@idle')
    expect(html).not.toContain('srcSet')
    expect(html).not.toContain('--thumb-img-')
  })

  it('keeps the box shape of the crop it replaces', () => {
    expect(html).toContain('--thumb-aspect:86 / 84')
    expect(html).toContain('width="86"')
    expect(html).toContain('height="84"')
  })

  it('is decorative: the card names the item', () => {
    expect(html).toMatch(/^<span class="accessory-thumb"[^>]*aria-hidden="true"/)
    expect(html).toContain('alt=""')
  })
})

describe('AccessoryThumb without a dedicated picture', () => {
  it('renders the beanie crop exactly as before when thumb is undefined', () => {
    const preview = accessoryPreview('beanie')
    if (!preview) throw new Error('the beanie has no preview')
    const sizes = '(min-width: 600px) 18vw, 24vw'
    expect(renderToStaticMarkup(<AccessoryThumb frame={preview.frame} box={preview.box} thumb={preview.thumb} sizes={sizes} />)).toBe(
      renderToStaticMarkup(<AccessoryThumb frame={preview.frame} box={preview.box} sizes={sizes} />),
    )
    expect(preview.thumb).toBeUndefined()
  })
})

describe('AccessoryThumb for the cocoa scarf (the owner\'s preview image, Phase 13)', () => {
  const preview = accessoryPreview('knit-scarf')
  if (!preview) throw new Error('the scarf has no preview')
  const html = renderToStaticMarkup(
    <AccessoryThumb frame={preview.frame} box={preview.box} thumb={preview.thumb} sizes="(min-width: 600px) 18vw, 24vw" />,
  )

  it('shows the preview image whole, not a crop of the overlay Koa wears', () => {
    expect(html).toContain('src="/characters/accessories/knit-scarf@thumb.webp"')
    expect(html).toContain('class="accessory-thumb__picture"')
    expect(html).not.toContain('knit-scarf@idle')
    expect(html).not.toContain('--thumb-img-')
  })

  it('keeps the box shape', () => {
    expect(html).toContain('--thumb-aspect:471 / 297')
    expect(html).toContain('width="471"')
    expect(html).toContain('height="297"')
  })
})
