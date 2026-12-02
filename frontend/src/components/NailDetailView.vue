<template>
  <view v-if="visible" class="nail-detail">
    <view class="detail-glow"></view>

    <view class="detail-topbar">
      <button class="detail-close ui-icon-button" aria-label="关闭单甲精修" hover-class="none" @tap="close">
        <text>✕</text>
      </button>
      <view class="detail-topbar-copy">
        <text class="detail-kicker">SINGLE NAIL · ATELIER</text>
        <text class="detail-title">单甲精修</text>
      </view>
      <view class="detail-history">
        <view class="detail-history-btn" :class="{ disabled: !canUndo }" @tap="undo">↶</view>
        <view class="detail-history-btn" :class="{ disabled: !canRedo }" @tap="redo">↷</view>
      </view>
    </view>

    <view class="detail-scope">
      <view
        v-for="option in scopeOptions"
        :key="option.id"
        class="detail-scope-tab"
        :class="{ active: s.studioScope === option.id }"
        @tap="switchScope(option.id)"
      >
        {{ option.label }}
      </view>
    </view>

    <view class="detail-stage">
      <view class="stage-orbit orbit-one"></view>
      <view class="stage-orbit orbit-two"></view>
      <view class="stage-grain"></view>
      <view class="finger-shadow"></view>
      <view class="finger" :style="{ transform: `scale(${zoom})` }">
        <view class="finger-highlight"></view>
        <view class="finger-ring">
          <view class="finger-ring-gem"></view>
        </view>
        <view class="detail-nail">
          <NailView :design="displayNail" :shape="s.currentLook.shape" variant="design" fill
            :editable="panelTab === 'decor'" :selected-ornament="selectedOrnament"
            @select-ornament="selectedOrnament = $event" @drag-start="snapshot" @move-ornament="moveOrnament" />
        </view>
      </view>
      <view class="stage-caption">
        <text class="stage-caption-label">{{ handLabel }} · {{ fingerLabel }}</text>
        <text class="stage-caption-title">{{ fixedStyle?.name ?? nail.color.name }}</text>
        <text class="stage-caption-meta">{{ fixedStyle ? '固定款式' : `${nail.color.code} · ${finishLabel}` }}</text>
      </view>
      <view class="stage-index">
        <text class="stage-index-top">N°</text>
        <text class="stage-index-number">{{ String(index + 1).padStart(2, '0') }}</text>
      </view>
      <view class="zoom-control">
        <view class="zoom-btn" @tap="zoomOut">−</view>
        <text>{{ Math.round(zoom * 100) }}%</text>
        <view class="zoom-btn" @tap="zoomIn">+</view>
      </view>
    </view>

    <view class="detail-panel">
      <view class="panel-handle"></view>
      <view v-if="!fixedStyle" class="panel-tabs">
        <view
          v-for="tab in panelTabs"
          :key="tab.id"
          class="panel-tab"
          :class="{ active: panelTab === tab.id }"
          @tap="panelTab = tab.id"
        >
          <text class="panel-tab-icon">{{ tab.icon }}</text>
          <text>{{ tab.label }}</text>
        </view>
      </view>

      <view v-if="!fixedStyle && panelTab === 'decor'" class="charm-toolbar">
        <button class="charm-add" :aria-expanded="charmTrayOpen" @tap="charmTrayOpen = !charmTrayOpen">
          {{ charmTrayOpen ? '收起素材' : '＋ 添加饰品' }}
        </button>
        <text class="charm-count">{{ nail.ornaments?.length || 0 }} / {{ ORNAMENT_LIMIT }}</text>
        <button class="charm-delete" :disabled="!picked" @tap="removeOrnament">删除所选</button>
      </view>

      <scroll-view scroll-y class="panel-scroll" :show-scrollbar="false">
        <view v-if="fixedStyle" class="fixed-detail">
          <text class="fixed-detail-hint">移除款式后，可继续编辑原来的甲面。</text>
          <button class="material-chip fixed-detail-remove" @tap="removeFixedStyle">移除固定款式</button>
          <view class="copy-entry" @tap="copyOpen = true">
            <text>复制此指</text>
            <text class="copy-entry-arrow">↗</text>
          </view>
        </view>
        <template v-else-if="panelTab === 'shape'">
          <view class="panel-section-head">
            <text>甲型</text>
            <text class="panel-section-note">应用到整套十指</text>
          </view>
          <view class="shape-grid">
            <view
              v-for="shape in shapes"
              :key="shape.id"
              class="shape-cell"
              :class="{ active: s.currentLook.shape === shape.id }"
              @tap="chooseShape(shape.id)"
            >
              <view class="shape-figure">
                <view class="shape-shell" :class="`shell-${shape.id}`"></view>
              </view>
              <text class="shape-name">{{ shape.label }}</text>
              <text class="shape-note">{{ shape.note }}</text>
            </view>
          </view>
        </template>

        <template v-else-if="panelTab === 'color'">
          <view class="detail-color-tabs">
            <button class="material-chip" :class="{ active: colorPanel === 'polish' }" @tap="colorPanel = 'polish'">底胶与质感</button>
            <button class="material-chip" :class="{ active: colorPanel === 'material' }" @tap="colorPanel = 'material'">材质</button>
          </view>
          <NailMaterialPicker v-if="colorPanel === 'material'" :selected="nail.material" :removable="Boolean(nail.material)"
            @select="chooseMaterial" @remove="chooseMaterial()" />
          <template v-else>
            <view class="finish-head">
              <text>质感</text>
              <text class="panel-section-note">{{ finishLabel }}</text>
            </view>
            <view class="finish-row">
              <view
                v-for="finish in finishes"
                :key="finish.id"
                class="finish-chip"
                :class="{ active: nail.finish === finish.id }"
                @tap="chooseFinish(finish.id)"
              >
                {{ finish.label }}
              </view>
            </view>
            <view class="panel-section-head">
              <text>底胶</text>
              <text class="panel-section-note">{{ visibleColors.length }} 色 · 单甲</text>
            </view>
            <scroll-view scroll-x class="detail-families" :show-scrollbar="false">
              <view class="detail-family-row">
                <button v-for="family in COLOR_FAMILY_ORDER" :key="family" class="material-chip"
                  :class="{ active: colorFamily === family }" @tap="colorFamily = family">{{ COLOR_FAMILY_LABEL[family] }}</button>
              </view>
            </scroll-view>
            <view class="color-grid">
              <view
                v-for="color in visibleColors"
                :key="color.id"
                class="color-cell"
                :class="{ active: nail.color.code === color.code }"
                @tap="chooseColor(color.id)"
              >
                <view class="color-swatch" :style="swatchStyle(color.hex)">
                  <view class="color-swatch-shine"></view>
                  <view v-if="nail.color.code === color.code" class="color-check">✓</view>
                </view>
                <text class="color-code">{{ color.code }}</text>
              </view>
            </view>
          </template>
        </template>

        <template v-else-if="panelTab === 'line'">
          <view class="panel-section-head">
            <text>线条</text>
            <text class="panel-section-note">甲面上的手绘线</text>
          </view>
          <view class="line-grid">
            <view
              v-for="line in lines"
              :key="line.id"
              class="line-cell"
              :class="{ active: (nail.line ?? 'none') === line.id }"
              @tap="chooseLine(line.id)"
            >
              <view class="line-figure">
                <view class="line-nail">
                  <view v-if="line.id !== 'none'" class="line-draw" :class="`draw-${line.id}`"></view>
                </view>
              </view>
              <text class="line-name">{{ line.label }}</text>
            </view>
          </view>
          <view class="option-note">
            <text class="option-note-label">A FINE LINE</text>
            <text class="option-note-copy">线条会和底胶、装饰一起保留在款式配方里。</text>
          </view>
        </template>

        <template v-else>
          <template v-if="charmTrayOpen">
            <view class="charm-groups">
              <button v-for="(group, index) in ORNAMENT_GROUPS" :key="group.id" class="material-chip"
                :class="{ active: charmGroup === index }" @tap="charmGroup = index">{{ group.label }}</button>
            </view>
            <view class="charm-tray">
              <button v-for="kind in ORNAMENT_GROUPS[charmGroup].kinds" :key="kind" class="charm-choice"
                :disabled="(nail.ornaments?.length || 0) >= ORNAMENT_LIMIT" @tap="addOrnament(kind)">
                <view class="charm-sample"><OrnamentGlyph :kind="kind" /></view>
                <text>{{ ORNAMENTS[kind] }}</text>
              </button>
            </view>
            <view class="charm-presets">
              <text>一键组合</text>
              <button v-for="preset in ORNAMENT_PRESETS" :key="preset.id" class="material-chip"
                :disabled="(nail.ornaments?.length || 0) + preset.items.length > ORNAMENT_LIMIT"
                @tap="appendOrnaments(preset.items)">{{ preset.label }}</button>
            </view>
          </template>
          <view v-if="nail.ornaments?.length" class="charm-settings">
            <view class="charm-list">
              <button v-for="(item, i) in nail.ornaments" :key="i" :class="{ picked: selectedOrnament === i }"
                @tap="selectedOrnament = i">{{ i + 1 }} · {{ ORNAMENTS[item.kind] }}</button>
            </view>
            <template v-if="picked">
              <view class="charm-setting">
                <text>大小</text>
                <slider :value="picked.size" :min="12" :max="54" :block-size="16" activeColor="#996940"
                  @changing="previewSlider('size', $event)" @change="commitSlider('size', $event)" />
                <text>{{ sliderPreview?.size ?? picked.size }}%</text>
              </view>
              <view class="charm-setting">
                <text>旋转</text>
                <slider :value="picked.angle" :min="-180" :max="180" :block-size="16" activeColor="#996940"
                  @changing="previewSlider('angle', $event)" @change="commitSlider('angle', $event)" />
                <text>{{ sliderPreview?.angle ?? picked.angle }}°</text>
              </view>
            </template>
          </view>
          <view v-if="nail.decor && nail.decor !== 'none'" class="legacy-decor">
            <text>旧版装饰 · {{ DECOR_META[nail.decor] }}</text>
            <button class="legacy-delete" @tap="removeLegacyDecor">清除旧版装饰</button>
          </view>
          <view class="option-note">
            <text class="option-note-label">COPY THIS NAIL</text>
            <text class="option-note-copy">把当前甲面的颜色、材质、线条和装饰复制到另一根手指。</text>
          </view>
          <view class="copy-entry" @tap="copyOpen = true">
            <text>复制此指</text>
            <text class="copy-entry-arrow">↗</text>
          </view>
        </template>
      </scroll-view>

      <view class="panel-footer">
        <view class="panel-footer-meta">
          <view class="footer-color-dot" :style="{ background: fixedStyle?.hex ?? nail.color.hex }"></view>
          <view class="footer-color-copy">
            <text class="footer-color-name">{{ fixedStyle?.name ?? nail.color.name }}</text>
            <text class="footer-color-sub">{{ fixedStyle ? '固定款式' : `${nail.color.code} · ${shapeLabel}` }}</text>
          </view>
        </view>
        <view class="panel-done" @tap="close">
          <text>完成</text>
          <text class="panel-done-arrow">↗</text>
        </view>
      </view>
    </view>

    <view v-if="copyOpen" class="copy-backdrop" @tap="copyOpen = false">
      <view class="copy-sheet" @tap.stop>
        <view class="copy-handle"></view>
        <view class="copy-head">
          <view>
            <text class="copy-kicker">COPY TO</text>
            <text class="copy-title">复制此指到</text>
          </view>
          <view class="copy-close" @tap="copyOpen = false">✕</view>
        </view>
        <view class="copy-hands">
          <view v-for="hand in handOptions" :key="hand.id" class="copy-hand">
            <text class="copy-hand-label">{{ hand.label }}</text>
            <view
              v-for="(label, fingerIndex) in fingerLabels"
              :key="fingerIndex"
              class="copy-finger"
              :class="{ disabled: props.hand === hand.id && props.index === fingerIndex }"
              @tap="copyTo(hand.id, fingerIndex)"
            >
              <text>{{ label }}</text>
              <text class="copy-finger-mark">{{ props.hand === hand.id && props.index === fingerIndex ? '当前' : '↗' }}</text>
            </view>
          </view>
        </view>
        <view class="copy-all" @tap="copyToAll">
          <text>复制到其余九指</text>
          <text>↗</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import NailView from './NailView.vue'
