import { describe, expect, it } from 'vitest'
import { catalog } from '../../config/catalog'
import {
  accessoryArt,
  accessoryFrame,
  accessoryPreview,
  bubbleLiftPercent,
  hasAccessoryArt,
  headroomAbove,
  koalaPoses,
} from './manifest'

describe('accessory artwork (Phase 11)', () => {
  it('has artwork for the beanie, on the idle pose', () => {
    expect(hasAccessoryArt('beanie')).toBe(true)
    expect(hasAccessoryArt('beanie', 'idle')).toBe(true)
  })

  it('registers the beanie as a front overlay with the exported idle frames', () => {
    expect(accessoryArt.beanie).toEqual({
      kind: 'overlay',
      layer: 'front',
      frames: { idle: accessoryFrame('beanie', 'idle') },
      bounds: { x: 289, y: 456, width: 443, height: 320 },
    })
    expect(accessoryFrame('beanie', 'idle')).toEqual({
      src: '/characters/accessories/beanie@idle.webp',
      srcSmall: '/characters/accessories/beanie@idle-512.webp',
    })
  })

  it('registers the round glasses as a front overlay with the exported idle frames', () => {
    expect(hasAccessoryArt('round-glasses')).toBe(true)
    expect(accessoryArt['round-glasses']).toEqual({
      kind: 'overlay',
      layer: 'front',
      frames: { idle: accessoryFrame('round-glasses', 'idle') },
      bounds: { x: 321, y: 739, width: 382, height: 158 },
    })
    expect(accessoryFrame('round-glasses', 'idle')).toEqual({
      src: '/characters/accessories/round-glasses@idle.webp',
      srcSmall: '/characters/accessories/round-glasses@idle-512.webp',
    })
  })

  it('registers the daisy as a front overlay with the exported idle frames (Phase 13)', () => {
    expect(hasAccessoryArt('daisy')).toBe(true)
    expect(accessoryArt.daisy).toEqual({
      kind: 'overlay',
      layer: 'front',
      frames: { idle: accessoryFrame('daisy', 'idle') },
      bounds: { x: 733, y: 610, width: 86, height: 84 },
      thumb: '/characters/accessories/daisy@thumb.webp',
    })
    expect(accessoryFrame('daisy', 'idle')).toEqual({
      src: '/characters/accessories/daisy@idle.webp',
      srcSmall: '/characters/accessories/daisy@idle-512.webp',
    })
  })

  it('has no artwork for any other item yet (missing art is never substituted)', () => {
    const withArt = ['beanie', 'round-glasses', 'daisy']
    expect(Object.keys(accessoryArt)).toEqual(withArt)
    for (const item of catalog.filter((i) => !withArt.includes(i.id))) {
      expect(hasAccessoryArt(item.id)).toBe(false)
    }
    expect(hasAccessoryArt('unknown-item')).toBe(false)
  })

  it('only registers art for items that exist in the catalog, in their slot', () => {
    const beanie = catalog.find((i) => i.id === 'beanie')
    expect(beanie?.slot).toBe('head')
    const glasses = catalog.find((i) => i.id === 'round-glasses')
    expect(glasses?.slot).toBe('face')
    expect(glasses?.category).toBe('glasses')
    expect(catalog.find((i) => i.id === 'daisy')?.slot).toBe('ear')
    for (const id of Object.keys(accessoryArt)) {
      expect(catalog.some((i) => i.id === id)).toBe(true)
    }
  })
})

