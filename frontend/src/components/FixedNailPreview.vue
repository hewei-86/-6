<template>
  <view class="fixed-preview" @tap="emit('close')" @touchmove.stop>
    <view class="fixed-preview-card" role="dialog" aria-modal="true" :aria-label="style.name" @tap.stop>
      <view class="fixed-preview-head">
        <text class="fixed-preview-title">{{ style.name }}</text>
        <button class="fixed-preview-close" aria-label="关闭款式预览" @tap="emit('close')">×</button>
      </view>

      <swiper class="fixed-preview-swiper" :current="current" :duration="200" @change="changeSlide">
        <swiper-item v-for="item in FIXED_NAIL_STYLES" :key="item.id">
          <view class="fixed-preview-figure">
            <image :src="item.source" class="fixed-preview-image" mode="aspectFit" />
          </view>
        </swiper-item>
      </swiper>

      <view class="fixed-preview-controls">
        <button class="fixed-preview-prev" aria-label="上一个款式" :disabled="current === 0" @tap="move(-1)">←</button>
        <text class="fixed-preview-count">{{ current + 1 }} / {{ FIXED_NAIL_STYLES.length }}</text>
        <button class="fixed-preview-next" aria-label="下一个款式" :disabled="current === lastIndex" @tap="move(1)">→</button>
      </view>
      <view class="fixed-preview-apply">
        <view class="fixed-preview-scopes">
          <button v-for="option in scopes" :key="option.id" :class="{ active: scope === option.id }"
            :aria-pressed="scope === option.id" @tap="scope = option.id">{{ option.label }}</button>
        </view>
        <button class="fixed-preview-place" @tap="emit('apply', style.id, scope)">放到工作台</button>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { FIXED_NAIL_STYLES } from '../data/fixedNailStyles'
import type { FixedNailStyleId } from '../data/fixedNailStyles'
import type { StudioScope } from '../types'

const props = defineProps<{ startAt: number }>()
const emit = defineEmits<{
  (event: 'close'): void
  (event: 'apply', id: FixedNailStyleId, scope: StudioScope): void
}>()

const lastIndex = FIXED_NAIL_STYLES.length - 1
const current = ref(props.startAt)
const style = computed(() => FIXED_NAIL_STYLES[current.value])
const scope = ref<StudioScope>('single')
const scopes = [
  { id: 'single', label: '单甲' },
  { id: 'five', label: '五指' },
  { id: 'ten', label: '十指' },
] as const

function changeSlide(event: { detail: { current: number } }) {
  current.value = event.detail.current
}

function move(offset: number) {
  current.value = Math.max(0, Math.min(lastIndex, current.value + offset))
}

// #ifdef H5
function handleKey(event: KeyboardEvent) {
  if (event.key === 'Escape') emit('close')
  else if (event.key === 'ArrowLeft') move(-1)
  else if (event.key === 'ArrowRight') move(1)
  else return
  event.preventDefault()
}
onMounted(() => window.addEventListener('keydown', handleKey))
onBeforeUnmount(() => window.removeEventListener('keydown', handleKey))
// #endif
</script>

<style scoped>
.fixed-preview {
  position: fixed;
  inset: 0;
  z-index: 1200;
  box-sizing: border-box;
  padding: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(33, 23, 17, .65);
}
.fixed-preview-card {
  width: 100%;
  max-width: 450px;
  box-sizing: border-box;
  padding: 10px 12px 8px;
  border: 1px solid #ead7c1;
  border-radius: 22px;
  background: #fcf2e6;
  box-shadow: 0 20px 55px rgba(43, 24, 16, .23);
  color: #563d2e;
}
.fixed-preview-head, .fixed-preview-controls { display: flex; align-items: center; justify-content: space-between; }
.fixed-preview-head { padding: 0 2px 7px 7px; }
.fixed-preview-title { font-size: 16px; font-weight: 650; }
.fixed-preview-controls { padding: 6px 2px 0; }
.fixed-preview-count { font-size: 12px; font-variant-numeric: tabular-nums; }
.fixed-preview button {
  min-width: 43px;
  margin: 0;
  padding: 0 8px;
  border: 1px solid transparent;
  border-radius: 20px;
  background: transparent;
  color: #6d4a34;
  font-size: 19px;
  line-height: 40px;
}
.fixed-preview button::after { border: 0; }
.fixed-preview button[disabled] { opacity: .43; }
.fixed-preview .fixed-preview-close { font-size: 23px; }
.fixed-preview-apply { display: flex; flex-wrap: wrap; gap: 6px; justify-content: space-between; align-items: center; padding: 4px 2px; }
.fixed-preview-scopes { display: flex; gap: 3px; }
.fixed-preview-scopes button { padding: 0 6px; font-size: 12px; line-height: 32px; background: #f3e7d9; }
.fixed-preview-scopes .active { border-color: #b0835e; background: #ebd5bf; font-weight: 650; }
.fixed-preview .fixed-preview-place { padding: 0 13px; background: #352318; color: #fff5e9; font-size: 13px; line-height: 38px; }
.fixed-preview-swiper {
  height: 54vh;
  max-height: 555px;
  border: 1px solid #efdfcf;
  border-radius: 15px;
  background: radial-gradient(ellipse at 47% 38%, #fff9ef, #eddfcf);
}
.fixed-preview-figure {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}
.fixed-preview-image { width: 85%; height: 92%; }
</style>
