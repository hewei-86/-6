export const FIXED_NAIL_STYLES = [
  { id: 'ice-crystal', name: '冰晶银蓝镶钻', hex: '#A4B9C9', source: '/static/nails/fixed-styles/ice-crystal.png' },
  { id: 'rose-shell', name: '裸粉碎贝母', hex: '#DCB2A4', source: '/static/nails/fixed-styles/rose-shell.png' },
  { id: 'champagne-sparkle', name: '香槟彩虹闪粉', hex: '#C68E79', source: '/static/nails/fixed-styles/champagne-sparkle.png' },
  { id: 'gold-starburst', name: '香槟金色星芒', hex: '#DDC1A9', source: '/static/nails/fixed-styles/gold-starburst.png' },
] as const

export type FixedNailStyleId = typeof FIXED_NAIL_STYLES[number]['id']

export function findFixedNailStyle(id: unknown) {
  return FIXED_NAIL_STYLES.find(style => style.id === id)
}
