import type { Author, CommunityPost, DecorId, Finish, Hand, Hands, Look, NailDesign } from '../types'
import { COLOR_MAP } from './catalog'

type NailSpec = [colorId: string, finish?: Finish, decor?: DecorId]

function nail([colorId, finish, decor = 'none']: NailSpec): NailDesign {
  const color = COLOR_MAP[colorId] ?? COLOR_MAP['nude-01']
  return {
    color: { ...color },
    finish: finish ?? color.finish,
    decor,
  }
}

function hand(specs: NailSpec[]): NailDesign[] {
  return specs.map(nail)
}

function twoHands(right: NailSpec[], left: NailSpec[] = right): Hands {
  return {
    right: hand(right),
    left: hand(left),
  }
}

export function cloneLook(look: Look): Look {
  return JSON.parse(JSON.stringify(look)) as Look
}

export const DEFAULT_LOOK: Look = {
  id: 'look-caramel',
  name: '焦糖拿铁',
  subtitle: '暖棕 · 猫眼 · 杏仁甲',
  shape: 'almond',
  theme: 'sand',
  source: 'curated',
  hands: twoHands([
    ['caramel-01', 'cat'],
    ['caramel-03', 'pearl', 'pearl'],
    ['nude-03', 'french'],
    ['caramel-01', 'cat', 'gold'],
    ['caramel-02', 'gloss'],
  ], [
    ['caramel-01', 'cat'],
    ['nude-03', 'french'],
    ['caramel-03', 'pearl'],
    ['caramel-01', 'cat'],
    ['caramel-02', 'gloss', 'pearl'],
  ]),
}

export const CURATED_LOOKS: Look[] = [
  DEFAULT_LOOK,
  {
    id: 'look-cream',
    name: '奶油月升',
    subtitle: '柔白 · 法式 · 珍珠',
    shape: 'squoval',
    theme: 'blush',
    source: 'curated',
    hands: twoHands([
      ['nude-03', 'pearl', 'pearl'],
      ['nude-04', 'french', 'line'],
      ['rose-04', 'pearl'],
      ['nude-04', 'french'],
      ['nude-01', 'gloss'],
    ]),
  },
  {
    id: 'look-ice',
    name: '海盐碎冰',
    subtitle: '冷银 · 镜面 · 芭蕾甲',
    shape: 'coffin',
    theme: 'ice',
    source: 'curated',
    hands: twoHands([
      ['cool-03', 'chrome'],
      ['cool-01', 'chrome'],
      ['special-03', 'pearl', 'pearl'],
      ['cool-02', 'pearl'],
      ['cool-04', 'cat', 'star'],
    ]),
  },
  {
    id: 'look-sage',
    name: '苔原来信',
    subtitle: '鼠尾草 · 磨砂 · 金箔',
    shape: 'almond',
    theme: 'sage',
    source: 'curated',
    hands: twoHands([
      ['green-01', 'matte'],
      ['earth-03', 'matte', 'gold'],
      ['green-03', 'matte'],
      ['green-02', 'gloss'],
      ['special-01', 'chrome', 'line'],
    ]),
  },
  {
    id: 'look-cocoa',
    name: '黑巧星屑',
    subtitle: '黑咖 · 星光 · 短甲',
    shape: 'squoval',
    theme: 'cocoa',
    source: 'curated',
    hands: twoHands([
      ['dark-01', 'gloss'],
      ['dark-02', 'cat', 'star'],
      ['earth-02', 'gloss'],
      ['special-01', 'chrome', 'gold'],
      ['dark-01', 'matte'],
    ]),
  },
  {
    id: 'look-wine',
    name: '勃艮第夜',
    subtitle: '酒红 · 镜面 · 长甲',
    shape: 'almond',
    theme: 'wine',
    source: 'curated',
    hands: twoHands([
      ['red-02', 'chrome'],
      ['red-01', 'gloss'],
      ['special-01', 'chrome'],
      ['red-03', 'gloss', 'gold'],
      ['rose-04', 'pearl'],
    ]),
  },
  {
    id: 'look-spring',
    name: '春日絮语',
    subtitle: '玫瑰 · 珠光 · 手绘',
    shape: 'squoval',
    theme: 'lavender',
    source: 'curated',
    hands: twoHands([
      ['rose-01', 'gloss'],
      ['rose-03', 'glitter', 'pearl'],
      ['nude-01', 'gloss', 'line'],
      ['rose-04', 'pearl'],
      ['special-03', 'pearl'],
    ]),
  },
  {
    id: 'look-amber',
    name: '琥珀时光',
    subtitle: '蜂蜜 · 贝母 · 秋日',
    shape: 'coffin',
    theme: 'porcelain',
    source: 'curated',
    hands: twoHands([
      ['earth-04', 'pearl'],
      ['caramel-03', 'pearl', 'gold'],
      ['earth-02', 'gloss'],
      ['special-01', 'chrome'],
      ['caramel-04', 'glitter'],
    ]),
  },
]

