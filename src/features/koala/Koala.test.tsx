import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it } from 'vitest'
import { Koala } from './Koala'

/** The `src` of every image in the figure, in document (= paint) order. */
function imageSources(html: string): string[] {
  return [...html.matchAll(/<img\b[^>]*\bsrc="([^"]+)"/g)].map((m) => m[1])
}

const render = (props: Partial<Parameters<typeof Koala>[0]> = {}) =>
  renderToStaticMarkup(<Koala width="200px" figureSizes="200px" {...props} />)

describe('Koala accessory layering (Phase 11)', () => {
  it('draws the beanie above the base and the blink frame', () => {
    expect(imageSources(render({ wearing: ['beanie'] }))).toEqual([
      '/characters/koa_idle_neutral.webp',
      '/characters/koa_idle_blink.webp',
      '/characters/accessories/beanie@idle.webp',
    ])
  })

  it('keeps the beanie on top while the eyes are closed (blink frame shown)', () => {
    const html = render({ wearing: ['beanie'], eyesClosed: true })
    expect(imageSources(html)).toEqual([
      '/characters/koa_idle_neutral.webp',
      '/characters/koa_idle_blink.webp',
      '/characters/accessories/beanie@idle.webp',
    ])
    expect(html).toMatch(/<img class="koala__img koala__img--blink is-soft"[^>]*style="opacity:1"/)
  })

  it('offers both beanie sizes and keeps it decorative', () => {
    const beanie = render({ wearing: ['beanie'] }).match(/<img\b[^>]*beanie@idle\.webp"[^>]*>/)?.[0]
    expect(beanie).toContain(
      'srcSet="/characters/accessories/beanie@idle-512.webp 512w, /characters/accessories/beanie@idle.webp 1024w"',
    )
    expect(beanie).toContain('alt=""')
  })

  it('draws the round glasses above the base and the blink frame, in both sizes, decorative', () => {
    const html = render({ wearing: ['round-glasses'] })
    expect(imageSources(html)).toEqual([
      '/characters/koa_idle_neutral.webp',
      '/characters/koa_idle_blink.webp',
      '/characters/accessories/round-glasses@idle.webp',
    ])
    const glasses = html.match(/<img\b[^>]*round-glasses@idle\.webp"[^>]*>/)?.[0]
    expect(glasses).toContain(
      'srcSet="/characters/accessories/round-glasses@idle-512.webp 512w, /characters/accessories/round-glasses@idle.webp 1024w"',
    )
    expect(glasses).toContain('alt=""')
  })

  it('keeps the round glasses on top while the eyes are closed (blink frame shown)', () => {
    const html = render({ wearing: ['round-glasses'], eyesClosed: true })
    expect(imageSources(html)).toEqual([
      '/characters/koa_idle_neutral.webp',
      '/characters/koa_idle_blink.webp',
      '/characters/accessories/round-glasses@idle.webp',
    ])
    expect(html).toMatch(/<img class="koala__img koala__img--blink is-soft"[^>]*style="opacity:1"/)
  })

  it('draws the beanie and the round glasses together', () => {
    expect(imageSources(render({ wearing: ['beanie', 'round-glasses'] }))).toEqual([
      '/characters/koa_idle_neutral.webp',
      '/characters/koa_idle_blink.webp',
      '/characters/accessories/beanie@idle.webp',
      '/characters/accessories/round-glasses@idle.webp',
    ])
  })

  it('draws the daisy above the base and the blink frame, in both sizes, decorative (Phase 13)', () => {
    const html = render({ wearing: ['daisy'] })
    expect(imageSources(html)).toEqual([
      '/characters/koa_idle_neutral.webp',
      '/characters/koa_idle_blink.webp',
      '/characters/accessories/daisy@idle.webp',
    ])
    const daisy = html.match(/<img\b[^>]*daisy@idle\.webp"[^>]*>/)?.[0]
    expect(daisy).toContain(
      'srcSet="/characters/accessories/daisy@idle-512.webp 512w, /characters/accessories/daisy@idle.webp 1024w"',
    )
    expect(daisy).toContain('alt=""')
    // The Shop/Wardrobe picture is never drawn on Koa.
    expect(html).not.toContain('daisy@thumb')
  })

  it('draws the daisy last, above the beanie and the round glasses (the ear slot paints last)', () => {
    expect(imageSources(render({ wearing: ['beanie', 'round-glasses', 'daisy'] }))).toEqual([
      '/characters/koa_idle_neutral.webp',
      '/characters/koa_idle_blink.webp',
      '/characters/accessories/beanie@idle.webp',
      '/characters/accessories/round-glasses@idle.webp',
      '/characters/accessories/daisy@idle.webp',
    ])
  })

  it('draws the knit scarf above the base and the blink frame, in both sizes, decorative (Phase 13)', () => {
    const html = render({ wearing: ['knit-scarf'] })
    expect(imageSources(html)).toEqual([
      '/characters/koa_idle_neutral.webp',
      '/characters/koa_idle_blink.webp',
      '/characters/accessories/knit-scarf@idle.webp',
    ])
    const scarf = html.match(/<img\b[^>]*knit-scarf@idle\.webp"[^>]*>/)?.[0]
    expect(scarf).toContain(
      'srcSet="/characters/accessories/knit-scarf@idle-512.webp 512w, /characters/accessories/knit-scarf@idle.webp 1024w"',
    )
    expect(scarf).toContain('alt=""')
    // The Shop/Wardrobe picture is never drawn on Koa.
    expect(html).not.toContain('knit-scarf@thumb')
  })

  it('draws the knit scarf after the head and face items and before the daisy (the slot order)', () => {
    expect(imageSources(render({ wearing: ['beanie', 'round-glasses', 'knit-scarf', 'daisy'] }))).toEqual([
      '/characters/koa_idle_neutral.webp',
      '/characters/koa_idle_blink.webp',
      '/characters/accessories/beanie@idle.webp',
      '/characters/accessories/round-glasses@idle.webp',
      '/characters/accessories/knit-scarf@idle.webp',
      '/characters/accessories/daisy@idle.webp',
    ])
  })

  it('draws nothing for items without artwork', () => {
    expect(imageSources(render({ wearing: ['hoodie-honey', 'hoodie-blush'] }))).toEqual([
      '/characters/koa_idle_neutral.webp',
      '/characters/koa_idle_blink.webp',
    ])
  })
})
