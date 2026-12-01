<template>
  <view class="nail-shell" :class="[
    `shape-${shape}`, `variant-${variant}`, `finish-${design.finish}`,
    { 'is-active': active, 'is-fill': fill },
  ]">
    <view class="nail-body">
      <view class="layer nail-base" :style="surfaceStyle"></view>
      <view class="layer nail-material"></view>
      <view class="layer nail-curve"></view>
      <view class="layer nail-grain"></view>
      <view v-if="lineStyle !== 'none'" class="layer nail-line" :class="`line-${lineStyle}`">
        <view class="line-stroke"></view>
        <view v-if="lineStyle === 'cross'" class="line-stroke line-stroke-second"></view>
      </view>
      <view class="layer nail-root"></view>
      <view v-if="design.finish !== 'matte'" class="layer nail-gloss"></view>
      <view class="layer nail-rim"></view>

      <view v-if="design.decor === 'pearl'" class="layer decor-pearls">
        <view class="pearl pearl-one"></view>
        <view class="pearl pearl-two"></view>
        <view class="pearl pearl-three"></view>
      </view>
      <view v-else-if="design.decor === 'gold'" class="layer decor-gold">
        <view class="gold-flake f1"></view>
        <view class="gold-flake f2"></view>
      </view>
      <view v-else-if="design.decor === 'star'" class="decor-star"></view>
      <view v-else-if="design.decor === 'line'" class="decor-line"></view>
      <PlacedOrnaments v-if="design.ornaments?.length" :items="design.ornaments" :editable="editable" :selected="selectedOrnament"
        @select="emit('select-ornament', $event)" @move="moveOrnament" @drag-start="emit('drag-start')" />
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { NailDesign, NailShape } from '../types'
import { nailSurface } from '../utils/color'
import PlacedOrnaments from './PlacedOrnaments.vue'

const emit = defineEmits<{
  (e: 'select-ornament', i: number): void
  (e: 'move-ornament', i: number, x: number, y: number): void
  (e: 'drag-start'): void
}>()
function moveOrnament(i: number, x: number, y: number) { emit('move-ornament', i, x, y) }

const props = withDefaults(
  defineProps<{
    design: NailDesign
    shape: NailShape
    variant?: 'fill' | 'design' | 'mini' | 'medium'
    active?: boolean
    fill?: boolean
    editable?: boolean
    selectedOrnament?: number
  }>(),
  { variant: 'medium', active: false, fill: false },
)
const surfaceStyle = computed(() => nailSurface(props.design.color.hex, props.design.finish))
const lineStyle = computed(() => props.design.line ?? 'none')
</script>

<style scoped>
.nail-shell {
  --light-angle: calc(var(--nail-gloss-angle, 128deg) - var(--nail-rotation, 0deg));
  --contact: 0.6px 1.4px 1.5px rgba(55, 31, 20, .27), 1.5px 3px 4px rgba(65, 39, 23, .16);
  --rim-light: .55;
  --taper-distance: 68px;
  position: relative;
  flex: none;
  box-shadow: var(--contact);
}
.variant-design { width: 34px; height: 64px; }
.variant-mini { width: 22px; height: 35px; --taper-distance: 42px; }
.variant-medium { width: 26px; height: 42px; --taper-distance: 50px; }
.variant-fill, .nail-shell.is-fill { width: 100%; height: 100%; }
.is-fill { --taper-distance: 165px; }
.nail-shell.is-active {
  box-shadow: 0 0 0 1px #fff5e7, 0 0 0 2.2px #ad804c, var(--contact);
}
.shape-almond {
  border-radius: 52% 52% 43% 43% / 63% 63% 26% 26%;
  --shoulder: 71%;
}
.shape-squoval {
  border-radius: 29% 29% 39% 39% / 15% 15% 23% 23%;
  --shoulder: 82%;
}
.shape-square {
  border-radius: 11% 11% 33% 33% / 5% 5% 20% 20%;
  --shoulder: 91%;
}
.shape-coffin {
  border-radius: 12% 12% 36% 36% / 6% 6% 21% 21%;
  transform: perspective(var(--taper-distance)) rotateX(16deg) scale(.94, .98);
  --shoulder: 85%;
}
.nail-body {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
  border-radius: inherit;
}
.layer { position: absolute; inset: 0; pointer-events: none; }
.nail-base, .nail-rim { border-radius: inherit; }

