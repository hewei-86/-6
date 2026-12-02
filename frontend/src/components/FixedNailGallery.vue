<template>
  <view class="fixed-gallery">
    <view class="gallery-head">
      <text class="gallery-hint">选款式后可放到工作台</text>
      <button v-if="removable" class="fixed-remove" @tap="emit('remove')">移除当前款式</button>
    </view>
    <view class="gallery-grid">
      <button v-for="(style, index) in FIXED_NAIL_STYLES" :key="style.id" class="fixed-style"
        :aria-label="`查看${style.name}大图`" hover-class="fixed-style-hover" @tap="emit('preview', index)">
        <view class="fixed-figure">
          <image class="fixed-image" :src="style.source" mode="aspectFit" />
        </view>
        <text class="fixed-name">{{ style.name }}</text>
      </button>
    </view>
  </view>
</template>

<script setup lang="ts">
import { FIXED_NAIL_STYLES } from '../data/fixedNailStyles'

defineProps<{ removable?: boolean }>()
const emit = defineEmits<{
  (event: 'preview', index: number): void
  (event: 'remove'): void
}>()
</script>

<style scoped>
.fixed-gallery { padding: 4px 0 8px; }
.gallery-head { display: flex; align-items: center; justify-content: space-between; min-height: 30px; margin-bottom: 4px; }
.gallery-hint { color: #765c48; font-size: 11px; }
.fixed-remove { margin: 0; padding: 3px 8px; background: #f1e2d4; color: #704b36; font-size: 11px; line-height: 1.6; }
.fixed-remove::after { border: 0; }
.gallery-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 6px; }
.fixed-style {
  width: 100%;
  margin: 0;
  padding: 0 2px 5px;
  border: 1px solid #e8d9ca;
  border-radius: 13px;
  background: #f6ebdf;
  color: #574034;
  text-align: center;
  line-height: 1.45;
}
.fixed-style::after { border: 0; }
.fixed-style-hover { border-color: #9a6b4c; background: #f4e2ce; }
.fixed-figure {
  height: 104px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: radial-gradient(ellipse at 52% 46%, #fffaf1, transparent 72%);
}
.fixed-image { width: 86%; height: 93px; }
.fixed-name { display: block; min-height: 2.9em; font-size: 11px; font-weight: 600; }
@media (min-width: 900px) and (min-height: 590px) {
  .gallery-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 9px; }
  .fixed-figure { height: 146px; }
  .fixed-image { height: 129px; }
  .fixed-name { min-height: 1.45em; font-size: 12px; }
}
</style>
