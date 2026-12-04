<template>
  <view class="ai-wear-screen">
    <view class="ai-wear-nav">
      <button class="nav-back ui-icon-button" aria-label="关闭 AI 一键穿戴" hover-class="none" @tap="close">✕</button>
      <view class="nav-copy">
        <text class="nav-kicker">AI FITTING ROOM</text>
        <text class="nav-title">AI 一键穿戴</text>
      </view>
      <view class="nav-spacer"></view>
    </view>

    <scroll-view class="ai-wear-body" scroll-y :show-scrollbar="false">
      <view class="ai-wear-heading">
        <text class="wear-kicker">JIMENG · SEEDREAM 4.0</text>
        <text class="wear-title">把你的手，<br />交给一套新美甲。</text>
        <text class="wear-desc">{{ design || s.aiTryOnPost ? '款式已带入，上传一张单手照片即可试戴。' : '上传一张手照和一张美甲参考图，预览参考款在你手上的效果。' }}</text>
      </view>

      <view class="tryon-quota">
        <text v-if="remainingQuota !== null">剩余 {{ remainingQuota }} 次 AI 试戴</text>
        <button class="quota-link" @tap="app.openMembership">会员中心 ›</button>
      </view>

      <view v-if="design" class="design-reference">
        <text class="design-reference-name">{{ design.name }}</text>
        <view v-if="differentHands" class="design-hand-picker" role="group" aria-label="选择试戴的手">
          <text class="design-hand-hint">左右手款式不同，选与照片对应的一只手</text>
          <view class="design-hand-options">
            <button v-for="hand in handOptions" :key="hand.id" class="design-hand-option"
              :class="{ selected: selectedHand === hand.id }" :aria-pressed="selectedHand === hand.id"
              :disabled="generating || Boolean(resultUrl)" @tap="selectedHand = hand.id">{{ hand.label }}</button>
          </view>
        </view>
        <view v-if="designHand" class="design-fingers">
          <view v-for="(nail, index) in design.hands[designHand]" :key="index" class="design-finger">
            <view class="design-nail">
              <NailView :design="nail" :shape="design.shape" variant="fill" />
            </view>
            <text>{{ fingerLabels[index] }}</text>
          </view>
        </view>
      </view>

      <view class="upload-grid" :class="{ 'single-upload': Boolean(design) }">
        <view class="upload-card" :class="{ filled: handPreview }" @tap="pickImage('hand')">
          <image v-if="handPreview" class="upload-preview" :src="handPreview" mode="aspectFill" />
          <view v-else class="upload-empty">
            <view class="upload-plus">＋</view>
            <text class="upload-label">自己的手</text>
          </view>
          <view class="upload-number">01</view>
          <view class="upload-overlay">
            <text class="upload-title">{{ handPreview ? '更换手照' : '上传手照' }}</text>
            <text class="upload-note">五指可见 · 自然光</text>
          </view>
        </view>

        <view v-if="!design" class="upload-card" :class="{ filled: referencePreview }" @tap="pickImage('reference')">
          <image v-if="referencePreview" class="upload-preview" :src="referencePreview" mode="aspectFill" />
          <view v-else class="upload-empty">
            <view class="upload-plus">＋</view>
            <text class="upload-label">参考款</text>
          </view>
          <view class="upload-number">02</view>
          <view class="upload-overlay">
            <text class="upload-title">{{ referencePreview ? '更换参考图' : '上传参考图' }}</text>
            <text class="upload-note">单甲 / 美甲手都可以</text>
          </view>
        </view>
      </view>

      <view class="wear-tips">
        <view class="tip-dot"></view>
        <text>{{ design ? '请拍清一只手的五片指甲。试戴会按原设计的五指顺序匹配款式。' : '手照请避免滤镜和严重阴影；参考图越清晰，甲面细节保留得越好。' }}</text>
      </view>

      <view class="prompt-card">
        <text class="prompt-label">补充要求 <text class="prompt-optional">可选</text></text>
        <textarea
          v-model="prompt"
          class="prompt-input"
          :maxlength="300"
          placeholder="比如：保留戒指和袖口，甲面更透亮一点"
          placeholder-class="prompt-placeholder"
          :auto-height="true"
        />
      </view>

      <view v-if="status !== 'idle'" class="job-card" :class="{ failed: status === 'failed', succeeded: status === 'succeeded' }">
        <view class="job-top">
          <view class="job-status-dot"></view>
          <text class="job-status">{{ statusText }}</text>
          <text v-if="status === 'processing' || status === 'submitted'" class="job-time">{{ elapsed }}s</text>
        </view>
        <view v-if="status === 'processing' || status === 'submitted'" class="job-track">
          <view class="job-track-fill"></view>
        </view>
        <text v-if="errorMessage" class="job-error">{{ errorMessage }}</text>
        <text v-else-if="status === 'succeeded'" class="job-note">生成已完成，结果仅自己可见，保存后才会进入作品。</text>
        <text v-else class="job-note">正在将参考款贴合到原手照。构图偏移时会自动重试一次。</text>
      </view>

      <view v-if="resultUrl" class="result-card">
        <image class="result-image" :src="resultUrl" mode="widthFix" />
        <view class="result-caption">
          <text class="result-kicker">YOUR AI FITTING</text>
          <text class="result-note">{{ resultNote }}</text>
        </view>
      </view>

      <view v-if="status === 'succeeded' && resultUrl" class="result-actions">
        <button class="action-secondary" :disabled="savingDraft" @tap="saveDraft">
          {{ draftSaved ? '已存入草稿箱' : savingDraft ? '保存中…' : '存为草稿' }}
        </button>
        <button class="action-secondary" :disabled="downloading" @tap="downloadResult">
          {{ downloading ? '下载中…' : '下载图片 ↓' }}
        </button>
        <button class="action-secondary" :disabled="saving || saved" @tap="saveResult">
          {{ saved ? '已保存到我的作品' : saving ? '保存中…' : '保存到我的作品' }}
        </button>
        <button class="action-primary" :disabled="publishing" @tap="publishResult">
          {{ publishing ? '打开中…' : '发布到社区 ↗' }}
        </button>
      </view>

      <button v-if="status === 'succeeded' && resultUrl" class="result-feedback"
        :disabled="feedbackSent || sendingFeedback" @tap="pickFeedback">
        {{ feedbackSent ? '已提交效果反馈' : sendingFeedback ? '正在提交…' : '结果不符？反馈效果' }}
      </button>

      <button v-if="!resultUrl" class="generate-button" :disabled="!canGenerate || generating || remainingQuota === 0" @tap="generate">
        <view class="generate-copy">
          <text class="generate-title">{{ generating ? '正在生成上手图…' : remainingQuota === 0 ? '试戴次数已用完' : '开始生成' }}</text>
          <text class="generate-note">{{ generating ? '正在生成并检查构图' : design ? '使用已保存作品进行单手试戴' : '上传手照和参考图即可试戴' }}</text>
        </view>
        <text class="generate-arrow">{{ generating ? '…' : '↗' }}</text>
      </button>

      <button v-else class="generate-button ghost" @tap="reset">再做一张</button>

      <view class="privacy-note">
        <text>图片会发送给即梦 / 火山方舟用于生成，生成结果保存后才会公开。请勿上传他人手部照片。</text>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import NailView from '../NailView.vue'
