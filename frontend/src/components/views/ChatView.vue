<template>
  <view class="chat-overlay" @tap="app.closeChat">
    <view class="chat-page" @tap.stop>
      <view class="chat-topbar">
        <button class="chat-back ui-icon-button" aria-label="返回" hover-class="none" @tap="app.closeChat">←</button>
        <view class="chat-head">
          <text class="chat-name">{{ s.chatPeer?.name || '对话' }}</text>
          <text class="chat-handle">{{ s.chatPeer?.handle || '' }}</text>
        </view>
        <view class="chat-back chat-ghost" aria-hidden="true"></view>
      </view>

      <scroll-view
        scroll-y
        class="chat-scroll"
        :scroll-into-view="scrollTarget"
        :scroll-with-animation="true"
        :show-scrollbar="false"
      >
        <view class="chat-body">
          <view v-if="!s.chatMessages.length && !s.chatLoading" class="chat-empty">
            <text>还没有消息，打个招呼吧</text>
          </view>

          <view
            v-for="message in s.chatMessages"
            :id="`msg-${message.id}`"
            :key="message.id"
            class="chat-row"
            :class="{ mine: message.mine }"
          >
            <view class="chat-bubble" :class="{ mine: message.mine }">
              <template v-if="message.kind === 'post' && message.post">
                <view class="chat-post" @tap="app.openPost(String(message.post.id))">
                  <image
                    v-if="message.post.images.length"
                    class="chat-post-image"
                    :src="message.post.images[0]"
                    mode="aspectFill"
                  />
                  <view v-else class="chat-post-placeholder"></view>
                  <view class="chat-post-copy">
                    <text class="chat-post-kicker">作品</text>
                    <text class="chat-post-title">{{ message.post.title }}</text>
                  </view>
                </view>
              </template>
              <template v-else>
                <text class="chat-text">{{ message.content }}</text>
              </template>
            </view>
            <text class="chat-time">{{ clock(message.createdAt) }}</text>
          </view>
        </view>
      </scroll-view>

      <view class="chat-input-bar">
        <view class="chat-work-button" @tap="togglePicker">作品</view>
        <input
          v-model="draft"
          class="chat-input"
          type="text"
          confirm-type="send"
          placeholder="说点什么…"
          placeholder-class="chat-placeholder"
          @confirm="send"
        />
        <view class="chat-send" :class="{ disabled: !draft.trim() }" @tap="send">发送</view>
      </view>

      <view v-if="pickerOpen" class="chat-picker" @tap.stop>
        <view class="chat-picker-head">
          <text class="chat-picker-title">发送我的作品</text>
          <text class="chat-picker-close" @tap="pickerOpen = false">×</text>
        </view>
        <scroll-view scroll-y class="chat-picker-scroll" :show-scrollbar="false">
          <view v-if="!myPosts.length" class="chat-picker-empty">
            <text>还没有已发布的作品</text>
          </view>
          <view
            v-for="post in myPosts"
            :key="post.id"
            class="chat-picker-item"
            @tap="sendPost(post.id)"
          >
            <image v-if="coverOf(post)" class="chat-picker-image" :src="coverOf(post)" mode="aspectFill" />
            <view v-else class="chat-picker-image chat-picker-image-empty"></view>
            <view class="chat-picker-copy">
              <text class="chat-picker-name">{{ post.title }}</text>
              <text class="chat-picker-meta">{{ post.tags.join(' · ') || '我的作品' }}</text>
            </view>
            <text class="chat-picker-arrow">›</text>
          </view>
        </scroll-view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue'
import { useAppStore } from '../../composables/useAppStore'
import type { CommunityPost } from '../../types'

const app = useAppStore()
const s = app.state
const draft = ref('')
const pickerOpen = ref(false)
const scrollTarget = ref('')
let timer: ReturnType<typeof setInterval> | null = null

const myPosts = computed(() =>
  app.allPosts.value.filter(
    (post) => post.author.userId === s.myUserId || post.author.id === app.user.id,
  ),
)

function coverOf(post: CommunityPost): string {
  return post.images?.[0] || post.coverUrl || ''
}

