const { test } = require('node:test')
const { deepEqual, equal, ok } = require('node:assert/strict')
const { existsSync } = require('node:fs')
const { join } = require('node:path')
const { MATERIALS, applyNailMaterial, readNailMaterial } = require('../src/data/nailMaterials.ts')

test('four material presets have distinct bundled textures and stable saved identifiers', () => {
  equal(Object.keys(MATERIALS).length, 4)
  equal(new Set(Object.values(MATERIALS).map(material => material.color.hex)).size, 4)
  for (const [id, material] of Object.entries(MATERIALS)) {
    equal(readNailMaterial(JSON.parse(JSON.stringify({ material: id })).material), id)
    ok(existsSync(join(__dirname, '../src', material.source)))
  }
  equal(readNailMaterial(undefined), undefined)
  equal(readNailMaterial('toString'), undefined)
  equal(readNailMaterial({ id: 'shell-flakes' }), undefined)
})

test('applying and removing a material preserves the nail line and editable ornaments', () => {
  const ornaments = [{ kind: 'drop', x: 42, y: 56, size: 24, angle: 12 }]
  const nail = { color: { hex: '#Daa' }, finish: 'cat', line: 'wave', decor: 'pearl', ornaments }
  applyNailMaterial(nail, 'shell-flakes')
  equal(nail.material, 'shell-flakes')
  deepEqual(nail.color, MATERIALS['shell-flakes'].color)
  equal(nail.finish, 'gloss')
  equal(nail.line, 'wave')
  equal(nail.decor, 'pearl')
  equal(nail.ornaments, ornaments)
  applyNailMaterial(nail, undefined)
  ok(!('material' in nail))
  deepEqual(nail.color, MATERIALS['shell-flakes'].color)
})
