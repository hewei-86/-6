const { test } = require('node:test')
const { deepEqual, ok } = require('node:assert/strict')
const { newOrnament, readOrnaments } = require('../src/data/ornaments.ts')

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
