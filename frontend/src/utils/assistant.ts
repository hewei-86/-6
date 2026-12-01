import type { AssistantCard, CommunityPost, Finish } from '../types'

export interface AssistantReply {
  content: string
  cards: AssistantCard[]
  followups: string[]
}

interface Preferences {
  fairSkin: boolean
  short: boolean
  long: boolean
  commute: boolean
  wedding: boolean
  autumn: boolean
  coolTone: boolean
  warmTone: boolean
  green: boolean
  red: boolean
  catEye: boolean
  french: boolean
  matte: boolean
  chrome: boolean
  noGlitter: boolean
  everyday: boolean
  dark: boolean
  changeBatch: boolean
}

const FINISH_KEYWORDS: Array<[keyof Preferences, Finish[]]> = [
  ['catEye', ['cat']],
  ['french', ['french']],
  ['matte', ['matte']],
  ['chrome', ['chrome']],
]

function parse(query: string): Preferences {
  const has = (...words: string[]) => words.some((word) => query.includes(word))
  return {
    fairSkin: has('黄皮', '显白', '肤色', '手黄', '暗沉'),
    short: has('短甲', '短一点', '短短的', '短款'),
    long: has('长甲', '显手长', '修长', '长一点'),
    commute: has('通勤', '上班', '日常', '低调', '简单'),
    wedding: has('婚礼', '新娘', '约会', '温柔', '浪漫'),
    autumn: has('秋冬', '秋天', '冬天', '秋季', '冬季'),
    coolTone: has('冷调', '冷色', '海盐', '冰', '蓝', '银', '灰'),
    warmTone: has('暖调', '暖色', '焦糖', '奶咖', '棕色', '咖色'),
    green: has('绿', '森系', '苔藓'),
    red: has('红', '酒红', '显气色'),
    catEye: has('猫眼'),
    french: has('法式'),
    matte: has('磨砂', '哑光'),
    chrome: has('镜面', '金属', '银'),
    noGlitter: has('不要亮片', '不喜欢亮片', '不要闪', '不要碎钻', '不要太闪'),
    everyday: has('日常', '百搭', '自然'),
    dark: has('暗黑', '酷', '黑色', '黑巧', '黑'),
    changeBatch: has('换一批', '再换', '换几套', '换别的'),
  }
}

function postScore(post: CommunityPost, p: Preferences): number {
  const haystack = `${post.title} ${post.caption} ${post.tags.join(' ')}`
  const colors = post.look.hands.right.map((n) => n.color)
  const finishes = post.look.hands.right.map((n) => n.finish)
  const decor = post.look.hands.right.map((n) => n.decor)
  const families = colors.map((c) => c.family)
  const shape = post.look.shape

  let score = 0
  if (p.fairSkin) {
    if (families.some((f) => ['red', 'caramel', 'earth'].includes(f))) score += 5
    if (haystack.includes('显白')) score += 3
  }
  if (p.short && (shape === 'squoval' || shape === 'square')) score += 4
  if (p.long && (shape === 'almond' || shape === 'coffin')) score += 4
  if (p.commute && (post.tags.includes('通勤') || post.tags.includes('法式'))) score += 5
  if (p.everyday && (families.some((f) => ['nude', 'rose'].includes(f)) || finishes.includes('gloss'))) score += 2
  if (p.wedding && (post.tags.includes('婚礼') || finishes.includes('pearl') || finishes.includes('french'))) score += 5
  if (p.autumn && (post.tags.includes('秋冬') || families.some((f) => ['caramel', 'earth', 'red'].includes(f)))) score += 4
  if (p.coolTone && families.some((f) => ['cool', 'dark', 'special'].includes(f))) score += 4
  if (p.warmTone && families.some((f) => ['caramel', 'earth'].includes(f))) score += 4
  if (p.green && families.includes('green')) score += 6
  if (p.red && families.includes('red')) score += 5
  if (p.catEye) {
    if (finishes.includes('cat')) score += 6
    if (haystack.includes('猫眼')) score += 2
  }
  if (p.french) {
    if (finishes.includes('french')) score += 6
    if (haystack.includes('法式')) score += 2
  }
  if (p.matte && finishes.includes('matte')) score += 6
  if (p.chrome && finishes.includes('chrome')) score += 6
  if (p.dark && (families.includes('dark') || haystack.includes('暗'))) score += 4
  if (p.noGlitter) {
    if (finishes.includes('glitter') || decor.includes('star') || decor.includes('gold')) score -= 7
  }
  score += Math.min(post.likes / 1000, 1.2)
  return score
}

