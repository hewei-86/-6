<template>
  <view class="author-overlay" @tap="app.closeAuthor">
    <view class="author-page" @tap.stop>
      <view class="author-topbar">
        <button class="author-back ui-icon-button" aria-label="返回" hover-class="none" @tap="app.closeAuthor">←</button>
        <text class="author-topbar-title">作者主页</text>
        <view class="author-back author-back-ghost" aria-hidden="true"></view>
      </view>

      <scroll-view scroll-y class="author-scroll" :show-scrollbar="false">
        <view v-if="s.authorLoading" class="author-loading">
          <text>正在加载作者…</text>
        </view>

        <template v-else-if="profile">
          <view class="author-hero">
            <view class="author-avatar" :style="{ background: profile.tone }">
              <image v-if="profile.avatarUrl" class="author-avatar-image" :src="profile.avatarUrl" mode="aspectFill" />
              <text v-else>{{ profile.initial }}</text>
            </view>
            <view class="author-copy">
              <text class="author-name">{{ profile.name }}</text>
              <text class="author-handle">{{ profile.handle }}</text>
            </view>
            <view v-if="profile.isSelf" class="author-self-chip">我</view>
          </view>

          <text class="author-bio">{{ profile.bio || '还没有填写简介' }}</text>

          <view class="author-stats">
            <view class="author-stat">
              <text class="author-stat-number">{{ profile.postCount }}</text>
              <text class="author-stat-label">作品</text>
            </view>
            <view class="author-stat-divider"></view>
            <view class="author-stat">
              <text class="author-stat-number">{{ profile.followingCount }}</text>
              <text class="author-stat-label">关注</text>
            </view>
            <view class="author-stat-divider"></view>
            <view class="author-stat">
              <text class="author-stat-number">{{ profile.followerCount }}</text>
              <text class="author-stat-label">粉丝</text>
            </view>
          </view>

          <view v-if="!profile.isSelf" class="author-actions">
            <view
              class="author-action dark"
              :class="{ followed: profile.isFollowing }"
              @tap="app.toggleFollow(profile.userId)"
            >
              {{ profile.isFollowing ? '已关注' : '关注' }}
            </view>
            <view class="author-action light" @tap="app.openChat(profile.userId)">私信</view>
          </view>

          <view class="author-section-head">
            <text class="author-section-title">TA 的作品</text>
            <text class="author-section-count">{{ profile.posts.length }} 套</text>
          </view>

          <view v-if="profile.posts.length" class="author-grid">
            <view
              v-for="post in profile.posts"
              :key="post.id"
              class="author-post"
              @tap="app.openPost(post.id)"
            >
              <image
                v-if="coverOf(post)"
                class="author-post-image"
                :src="coverOf(post)"
                mode="aspectFill"
              />
              <LookArtwork v-else :look="post.look" variant="card" />
              <view v-if="(post.images?.length || 0) > 1" class="author-post-count">
                {{ post.images?.length }}
              </view>
              <view class="author-post-caption">
                <text class="author-post-title">{{ post.title }}</text>
              </view>
            </view>
          </view>
          <view v-else class="author-empty">
            <text>TA 还没有公开发布作品</text>
          </view>
        </template>

        <view v-else class="author-loading">
          <text>没有找到这个作者</text>
        </view>
      </scroll-view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import LookArtwork from '../LookArtwork.vue'
import { useAppStore } from '../../composables/useAppStore'
import type { CommunityPost } from '../../types'

const app = useAppStore()
const s = app.state
const profile = computed(() => s.authorProfile)

function coverOf(post: CommunityPost): string {
  return post.images?.[0] || post.coverUrl || ''
}
</script>

<style scoped>
.author-overlay {
  position: absolute;
  inset: 0;
  z-index: 96;
  background: rgba(28, 20, 15, 0.32);
  display: flex;
  flex-direction: row;
  align-items: flex-end;
  animation: fade-in 160ms ease;
}

.author-page {
  width: 100%;
  height: 100%;
  border-radius: 0;
  background: #f8f1e7;
  display: flex;
  flex-direction: column;
  animation: author-up 220ms cubic-bezier(0.2, 0.8, 0.2, 1);
}