export const AUTHOR_LIST: Record<string, Author> = {
  mia: { id: 'mia', name: 'Mia', handle: '@mia.nail', initial: 'M', tone: '#A87565' },
  rina: { id: 'rina', name: 'Rina', handle: '@rina.polish', initial: 'R', tone: '#6E7B83' },
  ali: { id: 'ali', name: '阿梨', handle: '@pear.nails', initial: '梨', tone: '#705448' },
  xiaoman: { id: 'xiaoman', name: '小满', handle: '@xiaoman', initial: '满', tone: '#7A846D' },
  sofia: { id: 'sofia', name: 'Sofia', handle: '@sofia.atelier', initial: 'S', tone: '#71343E' },
  taotao: { id: 'taotao', name: '桃桃', handle: '@peach.nail', initial: '桃', tone: '#B97D77' },
  ruoan: { id: 'ruoan', name: '若安', handle: '@roan.nail', initial: '安', tone: '#9A795C' },
  linwan: { id: 'linwan', name: '林晚', handle: '@linwan', initial: '晚', tone: '#9B6C56' },
}

export const COMMUNITY_POSTS: CommunityPost[] = [
  {
    id: 'post-cream',
    look: CURATED_LOOKS[1],
    author: AUTHOR_LIST.mia,
    title: '奶油月升',
    caption: '今天的指尖是软软的法式，配了一点点珍珠。适合通勤，也很适合把秋天的光留住。',
    tags: ['法式', '通勤', '珍珠'],
    likes: 1284,
    comments: [
      {
        id: 'c1',
        author: AUTHOR_LIST.taotao,
        text: '这个配色好温柔，已加入下一次美甲清单。',
        time: '1 小时前',
      },
      {
        id: 'c2',
        author: AUTHOR_LIST.linwan,
        text: '方圆甲真的显手好看，学到了。',
        time: '42 分钟前',
      },
    ],
    time: '2 小时前',
    featured: true,
  },
  {
    id: 'post-ice',
    look: CURATED_LOOKS[2],
    author: AUTHOR_LIST.rina,
    title: '海盐碎冰',
    caption: '冷银镜面叠一点碎冰感，和冬天的羊毛外套很搭。灯光下会有一点点闪。',
    tags: ['镜面', 'Y2K', '冷调'],
    likes: 986,
    comments: [
      {
        id: 'c3',
        author: AUTHOR_LIST.ali,
        text: '这只手模也太好看了，想问色号！',
        time: '3 小时前',
      },
    ],
    time: '4 小时前',
  },
  {
    id: 'post-cocoa',
    look: CURATED_LOOKS[4],
    author: AUTHOR_LIST.ali,
    title: '黑巧星屑',
    caption: '想做一副看起来很酷、但又不是全黑的美甲。黑巧底色配一点金箔，像夜里的一小块银河。',
    tags: ['暗黑', '短甲', '金箔'],
    likes: 764,
    comments: [
      {
        id: 'c4',
        author: AUTHOR_LIST.ruoan,
        text: '这个粗细搭配很高级，收藏了。',
        time: '昨天',
      },
    ],
    time: '昨天',
  },
  {
    id: 'post-sage',
    look: CURATED_LOOKS[3],
    author: AUTHOR_LIST.xiaoman,
    title: '苔原来信',
    caption: '今年最喜欢的一副鼠尾草绿。磨砂质地配一点点金，像走进一场安静的森林。',
    tags: ['森系', '磨砂', '秋冬'],
    likes: 642,
    comments: [],
    time: '昨天',
  },
  {
    id: 'post-wine',
    look: CURATED_LOOKS[5],
    author: AUTHOR_LIST.sofia,
    title: '勃艮第夜',
    caption: '酒红镜面是冬天的底气。把指甲修成杏仁形，配一点香槟金，整个人会亮起来。',
    tags: ['酒红', '显白', '婚礼'],
    likes: 1532,
    comments: [
      {
        id: 'c5',
        author: AUTHOR_LIST.mia,
        text: '好显白，这个长度也太优雅了。',
        time: '2 天前',
      },
    ],
    time: '2 天前',
  },
  {
    id: 'post-caramel',
    look: CURATED_LOOKS[0],
    author: AUTHOR_LIST.linwan,
    title: '焦糖拿铁',
    caption: '把今天的咖啡色调进了指甲里。暖焦糖加一丢丢金，是最近的日常本命。',
    tags: ['焦糖', '通勤', '猫眼'],
    likes: 1120,
    comments: [
      {
        id: 'c6',
        author: AUTHOR_LIST.xiaoman,
        text: '黄皮真的可以，显得手很暖。',
        time: '2 天前',
      },
    ],
    time: '2 天前',
  },
  {
    id: 'post-spring',
    look: CURATED_LOOKS[6],
    author: AUTHOR_LIST.taotao,
    title: '春日絮语',
    caption: '把春天留在指尖。低饱和玫瑰配珠光，适合想温柔一点的日子。',
    tags: ['玫瑰', '珠光', '约会'],
    likes: 521,
    comments: [],
    time: '3 天前',
  },
  {
    id: 'post-amber',
    look: CURATED_LOOKS[7],
    author: AUTHOR_LIST.ruoan,
    title: '琥珀时光',
    caption: '秋天是属于琥珀色的。蜂蜜贝母加香槟金，像被阳光照过。',
    tags: ['琥珀', '贝母', '秋冬'],
    likes: 873,
    comments: [],
    time: '3 天前',
  },
]