.nail-curve {
  background:
    linear-gradient(90deg, rgba(58,30,24,.13), transparent 15%, transparent 71%, rgba(58,30,24,.12) 94%, rgba(58,30,24,.19)),
    radial-gradient(ellipse var(--shoulder) 85% at 43% 40%, transparent 49%, rgba(49,24,20,.08) 77%, rgba(49,24,20,.27) 100%),
    radial-gradient(ellipse 59% 83% at 36% 28%, rgba(255,248,232,.22), transparent 76%),
    linear-gradient(var(--light-angle), rgba(255,250,235,.13), transparent 39%, transparent 64%, rgba(49,24,20,.19));
}
.nail-grain {
  opacity: .032;
  background-image: radial-gradient(circle, #fff8e8 .22px, transparent .65px),
    radial-gradient(circle, #382a25 .16px, transparent .57px);
  background-size: 2.8px 3.7px, 3.3px 2.6px;
  background-position: 0 0, 1px 2px;
}
.nail-root {
  top: 88%;
  background: linear-gradient(to top, rgba(78,40,27,.21), rgba(94,50,31,.06) 45%, transparent);
}
.nail-rim {
  box-shadow: inset .7px .6px 0 rgba(255,250,238,var(--rim-light)),
    inset -.75px -1px 0 rgba(76,41,23,.33);
}
/* Counter-rotate the lamp around the plate centre on both fan layouts. */
.nail-gloss {
  transform: rotate(calc(0deg - var(--nail-rotation, 0deg)));
}
.nail-gloss::before, .nail-gloss::after {
  content: '';
  position: absolute;
  transform: rotate(calc(var(--nail-gloss-angle, 128deg) - 115deg));
}
.nail-gloss::before {
  left: 17%; top: 12%; width: 24%; height: 48%;
  background: radial-gradient(ellipse closest-side, rgba(255,255,255,.73), rgba(255,255,255,.50) 45%, rgba(255,255,255,.13) 74%, transparent);
}
.nail-gloss::after {
  left: 27%; top: 20%; width: 6%; height: 3.8%;
  border-radius: 50%;
  background: radial-gradient(ellipse closest-side, white 22%, rgba(255,255,255,.87) 51%, transparent);
}
.finish-matte { --rim-light: .24; }
.finish-gloss .nail-material {
  background: radial-gradient(ellipse 82% 62% at 49% 77%, rgba(255,196,169,.12), transparent 74%),
    radial-gradient(ellipse 77% 105% at 55% 52%, transparent 64%, rgba(255,241,221,.33) 85%, transparent);
}
.finish-gloss .nail-gloss::before {
  border-radius: 70% 25% 63% 35%;
  background: radial-gradient(ellipse closest-side, rgba(255,255,255,.84), rgba(255,251,243,.53) 45%, transparent);
}
.finish-matte .nail-grain { opacity: .085; }
.finish-matte .nail-material {
  background: radial-gradient(ellipse 88% 65% at 40% 4%, rgba(255,249,235,.23), transparent 85%);
}
.finish-cat .nail-material {
  background: linear-gradient(var(--light-angle), rgba(47,23,36,.23) 6%, transparent 32%,
    rgba(255,222,166,.08) 43%, rgba(255,224,170,.42) 48%, rgba(255,241,203,.94) 50%,
    rgba(255,227,178,.63) 51.3%, rgba(255,218,161,.15) 55%, transparent 63%, rgba(40,22,31,.23) 94%);
}
.finish-cat .nail-gloss { opacity: .72; }
.finish-cat .nail-material::after {
  content: ''; position: absolute; inset: 0;
  background: radial-gradient(ellipse at center, transparent 36%, rgba(36,18,31,.2) 76%, rgba(30,15,29,.43));
}
.finish-chrome .nail-material {
  background: linear-gradient(var(--light-angle), rgba(36,31,39,.48), rgba(255,255,255,.84) 22%,
    rgba(255,255,255,.79) 28%, rgba(38,33,44,.61) 33%, rgba(35,30,39,.46) 45%,
    rgba(255,252,241,.79) 54%, rgba(255,252,241,.89) 58%, transparent 64%, rgba(35,30,39,.34) 86%);
}
.finish-chrome .nail-gloss { opacity: .48; }
.finish-glitter .nail-material {
  background-image:
    radial-gradient(circle at 27% 32%, rgba(255,251,237,.89) 0 .35px, transparent .96px),
    radial-gradient(circle at 74% 68%, rgba(255,228,172,.84) 0 .38px, transparent .87px),
    radial-gradient(circle at 43% 13%, rgba(255,245,215,.62) 0 .3px, transparent .78px),
    radial-gradient(circle at 62% 73%, #966c49 0 .4px, transparent 1px);
  background-size: 8px 13px, 14px 9px, 11px 17px, 7px 11px;
}
.finish-glitter .nail-gloss { opacity: .68; }
.finish-pearl .nail-material {
  background: radial-gradient(ellipse 54% 27% at 72% 68%, rgba(215,227,247,.33), transparent),
    radial-gradient(ellipse 64% 31% at 31% 46%, rgba(255,223,215,.31), transparent),
    radial-gradient(ellipse 70% 43% at 37% 30%, rgba(255,249,236,.61), transparent),
    linear-gradient(var(--light-angle), rgba(255,238,243,.15) 14%, rgba(255,252,241,.42) 40%,
      rgba(226,238,249,.12) 66%, rgba(255,245,222,.24));
}
.finish-pearl .nail-gloss { opacity: .48; }
.finish-french .nail-material, .line-french .line-stroke {
  background: radial-gradient(ellipse 94% 85% at 50% 101%, transparent 96.6%,
    rgba(107,78,58,.18) 97.7%, #e5d8c9 98.8%, #fffaf2 100%);
}

.pearl, .gold-flake, .decor-star, .decor-line, .line-stroke { position: absolute; pointer-events: none; }
.pearl {
  height: 0;
  border-radius: 50%;
  background: radial-gradient(circle at 31% 23%, white 5%, #faf3e5 23%, #dfd2c2 58%, #b5a18d 83%, #c4b49f);
  box-shadow: .6px 1.2px 1.3px rgba(64,37,25,.5);
}
.pearl-one { left: 21%; top: 42%; width: 17%; padding-top: 17%; }
.pearl-two { left: 47%; top: 32%; width: 12%; padding-top: 12%; }
.pearl-three { left: 64%; top: 52%; width: 9%; padding-top: 9%; }
.gold-flake {
  border-radius: 12% 65% 19% 34% / 32% 23% 52% 23%;
  background: linear-gradient(153deg, #947348, #e7c177 28%, #fff0be 44%, #b28b4d 52%, #f3d696 79%, #aa854c);
  box-shadow: inset 0 .6px 0 rgba(255,245,202,.8), 0 .7px .5px rgba(83,52,29,.4);
}
.f1 { left: 51%; top: 29%; width: 24%; height: 4.2%; transform: rotate(-32deg); }
.f2 { left: 38%; top: 59%; width: 16%; height: 3%; transform: rotate(17deg); }
.decor-star { left: 60%; top: 29%; width: 20%; height: 14%; }
.decor-star::before, .decor-star::after {
  content: ''; position: absolute; border-radius: 50%;
  background: linear-gradient(135deg,#fff7dc,#dfb97b);
}
.decor-star::before { left: 38%; width: 24%; height: 100%; }
.decor-star::after { top: 40%; height: 20%; width: 100%; }
.decor-line, .line-stroke {
  box-sizing: border-box;
  border-radius: 50%;
  border-bottom: 1px solid rgba(252,235,202,.93);
}
.decor-line { left: 5%; top: 22%; width: 82%; height: 22%; transform: rotate(-22deg); }
.line-french .line-stroke { inset: 0; border: 0; border-radius: 0; }
.line-sweep .line-stroke, .line-cross .line-stroke {
  left: -7%; top: 34%; width: 111%; height: 19%; transform: rotate(-32deg);
}
.line-cross .line-stroke-second { top: 42%; transform: rotate(28deg); }
.line-wave .line-stroke { left: -10%; top: 30%; width: 76%; height: 22%; transform: rotate(-12deg); }
.line-wave .line-stroke::after {
  content: ''; position: absolute; left: 89%; top: 67%; width: 75%; height: 100%; border-radius: 50%;
  border-top: 1px solid rgba(252,235,202,.93);
}
</style>