import { useAppStore } from '../../composables/useAppStore'
import {
  ApiError,
  createAiTryonJob,
  getAiTryonJob,
  getMembership,
  mapRemoteLook,
  saveAiTryonResult,
  submitAiTryonFeedback,
  tryonDownloadUrl,
  type AiTryonFeedbackReason,
} from '../../services/api'
import { imageToDataUrl, postPhotoToDataUrl } from '../../utils/image'
import { saveImageToDevice } from '../../utils/download'
import type { Hand, Look, NailDesign } from '../../types'

const props = defineProps<{ design?: Look | null }>()
const app = useAppStore()
const s = app.state

type Slot = 'hand' | 'reference'
type JobStatus = 'idle' | 'submitted' | 'processing' | 'succeeded' | 'failed'

const handData = ref('')
const referenceData = ref('')
const handPreview = ref('')
const referencePreview = ref(s.aiTryOnPost?.photo || '')
const prompt = ref('')
const status = ref<JobStatus>('idle')
const jobId = ref<number | null>(null)
const resultUrl = ref('')
const feedbackSent = ref(false)
const sendingFeedback = ref(false)
const errorMessage = ref('')
const generating = ref(false)
const saving = ref(false)
const saved = ref(false)
const savingDraft = ref(false)
const draftSaved = ref(false)
const downloading = ref(false)
const publishing = ref(false)
const elapsed = ref(0)
const remainingQuota = ref<number | null>(null)
const selectedHand = ref<Hand | null>(null)
const handOptions: Array<{ id: Hand; label: string }> = [
  { id: 'left', label: '左手' },
  { id: 'right', label: '右手' },
]
const fingerLabels = ['拇指', '食指', '中指', '无名指', '小指']