import NailMaterialPicker from './NailMaterialPicker.vue'
import OrnamentGlyph from './OrnamentGlyph.vue'
import { ORNAMENT_GROUPS, ORNAMENT_LIMIT, ORNAMENT_PRESETS, ORNAMENTS, newOrnament } from '../data/ornaments'
import { useAppStore } from '../composables/useAppStore'
import {
  DECOR_META,
  COLOR_FAMILY_LABEL,
  COLOR_FAMILY_ORDER,
  FINISH_META,
  FINISH_ORDER,
  SHAPE_META,
  SHAPE_ORDER,
} from '../data/catalog'
import { cloneLook } from '../data/looks'
import { findFixedNailStyle } from '../data/fixedNailStyles'
import type { Finish, Hand, Look, NailLine, NailMaterial, NailOrnament, NailShape, StudioScope, OrnamentKind } from '../types'
import { lighten } from '../utils/color'

const props = defineProps<{
  visible: boolean
  hand: Hand
  index: number
  openDecor?: boolean
  initialOrnament?: OrnamentKind
}>()

const emit = defineEmits<{
  (event: 'update:visible', value: boolean): void
}>()

const app = useAppStore()
const s = app.state

const panelTab = ref<'shape' | 'color' | 'line' | 'decor'>('color')
const colorPanel = ref<'polish' | 'material'>('polish')
const copyOpen = ref(false)
const zoom = ref(1)
const undoStack = ref<Look[]>([])
const redoStack = ref<Look[]>([])