function cardReason(post: CommunityPost, p: Preferences): string {
  const colors = Array.from(new Set(post.look.hands.right.map((n) => n.color.family)))
  const finishes = Array.from(new Set(post.look.hands.right.map((n) => n.finish)))
  const pieces: string[] = []
  if (p.fairSkin && (colors.includes('red') || colors.includes('caramel'))) pieces.push('暖调显白')
  if (p.commute && post.tags.includes('通勤')) pieces.push('通勤不夸张')
  if (p.wedding && (post.tags.includes('婚礼') || finishes.includes('pearl'))) pieces.push('温柔有光泽')
  if (p.autumn && post.tags.includes('秋冬')) pieces.push('秋冬氛围')
  if (p.short && post.tags.includes('短甲')) pieces.push('适合短甲')
  if (p.long && (post.look.shape === 'almond' || post.look.shape === 'coffin')) pieces.push('显手长')
  if (p.catEye && finishes.includes('cat')) pieces.push('猫眼流线')
  if (p.french && finishes.includes('french')) pieces.push('柔和法式')
  if (p.matte && finishes.includes('matte')) pieces.push('磨砂质感')
  if (!pieces.length) {
    pieces.push(post.tags.slice(0, 2).join('、') || '日常耐看')
  }
  return `${pieces.slice(0, 2).join('，')}，和你的描述很贴合。`
}

export function buildLocalAssistantReply(
  query: string,
  posts: CommunityPost[],
  previousIds: string[] = [],
  contextQuery = '',
): AssistantReply {
  const p = parse(`${query} ${contextQuery}`)
  const ranked = posts
    .map((post) => ({ post, score: postScore(post, p) }))
    .sort((a, b) => b.score - a.score)

  let candidates = ranked.filter(({ post }) => !previousIds.includes(post.id))
  if (!candidates.length) candidates = ranked

  const selected = candidates.slice(0, 3).map(({ post }) => ({
    postId: post.id,
    reason: cardReason(post, p),
  }))

  const names = selected
    .map((card) => posts.find((post) => post.id === card.postId)?.look.name)
    .filter(Boolean)
    .join('、')

  const introParts: string[] = []
  if (p.fairSkin) introParts.push('偏黄的肤色更适合带一点暖调的奶咖、酒红和低饱和红棕，亮度过高的冷白反而容易显得手暗。')
  if (p.short) introParts.push('短甲建议落在方圆或柔和杏仁形上，指尖不要修得太尖，日常会更干净。')
  if (p.long) introParts.push('想显手长可以优先考虑杏仁形或芭蕾形，保留一点长度，手部线条会更舒展。')
  if (p.commute) introParts.push('通勤场景可以把重点放在低饱和和细腻光泽上，比大面积装饰更耐看。')
  if (p.wedding) introParts.push('婚礼或约会可以选带珠光、法式微笑线的款式，近看有细节，远看又很干净。')
  if (p.autumn) introParts.push('秋冬很适合焦糖、酒红、深烘咖啡这类有重量感的颜色，和针织、羊毛也会更协调。')
  if (!introParts.length) introParts.push('我先按社区里最近比较受欢迎、也容易驾驭的风格来找。')

  const closing = p.changeBatch
    ? `这一轮换三套不同感觉的，${names ? `可以重点看看 ${names}。` : '你可以再告诉我更偏好的颜色。'}`
    : `我翻了社区里的公开作品，挑了 ${selected.length} 套比较接近你现在描述的，先看看 ${names || '这几套'}。`

  return {
    content: `${introParts[0]} ${closing}`,
    cards: selected,
    followups: p.fairSkin
      ? ['再深一点', '不要太红', '换一批']
      : p.commute
        ? ['更日常一点', '想要显手长', '换一批']
        : ['再温柔一点', '想更显白', '换一批'],
  }
}