export const XHS_AUTHORS: Record<string, Author> = {
  cistusaa: { id: 'xhs-cistusaa', name: 'Cistusaa', handle: '@Cistusaa', initial: 'C', tone: '#7C5A45' },
  g88818: { id: 'xhs-g88818', name: 'G88818', handle: '@G88818', initial: 'G', tone: '#8E3F3A' },
  yaoyao: { id: 'xhs-yaoyao', name: 'yao瑶摇', handle: '@yao瑶摇', initial: '瑶', tone: '#6E6477' },
  lachao: { id: 'xhs-lachao', name: '辣炒小蚬子', handle: '@辣炒小蚬子', initial: '辣', tone: '#A34A3F' },
  jiangnan: { id: 'xhs-jiangnan', name: '江南甲铺中式美甲', handle: '@江南甲铺', initial: '江', tone: '#7D5B3D' },
  xiaolihua: { id: 'xhs-xiaolihua', name: '小梨花。', handle: '@小梨花。', initial: '梨', tone: '#9A6A45' },
  appletea: { id: 'xhs-appletea', name: '一杯苹果茶', handle: '@一杯苹果茶', initial: '茶', tone: '#A58C73' },
  manyou: { id: 'xhs-manyou', name: '漫游世界', handle: '@漫游世界', initial: '漫', tone: '#7E8B83' },
}