const fingerLabels = ['拇指', '食指', '中指', '无名指', '小指']
const handOptions: Array<{ id: Hand; label: string }> = [
  { id: 'left', label: '左手' },
  { id: 'right', label: '右手' },
]
const scopeOptions: Array<{ id: StudioScope; label: string }> = [
  { id: 'single', label: '单甲' },
  { id: 'five', label: '五指' },
  { id: 'ten', label: '十指' },
]
const panelTabs = [
  { id: 'shape' as const, label: '甲型', icon: '◇' },
  { id: 'color' as const, label: '底胶', icon: '◌' },
  { id: 'line' as const, label: '线条', icon: '／' },
  { id: 'decor' as const, label: '装饰', icon: '✦' },
]
const shapes = SHAPE_ORDER.map((id) => ({ id, ...SHAPE_META[id] }))
const finishes = FINISH_ORDER.map((id) => ({ id, ...FINISH_META[id] }))
const lines: Array<{ id: NailLine; label: string }> = [
  { id: 'none', label: '无' },
  { id: 'french', label: '法式' },
  { id: 'sweep', label: '斜掠' },
  { id: 'cross', label: '十字' },
  { id: 'wave', label: '水波' },
]
const colorFamily = ref('all')
const visibleColors = computed(() => colorFamily.value === 'all'
  ? s.catalogColors
  : s.catalogColors.filter(color => color.family === colorFamily.value))