let pollTimer: ReturnType<typeof setInterval> | null = null
let elapsedTimer: ReturnType<typeof setInterval> | null = null

function fingerAppearance(nail: NailDesign) {
  return [
    nail.color.hex.toLowerCase(), nail.finish, nail.decor, nail.line || 'none',
    (nail.ornaments || []).map(({ kind, x, y, size, angle }) => [kind, x, y, size, angle]),
  ]
}

const differentHands = computed(() => {
  if (!props.design) return false
  const { left, right } = props.design.hands
  return JSON.stringify(left.map(fingerAppearance)) !== JSON.stringify(right.map(fingerAppearance))
})
const designHand = computed<Hand | null>(() => {
  if (!props.design) return null
  return differentHands.value ? selectedHand.value : 'right'
})
const canGenerate = computed(() => Boolean(handData.value && (props.design ? designHand.value : referencePreview.value)))

async function refreshQuota() {
  try {
    remainingQuota.value = (await getMembership()).remaining_quota
  } catch {
    // The submit endpoint still makes the authoritative quota check.
  }
}

onMounted(() => { void refreshQuota() })
watch(() => s.membershipOpen, (open) => { if (!open) void refreshQuota() })

const resultNote = '即梦 AI · Seedream 4.0 · 上手效果预览'

const statusText = computed(() => {
  if (status.value === 'submitted') return '已提交 · 等待即梦'
  if (status.value === 'processing') return '即梦正在生成'
  if (status.value === 'succeeded') return '上手图已生成'
  if (status.value === 'failed') return '生成失败'
  return ''
})

function stopTimers() {
  if (pollTimer) clearInterval(pollTimer)
  if (elapsedTimer) clearInterval(elapsedTimer)
  pollTimer = null
  elapsedTimer = null
}

function close() {
  stopTimers()
  app.closeAiTryOn()
}

function reset() {
  stopTimers()
  status.value = 'idle'
  jobId.value = null
  resultUrl.value = ''
  feedbackSent.value = false
  errorMessage.value = ''
  generating.value = false
  saved.value = false
  draftSaved.value = false
  elapsed.value = 0
}

function pickImage(slot: Slot) {
  if (generating.value) return
  let sizeType: 'original' | 'compressed' = 'compressed'
  // #ifdef H5
  sizeType = 'original'
  // #endif
  uni.chooseImage({
    count: 1,
    sizeType: [sizeType],
    sourceType: ['album', 'camera'],
    success: async (result) => {
      const path = result.tempFilePaths?.[0]
      if (!path) return
      try {
        const data = await imageToDataUrl(path, 2200, .94)
        if (slot === 'hand') {
          handData.value = data
          handPreview.value = path
        } else {
          referenceData.value = data
          referencePreview.value = path
        }
        errorMessage.value = ''
      } catch (error) {
        uni.showToast({ title: error instanceof Error ? error.message : '图片读取失败', icon: 'none' })
      }
    },
  })
}

