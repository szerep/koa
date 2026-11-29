import { useEffect, useRef, useState, useSyncExternalStore } from 'react'
import { Check, Shirt, X } from 'lucide-react'
import { AnimatePresence, motion, useAnimate, useReducedMotion } from 'motion/react'
import { categories, catalog, itemById } from '../../config/catalog'
import {
  isEquipped,
  isOwned,
  shortfall,
  wornItemIds,
  type ItemCategory,
  type ShopItem,
} from '../../core/shop/shop'
import { KoaCompanion } from '../../features/koala/KoaCompanion'
import { koalaStore } from '../../features/koala/store'
import { accessoryPreview, hasAccessoryArt } from '../../features/koala/manifest'
import { AccessoryThumb } from '../../features/koala/AccessoryThumb'
import { walletStore } from '../../features/rewards/store'
import { wardrobeStore } from '../../features/shop/store'
import { Button } from '../../ui/Button'
import { CoinGlyph } from '../../ui/glyphs'
import { SegmentedControl } from '../../ui/SegmentedControl'
import { wardrobeNav } from '../navigation'
import { toggleWear as toggleWearItem } from '../toggleWear'
import './shop.css'

const CONFIRM_MS = 3500

/**
 * The buy button relabels in place (price → "Buy for N?" → "Wearing"), so the second tap of a
 * double-tap lands on the next step: it bought without the confirmation, then took the item off.
 * Only the first click of a multi-click counts (`detail` is 0 for keyboard activation).
 */
const isRepeatClick = (e: React.MouseEvent) => e.detail > 1

export function ShopScreen() {
  const wallet = useSyncExternalStore(walletStore.subscribe, walletStore.getState)
  const wardrobe = useSyncExternalStore(wardrobeStore.subscribe, wardrobeStore.getState)
  const [category, setCategory] = useState<ItemCategory>('hats')
  const [notice, setNotice] = useState<{ id: number; text: string } | null>(null)
  const noticeId = useRef(0)

  const wearing = wornItemIds(wardrobe).flatMap((id) => {
    const item = itemById(id)
    return item ? [item] : []
  })
  const wearingWithoutArt = wearing.filter((item) => !hasAccessoryArt(item.id))
  const items = catalog.filter((item) => item.category === category)
  // The Wardrobe is offered once there's something in it.
  const ownsSomething = catalog.some((item) => isOwned(wallet, item.id))
  const wardrobeEntry = useRef<HTMLButtonElement>(null)

  // Back from the Wardrobe with Done: keyboard focus returns to "Open wardrobe".
  useEffect(() => {
    if (wardrobeNav.takeFocus('shop')) wardrobeEntry.current?.focus()
  }, [])

  useEffect(() => {
    if (!notice) return
    const id = window.setTimeout(() => setNotice(null), 2800)
    return () => window.clearTimeout(id)
  }, [notice])

  const say = (text: string) => setNotice({ id: ++noticeId.current, text })

  const buy = (item: ShopItem) => {
    const result = walletStore.purchase(item)
    if (result.ok) {
      wardrobeStore.equip(item) // put it on right away; easy to take off again
      koalaStore.showOff()
      say(`${item.name} is yours. Koa is wearing it now.`)
    } else if (result.reason === 'insufficientFunds') {
      const missing = shortfall(result.wallet, item)
      say(`You need ${missing} more ${missing === 1 ? 'coin' : 'coins'} for the ${item.name.toLowerCase()}.`)
    } else if (result.reason === 'alreadySpent') {
      say(`You already own the ${item.name.toLowerCase()}.`)
    }
  }

  const toggleWear = (item: ShopItem) => {
    const result = toggleWearItem(item)
    if (result) say(result.message)
  }

  return (
    <div className="shop">
      <section className="shop__preview" aria-labelledby="shop-title">
        <div className="shop__koala">
          <KoaCompanion width="clamp(120px, 34vw, 190px)" figureSizes="(min-width: 960px) 190px, 34vw" wearing={wearing.map((i) => i.id)} />
        </div>
        <div className="shop__outfit">
          <h1 id="shop-title" className="shop__title">
            Shop
          </h1>
          {wearing.length === 0 ? (
            <p className="shop__hint">Koa isn't wearing anything special yet. Pick something cozy below.</p>
          ) : (
            <ul className="shop__wearing" aria-label="Koa is wearing">
              {wearing.map((item) => (
                <li key={item.id}>
                  <button
                    type="button"
                    className="wearing-chip"
                    onClick={() => toggleWear(item)}
                    aria-label={`Take off the ${item.name.toLowerCase()}`}
                  >
                    <span className="wearing-chip__swatch" style={{ background: item.swatch }} aria-hidden="true" />
                    {item.name}
                    <X size={14} aria-hidden="true" />
                  </button>
                </li>
              ))}
            </ul>
          )}
          {wearingWithoutArt.length > 0 && (
            <p className="shop__art-note">
              Accessory artwork is still being made, so Koa can't show {wearing.length > 1 ? 'these' : 'this'} off
              yet. Your outfit is saved.
            </p>
          )}
        </div>
        {ownsSomething && (
          <Button
            ref={wardrobeEntry}
            variant="secondary"
            className="shop__wardrobe"
            icon={<Shirt />}
            onClick={() => wardrobeNav.open('shop')}
          >
            Open wardrobe
          </Button>
        )}
      </section>

      <SegmentedControl
        className="shop__tabs"
        label="Item category"
        options={categories.map((c) => ({ value: c.id, label: c.label }))}
        value={category}
        onChange={setCategory}
      />

      <ul className="shop__grid" aria-label={`${categories.find((c) => c.id === category)?.label} for Koa`}>
        {items.map((item) => (
          <li key={item.id}>
            <ItemCard
              item={item}
              owned={isOwned(wallet, item.id)}
              equipped={isEquipped(wardrobe, item)}
              missing={shortfall(wallet, item)}
              onBuy={() => buy(item)}
              onToggleWear={() => toggleWear(item)}
            />
          </li>
        ))}
      </ul>

      <div className="shop__toast-area" role="status" aria-live="polite">
        <AnimatePresence>
          {notice && (
            <motion.p
              key={notice.id}
              className="shop__toast"
              initial={{ opacity: 0, y: 12, scale: 0.96 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: 6 }}
              transition={{ type: 'spring', stiffness: 420, damping: 32 }}
            >
              {notice.text}
            </motion.p>
          )}
        </AnimatePresence>
      </div>
    </div>
  )
}

