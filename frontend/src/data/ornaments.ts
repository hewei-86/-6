import type { NailOrnament, OrnamentKind } from '../types'

export const ORNAMENT_LIMIT = 5
export const ORNAMENT_EDGE = 8
export const ORNAMENTS: Record<OrnamentKind, string> = {
  drop: '水滴钻', bead: '单颗珍珠', chain: '细金链', gem: '方钻', silver: '碎银箔',
  moon: '月牙', bow: '蝴蝶结', shell: '贝壳片', flower: '小花',
}

export function newOrnament(kind: OrnamentKind, items: NailOrnament[]): NailOrnament {
  const slots = [[50, 47], [38, 66], [62, 32], [62, 68], [36, 34]]
  const clearances = slots.map(([x, y]) => Math.min(...items.map(item => Math.hypot(x - item.x, y - item.y))))
  const openSlot = clearances.findIndex(clearance => clearance >= 18)
  const [x, y] = slots[openSlot >= 0 ? openSlot : clearances.indexOf(Math.max(...clearances))]
  return { kind, x, y, size: kind === 'chain' ? 46 : 24, angle: 0 }
}

export function bound(value: number, min: number, max: number) {
  return Math.max(min, Math.min(max, Math.round(value)))
}

export function readOrnaments(value: unknown): NailOrnament[] | undefined {
  if (!Array.isArray(value)) return undefined
  const result: NailOrnament[] = []
  for (const item of value) {
    if (!item || !Object.prototype.hasOwnProperty.call(ORNAMENTS, item.kind)) continue
    if (![item.x, item.y, item.size, item.angle].every(Number.isFinite)) continue
    result.push({ kind: item.kind, x: bound(item.x, ORNAMENT_EDGE, 100 - ORNAMENT_EDGE),
      y: bound(item.y, ORNAMENT_EDGE, 100 - ORNAMENT_EDGE),
      size: bound(item.size, 12, 54), angle: bound(item.angle, -180, 180) })
    if (result.length === ORNAMENT_LIMIT) break
  }
  return result.length ? result : undefined
}