async function pollJob(id: number) {
  try {
    const job = await getAiTryonJob(id)
    status.value = job.status
    if (typeof job.remaining_quota === 'number') remainingQuota.value = job.remaining_quota
    if (job.status === 'succeeded') {
      resultUrl.value = job.result_url || ''
      feedbackSent.value = Boolean(job.feedback_reason)
      errorMessage.value = ''
      stopTimers()
      generating.value = false
    } else if (job.status === 'failed') {
      errorMessage.value = job.error_message || '即梦生成失败，请稍后重试'
      stopTimers()
      generating.value = false
    }
  } catch (error) {
    // Keep polling through transient network failures.
    if (error instanceof ApiError && error.status >= 400) {
      errorMessage.value = error.message
    }
  }
}

function pickFeedback() {
  const id = jobId.value
  if (!id || feedbackSent.value || sendingFeedback.value) return
  const reasons: AiTryonFeedbackReason[] = ['hand_changed', 'design_mismatch', 'other']
  uni.showActionSheet({
    itemList: ['手部变化明显', '美甲款式不符', '其他效果问题'],
    success: async ({ tapIndex }) => {
      const reason = reasons[tapIndex]
      if (!reason || jobId.value !== id || sendingFeedback.value) return
      sendingFeedback.value = true
      try {
        await submitAiTryonFeedback(id, reason)
        if (jobId.value === id) feedbackSent.value = true
        uni.showToast({ title: '反馈已提交' })
      } catch (error) {
        uni.showToast({ title: error instanceof Error ? error.message : '提交失败', icon: 'none' })
      } finally {
        sendingFeedback.value = false
      }
    },
  })
}

async function generate() {
  if (!canGenerate.value || generating.value || remainingQuota.value === 0) return
  const look = props.design ?? s.aiTryOnPost?.look ?? s.currentLook
  const hand = designHand.value
  generating.value = true
  errorMessage.value = ''
  resultUrl.value = ''
  feedbackSent.value = false
  saved.value = false
  status.value = 'submitted'
  elapsed.value = 0
  stopTimers()
  elapsedTimer = setInterval(() => {
    elapsed.value += 1
  }, 1000)
  try {
    const input = {
      hand_image: handData.value,
      prompt: prompt.value.trim(),
      look_snapshot: {
        name: look.name,
        shape: look.shape,
        nails: look.hands,
      },
      shape: look.shape,
    }
    const job = await createAiTryonJob(hand
      ? { ...input, design_hand: hand }
      : { ...input, reference_image: referenceData.value || await postPhotoToDataUrl(referencePreview.value) })
    jobId.value = job.id
    status.value = job.status
    if (typeof job.remaining_quota === 'number') remainingQuota.value = job.remaining_quota
    pollTimer = setInterval(() => {
      if (jobId.value) void pollJob(jobId.value)
    }, 3000)
    void pollJob(job.id)
  } catch (error) {
    status.value = 'failed'
    generating.value = false
    stopTimers()
    errorMessage.value = error instanceof Error ? error.message : '提交生成任务失败'
    if (error instanceof ApiError && error.status === 429) void refreshQuota()
  }
}

async function saveResult() {
  if (!jobId.value || saving.value || saved.value) return
  saving.value = true
  try {
    const result = await saveAiTryonResult(jobId.value)
    app.addSavedLook(mapRemoteLook(result.look, 'AI'))
    saved.value = true
    uni.showToast({ title: '已保存到我的作品', icon: 'none' })
  } catch (error) {
    uni.showToast({ title: error instanceof Error ? error.message : '保存失败', icon: 'none' })
  } finally {
    saving.value = false
  }
}

