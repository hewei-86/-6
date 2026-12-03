import type { Finish, NailDesign, NailMaterial, Polish } from '../types'

function material(id: NailMaterial, code: string, name: string, hex: string, finish: Finish, note: string) {
  const color: Polish = { id: `material-${id}`, code, name, hex, finish, family: 'special' }
  return { id, color, note, source: `/static/nails/materials/${id}.png` }
}

export const MATERIALS = {
  'shell-flakes': {
    ...material('shell-flakes', 'AY-M01', '裸粉碎贝母', '#E4B5B4', 'gloss', '透粉底 · 细碎暖珠光'),
    source: '/static/nails/materials/shell-flakes-v3.png',
  },
  'champagne-flakes': material('champagne-flakes', 'AY-M02', '香槟彩虹闪粉', '#BC887A', 'gloss', '细闪底 · 虹彩亮片'),
  'ice-silver': material('ice-silver', 'AY-M03', '冰晶银蓝', '#96B9CE', 'gloss', '浅冰蓝 · 银色微闪'),
  'pearl-satin': material('pearl-satin', 'AY-M04', '奶白珍珠缎光', '#D9C6BC', 'pearl', '奶白底 · 柔和缎光'),
}

export function readNailMaterial(value: unknown): NailMaterial | undefined {
  return typeof value === 'string' && Object.prototype.hasOwnProperty.call(MATERIALS, value)
    ? value as NailMaterial
    : undefined
}

export function applyNailMaterial(nail: NailDesign, id: NailMaterial | undefined) {
  if (!id) {
    delete nail.material
    return
  }
  const { color } = MATERIALS[id]
  nail.material = id
  nail.color = { ...color }
  nail.finish = color.finish
}