const nail = computed(() => s.currentLook.hands[props.hand][props.index])
const fixedStyle = computed(() => findFixedNailStyle(nail.value.fixedStyle))
const charmGroup = ref(0)
const selectedOrnament = ref(-1)
const charmTrayOpen = ref(false)
const picked = computed(() => nail.value.ornaments?.[selectedOrnament.value])
type SliderField = 'size' | 'angle'
type SliderInput = { detail: { value: number } }
const sliderPreview = ref<Partial<Record<SliderField, number>> | null>(null)
const displayNail = computed(() => {
  if (!sliderPreview.value) return nail.value
  const ornaments = nail.value.ornaments?.map((item, index) =>
    index === selectedOrnament.value ? { ...item, ...sliderPreview.value } : item)
  return { ...nail.value, ornaments }
})

watch([selectedOrnament, panelTab, () => props.visible], () => { sliderPreview.value = null })

watch(() => props.visible, visible => {
  if (!visible) return
  panelTab.value = props.openDecor ? 'decor' : 'color'
  colorPanel.value = nail.value.material ? 'material' : 'polish'
  colorFamily.value = 'all'
  charmGroup.value = 0
  selectedOrnament.value = (nail.value.ornaments?.length ?? 0) - 1
  charmTrayOpen.value = !nail.value.ornaments?.length && !props.initialOrnament
  if (props.initialOrnament && !fixedStyle.value) addOrnament(props.initialOrnament)
})

function addOrnament(kind: OrnamentKind) {
  appendOrnaments([newOrnament(kind, nail.value.ornaments ?? [])])
}

function appendOrnaments(added: NailOrnament[]) {
  const items = nail.value.ornaments ?? []
  if (items.length + added.length > ORNAMENT_LIMIT) {
    app.showToast('每片甲最多可放 5 件饰品')
    return
  }
  snapshot()
  nail.value.ornaments = [...items, ...added.map(item => ({ ...item }))]
  selectedOrnament.value = items.length
}

function moveOrnament(index: number, x: number, y: number) {
  const item = nail.value.ornaments?.[index]
  if (item) Object.assign(item, { x, y })
}
function previewSlider(field: SliderField, event: SliderInput) {
  sliderPreview.value = { [field]: event.detail.value }
}
function commitSlider(field: SliderField, event: SliderInput) {
  sliderPreview.value = null
  const item = picked.value
  const value = event.detail.value
  if (!item || item[field] === value) return
  snapshot()
  item[field] = value
}
function removeOrnament() {
  if (!picked.value) return
  snapshot()
  const remaining = nail.value.ornaments!.filter((_, i) => i !== selectedOrnament.value)
  nail.value.ornaments = remaining.length ? remaining : undefined
  selectedOrnament.value = Math.min(selectedOrnament.value, remaining.length - 1)
  if (!remaining.length) charmTrayOpen.value = true
}
function removeLegacyDecor() {
  snapshot()
  nail.value.decor = 'none'
}
const handLabel = computed(() => (props.hand === 'left' ? '左手' : '右手'))
const fingerLabel = computed(() => fingerLabels[props.index] ?? '')
const finishLabel = computed(() => FINISH_META[nail.value.finish].label)
const shapeLabel = computed(() => SHAPE_META[s.currentLook.shape].label)
const canUndo = computed(() => undoStack.value.length > 0)
const canRedo = computed(() => redoStack.value.length > 0)

function snapshot() {
  undoStack.value.push(cloneLook(s.currentLook))
  if (undoStack.value.length > 24) undoStack.value.shift()
  redoStack.value = []
}

function undo() {
  sliderPreview.value = null
  const previous = undoStack.value.pop()
  if (!previous) return
  redoStack.value.push(cloneLook(s.currentLook))
  s.currentLook = previous
  syncSelectedOrnament()
}

function redo() {
  sliderPreview.value = null
  const next = redoStack.value.pop()
  if (!next) return
  undoStack.value.push(cloneLook(s.currentLook))
  s.currentLook = next
  syncSelectedOrnament()
}

function syncSelectedOrnament() {
  const last = (nail.value.ornaments?.length ?? 0) - 1
  selectedOrnament.value = Math.min(Math.max(selectedOrnament.value, 0), last)
}

function close() {
  emit('update:visible', false)
}

function switchScope(scope: StudioScope) {
  if (scope === 'single') return
  app.setStudioScope(scope)
  app.showToast(scope === 'five' ? '切换到五指范围' : '切换到十指范围')
  close()
}

function chooseColor(colorId: string) {
  snapshot()
  app.applyPolish(colorId, 'single')
}

function chooseMaterial(id?: NailMaterial) {
  snapshot()
  app.applyMaterial(id, 'single')
}

