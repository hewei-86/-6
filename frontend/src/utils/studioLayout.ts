import type { Hand, StudioLayout, StudioNailPlacement } from '../types'

export const STUDIO_HAND_SCALE = { min: 85, max: 110, step: 5, initial: 100 }
export const STUDIO_NAIL_SIZE = { min: 75, max: 125, step: 5 }
export const STUDIO_NAIL_ANGLE = { min: -40, max: 40, step: 1 }

const stageBounds = { left: 6, right: 94, top: 18, bottom: 82 }

const fingers = [
  { x: 14, y: 72, width: 18.2, maxWidth: 48, height: 14, maxHeight: 80, angle: -13 },
  { x: 31, y: 45, width: 15.3, maxWidth: 45, height: 15.2, maxHeight: 87, angle: -8 },
  { x: 50, y: 30, width: 16.8, maxWidth: 48, height: 16.4, maxHeight: 94, angle: 0 },
  { x: 69, y: 47, width: 15, maxWidth: 43, height: 14.9, maxHeight: 85, angle: 8 },
  { x: 87, y: 69, width: 12.8, maxWidth: 37, height: 12.1, maxHeight: 72, angle: 12 },
]

export function studioHandScale(value: unknown): number {
  const { min, max, step, initial } = STUDIO_HAND_SCALE
  if (typeof value !== 'number' || !Number.isFinite(value)) return initial
  return Math.max(min, Math.min(max, Math.round(value / step) * step))
}

export function readStudioHandScale(value: unknown): Record<Hand, number> {
  const saved = value && typeof value === 'object' ? value as Partial<Record<Hand, unknown>> : {}
  return { left: studioHandScale(saved.left), right: studioHandScale(saved.right) }
}

export function defaultStudioPlacement(index: number, hand: Hand): StudioNailPlacement {
  const finger = fingers[index] ?? fingers[0]
  return {
    x: hand === 'left' ? finger.x / 2 : 100 - finger.x / 2,
    y: finger.y,
    size: 100,
    angle: hand === 'left' ? finger.angle : -finger.angle,
  }
}

function bounded(value: number, min: number, max: number) {
  return Math.min(max, Math.max(min, Math.round(value * 100) / 100))
}

export function moveStudioPlacement(origin: StudioNailPlacement, deltaX: number, deltaY: number): StudioNailPlacement {
  return {
    ...origin,
    x: bounded(origin.x + deltaX, stageBounds.left, stageBounds.right),
    y: bounded(origin.y + deltaY, stageBounds.top, stageBounds.bottom),
  }
}

function isFiniteNumber(value: unknown): value is number {
  return typeof value === 'number' && Number.isFinite(value)
}

export function readStudioLayout(value: unknown): StudioLayout | undefined {
  if (!value || typeof value !== 'object') return undefined
  const raw = value as Partial<Record<Hand, Record<number, Partial<StudioNailPlacement>>>>
  const layout: StudioLayout = { left: {}, right: {} }
  for (const hand of ['left', 'right'] as const) {
    fingers.forEach((_, index) => {
      const item = raw[hand]?.[index]
      if (!item || !isFiniteNumber(item.x) || !isFiniteNumber(item.y)
        || !isFiniteNumber(item.size) || !isFiniteNumber(item.angle)) return
      layout[hand][index] = moveStudioPlacement({
        x: item.x,
        y: item.y,
        size: bounded(item.size, STUDIO_NAIL_SIZE.min, STUDIO_NAIL_SIZE.max),
        angle: bounded(item.angle, STUDIO_NAIL_ANGLE.min, STUDIO_NAIL_ANGLE.max),
      }, 0, 0)
    })
  }
  return Object.keys(layout.left).length || Object.keys(layout.right).length ? layout : undefined
}

export function studioNailStyle(index: number, hand: Hand, scale: number, placement = defaultStudioPlacement(index, hand)) {
  const finger = fingers[index] ?? fingers[0]
  return {
    left: `${placement.x}%`,
    top: `${placement.y}%`,
    width: `${finger.width / 2}%`,
    maxWidth: `${finger.maxWidth}px`,
    height: `${finger.height}vw`,
    maxHeight: `${finger.maxHeight}px`,
    '--nail-rotation': `${placement.angle}deg`,
    '--nail-scale': studioHandScale(scale) * placement.size / 10_000,
  }
}