function aiDraftPayload() {
  const now = new Date()
  const stamp = `${now.getMonth() + 1}月${now.getDate()}日`
  return {
    title: `AI 上手图 · ${stamp}`.slice(0, 80),
    caption: prompt.value.trim() || '用 AI 把喜欢的款式穿戴到自己的手上。',
    tags: ['AI一键穿戴', '美甲', s.currentLook.theme],
  }
}

async function saveDraft() {
  if (!jobId.value || savingDraft.value) return
  savingDraft.value = true
  try {
    const draft = await app.saveAiTryonResultDraft(jobId.value, aiDraftPayload())
    if (draft) draftSaved.value = true
  } finally {
    savingDraft.value = false
  }
}

async function downloadResult() {
  if (!jobId.value || downloading.value) return
  downloading.value = true
  try {
    await saveImageToDevice({
      url: tryonDownloadUrl(jobId.value),
      filename: `jiayu-ai-${jobId.value}.jpg`,
    })
    uni.showToast({ title: '图片已保存', icon: 'none' })
  } catch (error) {
    uni.showToast({ title: error instanceof Error ? error.message : '下载失败', icon: 'none' })
  } finally {
    downloading.value = false
  }
}

// 发布不再写死文案：先存草稿，再打开已回填的发布弹层，让用户自己改标题和正文
async function publishResult() {
  if (!jobId.value || publishing.value) return
  publishing.value = true
  try {
    const draft = await app.saveAiTryonResultDraft(jobId.value, aiDraftPayload())
    if (!draft) return
    draftSaved.value = true
    stopTimers()
    app.closeAiTryOn()
    app.openPublishDraft(draft.id)
  } finally {
    publishing.value = false
  }
}

onUnmounted(stopTimers)
</script>

<style scoped>
.tryon-quota {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin: 12px 0;
  color: #735b48;
  font-size: 13px;
}

.quota-link {
  margin: 0 0 0 auto;
  padding: 6px 12px;
  border: 1px solid #e4d3c2;
  border-radius: 18px;
  background: #fff9f3;
  color: #6e442d;
  font-size: 12px;
  line-height: 1.5;
}

.quota-link::after {
  border: 0;
}

