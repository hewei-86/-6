import type { NailOrnament, OrnamentKind } from '../types'

export const ORNAMENT_LIMIT = 5
export const ORNAMENT_EDGE = 8
export const ORNAMENTS: Record<OrnamentKind, string> = {
  drop: '水滴钻', bead: '单颗珍珠', chain: '细金链', gem: '方钻', silver: '碎银箔',
  moon: '月牙', bow: '蝴蝶结', shell: '贝壳片', flower: '小花',
  crystal: '圆切钻', heart: '粉心钻', stud: '金铆钉', 'gold-foil': '香槟金箔', star: '四芒星', butterfly: '珠光蝴蝶',
  'silver-ribbon': '银色细线',
}

export const ORNAMENT_GROUPS: Array<{ id: string; label: string; kinds: OrnamentKind[] }> = [
  { id: 'stones', label: '珍珠钻石', kinds: ['bead', 'gem', 'crystal', 'drop', 'heart'] },
  { id: 'metals', label: '金属箔片', kinds: ['chain', 'silver', 'gold-foil', 'stud', 'moon', 'star', 'silver-ribbon'] },
  { id: 'figures', label: '蝴蝶花朵', kinds: ['bow', 'butterfly', 'flower', 'shell'] },
]

export const ORNAMENT_PRESETS: Array<{ id: string; label: string; items: NailOrnament[] }> = [
  {
    id: 'pearl-cluster', label: '珍珠簇',
    items: [
      { kind: 'bead', x: 39, y: 42, size: 23, angle: 0 },
      { kind: 'bead', x: 58, y: 52, size: 17, angle: 0 },
      { kind: 'bead', x: 54, y: 34, size: 12, angle: 0 },
    ],
  },
  {
    id: 'tip-chain', label: '甲尖金链',
    items: [
      { kind: 'chain', x: 50, y: 31, size: 52, angle: -7 },
      { kind: 'stud', x: 32, y: 39, size: 13, angle: 0 },
      { kind: 'stud', x: 69, y: 37, size: 13, angle: 0 },
    ],
  },
  {
    id: 'ice-crystal', label: '冰蓝镶钻',
    items: [
      { kind: 'silver-ribbon', x: 50, y: 23, size: 54, angle: -5 },
      { kind: 'drop', x: 50, y: 39, size: 41, angle: 0 },
      { kind: 'crystal', x: 50, y: 50, size: 22, angle: 0 },
      { kind: 'drop', x: 50, y: 61, size: 41, angle: 180 },
      { kind: 'silver-ribbon', x: 50, y: 78, size: 54, angle: 4 },
    ],
  },
]

export function newOrnament(kind: OrnamentKind, items: NailOrnament[]): NailOrnament {
  const slots = [[50, 47], [38, 66], [62, 32], [62, 68], [36, 34]]
  const clearances = slots.map(([x, y]) => Math.min(...items.map(item => Math.hypot(x - item.x, y - item.y))))
  const openSlot = clearances.findIndex(clearance => clearance >= 18)
  const [x, y] = slots[openSlot >= 0 ? openSlot : clearances.indexOf(Math.max(...clearances))]
  const size = kind === 'chain' || kind === 'silver-ribbon' ? 46 : kind === 'stud' ? 16 : kind === 'butterfly' ? 34 : 24
  return { kind, x, y, size, angle: 0 }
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
