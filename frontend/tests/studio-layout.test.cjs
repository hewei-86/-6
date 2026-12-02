const { test } = require('node:test')
const { deepEqual, equal, ok } = require('node:assert/strict')
const { defaultStudioPlacement, moveStudioPlacement, readStudioHandScale, readStudioLayout, studioNailStyle } = require('../src/utils/studioLayout.ts')

test('old and partial workspace settings default each hand independently', () => {
  deepEqual(readStudioHandScale(undefined), { left: 100, right: 100 })
  deepEqual(readStudioHandScale({ left: 87, right: '110' }), { left: 85, right: 100 })
  deepEqual(readStudioHandScale({ left: 999, right: 75 }), { left: 110, right: 85 })
})

test('each finger has its own proportions and the two layouts mirror each other', () => {
  const left = Array.from({ length: 5 }, (_, index) => studioNailStyle(index, 'left', 100))
  const right = Array.from({ length: 5 }, (_, index) => studioNailStyle(index, 'right', 110))
  left.forEach((item, index) => {
    equal(Number.parseFloat(item.left) + Number.parseFloat(right[index].left), 100)
    equal(Number.parseFloat(item['--nail-rotation']) + Number.parseFloat(right[index]['--nail-rotation']), 0)
    equal(item.top, right[index].top)
    equal(right[index]['--nail-scale'], 1.1)
    equal(item['--nail-scale'], 1)
  })
  ok(Number.parseFloat(left[0].width) > Number.parseFloat(left[4].width))
  ok(Number.parseFloat(left[2].height) > Number.parseFloat(left[0].height))
  ok(Number.parseFloat(left[2].top) < Number.parseFloat(left[1].top))
})

test('drag placement is relative to the whole canvas and keeps the original size and angle', () => {
  const start = { ...defaultStudioPlacement(2, 'left'), size: 110, angle: -15 }
  const moved = moveStudioPlacement(start, 50, 16.654)
  deepEqual(moved, { x: 75, y: 46.65, size: 110, angle: -15 })
  deepEqual(moveStudioPlacement(start, -200, 200), { x: 6, y: 82, size: 110, angle: -15 })
  const style = studioNailStyle(2, 'left', 110, moved)
  equal(style.left, '75%')
  equal(style.top, '46.65%')
  equal(style['--nail-scale'], 1.21)
  equal(style['--nail-rotation'], '-15deg')
})

test('saved layouts ignore malformed fields and fall back to the original geometry for old looks', () => {
  equal(readStudioLayout(undefined), undefined)
  const saved = { left: { 1: { x: 66.54, y: 40, size: 115, angle: -20 } }, right: {} }
  deepEqual(readStudioLayout(JSON.parse(JSON.stringify(saved))), saved)
  deepEqual(readStudioLayout({
    left: { ...saved.left, 2: { x: '13', y: 40, size: 100, angle: 0 }, 5: saved.left[1] },
    right: { 0: { x: 110, y: 9, size: 180, angle: -90 } },
  }), { left: saved.left, right: { 0: { x: 94, y: 18, size: 125, angle: -40 } } })
})