.ai-wear-screen {
  position: absolute;
  inset: 0;
  z-index: 40;
  display: flex;
  flex-direction: column;
  background: #f8f1e7;
  color: #241b16;
}
.ai-wear-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: calc(14px + env(safe-area-inset-top)) 20px 14px;
  border-bottom: 1px solid rgba(59, 43, 34, 0.08);
}
.nav-back {
  width: 38px;
  height: 38px;
  border: 1px solid rgba(59, 43, 34, 0.18);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
}
.nav-copy { display: flex; flex-direction: column; align-items: center; gap: 3px; }
.nav-kicker { font-size: 9px; letter-spacing: 0.24em; color: #9f8875; }
.nav-title { font-family: 'Noto Serif SC', serif; font-size: 19px; letter-spacing: 0.08em; }
.nav-spacer { width: 38px; }
.ai-wear-body { flex: 1; height: 0; padding: 0 20px calc(28px + env(safe-area-inset-bottom)); box-sizing: border-box; }
.ai-wear-heading { padding: 26px 0 20px; }
.wear-kicker { display: block; font-size: 9px; letter-spacing: 0.23em; color: #b09072; }
.wear-title { display: block; margin-top: 10px; font-family: 'Noto Serif SC', serif; font-size: 30px; line-height: 1.35; letter-spacing: -0.02em; }
.wear-desc { display: block; margin-top: 12px; font-size: 12px; line-height: 1.8; color: #76665a; }
.upload-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.upload-grid.single-upload { grid-template-columns: minmax(0, 1fr); }
.design-reference {
  margin-bottom: 14px;
  padding: 14px;
  border: 1px solid #e4d1bf;
  border-radius: 16px;
  background: #fffbf6;
}
.design-reference-name { display: block; font-size: 14px; font-weight: 600; }
.design-hand-picker { margin-top: 10px; }
.design-hand-hint { display: block; color: #795d47; font-size: 11px; }
.design-hand-options { display: flex; gap: 8px; margin-top: 8px; }
.design-hand-option {
  margin: 0;
  padding: 0 15px;
  min-height: 36px;
  border: 1px solid #dbc5b1;
  border-radius: 20px;
  background: #f7eee3;
  color: #634733;
  font-size: 12px;
  line-height: 34px;
}
.design-hand-option.selected { border-color: #6e4935; background: #6e4935; color: #fff6ed; }
.design-fingers { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 5px; margin-top: 12px; }
.design-finger {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
  color: #674b39;
  font-size: 11px;
}
.design-nail { width: 31px; height: 62px; }
.upload-card {
  position: relative;
  height: 174px;
  overflow: hidden;
  border: 1px dashed rgba(91, 68, 53, 0.3);
  border-radius: 22px;
  background: rgba(255, 251, 244, 0.6);
}
.upload-card.filled { border-style: solid; border-color: rgba(91, 68, 53, 0.14); }
.upload-preview { position: absolute; inset: 0; width: 100%; height: 100%; }
.upload-empty { height: 100%; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px; color: #9e8773; }
.upload-plus { width: 38px; height: 38px; border: 1px solid rgba(158, 135, 115, 0.4); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 20px; }
.upload-label { font-size: 12px; letter-spacing: 0.08em; }
.upload-number { position: absolute; top: 12px; left: 14px; font-family: Georgia, serif; font-size: 11px; letter-spacing: 0.1em; color: rgba(255, 250, 241, 0.9); z-index: 1; }
.upload-overlay {
  position: absolute;
  right: 0;
  bottom: 0;
  left: 0;
  z-index: 1;
  display: flex;
  flex-direction: column;
  gap: 3px;
  padding: 26px 13px 12px;
  background: linear-gradient(180deg, transparent, rgba(30, 22, 17, 0.62));
  color: #fffaf1;
}
.upload-title { font-size: 13px; letter-spacing: 0.04em; }
.upload-note { font-size: 9px; color: rgba(255, 250, 241, 0.7); }
.upload-card:not(.filled) .upload-overlay {
  background: linear-gradient(180deg, transparent, rgba(248, 241, 231, 0.96) 58%);
  color: #5d493b;
}
.upload-card:not(.filled) .upload-note { color: #a38a73; }
.upload-card:not(.filled) .upload-number { color: #b5a08f; }
.wear-tips { display: flex; gap: 8px; align-items: flex-start; margin: 12px 2px 0; font-size: 10px; line-height: 1.65; color: #927b69; }
.tip-dot { flex: none; width: 4px; height: 4px; margin-top: 6px; border-radius: 50%; background: #b09072; }
.prompt-card { margin-top: 18px; padding: 14px 15px; border: 1px solid rgba(91, 68, 53, 0.12); border-radius: 18px; background: rgba(255, 251, 244, 0.6); }
.prompt-label { display: block; font-size: 11px; color: #5c493d; }
.prompt-optional { margin-left: 5px; color: #b5a08f; }
.prompt-input { width: 100%; min-height: 36px; margin-top: 7px; font-size: 12px; line-height: 1.7; color: #35271f; }
.prompt-placeholder { color: #b6a493; }
.job-card { margin-top: 16px; padding: 15px 16px; border-radius: 18px; background: rgba(255, 251, 244, 0.72); border: 1px solid rgba(176, 144, 114, 0.18); }
.job-card.failed { background: rgba(124, 61, 51, 0.06); border-color: rgba(124, 61, 51, 0.18); }
.job-card.succeeded { background: rgba(141, 153, 130, 0.08); border-color: rgba(141, 153, 130, 0.22); }
.job-top { display: flex; align-items: center; gap: 8px; }
.job-status-dot { width: 6px; height: 6px; border-radius: 50%; background: #b09072; }
.job-card.failed .job-status-dot { background: #a65b4d; }
.job-card.succeeded .job-status-dot { background: #7f8f73; }
.job-status { font-size: 12px; letter-spacing: 0.04em; }
.job-time { margin-left: auto; font-family: Georgia, serif; font-size: 12px; color: #9d8672; }
.job-track { height: 2px; margin-top: 12px; overflow: hidden; background: rgba(91, 68, 53, 0.1); }
.job-track-fill { width: 42%; height: 100%; background: linear-gradient(90deg, #c6a57d, #8d9982); animation: job-progress 2.4s ease-in-out infinite; }
.job-note, .job-error { display: block; margin-top: 11px; font-size: 11px; line-height: 1.65; color: #887361; }
.job-error { color: #964e41; }
.result-card { margin-top: 18px; overflow: hidden; border-radius: 26px; background: #ece2d4; }
.result-image { display: block; width: 100%; }
.result-caption { display: flex; flex-direction: column; gap: 4px; padding: 14px 16px 16px; background: #fffaf2; }
.result-kicker { font-size: 8px; letter-spacing: 0.22em; color: #b09072; }
.result-note { font-size: 10px; color: #9b8674; }
.result-actions { display: grid; grid-template-columns: 1fr 1fr; gap: 9px; margin-top: 14px; }
.result-feedback { margin: 8px auto 0; padding: 0 12px; color: #735647; background: transparent; border: 0; font-size: 13px; }
.result-feedback::after { border: 0; }
.action-secondary, .action-primary { height: 46px; border-radius: 999px; font-size: 11px; line-height: 46px; }
.action-secondary { border: 1px solid rgba(91, 68, 53, 0.2); background: transparent; color: #4e3d31; }
.action-primary { background: #241b16; color: #fffaf1; }
.generate-button {
  width: 100%;
  height: 64px;
  margin-top: 18px;
  padding: 0 20px;
  border-radius: 22px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  text-align: left;
  background: #241b16;
  color: #fffaf1;
}
.generate-button[disabled] { opacity: 0.4; }
.generate-button.ghost { justify-content: center; height: 50px; background: transparent; border: 1px solid rgba(91, 68, 53, 0.24); color: #4e3d31; font-size: 12px; }
.generate-copy { display: flex; flex-direction: column; gap: 4px; }
.generate-title { font-family: 'Noto Serif SC', serif; font-size: 17px; letter-spacing: 0.05em; }
.generate-note { font-size: 9px; letter-spacing: 0.06em; color: rgba(255, 250, 241, 0.55); }
.generate-arrow { font-size: 22px; color: #c6a57d; }
.privacy-note { padding: 18px 2px 0; font-size: 9px; line-height: 1.7; color: #b09c8b; }
@keyframes job-progress {
  0% { transform: translateX(-110%); }
  50% { transform: translateX(90%); }
  100% { transform: translateX(220%); }
}

.nav-back,
.nav-spacer {
  width: 44px;
}

.nav-back {
  height: 44px;
}

.wear-desc {
  font-size: 14px;
  line-height: 1.65;
}

.upload-grid {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.upload-note,
.wear-tips,
.privacy-note {
  font-size: 12px;
}

.wear-tips,
.privacy-note,
.result-note {
  color: var(--app-muted, #735b48);
}

.prompt-input {
  font-size: 16px;
}

@media (max-width: 360px) {
  .ai-wear-body {
    padding-inline: 14px;
  }

  .wear-title {
    font-size: 25px;
  }
}

/* #ifdef H5 */
@media (min-width: 900px) {
  .ai-wear-body {
    width: 100%;
    max-width: 720px;
    margin-inline: auto;
  }

  .upload-card {
    height: clamp(174px, 24vh, 230px);
  }
}
/* #endif */
</style>