export const XHS_POSTS: CommunityPost[] = [
  {
    id: 'xhs-06',
    look: CURATED_LOOKS[7],
    author: XHS_AUTHORS.cistusaa,
    title: '琥珀蓝调撞色',
    caption: '来自小红书 @Cistusaa 的秋冬撞色灵感：琥珀棕、雾蓝和一点点金箔，像把一场落日戴在手上。',
    tags: ['猫眼', '秋冬', '琥珀'],
    likes: 2680,
    comments: [],
    time: '小红书',
    featured: true,
    external: true,
    coverUrl: '/static/community/xhs-06.jpg',
    sourceUrl: 'https://www.xiaohongshu.com/explore/699ec3cd000000001d0267ee',
    sourceLabel: '小红书 · @Cistusaa',
  },
  {
    id: 'xhs-04',
    look: CURATED_LOOKS[5],
    author: XHS_AUTHORS.g88818,
    title: '冬日圣诞红晕染',
    caption: '来自小红书 @G88818 的圣诞红晕染与波点小树，红得很暖，适合年末的每一场见面。',
    tags: ['圣诞', '晕染', '红色'],
    likes: 1930,
    comments: [],
    time: '小红书',
    external: true,
    coverUrl: '/static/community/xhs-04.jpg',
    sourceUrl: 'https://www.xiaohongshu.com/explore/6936db03000000001e012763',
    sourceLabel: '小红书 · @G88818',
  },
  {
    id: 'xhs-03',
    look: CURATED_LOOKS[2],
    author: XHS_AUTHORS.yaoyao,
    title: '灰紫细闪渐变',
    caption: '来自小红书 @yao瑶摇 的小众灰紫渐变，细闪不抢戏，近看才发现的温柔。',
    tags: ['细闪', '渐变', '冷调'],
    likes: 1540,
    comments: [],
    time: '小红书',
    external: true,
    coverUrl: '/static/community/xhs-03.jpg',
    sourceUrl: 'https://www.xiaohongshu.com/explore/69c1e546000000001a024a62',
    sourceLabel: '小红书 · @yao瑶摇',
  },
  {
    id: 'xhs-10',
    look: CURATED_LOOKS[5],
    author: XHS_AUTHORS.lachao,
    title: '红色波点猫眼',
    caption: '来自小红书 @辣炒小蚬子 的过年红波点猫眼，喜气但不俗气，配毛衣很好看。',
    tags: ['猫眼', '红色', '新年'],
    likes: 2210,
    comments: [],
    time: '小红书',
    external: true,
    coverUrl: '/static/community/xhs-10.jpg',
    sourceUrl: 'https://www.xiaohongshu.com/explore/698c6bcd000000000a02a10f',
    sourceLabel: '小红书 · @辣炒小蚬子',
  },
  {
    id: 'xhs-05',
    look: CURATED_LOOKS[0],
    author: XHS_AUTHORS.jiangnan,
    title: '美拉德色系图鉴',
    caption: '来自小红书 @江南甲铺中式美甲 的秋冬美拉德合集：焦糖、栗棕、奶咖，一整个暖住。',
    tags: ['美拉德', '秋冬', '通勤'],
    likes: 3120,
    comments: [],
    time: '小红书',
    external: true,
    coverUrl: '/static/community/xhs-05.jpg',
    sourceUrl: 'https://www.xiaohongshu.com/explore/69881cd0000000001d012769',
    sourceLabel: '小红书 · @江南甲铺中式美甲',
  },
  {
    id: 'xhs-07',
    look: CURATED_LOOKS[0],
    author: XHS_AUTHORS.xiaolihua,
    title: '焦糖琥珀晕染',
    caption: '来自小红书 @小梨花。的焦糖琥珀晕染，琥珀里有一点金，像秋天的糖炒栗子。',
    tags: ['焦糖', '晕染', '秋冬'],
    likes: 1760,
    comments: [],
    time: '小红书',
    external: true,
    coverUrl: '/static/community/xhs-07.jpg',
    sourceUrl: 'https://www.xiaohongshu.com/explore/694bd049000000001e033aa8',
    sourceLabel: '小红书 · @小梨花。',
  },
  {
    id: 'xhs-01',
    look: CURATED_LOOKS[1],
    author: XHS_AUTHORS.appletea,
    title: '淡人美女感美甲',
    caption: '来自小红书 @一杯苹果茶 的低饱和淡人美甲，裸粉、奶白和一点点银光，干净又耐看。',
    tags: ['裸色', '法式', '通勤'],
    likes: 1430,
    comments: [],
    time: '小红书',
    external: true,
    coverUrl: '/static/community/xhs-01.jpg',
    sourceUrl: 'https://www.xiaohongshu.com/explore/6a50d1a20000000017008d16',
    sourceLabel: '小红书 · @一杯苹果茶',
  },
  {
    id: 'xhs-02',
    look: CURATED_LOOKS[6],
    author: XHS_AUTHORS.manyou,
    title: '美到爆的春日美甲',
    caption: '来自小红书 @漫游世界 的春夏美甲收藏，粉橘、珠光和手绘小花，适合想换心情的日子。',
    tags: ['春日', '珠光', '约会'],
    likes: 2080,
    comments: [],
    time: '小红书',
    external: true,
    coverUrl: '/static/community/xhs-02.jpg',
    sourceUrl: 'https://www.xiaohongshu.com/explore/694aa326000000001d03f1e7',
    sourceLabel: '小红书 · @漫游世界',
  },
]

export const AI_OPENERS = [
  '黄皮适合什么秋冬色？',
  '想要短甲通勤款',
  '婚礼美甲，温柔一点',
  '显手长的甲形',
  '不喜欢亮片，换一批',
]

export const WORKBENCH_SEED_HISTORY = [
  {
    id: 'job-001',
    lookName: '奶油月升',
    createdAt: '今天 09:42',
    status: 'success' as const,
    look: cloneLook(CURATED_LOOKS[1]),
  },
  {
    id: 'job-002',
    lookName: '焦糖拿铁',
    createdAt: '昨天 18:06',
    status: 'success' as const,
    look: cloneLook(CURATED_LOOKS[0]),
  },
]