function clock(iso: string): string {
  if (!iso) return ''
  const date = new Date(iso)
  if (Number.isNaN(date.getTime())) return ''
  return `${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
}

function scrollToBottom() {
  const last = s.chatMessages[s.chatMessages.length - 1]
  if (!last) return
  scrollTarget.value = `msg-${last.id}`
}

async function send() {
  const content = draft.value.trim()
  if (!content) return
  draft.value = ''
  await app.sendMessage({ content, kind: 'text' })
  await nextTick()
  scrollToBottom()
}

async function sendPost(postId: string) {
  pickerOpen.value = false
  await app.sendMessage({ kind: 'post', postId: Number(postId) })
  await nextTick()
  scrollToBottom()
}

function togglePicker() {
  pickerOpen.value = !pickerOpen.value
}

watch(
  () => s.chatMessages.length,
  async () => {
    await nextTick()
    scrollToBottom()
  },
)

onMounted(async () => {
  await nextTick()
  scrollToBottom()
  timer = setInterval(() => {
    app.pollChat()
  }, 4000)
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
  timer = null
})
</script>

<style scoped>
.chat-overlay {
  position: absolute;
  inset: 0;
  z-index: 100;
  background: rgba(28, 20, 15, 0.3);
  display: flex;
  flex-direction: row;
  align-items: flex-end;
}

.chat-page {
  position: relative;
  width: 100%;
  height: 100%;
  border-radius: 0;
  background: #f7efe4;
  display: flex;
  flex-direction: column;
  animation: chat-up 220ms cubic-bezier(0.2, 0.8, 0.2, 1);
}

@keyframes chat-up {
  from {
    transform: translateY(26px);
    opacity: 0.6;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.chat-topbar {
  flex: none;
  height: calc(50px + env(safe-area-inset-top));
  padding: env(safe-area-inset-top) 14px 0;
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid rgba(109, 81, 57, 0.09);
}

.chat-back {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  border: 1px solid rgba(104, 76, 53, 0.16);
  background: rgba(255, 250, 243, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: Georgia, serif;
  font-size: 14px;
  color: #6f543f;
}

.chat-ghost {
  opacity: 0;
}

.chat-head {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}

.chat-name {
  font-family: 'Noto Serif SC', 'Songti SC', serif;
  font-size: 12px;
  color: #35261d;
}

.chat-handle {
  font-family: 'Manrope', 'Noto Sans SC', sans-serif;
  font-size: 6px;
  color: #a78d75;
}

.chat-scroll {
  flex: 1;
  min-height: 0;
}

.chat-body {
  padding: 16px 14px 10px;
  display: flex;
  flex-direction: column;
  gap: 11px;
}

.chat-empty {
  margin-top: 40px;
  display: flex;
  justify-content: center;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 8px;
  color: #ad9380;
}

.chat-row {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 3px;
}

.chat-row.mine {
  align-items: flex-end;
}

.chat-bubble {
  max-width: 76%;
  padding: 9px 12px;
  border-radius: 14px 14px 14px 4px;
  background: rgba(255, 251, 245, 0.95);
  border: 1px solid rgba(109, 81, 57, 0.09);
}

.chat-bubble.mine {
  border-radius: 14px 14px 4px 14px;
  background: #2e231c;
  border-color: #2e231c;
}

.chat-text {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 9px;
  line-height: 1.65;
  color: #4a3728;
  word-break: break-word;
}

.chat-bubble.mine .chat-text {
  color: #f6e8d8;
}

.chat-time {
  font-family: 'Manrope', 'Noto Sans SC', sans-serif;
  font-size: 5.6px;
  color: #b39b86;
}

.chat-post {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 8px;
  min-width: 150px;
}

.chat-post-image {
  width: 42px;
  height: 52px;
  border-radius: 7px;
  flex: none;
}

.chat-post-placeholder {
  width: 42px;
  height: 52px;
  border-radius: 7px;
  flex: none;
  background: rgba(226, 210, 192, 0.8);
}

.chat-post-copy {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.chat-post-kicker {
  font-family: 'Manrope', sans-serif;
  font-size: 5.5px;
  letter-spacing: 1px;
  color: #b08a63;
}

.chat-post-title {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 8.5px;
  color: #4a3728;
}

.chat-bubble.mine .chat-post-title {
  color: #f3e3d1;
}

.chat-bubble.mine .chat-post-kicker {
  color: #c9a479;
}

.chat-input-bar {
  flex: none;
  padding: 9px 12px calc(10px + env(safe-area-inset-bottom));
  border-top: 1px solid rgba(109, 81, 57, 0.1);
  background: #faf4ea;
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 7px;
}

.chat-work-button {
  flex: none;
  height: 32px;
  padding: 0 10px;
  border-radius: 16px;
  border: 1px solid rgba(107, 78, 55, 0.24);
  display: flex;
  align-items: center;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 7.5px;
  color: #7a5f48;
}

.chat-input {
  flex: 1;
  height: 34px;
  padding: 0 12px;
  border-radius: 17px;
  background: rgba(255, 251, 244, 0.95);
  border: 1px solid rgba(107, 78, 55, 0.14);
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 9px;
  color: #4a3728;
}

.chat-placeholder {
  color: #b59e89;
  font-size: 8.5px;
}

.chat-send {
  flex: none;
  height: 34px;
  padding: 0 13px;
  border-radius: 17px;
  background: #2b211b;
  color: #f8ecde;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 8px;
  display: flex;
  align-items: center;
}

.chat-send.disabled {
  opacity: 0.45;
}

.chat-picker {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  max-height: 56%;
  padding: 12px 16px calc(14px + env(safe-area-inset-bottom));
  border-radius: 22px 22px 0 0;
  background: #fdf8f0;
  border-top: 1px solid rgba(107, 78, 55, 0.12);
  display: flex;
  flex-direction: column;
  animation: picker-up 180ms ease;
}

@keyframes picker-up {
  from {
    transform: translateY(18px);
    opacity: 0.6;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.chat-picker-head {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.chat-picker-title {
  font-family: 'Noto Serif SC', 'Songti SC', serif;
  font-size: 12px;
  color: #3a2a20;
}

.chat-picker-close {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  border: 1px solid rgba(104, 76, 53, 0.16);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  color: #8c715a;
}

.chat-picker-scroll {
  max-height: 240px;
}

.chat-picker-item {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 10px;
  padding: 8px 0;
  border-bottom: 1px solid rgba(109, 81, 57, 0.08);
}

.chat-picker-image {
  width: 40px;
  height: 48px;
  border-radius: 7px;
  flex: none;
}

.chat-picker-image-empty {
  background: rgba(230, 216, 199, 0.8);
}

.chat-picker-copy {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.chat-picker-name {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 9px;
  color: #433023;
}

.chat-picker-meta {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 6.5px;
  color: #a78f79;
}

.chat-picker-arrow {
  font-family: Georgia, serif;
  font-size: 17px;
  color: #b19a84;
}

.chat-picker-empty {
  padding: 26px 0;
  text-align: center;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 8px;
  color: #a78f79;
}

.chat-back {
  width: 44px;
  height: 44px;
}

.chat-scroll {
  height: 0;
}

.chat-text {
  font-size: 14px;
  line-height: 1.6;
  overflow-wrap: anywhere;
}

.chat-time,
.chat-handle {
  font-size: 11px;
  color: var(--app-muted, #735b48);
}

.chat-empty,
.chat-send,
.chat-work-button {
  font-size: 12px;
}

.chat-input {
  min-width: 0;
  height: 44px;
  font-size: 16px;
}

.chat-work-button,
.chat-send,
.chat-picker-close {
  min-height: 44px;
}

.chat-work-button,
.chat-picker-close {
  min-width: 44px;
}

.chat-send {
  padding-inline: 10px;
  white-space: nowrap;
}

/* #ifdef H5 */
@media (min-width: 900px) {
  .chat-body,
  .chat-input-bar {
    width: 100%;
    max-width: 760px;
    margin-inline: auto;
  }
}
/* #endif */
</style>