@keyframes author-up {
  from {
    transform: translateY(24px);
    opacity: 0.6;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.author-topbar {
  flex: none;
  height: calc(48px + env(safe-area-inset-top));
  padding: env(safe-area-inset-top) 16px 0;
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
}

.author-back {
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

.author-back-ghost {
  opacity: 0;
}

.author-topbar-title {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 9px;
  letter-spacing: 1px;
  color: #6d5340;
}

.author-scroll {
  flex: 1;
  min-height: 0;
}

.author-hero {
  padding: 6px 18px 0;
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 12px;
}

.author-avatar {
  overflow: hidden;
  width: 58px;
  height: 58px;
  border-radius: 50%;
  flex: none;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #f8ebdb;
  font-family: 'Noto Serif SC', 'Songti SC', serif;
  font-size: 22px;
  border: 1px solid rgba(255, 245, 231, 0.3);
}

.author-avatar-image {
  width: 100%;
  height: 100%;
}

.author-copy {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.author-name {
  font-family: 'Noto Serif SC', 'Songti SC', serif;
  font-size: 19px;
  letter-spacing: 0.8px;
  color: #35261d;
}

.author-handle {
  font-family: 'Manrope', 'Noto Sans SC', sans-serif;
  font-size: 7.5px;
  color: #a78d75;
}

.author-self-chip {
  height: 20px;
  padding: 0 9px;
  border-radius: 10px;
  background: rgba(226, 210, 190, 0.6);
  color: #8a6a4b;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 7px;
  display: flex;
  align-items: center;
}

.author-bio {
  display: block;
  padding: 13px 18px 0;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 9px;
  line-height: 1.75;
  color: #7c6551;
}

.author-stats {
  margin: 15px 18px 0;
  padding-top: 13px;
  border-top: 1px solid rgba(109, 81, 57, 0.12);
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 22px;
}

.author-stat {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.author-stat-number {
  font-family: 'Manrope', 'Cormorant Garamond', Georgia, serif;
  font-size: 21px;
  font-weight: 500;
  line-height: 1;
  color: #3c2b20;
}

.author-stat-label {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 6.5px;
  color: #a08a74;
}

.author-stat-divider {
  width: 1px;
  height: 18px;
  background: rgba(109, 81, 57, 0.12);
}

.author-actions {
  margin: 16px 18px 0;
  display: flex;
  flex-direction: row;
  gap: 8px;
}

.author-action {
  flex: 1;
  height: 37px;
  border-radius: 19px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 8.5px;
  letter-spacing: 0.5px;
}

.author-action.dark {
  background: #2b211b;
  color: #f8ecde;
}

.author-action.dark.followed {
  background: rgba(233, 220, 205, 0.8);
  color: #7a5f48;
}

.author-action.light {
  flex: 0 0 108px;
  border: 1px solid rgba(107, 78, 55, 0.24);
  background: rgba(255, 250, 243, 0.6);
  color: #6c523d;
}

.author-section-head {
  margin: 22px 18px 0;
  display: flex;
  flex-direction: row;
  align-items: flex-end;
  justify-content: space-between;
}

.author-section-title {
  font-family: 'Noto Serif SC', 'Songti SC', serif;
  font-size: 14px;
  letter-spacing: 0.6px;
  color: #3a2a20;
}

.author-section-count {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 7px;
  color: #a78f79;
}

.author-grid {
  padding: 11px 18px 26px;
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 9px;
}

.author-post {
  position: relative;
  height: 152px;
  border-radius: 15px;
  overflow: hidden;
  background: rgba(236, 224, 210, 0.7);
}

.author-post-image {
  width: 100%;
  height: 100%;
}

.author-post-count {
  position: absolute;
  right: 7px;
  top: 7px;
  min-width: 18px;
  height: 16px;
  padding: 0 4px;
  border-radius: 8px;
  background: rgba(43, 33, 27, 0.55);
  color: #f7eadc;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 6.5px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.author-post-caption {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  padding: 22px 10px 9px;
  background: linear-gradient(to top, rgba(32, 22, 16, 0.72), rgba(32, 22, 16, 0.28) 55%, transparent);
}

.author-post-title {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 10px;
  line-height: 1.35;
  color: #fdf6ec;
  text-shadow: 0 1px 2px rgba(28, 18, 12, 0.45);
}

.author-empty,
.author-loading {
  padding: 60px 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 8px;
  color: #a58d77;
}

.author-back {
  width: 44px;
  height: 44px;
}

.author-scroll {
  height: 0;
}

.author-bio {
  color: var(--app-muted, #735b48);
  font-size: 14px;
  line-height: 1.65;
  overflow-wrap: anywhere;
}

.author-action {
  min-height: 44px;
}

.author-post-title {
  font-size: 14px;
}

/* #ifdef H5 */
@media (min-width: 900px) {
  .author-scroll {
    width: 100%;
    max-width: 800px;
    margin-inline: auto;
  }
}
/* #endif */
</style>