interface ItemCardProps {
  item: ShopItem
  owned: boolean
  equipped: boolean
  missing: number
  onBuy: () => void
  onToggleWear: () => void
}

function ItemCard({ item, owned, equipped, missing, onBuy, onToggleWear }: ItemCardProps) {
  const [confirming, setConfirming] = useState(false)
  const [card, animate] = useAnimate<HTMLElement>()
  const reduceMotion = useReducedMotion()

  useEffect(() => {
    if (!confirming) return
    const id = window.setTimeout(() => setConfirming(false), CONFIRM_MS)
    return () => window.clearTimeout(id)
  }, [confirming])

  let action
  if (owned) {
    action = (
      <Button
        variant={equipped ? 'primary' : 'secondary'}
        className="item-card__action"
        icon={equipped ? <Check /> : undefined}
        aria-pressed={equipped}
        onClick={(e) => {
          if (!isRepeatClick(e)) onToggleWear()
        }}
      >
        {equipped ? 'Wearing' : 'Wear'}
        {/* Several cards have this button; the item makes each name unique ("Wear the daisy"). */}
        <span className="visually-hidden"> the {item.name.toLowerCase()}</span>
      </Button>
    )
  } else if (missing > 0) {
    action = (
      <div className="item-card__locked">
        <span className="item-card__price">
          <CoinGlyph size={18} />
          {item.price}
          {/* Read as "120 coins, 119 to go" rather than "120 119 to go". */}
          <span className="visually-hidden"> coins,</span>
        </span>
        <span className="item-card__need">{missing} to go</span>
      </div>
    )
  } else if (confirming) {
    action = (
      <Button
        className="item-card__action item-card__action--confirm"
        onClick={(e) => {
          if (isRepeatClick(e)) return
          setConfirming(false)
          // A small settle on the card. Animated in place (not by remounting the card), so focus
          // stays on this button as it becomes "Wearing". Reduced motion: no movement.
          if (!reduceMotion && card.current) {
            animate(card.current, { scale: [0.96, 1] }, { type: 'spring', stiffness: 500, damping: 18 })
          }
          onBuy()
        }}
      >
        Buy for {item.price}?
      </Button>
    )
  } else {
    action = (
      <Button
        variant="secondary"
        className="item-card__action"
        icon={<CoinGlyph size={18} />}
        onClick={() => setConfirming(true)}
        aria-label={`Buy ${item.name} for ${item.price} coins`}
      >
        {item.price}
      </Button>
    )
  }

  const preview = accessoryPreview(item.id)

  return (
    <article ref={card} className={`item-card${equipped ? ' is-equipped' : ''}`}>
      <div className="item-card__art">
        {preview ? (
          <AccessoryThumb
            frame={preview.frame}
            box={preview.box}
            thumb={preview.thumb}
            sizes="(min-width: 960px) 150px, (min-width: 600px) 18vw, 24vw"
          />
        ) : (
          <span className="item-card__swatch" style={{ background: item.swatch }} aria-hidden="true" />
        )}
        {!hasAccessoryArt(item.id) && <span className="item-card__art-status">Artwork coming soon</span>}
        {owned && <span className="item-card__owned">Owned</span>}
      </div>
      <h2 className="item-card__name">{item.name}</h2>
      <p className="item-card__desc">{item.description}</p>
      {action}
    </article>
  )
}