describe('accessory bounds (Shop picture and bubble headroom)', () => {
  it('keeps the beanie bounds inside the canvas and around the head', () => {
    const b = accessoryArt.beanie.kind === 'overlay' ? accessoryArt.beanie.bounds : undefined
    expect(b).toBeDefined()
    if (!b) return
    expect(b.x).toBeGreaterThanOrEqual(0)
    expect(b.x + b.width).toBeLessThanOrEqual(1024)
    expect(b.y + b.height).toBeLessThan(koalaPoses.idle.figure.y + koalaPoses.idle.figure.height)
  })

  it('keeps the round-glasses bounds on the face, inside the figure and centered on the axis', () => {
    const art = accessoryArt['round-glasses']
    const g = art.kind === 'overlay' ? art.bounds : undefined
    expect(g).toBeDefined()
    if (!g) return
    const fig = koalaPoses.idle.figure
    expect(g.y).toBeGreaterThan(fig.y)
    expect(g.x).toBeGreaterThan(fig.x)
    expect(g.x + g.width).toBeLessThan(fig.x + fig.width)
    expect(Math.abs(g.x + g.width / 2 - 512)).toBeLessThanOrEqual(4)
  })

  it('keeps the daisy bounds on Koa’s left ear (the viewer’s right), inside the figure, below its top', () => {
    const art = accessoryArt.daisy
    const d = art.kind === 'overlay' ? art.bounds : undefined
    expect(d).toBeDefined()
    if (!d) return
    const fig = koalaPoses.idle.figure
    expect(d.x).toBeGreaterThan(512)
    expect(d.y).toBeGreaterThanOrEqual(fig.y)
    expect(d.x + d.width).toBeLessThan(fig.x + fig.width)
    // Clear of the eyes: the daisy ends above the round glasses' top (canvas row 739).
    expect(d.y + d.height).toBeLessThan(739)
  })

  it('crops the Shop picture from the same idle frame Koa wears', () => {
    expect(accessoryPreview('beanie')).toEqual({
      frame: accessoryFrame('beanie', 'idle'),
      box: { x: 289, y: 456, width: 443, height: 320 },
    })
    expect(accessoryPreview('round-glasses')).toEqual({
      frame: accessoryFrame('round-glasses', 'idle'),
      box: { x: 321, y: 739, width: 382, height: 158 },
    })
    // The daisy's tiny box gets its dedicated picture of the same box; its frame stays the one Koa wears.
    expect(accessoryPreview('daisy')).toEqual({
      frame: accessoryFrame('daisy', 'idle'),
      box: { x: 733, y: 610, width: 86, height: 84 },
      thumb: '/characters/accessories/daisy@thumb.webp',
    })
    // Only the daisy has one: the beanie and the glasses are cropped from their frames as before.
    expect(Object.entries(accessoryArt).filter(([, art]) => art.kind === 'overlay' && art.thumb).map(([id]) => id)).toEqual(['daisy'])
    expect(accessoryPreview('cap')).toBeNull()
    expect(accessoryPreview('unknown-item')).toBeNull()
  })

  it('reports how far worn art reaches above the figure box (the pom-pom)', () => {
    expect(headroomAbove(['beanie'])).toBe(koalaPoses.idle.figure.y - 456)
    expect(headroomAbove(['beanie', 'knit-scarf'])).toBe(101)
  })

  it('needs no headroom without a hat that has art', () => {
    expect(headroomAbove([])).toBe(0)
    expect(headroomAbove(['cap', 'round-glasses', 'unknown-item'])).toBe(0)
  })

  it('lets the glasses add no headroom next to the beanie', () => {
    expect(headroomAbove(['beanie', 'round-glasses'])).toBe(101)
  })

  it('lets the daisy add no headroom, alone or with the beanie and the glasses', () => {
    expect(headroomAbove(['daisy'])).toBe(0)
    expect(bubbleLiftPercent(['daisy'])).toBe(0)
    expect(headroomAbove(['beanie', 'round-glasses', 'daisy'])).toBe(101)
  })

  it('lifts the speech bubble by that headroom, as a share of the figure height', () => {
    expect(bubbleLiftPercent(['beanie'])).toBeCloseTo((101 / 843) * 100, 6)
    expect(bubbleLiftPercent([])).toBe(0)
    expect(bubbleLiftPercent(['cap', 'round-glasses'])).toBe(0)
  })
})