function removeFixedStyle() {
  snapshot()
  app.applyFixedNailStyle(undefined)
}

function chooseFinish(finish: Finish) {
  snapshot()
  app.applyFinish(finish, 'single')
}

function chooseShape(shape: NailShape) {
  if (shape === s.currentLook.shape) return
  snapshot()
  app.setShape(shape)
}

function chooseLine(line: NailLine) {
  snapshot()
  app.applyLine(line, 'single')
}


function swatchStyle(hex: string) {
  return {
    background: `radial-gradient(circle at 30% 20%, ${lighten(hex, 0.52)} 0%, ${hex} 42%, ${hex} 68%, ${lighten(hex, 0.12)} 100%)`,
  }
}

function zoomIn() {
  zoom.value = Math.min(1.35, Math.round((zoom.value + 0.1) * 10) / 10)
}

function zoomOut() {
  zoom.value = Math.max(0.75, Math.round((zoom.value - 0.1) * 10) / 10)
}

function copyTo(hand: Hand, index: number) {
  if (hand === props.hand && index === props.index) return
  snapshot()
  const source = s.currentLook.hands[props.hand][props.index]
  s.currentLook.hands[hand][index] = {
    ...source,
    color: { ...source.color },
    ornaments: source.ornaments?.map(item => ({ ...item })),
  }
  copyOpen.value = false
  app.showToast(`已复制到${hand === 'left' ? '左手' : '右手'} · ${fingerLabels[index]}`)
}

function copyToAll() {
  snapshot()
  const source = s.currentLook.hands[props.hand][props.index]
  ;(['left', 'right'] as const).forEach((hand) => {
    s.currentLook.hands[hand].forEach((_, index) => {
      if (hand === props.hand && index === props.index) return
      s.currentLook.hands[hand][index] = {
        ...source,
        color: { ...source.color },
        ornaments: source.ornaments?.map(item => ({ ...item })),
      }
    })
  })
  copyOpen.value = false
  app.showToast('已复制到其余九指')
}
</script>

