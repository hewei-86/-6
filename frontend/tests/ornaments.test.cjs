const { test } = require('node:test')
const { deepEqual, ok } = require('node:assert/strict')
const { ORNAMENTS, ORNAMENT_GROUPS, ORNAMENT_PRESETS, newOrnament, readOrnaments } = require('../src/data/ornaments.ts')

test('saved ornaments retain coordinates at the edge of the editable area', () => {
  const ornament = { kind: 'chain', x: 8, y: 92, size: 38, angle: -45 }
  deepEqual(readOrnaments([ornament]), [ornament])
})

test('adding after removing a middle ornament uses open space', () => {
  const ornaments = []
  for (const kind of ['bead', 'gem', 'bow']) ornaments.push(newOrnament(kind, ornaments))
  ornaments.splice(1, 1)
  const added = newOrnament('chain', ornaments)
  ok(ornaments.every(item => Math.hypot(item.x - added.x, item.y - added.y) >= 18))
})

test('every ornament is available in one group and survives saving and reloading', () => {
  const kinds = ORNAMENT_GROUPS.flatMap(group => group.kinds)
  deepEqual([...kinds].sort(), Object.keys(ORNAMENTS).sort())
  ok(kinds.includes('silver-ribbon'))
  for (const kind of kinds) {
    const ornament = { kind, x: 41, y: 47, size: 30, angle: 25 }
    deepEqual(readOrnaments([ornament]), [ornament])
  }
})

test('presets are editable saved pieces with distinct positions', () => {
  deepEqual(ORNAMENT_PRESETS.map(preset => preset.id), ['pearl-cluster', 'tip-chain', 'ice-crystal'])
  for (const { items } of ORNAMENT_PRESETS) {
    deepEqual(readOrnaments(items), items)
    ok(new Set(items.map(item => `${item.x}:${item.y}`)).size === items.length)
  }
})
