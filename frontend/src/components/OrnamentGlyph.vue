<template>
  <view class="jewel" :class="`jewel-${kind}`">
    <view class="jewel-contact"></view>
    <view class="jewel-face">
      <template v-if="kind === 'chain'">
        <view v-for="n in 5" :key="n" class="chain-link"
          :class="{ crossing: n % 2 === 0 }"
          :style="{ left: (n * 15 - 9) + '%', top: (35 + (2 - Math.abs(3 - n)) * 6) + '%' }"></view>
      </template>
      <view v-else-if="kind === 'drop' || kind === 'gem' || kind === 'crystal'" class="gem-glint"></view>
    </view>
  </view>
</template>

<script setup lang="ts">
import type { OrnamentKind } from '../types'
defineProps<{ kind: OrnamentKind }>()
</script>

<style scoped>
.jewel {
  --shadow-top: 72%;
  --shadow-width: 70%;
  position: relative;
  display: block;
  width: 100%;
  padding-top: 100%;
  box-sizing: border-box;
  pointer-events: none;
}

.jewel-contact {
  position: absolute;
  top: var(--shadow-top);
  left: 50%;
  width: var(--shadow-width);
  height: 23%;
  transform: translateX(-44%);
  background:
    radial-gradient(ellipse 36% 26% at 53% 32%, #30201c82, #3e282446 55%, transparent),
    radial-gradient(ellipse 50% 46% at 55% 54%, #59362b48, #59362b2e 54%, transparent);
}

.jewel-bead .jewel-contact,
.jewel-drop .jewel-contact,
.jewel-gem .jewel-contact,
.jewel-crystal .jewel-contact {
  top: 65%;
  left: 54%;
  width: 85%;
  height: 34%;
  background:
    radial-gradient(ellipse 43% 22% at 48% 64%, #30201c8c 9%, #49302855 47%, transparent 95%),
    radial-gradient(ellipse 52% 43% at 52% 55%, #6d433b53, transparent 94%);
}

.jewel-face { position: absolute; inset: 0; }
.jewel-face::before, .jewel-face::after { content: ''; position: absolute; box-sizing: border-box; }

.jewel-gem { --stone-turn: 12deg; --stone-radius: 14%; --setting: 12%; --table: 18%; }
.jewel-crystal { --stone-turn: 0deg; --stone-radius: 50%; --setting: 10%; --table: 17%; }
.jewel-drop {
  --stone-turn: 45deg;
  --stone-radius: 9% 54% 54% 54%;
  --setting: 13% 19%;
  --table: 19% 24%;
}
.jewel-drop .jewel-face::before, .jewel-gem .jewel-face::before, .jewel-crystal .jewel-face::before {
  inset: var(--setting);
  border-radius: var(--stone-radius);
  transform: rotate(var(--stone-turn));
  background: linear-gradient(143deg, #fff5d7 10%, #a68b64 28%, #e5cd9f 47%, #584f49 75%, #c6ad8a 94%);
  box-shadow: .4px .8px .8px #42291e75;
}
.jewel-drop .jewel-face::after, .jewel-gem .jewel-face::after, .jewel-crystal .jewel-face::after {
  inset: var(--table);
  border-radius: var(--stone-radius);
  transform: rotate(var(--stone-turn));
  background:
    linear-gradient(137deg, #edfaff, #7394a5 28%, #ecf6fa 31%, #bbc8d2 52%, #f0f7fc 63%, #476b80 87%);
  background:
    radial-gradient(ellipse 58% 35% at 25% 23%, #fffdecd9, transparent 76%),
    linear-gradient(145deg, #faf8ed38 24%, transparent 46%, #a9d4e659 75%, transparent),
    conic-gradient(from 8deg at 45% 48%, #bbc9ce, #f6fbfc 42deg, #7c8a90 44deg, #a8bac2 84deg,
      #f2f6f7 86deg, #c2ccd2 136deg, #5f7078 139deg, #93a6b1 191deg,
      #f4faf9 194deg, #bccbd0 229deg, #6e797e 232deg, #acbfc8 275deg, #fffcf7 291deg, #bbc9ce);
  box-shadow: inset .5px .6px #f8fdfeaf, inset -.6px -.7px #4d687578;
}
.gem-glint {
  position: absolute;
  z-index: 1;
  left: 26%;
  top: 26%;
  width: 34%;
  height: 19%;
  transform: rotate(-28deg);
  background: radial-gradient(ellipse closest-side, #fffefa 14%, #fffdf0cf 34%, transparent 94%);
}

.jewel-bead .jewel-face::before {
  inset: 9%;
  border-radius: 50%;
  background:
    radial-gradient(ellipse 57% 36% at 72% 71%, #b8d5e45c, transparent 74%),
    radial-gradient(ellipse 57% 65% at 21% 75%, #f2bcac57, transparent 81%),
    radial-gradient(circle at 29% 24%, #fffefd 2%, #fff7e9 17%, #e8dbcf 45%, #ad9285 80%, #d3bca6 96%);
  box-shadow: inset -.6px -1px 1.3px #65473d68, .4px 1px .9px #51332165;
}
.jewel-bead .jewel-face::after {
  left: 19%; top: 17%; width: 35%; height: 29%;
  transform: rotate(-23deg);
  background: radial-gradient(ellipse closest-side, #fffffff5, #fffdf0b0 34%, transparent 100%);
}

.jewel-chain { --shadow-top: 48%; --shadow-width: 96%; }
.chain-link {
  position: absolute;
  width: 28%;
  height: 21%;
  box-sizing: border-box;
  border-radius: 50%;
  border: .8px solid #ba8d43;
  border-top-color: #ffedaf;
  border-right-color: #d9b368;
  box-shadow: inset .4px -.6px #61431cab, inset -.35px .55px #fff7cda6, .2px .65px .65px #4f321d95;
  transform: rotate(-20deg);
}
.chain-link.crossing {
  transform: rotate(19deg) scaleY(.76);
  border-top-color: #fff6c9;
  border-right-color: #ab7a38;
  z-index: 1;
}

.jewel-silver-ribbon {
  --shadow-top: 45%;
  --shadow-width: 95%;
}
.jewel-silver-ribbon .jewel-contact { height: 10%; }
.jewel-silver-ribbon .jewel-face::before {
  inset: 44% 5% 43%;
  border-radius: 65% 31% 49% 64% / 60% 72% 59% 41%;
  background: linear-gradient(180deg, #647588, #edfaff 30%, #afc3d1 50%, #526777 76%, #e2f4fc);
  box-shadow: .2px .65px .55px #34495386;
}

.jewel-silver .jewel-face::before, .jewel-silver .jewel-face::after {
  inset: 21% 37% 31% 14%;
  border-radius: 67% 14% 46% 18%;
  background: linear-gradient(131deg, #62717b, #acbcc5 30%, white 44%, #8698a3 51%, #e6eef2 75%, #65727b);
  box-shadow: inset 0 .55px #f8fcfe, 0 1px .65px #54494d70;
  transform: rotate(22deg);
}
.jewel-silver .jewel-face::after { inset: 53% 13% 14% 60%; transform: rotate(-24deg); }

.jewel-moon .jewel-face::before {
  inset: 9%;
  border-radius: 50%;
  background: radial-gradient(circle at 70% 29%, transparent 49%, #8d642b 50%, #fdf0c8 53%, #f3d692 59%, #ab7d42 77%, #d6ac63);
}

.jewel-bow { --shadow-top: 53%; --shadow-width: 91%; }
.jewel-bow .jewel-face::before, .jewel-bow .jewel-face::after {
  top: 27%; width: 44%; height: 43%;
  background:
    radial-gradient(ellipse at 16% 14%, #fff3e7b9, transparent 55%),
    linear-gradient(138deg, #eec2b2 0%, #f6cfc5 22%, #aa6578 48%, #e5afa8 62%, #8f4d64 83%, #c48b8c);
  box-shadow: inset 0 .6px #ffe6d2c9, inset 0 -.8px #a15e70a8, 0 .8px .65px #6841378c;
}
.jewel-bow .jewel-face::before { left: 7%; border-radius: 42% 78% 24% 47%; transform: rotate(12deg); }
.jewel-bow .jewel-face::after { right: 7%; border-radius: 78% 42% 47% 24%; transform: rotate(-12deg); }
.jewel-bow::after {
  content: ''; position: absolute; top: 34%; left: 42%; width: 16%; height: 29%;
  border-radius: 44%; background: linear-gradient(120deg, #ffdcd0 14%, #c78990 51%, #a76272);
  box-shadow: inset 0 .6px #fff0da, 0 .6px .7px #613b37a6;
}

.jewel-shell .jewel-face::before {
  inset: 16% 9% 17%;
  border-radius: 55% 54% 48% 48% / 72% 72% 27% 27%;
  background: linear-gradient(32deg,#b99c94,#fff2dc 57%,#cfb5ab);
  background: repeating-conic-gradient(from -61deg at 51% 97%, #cfb0a8 0deg, #fff2dd 7deg, #e1c9bc 14deg);
  box-shadow: inset .5px .8px #fff4dd, inset -.5px -1px #a6897d7d, 0 1px .65px #5941367a;
}

.jewel-flower .jewel-face {
  background:
    radial-gradient(ellipse at 50% 29%, #fff7ea 0, #ebc4b5 14%, transparent 19%),
    radial-gradient(ellipse at 72% 44%, #fff0e8 0, #e3b1b0 15%, transparent 20%),
    radial-gradient(ellipse at 65% 70%, #f9e4d7 0, #dca7a1 15%, transparent 20%),
    radial-gradient(ellipse at 35% 70%, #f5ded1 0, #d8a7a6 14%, transparent 19%),
    radial-gradient(ellipse at 27% 43%, #fff0dd 0, #ebbfaf 14%, transparent 19%);
}
.jewel-flower .jewel-face::before {
  inset: 39%;
  border-radius: 50%;
  background: radial-gradient(circle at 30% 27%, #fff2af, #d5a758 48%, #92682f);
  box-shadow: 0 .7px .6px #6a443880;
}

.jewel-heart .jewel-face { inset: 13% 12% 8%; }
.jewel-heart .jewel-face::before, .jewel-heart .jewel-face::after {
  left: 50%; top: 0; width: 47%; height: 84%;
  border-radius: 60% 60% 14% 14%;
  transform: rotate(-45deg);
  transform-origin: 0 100%;
  background:
    radial-gradient(ellipse at 32% 19%, #fff3ef 6%, #fff3ef00 39%),
    linear-gradient(136deg, #ef9bb0 15%, #cd5277 48%, #e884a3 52%, #8e334f 96%);
  box-shadow: inset 0 -.7px #8f3656, 0 .65px 1px #4e233568;
}
.jewel-heart .jewel-face::after { left: 3%; transform: rotate(45deg); transform-origin: 100% 100%; }

.jewel-stud .jewel-face::before {
  inset: 16%;
  border-radius: 50%;
  background: radial-gradient(circle at 31% 24%, #fff7cc 8%, #edc27a 32%, #a87538 65%, #66431f 89%, #ddba72);
  box-shadow: inset -.75px -.8px #84602e, .2px .8px 1px #4b30246b;
}

.jewel-gold-foil .jewel-face::before, .jewel-gold-foil .jewel-face::after {
  inset: 15% 34% 28% 13%;
  transform: rotate(29deg);
  border-radius: 20% 68% 18% 46% / 37% 21% 65% 22%;
  background: linear-gradient(148deg, #73532d 5%, #f0c77a 31%, #fff1ba 41%, #ab7437 45%, #edb966 66%, #fff1ac 82%, #806034);
  box-shadow: inset 0 .75px #ffedb6, 0 .8px .9px #57412d8b;
}
.jewel-gold-foil .jewel-face::after { inset: 53% 12% 13% 53%; transform: rotate(-22deg); }

.jewel-star .jewel-face::before, .jewel-star .jewel-face::after {
  inset: 5% 42%;
  border-radius: 50%;
  transform: rotate(12deg);
  background: linear-gradient(135deg, #8b562a, #fbe0a5 33%, #fffaf0 52%, #a8793a 74%, #e4ae63);
  box-shadow: .4px .6px .8px #593b2785;
}
.jewel-star .jewel-face::after { transform: rotate(102deg) scaleY(.78); }

.jewel-butterfly { --shadow-top: 56%; --shadow-width: 92%; }
.jewel-butterfly .jewel-face::before, .jewel-butterfly .jewel-face::after {
  top: 20%; left: 8%; width: 43%; height: 57%;
  border-radius: 64% 56% 19% 59%;
  transform: rotate(-19deg);
  background:
    radial-gradient(ellipse at 32% 19%, #fffdf0, #fffdf000 48%),
    linear-gradient(151deg, #e5c6eb 4%, #a27ba9 43%, #e8d8e7 49%, #b7d1d5 65%, #785c91 92%);
  box-shadow: inset 0 .65px #fff5eb, inset -.5px -.8px #81648b, .4px .8px .8px #52425c7a;
}
.jewel-butterfly .jewel-face::after { right: 8%; left: auto; border-radius: 56% 64% 59% 19%; transform: rotate(19deg); }
.jewel-butterfly::after {
  content: ''; position: absolute; inset: 29% 46% 25%; border-radius: 45%;
  background: linear-gradient(110deg, #fff0ba, #c38c4f 63%, #86552d);
}
</style>