<style scoped>
.fixed-detail { padding: 12px 2px; }
.fixed-detail-hint { display: block; margin-bottom: 10px; color: #755741; font-size: 12px; }
.fixed-detail-remove { margin-bottom: 7px; }
.detail-color-tabs { display: flex; gap: 6px; padding: 4px 0 8px; }
.charm-toolbar { display:flex; flex:none; align-items:center; gap:8px; padding:8px 0 5px; }
.charm-toolbar button, .legacy-delete { margin:0; padding:8px 12px; border-radius:9px; font-size:12px; line-height:1.5; }
.charm-toolbar .charm-add { background:#513829; color:#fff5e9; }
.charm-toolbar .charm-delete, .legacy-delete { background:#f2e5db; color:#873e37; }
.charm-count { margin-right:auto; color:#725745; font-size:11px; }
.charm-toolbar button::after, .legacy-delete::after { border:0; }
.charm-toolbar .charm-delete[disabled], .charm-choice[disabled] { opacity:.46; }
.charm-groups, .charm-presets, .detail-family-row { display:flex; align-items:center; gap:5px; margin:0 0 8px; }
.detail-family-row { display:inline-flex; white-space:nowrap; }
.detail-families { width:100%; white-space:nowrap; }
.material-chip { flex:none; margin:0; padding:5px 9px; color:#674a36; background:#f0e3d5; font-size:11px; line-height:1.5; border-radius:20px; }
.material-chip.active { color:#fff8e9; background:#68432e; }
.material-chip[disabled] { opacity:.46; }
.material-chip::after { border:0; }
.charm-presets { flex-wrap:wrap; color:#674a36; font-size:11px; }
.charm-tray { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:6px; margin-bottom:8px; }
.charm-choice, .charm-list button { margin:0; padding:5px 2px; border-radius:9px; background:#f4e9dc; color:#513a2a; font-size:11px; line-height:1.5; }
.charm-choice::after, .charm-list button::after { border:0; }
.charm-sample { width:27px; height:27px; margin:0 auto 3px; }
.charm-settings { background:#fffaf3; border-radius:12px; padding:10px; margin-bottom:18px; }
.charm-list, .charm-setting { display:flex; align-items:center; gap:5px; }
.charm-list { flex-wrap:wrap; margin-bottom:8px; }
.charm-list button { padding:4px 7px; }
.charm-list .picked { background:#68432e; color:#fff7e9; }
.charm-setting { font-size:12px; color:#674c38; }
.charm-setting slider { flex:1; margin:8px 12px; }
.charm-setting text:last-child { min-width:36px; text-align:right; }
.legacy-decor { display:flex; align-items:center; justify-content:space-between; gap:8px; margin:0 0 9px; color:#674c38; font-size:12px; }
.nail-detail {
  position: fixed;
  inset: 0;
  z-index: 130;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background: #1d1713;
  color: #f5eadc;
}

.detail-glow {
  position: absolute;
  left: 50%;
  top: 27%;
  width: 420px;
  height: 420px;
  border-radius: 50%;
  transform: translateX(-50%);
  background: radial-gradient(circle, rgba(198, 165, 125, 0.22), transparent 66%);
  pointer-events: none;
}

.detail-topbar {
  position: relative;
  z-index: 3;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 52px 22px 8px;
  flex: none;
}

.detail-close {
  width: 36px;
  height: 36px;
  border: 1px solid rgba(245, 234, 220, 0.22);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #f5eadc;
  font-size: 13px;
}

.detail-topbar-copy {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 3px;
}

.detail-kicker {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 7px;
  letter-spacing: 1.8px;
  color: rgba(245, 234, 220, 0.48);
}

.detail-title {
  font-family: 'Noto Serif SC', 'Songti SC', Georgia, serif;
  font-size: 18px;
  letter-spacing: 1px;
}

.detail-history {
  display: flex;
  gap: 6px;
}

.detail-history-btn {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  border: 1px solid rgba(245, 234, 220, 0.16);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  color: rgba(245, 234, 220, 0.8);
}

.detail-history-btn.disabled {
  opacity: 0.28;
}

.detail-scope {
  position: relative;
  z-index: 3;
  align-self: center;
  display: flex;
  gap: 4px;
  padding: 4px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.07);
  border: 1px solid rgba(255, 255, 255, 0.08);
  flex: none;
}

.detail-scope-tab {
  min-width: 52px;
  height: 26px;
  padding: 0 12px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 9px;
  color: rgba(245, 234, 220, 0.55);
}

.detail-scope-tab.active {
  background: #f5eadc;
  color: #241b16;
}

.detail-stage {
  position: relative;
  z-index: 2;
  flex: 1;
  min-height: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stage-orbit {
  position: absolute;
  border: 1px solid rgba(198, 165, 125, 0.14);
  border-radius: 50%;
  pointer-events: none;
}

.orbit-one {
  width: 300px;
  height: 300px;
}

.orbit-two {
  width: 230px;
  height: 230px;
  border-color: rgba(198, 165, 125, 0.08);
}

.stage-grain {
  position: absolute;
  inset: 0;
  opacity: 0.18;
  background-image: radial-gradient(rgba(255, 255, 255, 0.28) 0.55px, transparent 0.55px);
  background-size: 4px 4px;
  pointer-events: none;
}

.finger-shadow {
  position: absolute;
  width: 146px;
  height: 280px;
  border-radius: 70px 70px 34px 34px;
  background: rgba(0, 0, 0, 0.36);
  filter: blur(18px);
  transform: translate(8px, 12px) rotate(4deg);
}

.finger {
  position: relative;
  width: 122px;
  height: 260px;
  border-radius: 62px 62px 30px 30px;
  background:
    linear-gradient(90deg, rgba(255, 255, 255, 0.1), transparent 35%),
    linear-gradient(160deg, #b77d63 0%, #98614e 52%, #74463b 100%);
  box-shadow:
    inset -8px 0 14px rgba(50, 25, 18, 0.24),
    inset 8px 0 12px rgba(255, 226, 201, 0.1),
    0 24px 50px rgba(0, 0, 0, 0.32);
  transform-origin: 50% 50%;
}

.finger-highlight {
  position: absolute;
  left: 22px;
  top: 26px;
  width: 18px;
  height: 160px;
  border-radius: 50%;
  background: linear-gradient(180deg, rgba(255, 245, 232, 0.3), rgba(255, 245, 232, 0));
  filter: blur(4px);
}

.finger-ring {
  position: absolute;
  left: 18px;
  bottom: 54px;
  width: 86px;
  height: 18px;
  border-radius: 50%;
  border: 2px solid #c9a779;
  opacity: 0.75;
  transform: rotate(-3deg);
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.3);
}

.finger-ring-gem {
  position: absolute;
  left: 50%;
  top: -4px;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  transform: translateX(-50%);
  background: #f4e3c6;
  box-shadow: 0 0 8px rgba(255, 239, 208, 0.8);
}

.detail-nail {
  position: absolute;
  left: 10.5%;
  top: 8px;
  width: 79%;
  height: 57%;
  z-index: 2;
}

.stage-caption {
  position: absolute;
  left: 24px;
  bottom: 22px;
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.stage-caption-label {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 7px;
  letter-spacing: 1.4px;
  color: rgba(245, 234, 220, 0.5);
}

.stage-caption-title {
  font-family: 'Noto Serif SC', 'Songti SC', Georgia, serif;
  font-size: 17px;
  letter-spacing: 0.6px;
  color: #f5eadc;
}

.stage-caption-meta {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 8px;
  color: rgba(245, 234, 220, 0.52);
}

.stage-index {
  position: absolute;
  right: 24px;
  top: 20px;
  display: flex;
  align-items: flex-start;
  gap: 2px;
  color: rgba(245, 234, 220, 0.45);
}

.stage-index-top {
  font-size: 8px;
  margin-top: 3px;
}

.stage-index-number {
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-size: 28px;
  line-height: 1;
}

.zoom-control {
  position: absolute;
  right: 22px;
  bottom: 22px;
  height: 28px;
  padding: 0 7px;
  border: 1px solid rgba(245, 234, 220, 0.18);
  border-radius: 14px;
  display: flex;
  align-items: center;
  gap: 8px;
  color: rgba(245, 234, 220, 0.7);
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 8px;
}

.zoom-btn {
  width: 18px;
  height: 18px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.08);
  font-size: 11px;
}

.detail-panel {
  position: relative;
  z-index: 4;
  flex: none;
  height: 390px;
  padding: 0 20px;
  border-radius: 30px 30px 0 0;
  background: #f8f1e7;
  color: #241b16;
  box-shadow: 0 -18px 60px rgba(0, 0, 0, 0.18);
  display: flex;
  flex-direction: column;
}

.panel-handle {
  width: 34px;
  height: 3px;
  margin: 9px auto 7px;
  border-radius: 2px;
  background: rgba(36, 27, 22, 0.16);
}

.panel-tabs {
  display: flex;
  gap: 4px;
  flex: none;
}

.panel-tab {
  flex: 1;
  height: 44px;
  border-radius: 13px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 2px;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 8px;
  color: rgba(36, 27, 22, 0.45);
}

.panel-tab-icon {
  font-size: 12px;
  line-height: 1;
}

.panel-tab.active {
  background: #241b16;
  color: #f8f1e7;
}

.panel-scroll {
  flex: 1;
  min-height: 0;
  margin-top: 6px;
}

.panel-section-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: 9px;
  font-family: 'Noto Serif SC', 'Songti SC', Georgia, serif;
  font-size: 12px;
}

.panel-section-note {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 7px;
  letter-spacing: 0.3px;
  color: rgba(36, 27, 22, 0.42);
}

.shape-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 7px;
}

.shape-cell {
  padding: 9px 4px 8px;
  border-radius: 12px;
  border: 1px solid rgba(36, 27, 22, 0.08);
  background: rgba(255, 255, 255, 0.46);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}

.shape-cell.active {
  border-color: #241b16;
  background: #fffaf2;
}

.shape-figure {
  height: 38px;
  display: flex;
  align-items: flex-end;
  justify-content: center;
}

.shape-shell {
  width: 20px;
  height: 33px;
  border: 1px solid rgba(36, 27, 22, 0.7);
  background: linear-gradient(160deg, #ead6c0, #c8a98b);
}

.shell-almond { border-radius: 50% 50% 36% 36% / 64% 64% 36% 36%; }
.shell-squoval { border-radius: 7px 7px 5px 5px; }
.shell-square { border-radius: 3px 3px 2px 2px; }
.shell-coffin { border-radius: 50% 50% 3px 3px / 22% 22% 3px 3px; clip-path: polygon(10% 0, 90% 0, 100% 100%, 0 100%); }

.shape-name {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 8px;
  color: #241b16;
}

.shape-note {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 6px;
  color: rgba(36, 27, 22, 0.38);
}

.color-grid {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 9px 6px;
}

.color-cell {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.color-swatch {
  position: relative;
  width: 39px;
  height: 39px;
  border-radius: 50%;
  box-shadow:
    inset 0 2px 4px rgba(255, 255, 255, 0.4),
    inset 0 -3px 5px rgba(26, 17, 13, 0.18),
    0 2px 5px rgba(36, 27, 22, 0.08);
}

.color-cell.active .color-swatch {
  outline: 1.5px solid #241b16;
  outline-offset: 2px;
}

.color-swatch-shine {
  position: absolute;
  left: 23%;
  top: 14%;
  width: 32%;
  height: 22%;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.45);
  filter: blur(1px);
}

.color-check {
  position: absolute;
  right: -2px;
  bottom: -1px;
  width: 15px;
  height: 15px;
  border-radius: 50%;
  background: #241b16;
  color: #f8f1e7;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 7px;
}

.color-code {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 6px;
  color: rgba(36, 27, 22, 0.45);
}

.finish-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin: 15px 0 7px;
  font-family: 'Noto Serif SC', 'Songti SC', Georgia, serif;
  font-size: 11px;
}

.finish-row {
  display: flex;
  gap: 5px;
  overflow-x: auto;
  padding-bottom: 3px;
}

.finish-chip {
  flex: none;
  height: 24px;
  padding: 0 11px;
  border-radius: 12px;
  border: 1px solid rgba(36, 27, 22, 0.12);
  display: flex;
  align-items: center;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 8px;
  color: rgba(36, 27, 22, 0.55);
}

.finish-chip.active {
  background: #241b16;
  border-color: #241b16;
  color: #f8f1e7;
}

.line-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 7px;
}

.line-cell {
  padding: 8px 3px;
  border-radius: 11px;
  border: 1px solid rgba(36, 27, 22, 0.08);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
}

.line-cell.active {
  border-color: #241b16;
  background: #fffaf2;
}

.line-figure {
  height: 42px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.line-nail {
  position: relative;
  width: 22px;
  height: 34px;
  border-radius: 9px 9px 5px 5px;
  background: #ead6c0;
  overflow: hidden;
}

.line-draw {
  position: absolute;
  inset: 0;
}

.draw-french { top: 0; height: 9px; background: #fffaf2; border-bottom: 1px solid #b58269; }
.draw-sweep { background: linear-gradient(145deg, transparent 46%, #b58269 47%, #b58269 49%, transparent 50%); }
.draw-cross { background: linear-gradient(45deg, transparent 47%, #b58269 48%, #b58269 50%, transparent 51%), linear-gradient(-45deg, transparent 47%, #b58269 48%, #b58269 50%, transparent 51%); }
.draw-wave { background: radial-gradient(ellipse at 50% 60%, transparent 42%, #b58269 43%, #b58269 45%, transparent 46%); }

.line-name {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 7px;
  color: rgba(36, 27, 22, 0.55);
}

.option-note {
  margin: 12px 0 9px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.option-note-label {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 6px;
  letter-spacing: 1.2px;
  color: rgba(36, 27, 22, 0.36);
}

.option-note-copy {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 8px;
  line-height: 1.6;
  color: rgba(36, 27, 22, 0.5);
}

.copy-entry {
  height: 38px;
  margin-bottom: 8px;
  border-radius: 13px;
  border: 1px solid rgba(36, 27, 22, 0.14);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 13px;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 9px;
}

.copy-entry-arrow {
  font-size: 12px;
}

.panel-footer {
  flex: none;
  height: 58px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-top: 1px solid rgba(36, 27, 22, 0.08);
}

.panel-footer-meta {
  display: flex;
  align-items: center;
  gap: 8px;
}

.footer-color-dot {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  box-shadow: inset 0 1px 2px rgba(255, 255, 255, 0.5);
}

.footer-color-copy {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.footer-color-name {
  font-family: 'Noto Serif SC', 'Songti SC', Georgia, serif;
  font-size: 10px;
}

.footer-color-sub {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 6px;
  color: rgba(36, 27, 22, 0.4);
}

.panel-done {
  height: 36px;
  padding: 0 15px;
  border-radius: 18px;
  background: #241b16;
  color: #f8f1e7;
  display: flex;
  align-items: center;
  gap: 8px;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 9px;
}

.panel-done-arrow {
  font-size: 12px;
}

.copy-backdrop {
  position: absolute;
  inset: 0;
  z-index: 20;
  background: rgba(18, 14, 11, 0.55);
  display: flex;
  align-items: flex-end;
}

.copy-sheet {
  width: 100%;
  padding: 10px 20px 24px;
  border-radius: 28px 28px 0 0;
  background: #f8f1e7;
  color: #241b16;
}

.copy-handle {
  width: 34px;
  height: 3px;
  margin: 0 auto 15px;
  border-radius: 2px;
  background: rgba(36, 27, 22, 0.16);
}

.copy-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 12px;
}

.copy-head > view:first-child {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.copy-kicker {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 6px;
  letter-spacing: 1.5px;
  color: rgba(36, 27, 22, 0.38);
}

.copy-title {
  font-family: 'Noto Serif SC', 'Songti SC', Georgia, serif;
  font-size: 18px;
}

.copy-close {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  border: 1px solid rgba(36, 27, 22, 0.14);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 10px;
}

.copy-hands {
  display: flex;
  gap: 16px;
}

.copy-hand {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.copy-hand-label {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 7px;
  letter-spacing: 1px;
  color: rgba(36, 27, 22, 0.4);
  margin-bottom: 2px;
}

.copy-finger {
  height: 34px;
  padding: 0 10px;
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.5);
  border: 1px solid rgba(36, 27, 22, 0.07);
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 8px;
}

.copy-finger.disabled {
  opacity: 0.38;
}

.copy-finger-mark {
  font-size: 7px;
  color: rgba(36, 27, 22, 0.4);
}

.copy-all {
  height: 42px;
  margin-top: 12px;
  border-radius: 14px;
  background: #241b16;
  color: #f8f1e7;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 14px;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 9px;
}

.detail-topbar {
  padding-top: calc(14px + env(safe-area-inset-top));
}

.detail-close,
.detail-history-btn {
  width: 44px;
  height: 44px;
}

.detail-scope-tab,
.panel-tab {
  min-height: 34px;
  font-size: 11px;
}

.copy-close {
  width: 44px;
  height: 44px;
}

.copy-finger {
  min-height: 40px;
}

@media (max-height: 680px) {
  .finger {
    width: 88px;
    height: 180px;
  }

  .finger-shadow {
    width: 106px;
    height: 196px;
  }
}

/* #ifdef H5 */
@media (min-width: 900px) {
  .nail-detail {
    left: max(0px, calc((100vw - 1050px) / 2));
    right: max(0px, calc((100vw - 1050px) / 2));
    border-inline: 1px solid rgba(245, 234, 220, 0.15);
    box-shadow: 0 0 0 100vmax rgba(25, 18, 14, 0.65);
  }

  .detail-panel {
    width: min(100%, 720px);
    align-self: center;
  }

  .copy-sheet {
    width: min(100%, 520px);
    margin-inline: auto;
  }
}
/* #endif */
</style>
