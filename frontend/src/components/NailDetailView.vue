<template>
  <view v-if="visible" class="nail-detail">
    <view class="detail-topbar">
      <button class="detail-close ui-icon-button" aria-label="关闭单甲精修" hover-class="none" @tap="close">
        <text>✕</text>
      </button>
      <view class="detail-topbar-copy">
        <text class="detail-title">单甲精修</text>
        <text class="detail-finger-label">{{ handLabel }} · {{ fingerLabel }}</text>
      </view>
      <view class="detail-history">
        <button class="detail-history-btn ui-icon-button" aria-label="撤销" :disabled="!canUndo" @tap="undo">↶</button>
        <button class="detail-history-btn ui-icon-button" aria-label="重做" :disabled="!canRedo" @tap="redo">↷</button>
      </view>
    </view>

    <view class="detail-stage">
      <view class="detail-scope">
        <button v-for="option in scopeOptions" :key="option.id" class="detail-scope-tab"
          :class="{ active: s.studioScope === option.id }" :aria-pressed="s.studioScope === option.id"
          @tap="switchScope(option.id)">{{ option.label }}</button>
      </view>
      <view class="stage-center">
        <view class="detail-nail" :class="{ 'detail-nail-fixed': fixedStyle }" :style="{ transform: `scale(${zoom})` }">
          <NailView :design="displayNail" :shape="s.currentLook.shape" variant="design" fill
            :editable="panelTab === 'decor'" :selected-ornament="selectedOrnament"
            @select-ornament="selectedOrnament = $event" @drag-start="snapshot" @move-ornament="moveOrnament" />
        </view>
      </view>
      <view class="stage-bottom">
        <view class="stage-caption">
          <text class="stage-caption-title">{{ fixedStyle?.name ?? nail.color.name }}</text>
          <text class="stage-caption-meta">{{ fixedStyle ? '固定款式' : `${nail.color.code} · ${finishLabel} · ${shapeLabel}` }}</text>
        </view>
        <view class="zoom-control">
          <button class="zoom-btn" aria-label="缩小甲片" @tap="zoomOut">−</button>
          <text>{{ Math.round(zoom * 100) }}%</text>
          <button class="zoom-btn" aria-label="放大甲片" @tap="zoomIn">+</button>
        </view>
      </view>
    </view>

    <view class="detail-panel">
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
      </view>

      <scroll-view scroll-y class="panel-scroll" :show-scrollbar="false">
        <view v-if="fixedStyle" class="fixed-detail">
          <text class="fixed-detail-hint">移除款式后，可继续编辑原来的甲面。</text>
          <button class="material-chip fixed-detail-remove" @tap="removeFixedStyle">移除固定款式</button>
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
            <scroll-view scroll-x class="finish-scroll" :show-scrollbar="false">
              <view class="finish-row">
                <view v-for="finish in finishes" :key="finish.id" class="finish-chip"
                  :class="{ active: nail.finish === finish.id }" @tap="chooseFinish(finish.id)">
                  {{ finish.label }}
                </view>
              </view>
            </scroll-view>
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
                <view class="color-swatch" :style="{ background: color.surface }">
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
        </template>

        <template v-else>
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
                <text>角度</text>
                <slider :value="picked.angle" :min="-180" :max="180" :block-size="16" activeColor="#996940"
                  @changing="previewSlider('angle', $event)" @change="commitSlider('angle', $event)" />
                <text>{{ sliderPreview?.angle ?? picked.angle }}°</text>
              </view>
              <button class="charm-delete" @tap="removeOrnament">删除所选饰品</button>
            </template>
          </view>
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
          <view v-if="nail.decor && nail.decor !== 'none'" class="legacy-decor">
            <text>旧版装饰 · {{ DECOR_META[nail.decor] }}</text>
            <button class="legacy-delete" @tap="removeLegacyDecor">清除旧版装饰</button>
          </view>
        </template>
      </scroll-view>

      <view class="panel-footer">
        <button class="copy-entry" @tap="copyOpen = true">复制此指</button>
        <button class="panel-done" @tap="close">完成</button>
      </view>
    </view>

    <view v-if="copyOpen" class="copy-backdrop" @tap="copyOpen = false">
      <view class="copy-sheet" @tap.stop>
        <view class="copy-handle"></view>
        <view class="copy-head">
          <view>
            <text class="copy-title">复制此指到</text>
            <text class="copy-source">{{ handLabel }} · {{ fingerLabel }}</text>
          </view>
          <button class="copy-close ui-icon-button" aria-label="关闭复制面板" @tap="copyOpen = false">✕</button>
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
import { nailSurface } from '../utils/color'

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
const visibleColors = computed(() => {
  const colors = colorFamily.value === 'all'
    ? s.catalogColors
    : s.catalogColors.filter(color => color.family === colorFamily.value)
  return colors.map(color => ({ ...color, surface: nailSurface(color.hex, color.finish).background }))
})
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
  copyOpen.value = false
  if (!visible) return
  zoom.value = 1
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
.fixed-detail { padding: 11px 12px; border: 1px solid #edddce; border-radius: 13px; background: #fcf3e9; }
.fixed-detail-hint { display: block; margin-bottom: 8px; color: #755741; font-size: 12px; }
.fixed-detail-remove { display: inline-flex; padding: 7px 11px; }
.detail-color-tabs { display: flex; gap: 6px; padding: 4px 0 8px; }
.charm-toolbar { display:flex; flex:none; align-items:center; gap:8px; padding:8px 0 5px; }
.charm-toolbar button, .charm-delete, .legacy-delete { margin:0; padding:7px 10px; border-radius:9px; font-size:12px; line-height:1.5; }
.charm-toolbar .charm-add { background:#513829; color:#fff5e9; }
.charm-delete, .legacy-delete { background:#f4e5dc; color:#833f34; }
.charm-delete { align-self: flex-end; margin-top: 4px; }
.charm-count { margin-right:auto; color:#725745; font-size:11px; }
.charm-toolbar button::after, .charm-delete::after, .legacy-delete::after { border:0; }
.charm-choice[disabled] { opacity:.46; }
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
.charm-settings { display:flex; flex-direction:column; background:#fcf3e9; border:1px solid #edddce; border-radius:13px; padding:9px; margin-bottom:9px; }
.charm-list, .charm-setting { display:flex; align-items:center; gap:5px; }
.charm-list { flex-wrap:wrap; margin-bottom:4px; }
.charm-list button { padding:4px 7px; }
.charm-list .picked { background:#68432e; color:#fff7e9; }
.charm-setting { font-size:12px; color:#674c38; }
.charm-setting slider { flex:1; min-width:0; margin:4px 9px; }
.charm-setting text:last-child { min-width:36px; text-align:right; }
.legacy-decor { display:flex; align-items:center; justify-content:space-between; gap:8px; margin:0 0 9px; color:#674c38; font-size:12px; }
.nail-detail {
  position: fixed;
  inset: 0;
  z-index: 130;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background: #f6efe6;
  color: #4a3023;
}
.detail-topbar {
  flex: none;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: calc(13px + env(safe-area-inset-top)) 16px 11px;
}
.detail-topbar-copy { min-width: 0; flex: 1; display: flex; flex-direction: column; gap: 3px; }
.detail-title {
  font-family: 'Noto Serif SC', 'Songti SC', Georgia, serif;
  font-size: 21px;
  font-weight: 700;
  line-height: 1.15;
}
.detail-finger-label { color: #795d49; font-size: 12px; line-height: 1.3; }
.detail-history { flex: none; display: flex; gap: 6px; }
.detail-close, .detail-history-btn, .copy-close {
  margin: 0;
  padding: 0;
  width: 42px;
  height: 42px;
  border: 1px solid #e4d1bf;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #fdf8f0;
  color: #604533;
  font-size: 17px;
}
.detail-close, .copy-close { font-size: 13px; }
.detail-history-btn[disabled] { opacity: .48; }
.detail-close::after, .detail-history-btn::after, .copy-close::after,
.detail-scope-tab::after, .zoom-btn::after, .panel-footer button::after { border: 0; }

.detail-stage {
  --detail-nail-height: clamp(132px, 23.7vh, 212px);
  flex: 1;
  min-height: 0;
  margin: 0 16px 10px;
  padding: 10px 12px 11px;
  border: 1px solid #e8d9c8;
  border-radius: 22px;
  background: radial-gradient(ellipse at 49% 43%, #fff8ee 3%, #efe4d7 57%, #e9dbca 100%);
  box-shadow: inset 0 1px 0 #fffaef, 0 7px 16px #52361f0c;
  display: flex;
  flex-direction: column;
}
.detail-scope {
  flex: none;
  align-self: flex-end;
  display: flex;
  align-items: center;
  gap: 3px;
  padding: 3px;
  border: 1px solid #e5d4c2;
  border-radius: 19px;
  background: #fcf4e9a8;
}
.detail-scope-tab {
  margin: 0;
  padding: 0 9px;
  min-width: 44px;
  border-radius: 16px;
  background: transparent;
  color: #6e513d;
  font-size: 11px;
  line-height: 27px;
}
.detail-scope-tab.active { background: #ead9c5; color: #4e3426; font-weight: 650; }
.stage-center { flex: 1; min-height: 0; display: flex; align-items: center; justify-content: center; }
.detail-nail {
  position: relative;
  flex: none;
  height: var(--detail-nail-height);
  width: calc(var(--detail-nail-height) * .57);
}
.detail-nail::before {
  content: '';
  position: absolute;
  inset: 9% 9% 5% 10%;
  border-radius: 51% 46% 39% 40% / 50% 53% 26% 26%;
  box-shadow: 8px 12px 23px rgba(67, 42, 27, .25);
  pointer-events: none;
}
.detail-nail-fixed::before {
  inset: 12% 23% 6%;
  box-shadow: 7px 11px 19px rgba(67, 42, 27, .22);
}
.stage-bottom { flex: none; display: flex; justify-content: space-between; align-items: flex-end; gap: 8px; }
.stage-caption { min-width: 0; display: flex; flex-direction: column; gap: 4px; }
.stage-caption-title {
  font-family: 'Noto Serif SC', 'Songti SC', Georgia, serif;
  font-size: 16px;
  font-weight: 700;
  line-height: 1.15;
}
.stage-caption-meta { color: #725640; font-size: 11px; line-height: 1.25; }
.zoom-control {
  flex: none;
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 1px 3px;
  border: 1px solid #e5d3bf;
  border-radius: 20px;
  background: #fcf6ed;
  color: #614533;
  font-size: 11px;
  font-variant-numeric: tabular-nums;
}
.zoom-control text { min-width: 32px; text-align: center; }
.zoom-btn {
  width: 31px;
  margin: 0;
  padding: 0;
  border-radius: 50%;
  background: transparent;
  color: #654631;
  font-size: 16px;
  line-height: 33px;
}

.detail-panel {
  flex: none;
  display: flex;
  flex-direction: column;
  min-height: 0;
  height: clamp(270px, 45.5vh, 425px);
  padding: 11px 16px calc(4px + env(safe-area-inset-bottom));
  border-radius: 24px 24px 0 0;
  border-top: 1px solid #e8dacb;
  background: #fdf8f1;
  box-shadow: 0 -7px 23px #5337200b;
}
.panel-tabs {
  flex: none;
  display: flex;
  gap: 4px;
  padding: 3px;
  background: #f4e9dd;
  border-radius: 15px;
}
.panel-tab {
  flex: 1;
  height: 38px;
  border-radius: 11px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  color: #6d5140;
  font-size: 12px;
  white-space: nowrap;
}
.panel-tab-icon { color: #a4734d; font-size: 14px; line-height: 1; }
.panel-tab.active { background: #fffaf3; color: #4c3123; box-shadow: 0 1px 3px #5f3e231f; font-weight: 700; }
.panel-scroll { flex: 1; width: 100%; min-height: 0; height: 0; margin-top: 8px; }
.panel-section-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: 6px;
  color: #4d3325;
  font-size: 13px;
  font-weight: 650;
}
.panel-section-note { color: #795c48; font-size: 11px; font-weight: 400; }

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
.shell-coffin { border-radius: 4px 4px 5px 5px; transform: perspective(39px) rotateX(15deg) scale(.93, .97); }

.shape-name {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 11px;
  color: #4c3224;
}

.shape-note {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 9px;
  color: #785b46;
}

.color-grid {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 9px 4px;
  padding: 2px 0 8px;
}

.color-cell {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.color-swatch {
  position: relative;
  width: 26px;
  height: 40px;
  border-radius: 54% 54% 41% 41% / 61% 61% 22% 22%;
  box-shadow:
    inset 0 2px 4px rgba(255, 255, 255, 0.4),
    inset 0 -3px 5px rgba(26, 17, 13, 0.18),
    0 2px 5px rgba(36, 27, 22, 0.08);
}

.color-cell.active .color-swatch {
  outline: 1.5px solid #241b16;
  outline-offset: 2px;
}

.color-swatch::before {
  content: '';
  position: absolute;
  inset: 9% 51% 38% 19%;
  background: radial-gradient(ellipse, rgba(255,255,255,.61) 8%, rgba(255,255,255,.27) 53%, transparent 76%);
  transform: rotate(10deg);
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
  font-size: 9px;
  color: #735740;
}

.finish-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin: 0 0 5px;
  font-family: 'Noto Serif SC', 'Songti SC', Georgia, serif;
  font-size: 13px;
}

.finish-scroll { width: 100%; white-space: nowrap; margin-bottom: 6px; }
.finish-row {
  display: inline-flex;
  gap: 5px;
}

.finish-chip {
  flex: none;
  height: 28px;
  padding: 0 9px;
  border-radius: 12px;
  border: 1px solid rgba(36, 27, 22, 0.12);
  display: flex;
  align-items: center;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 11px;
  color: #6d513d;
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
  font-size: 11px;
  color: #735640;
}

.panel-footer {
  flex: none;
  display: flex;
  gap: 8px;
  align-items: stretch;
  padding: 8px 0 4px;
  border-top: 1px solid #ebded1;
}
.panel-footer button {
  flex: 1;
  min-width: 0;
  margin: 0;
  padding: 0 11px;
  border-radius: 13px;
  font-size: 13px;
  font-weight: 650;
  line-height: 42px;
}
.copy-entry { background: #f6e9db; color: #654936; border: 1px solid #ead8c5; }
.panel-done { background: #352319; color: #fff6e9; border: 1px solid #352319; }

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
  padding: 10px 18px calc(16px + env(safe-area-inset-bottom));
  border-radius: 28px 28px 0 0;
  background: #fdf8f1;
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

.copy-source { color: #795c48; font-size: 12px; }

.copy-title {
  font-family: 'Noto Serif SC', 'Songti SC', Georgia, serif;
  font-size: 18px;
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
  font-size: 12px;
  color: #795c48;
  margin-bottom: 2px;
}

.copy-finger {
  height: 39px;
  padding: 0 10px;
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.5);
  border: 1px solid rgba(36, 27, 22, 0.07);
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 12px;
}

.copy-finger.disabled {
  opacity: 0.38;
}

.copy-finger-mark {
  font-size: 11px;
  color: #795c48;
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
  font-size: 13px;
}

@media (max-height: 720px) {
  .detail-stage { --detail-nail-height: clamp(95px, 19.5vh, 148px); }
  .detail-panel { height: 45vh; }
}
@media (max-height: 580px) {
  .detail-topbar { padding-top: calc(6px + env(safe-area-inset-top)); padding-bottom: 6px; }
  .detail-stage { --detail-nail-height: clamp(69px, 17vh, 101px); margin-bottom: 6px; padding-block: 5px; }
  .detail-panel { padding-top: 5px; }
}

/* #ifdef H5 */
@media (min-width: 900px) {
  .nail-detail {
    left: max(0px, calc((100vw - 1050px) / 2));
    right: max(0px, calc((100vw - 1050px) / 2));
    border-inline: 1px solid #e6d6c5;
    box-shadow: 0 0 0 100vmax rgba(43, 32, 24, .48);
  }
  .copy-sheet { width: min(100%, 550px); margin-inline: auto; }
}
@media (min-width: 900px) and (min-height: 640px) {
  .nail-detail {
    display: grid;
    grid-template-columns: minmax(0, 1.1fr) minmax(0, .9fr);
    grid-template-rows: auto minmax(0, 1fr);
    gap: 10px 14px;
    padding: 0 16px 16px;
  }
  .detail-topbar { grid-column: 1 / -1; padding-inline: 0; padding-bottom: 3px; }
  .detail-stage { --detail-nail-height: clamp(174px, 29vh, 255px); margin: 0; }
  .detail-panel { height: auto; border: 1px solid #ecdccd; border-radius: 22px; }
}
/* #endif */
</style>
