<template>
  <view
    class="artwork"
    :class="[`variant-${variant}`]"
    :style="{ background: theme.bg, color: theme.ink }"
  >
    <view class="artwork-grain"></view>
    <view class="artwork-halo" :style="{ background: theme.halo }"></view>
    <view class="artwork-arc" :style="{ borderColor: theme.accent }"></view>
    <view class="artwork-arc arc-two" :style="{ borderColor: theme.accent }"></view>
    <text v-if="showLabels" class="artwork-kicker" :style="{ color: theme.muted }">{{ theme.label }}</text>
    <text v-if="showLabels" class="artwork-index" :style="{ color: theme.ink }">{{ indexLabel }}</text>

    <view class="nail-fan">
      <view
        v-for="(nail, position) in fanNails"
        :key="`${look.id}-${position}`"
        class="fan-nail"
        :class="`fan-${position}`"
        :style="{ transform: `rotate(${fanRotate[position]}deg)`, '--nail-rotation': `${fanRotate[position]}deg` }"
      >
        <NailView
          :design="nail"
          :shape="look.shape"
          :variant="variant === 'detail' ? 'design' : variant === 'poster' ? 'medium' : 'mini'"
        />
      </view>
    </view>

    <view v-if="showName" class="artwork-caption">
      <text class="artwork-name">{{ look.name }}</text>
      <text class="artwork-sub" :style="{ color: theme.muted }">{{ look.subtitle }}</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { Look } from '../types'
import { ART_THEMES } from '../data/catalog'
import NailView from './NailView.vue'

const props = withDefaults(
  defineProps<{
    look: Look
    variant?: 'card' | 'detail' | 'mini' | 'poster'
    showName?: boolean
      showLabels?: boolean
    indexLabel?: string
  }>(),
  {
    variant: 'card',
    showName: false,
    showLabels: true,
    indexLabel: 'N° 01',
  },
)

const theme = computed(() => ART_THEMES[props.look.theme] ?? ART_THEMES.sand)
const fanNails = computed(() => props.look.hands.right.slice(0, 5))
const fanRotate = [-25, -11, 0, 12, 25]
</script>

<style scoped>
.artwork {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
  isolation: isolate;
}

.artwork-grain {
  position: absolute;
  inset: 0;
  background-image:
    radial-gradient(circle at 20% 26%, rgba(255, 255, 255, 0.34) 0 0.6px, transparent 0.8px),
    radial-gradient(circle at 68% 53%, rgba(55, 38, 28, 0.18) 0 0.5px, transparent 0.8px);
  background-size: 7px 7px, 11px 11px;
  opacity: 0.38;
  pointer-events: none;
}

.artwork-halo {
  position: absolute;
  width: 78%;
  height: 66%;
  top: 12%;
  left: 12%;
  border-radius: 50%;
  filter: blur(2px);
}

.artwork-halo::after {
  content: '';
}

.artwork-arc {
  position: absolute;
  width: 84%;
  height: 72%;
  left: 8%;
  top: 14%;
  border: 1px solid rgba(255, 255, 255, 0.28);
  border-radius: 50%;
  transform: rotate(-19deg);
  opacity: 0.65;
}

.arc-two {
  width: 58%;
  height: 94%;
  left: 22%;
  top: -15%;
  transform: rotate(31deg);
  opacity: 0.2;
}

.artwork-kicker {
  position: absolute;
  left: 9%;
  top: 7%;
  z-index: 3;
  font-family: 'Manrope', 'Avenir Next', sans-serif;
  font-size: 7px;
  letter-spacing: 1.7px;
  white-space: nowrap;
}

.artwork-index {
  position: absolute;
  right: 8%;
  bottom: 5%;
  z-index: 1;
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-size: 40px;
  line-height: 0.8;
  opacity: 0.15;
  letter-spacing: -1px;
}

.nail-fan {
  position: absolute;
  inset: 0;
  z-index: 2;
}

.fan-nail {
  position: absolute;
  transform-origin: center;
  transition: transform 240ms ease;
}

.fan-0 {
  left: 14%;
  top: 59%;
}

.fan-1 {
  left: 29%;
  top: 28%;
}

.fan-2 {
  left: 45%;
  top: 17%;
}

.fan-3 {
  left: 60%;
  top: 28%;
}

.fan-4 {
  left: 72%;
  top: 57%;
}

.variant-mini .nail-fan {
  transform: scale(0.88);
  transform-origin: 50% 45%;
}

.variant-detail .fan-nail {
  transform-origin: center;
}

.variant-detail .fan-0 {
  left: 13%;
  top: 53%;
}

.variant-detail .fan-1 {
  left: 28%;
  top: 24%;
}

.variant-detail .fan-2 {
  left: 44%;
  top: 13%;
}

.variant-detail .fan-3 {
  left: 60%;
  top: 25%;
}

.variant-detail .fan-4 {
  left: 71%;
  top: 52%;
}

.variant-poster .fan-0 {
  left: 14%;
  top: 57%;
}

.variant-poster .fan-1 {
  left: 29%;
  top: 25%;
}

.variant-poster .fan-2 {
  left: 45%;
  top: 14%;
}

.variant-poster .fan-3 {
  left: 61%;
  top: 26%;
}

.variant-poster .fan-4 {
  left: 73%;
  top: 55%;
}

.artwork-caption {
  position: absolute;
  left: 9%;
  bottom: 8%;
  z-index: 4;
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.artwork-name {
  font-family: 'Noto Serif SC', 'Songti SC', 'SimSun', serif;
  font-size: 16px;
  font-weight: 500;
  letter-spacing: 1px;
}

.artwork-sub {
  font-family: 'Noto Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif;
  font-size: 8px;
  letter-spacing: 0.8px;
}
</style>
