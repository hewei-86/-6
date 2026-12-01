<template>
  <view class="profile-frame">
  <scroll-view scroll-y class="screen-scroll profile-scroll" :show-scrollbar="false">
    <view class="profile-page">
      <view class="profile-topbar">
        <view>
          <text class="profile-kicker">MY NAIL ARCHIVE</text>
          <text class="profile-heading">我的</text>
        </view>
        <button class="topbar-action" @tap="settings = 'menu'">设置</button>
      </view>

      <view class="profile-card">
        <view class="profile-card-orb orb-one"></view>
        <view class="profile-card-orb orb-two"></view>
        <view class="profile-card-top">
          <view class="large-avatar">
            <image v-if="app.user.avatarUrl" :src="app.user.avatarUrl" mode="aspectFill" />
            <text v-else>{{ app.user.initial }}</text>
          </view>
          <view class="profile-identity">
            <view class="name-row">
              <text class="profile-name">{{ app.user.name }}</text>
            </view>
            <text class="profile-handle">{{ app.user.handle }}</text>
          </view>
          <button class="edit-button" @tap="settings = 'edit'">编辑资料</button>
        </view>
        <text v-if="app.user.bio" class="profile-bio">{{ app.user.bio }}</text>
        <view class="profile-stats">
          <view class="stat-item">
            <text class="stat-number">{{ savedLooks.length }}</text>
            <text class="stat-label">作品</text>
          </view>
          <view class="stat-divider"></view>
          <view class="stat-item">
            <text class="stat-number">{{ s.myFollowingCount }}</text>
            <text class="stat-label">关注</text>
          </view>
          <view class="stat-divider"></view>
          <view class="stat-item">
            <text class="stat-number">{{ s.myFollowerCount }}</text>
            <text class="stat-label">粉丝</text>
          </view>
        </view>
      </view>

      <button class="membership-entry" @tap="app.openMembership">
        <view class="membership-entry-copy">
          <text>会员中心</text>
          <text class="membership-entry-note">AI 试戴额度与订单</text>
        </view>
        <text class="about-arrow" aria-hidden="true">›</text>
      </button>

      <view class="profile-tabs">
        <button v-for="item in sections" :key="item.id" class="profile-tab"
          :class="{ selected: section === item.id }" :aria-pressed="section === item.id"
          @tap="section = item.id">{{ item.label }}</button>
      </view>

      <view v-if="section === 'works'" class="section-block">
        <view class="section-head">
          <view class="section-heading-copy">
            <text class="section-title">我的作品</text>
          </view>
          <view class="section-action" @tap="app.setTab('studio')">
            <text>继续创作</text>
            <text class="section-arrow">→</text>
          </view>
        </view>

        <view class="works-toolbar">
          <view class="work-filters">
            <button v-for="option in filters" :key="option.id" class="work-filter"
              :class="{ selected: filter === option.id }" :aria-pressed="filter === option.id"
              @tap="filter = option.id">{{ option.label }}</button>
          </view>
          <button class="sync-action" :disabled="s.lookListStatus === 'loading'" @tap="app.loadSavedLooks">
            {{ s.lookListStatus === 'loading' ? '同步中…' : s.lookListStatus === 'error' ? '重试同步' : '同步' }}
          </button>
        </view>
        <text v-if="s.lookListStatus === 'error'" class="works-hint">云端作品暂时无法加载，已保留本机作品。</text>
        <text v-else-if="!visibleLooks.length" class="works-hint">{{ filter === 'published' ? '还没有已发布作品。' : '还没有可查看的作品。' }}</text>
        <view class="looks-grid">
          <view v-for="look in visibleLooks" :key="look.id" class="saved-look">
            <view class="saved-cover" @tap="lookStatus(look) === 'published' ? viewPublished(look) : app.continueEditing(look.id)">
              <image v-if="look.coverUrl" class="saved-cover-image" :src="look.coverUrl" mode="aspectFill" />
              <LookArtwork v-else :look="look" variant="card" />
              <view class="status-badge" :class="lookStatus(look) === 'published' ? 'badge-published' : 'badge-draft'">
                {{ lookStatus(look) === 'published' ? '已发布' : '设计稿' }}
              </view>
              <button class="saved-remove" :disabled="Boolean(s.deletingLookId)" @tap.stop="confirmRemoveLook(look)">
                {{ s.deletingLookId === look.id ? '删除中…' : s.failedLookDeletes.includes(look.id) ? '重试删除' : '删除' }}
              </button>
            </view>
            <view class="saved-meta">
              <text class="saved-name">{{ look.name }}</text>
              <text class="saved-sub">{{ SHAPE_META[look.shape].label }}甲 · {{ subtitleOf(look) }}</text>
              <text v-if="s.pendingLookIds.includes(look.id)" class="sync-label">待同步</text>
            </view>
            <view class="saved-actions">
              <view class="saved-action ghost" @tap.stop="app.continueEditing(look.id)">继续创作</view>
              <view
                v-if="lookStatus(look) === 'draft'"
                class="saved-action solid"
                @tap.stop="app.openPublish(look.id)"
              >
                发布
              </view>
              <view v-else class="saved-action solid" @tap.stop="viewPublished(look)">查看</view>
            </view>
          </view>
          <view v-if="filter !== 'published'" class="saved-look create-look" @tap="app.setTab('studio')">
            <view class="create-look-inner">
              <view class="create-plus">＋</view>
              <text class="create-label">新的十指</text>
              <text class="create-sub">从一块空白开始</text>
            </view>
          </view>
        </view>
      </view>

      <view v-else-if="section === 'drafts'" class="section-block">
        <view class="section-head">
          <view class="section-heading-copy">
            <text class="section-title">发布草稿</text>
          </view>
          <text class="section-count">{{ draftCountLabel }}</text>
        </view>

        <scroll-view v-if="publishDrafts.length" scroll-x class="drafts-scroll" :show-scrollbar="false">
          <view class="drafts-row">
            <view v-for="draft in publishDrafts" :key="draft.id" class="draft-card">
              <view class="draft-cover" @tap="app.openPublishDraft(draft.id)">
                <image
                  v-if="draft.images[0]"
                  class="draft-cover-image"
                  :src="draft.images[0]"
                  mode="aspectFill"
                />
                <view v-else class="draft-cover-empty">
                  <text class="draft-cover-glyph">✦</text>
                </view>
                <view v-if="draft.images.length" class="draft-count">{{ draft.images.length }} 图</view>
                <view v-if="draft.source === 'ai-tryon'" class="draft-source">AI</view>
                <view v-if="draft.pendingSync" class="draft-source draft-pending">本机</view>
              </view>
              <text class="draft-title" @tap="app.openPublishDraft(draft.id)">
                {{ draft.title || '未命名草稿' }}
              </text>
              <text class="draft-meta">{{ draftMeta(draft) }}</text>
              <view class="draft-actions">
                <view class="draft-action ghost" @tap.stop="app.openPublishDraft(draft.id)">编辑</view>
                <view class="draft-action solid" @tap.stop="publishDraftNow(draft.id)">发布</view>
                <view class="draft-remove" @tap.stop="confirmRemoveDraft(draft.id, draft.title)">×</view>
              </view>
            </view>
          </view>
        </scroll-view>

        <view v-else class="draft-empty" @tap="app.setTab('studio')">
          <view class="draft-empty-mark">✎</view>
          <view class="draft-empty-copy">
            <text class="draft-empty-title">草稿箱是空的</text>
            <text class="draft-empty-sub">发布页填一半可以先存下来，AI 上手图也能一键存进来</text>
          </view>
          <text class="draft-empty-arrow">→</text>
        </view>
      </view>

      <view v-else class="section-block">
        <view class="section-head">
          <view class="section-heading-copy">
            <text class="section-title">收藏的灵感</text>
          </view>
          <text class="section-count">{{ favoritePosts.length }} 套</text>
        </view>
        <scroll-view v-if="favoritePosts.length" scroll-x class="favorites-scroll" :show-scrollbar="false">
          <view class="favorites-row">
            <view
              v-for="post in favoritePosts"
              :key="post.id"
              class="favorite-card"
              @tap="app.openPost(post.id)"
            >
              <view class="favorite-art">
                <image
                  v-if="post.images?.[0] || post.coverUrl"
                  class="favorite-photo"
                  :src="post.images?.[0] || post.coverUrl"
                  mode="aspectFill"
                  lazy-load
                />
                <text v-else class="favorite-no-photo">原帖无照片</text>
              </view>
              <text class="favorite-title">{{ post.title }}</text>
              <text v-if="post.caption" class="favorite-caption">{{ post.caption }}</text>
            </view>
          </view>
        </scroll-view>
        <view v-else class="empty-favorites" @tap="app.setTab('community')">
          <text>还没有收藏，去社区逛逛</text>
          <text class="empty-arrow">→</text>
        </view>
      </view>

      <button class="about-entry" @tap="openAbout">
        <text>关于甲语</text>
        <text class="about-arrow" aria-hidden="true">›</text>
      </button>
    </view>
  </scroll-view>
  <ProfileSettingsSheet v-if="settings" :initial-panel="settings" @close="settings = null" />
  </view>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import LookArtwork from '../LookArtwork.vue'
import ProfileSettingsSheet from './ProfileSettingsSheet.vue'
import { lookStatus, useAppStore } from '../../composables/useAppStore'
import { SHAPE_META } from '../../data/catalog'
import type { Look, PublishDraft } from '../../types'

const app = useAppStore()
const s = app.state

const savedLooks = computed(() => s.savedLooks)
const favoritePosts = computed(() =>
  s.favoritePostIds
    .map((id) => app.getPost(id))
    .filter((post): post is NonNullable<typeof post> => Boolean(post)),
)
const settings = ref<'menu' | 'edit' | null>(null)
const section = ref<'works' | 'drafts' | 'favorites'>('works')
const sections = [
  { id: 'works', label: '我的作品' },
  { id: 'drafts', label: '发布草稿' },
  { id: 'favorites', label: '收藏' },
] as const
const filter = ref<'all' | 'draft' | 'published'>('all')
const filters = [
  { id: 'all', label: '全部' },
  { id: 'draft', label: '设计稿' },
  { id: 'published', label: '已发布' },
] as const
const visibleLooks = computed(() =>
  filter.value === 'all' ? savedLooks.value : savedLooks.value.filter((look) => lookStatus(look) === filter.value),
)

const publishDrafts = computed(() => s.publishDrafts)
const draftCountLabel = computed(() =>
  publishDrafts.value.length ? `${publishDrafts.value.length} 份` : '空',
)

function openAbout() {
  uni.navigateTo({ url: '/pages/about/index' })
}

function draftMeta(draft: PublishDraft): string {
  const time = relativeDraftTime(draft.updatedAt)
  const link = draft.lookId ? savedLooks.value.find((item) => item.id === draft.lookId)?.name : ''
  if (link) return `${link} · ${time}`
  if (draft.source === 'ai-tryon') return `AI 生成图 · ${time}`
  return draft.images.length ? `只发图片 · ${time}` : `待补图片 · ${time}`
}

function relativeDraftTime(iso: string): string {
  const diff = Date.now() - new Date(iso).getTime()
  if (Number.isNaN(diff) || diff < 60_000) return '刚刚'
  if (diff < 3_600_000) return `${Math.floor(diff / 60_000)} 分钟前`
  if (diff < 86_400_000) return `${Math.floor(diff / 3_600_000)} 小时前`
  return `${Math.floor(diff / 86_400_000)} 天前`
}

function publishDraftNow(draftId: string) {
  const draft = publishDrafts.value.find((item) => item.id === draftId)
  if (!draft) return
  if (!draft.images.length) {
    app.showToast('草稿还没有图片，先补一张再发布')
    app.openPublishDraft(draftId)
    return
  }
  if (!draft.title.trim()) {
    app.showToast('先给草稿起个标题')
    app.openPublishDraft(draftId)
    return
  }
  uni.showModal({
    title: '发布这份草稿？',
    content: `「${draft.title}」会立即出现在社区。`,
    confirmText: '发布',
    cancelText: '再改改',
    success: (result) => {
      if (result.confirm) void app.publishDraft(draftId)
      else app.openPublishDraft(draftId)
    },
  })
}

function confirmRemoveDraft(draftId: string, title: string) {
  uni.showModal({
    title: '删除草稿？',
    content: `「${title || '未命名草稿'}」删除后无法恢复。`,
    confirmText: '删除',
    confirmColor: '#a2594b',
    cancelText: '取消',
    success: (result) => {
      if (result.confirm) void app.removePublishDraft(draftId)
    },
  })
}

function confirmRemoveLook(look: Look) {
  const published = lookStatus(look) === 'published'
  uni.showModal({
    title: '删除这件作品？',
    content: published
      ? `「${look.name}」会从我的作品移除，已发布的帖子仍保留在社区。`
      : `「${look.name}」删除后无法恢复。`,
    confirmText: '删除',
    confirmColor: '#a2594b',
    cancelText: '取消',
    success: (result) => {
      if (result.confirm) void app.deleteSavedLook(look.id)
    },
  })
}

onMounted(() => {
  if (!s.publishDraftsLoaded) void app.loadPublishDrafts()
  void app.loadSavedLooks()
})

function subtitleOf(look: Look): string {
  return lookStatus(look) === 'published' ? '已发布' : '设计稿'
}

function viewPublished(look: Look) {
  if (look.publishedPostId) {
    void app.openLinkedPost(look.publishedPostId)
  } else {
    app.showToast('这条帖子目前不可查看')
  }
}
</script>

<style scoped>
.profile-scroll {
  height: 100%;
  background: #f8f1e7;
}

.profile-page {
  min-height: 100%;
  padding: 21px 18px 22px;
  background:
    radial-gradient(circle at 98% 1%, rgba(232, 214, 195, 0.6), transparent 25%),
    #f8f1e7;
}

.about-entry, .membership-entry {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  min-height: 48px;
  margin: 20px 0 0;
  padding: 0 15px;
  border: 1px solid #e9d9c9;
  border-radius: 14px;
  background: #fffbf6;
  color: #4f3627;
  font-size: 13px;
  font-weight: 600;
  line-height: 1.4;
}

.about-entry::after, .membership-entry::after {
  border: 0;
}

.membership-entry {
  margin-top: 14px;
  padding: 9px 15px;
  text-align: left;
}

.membership-entry-copy {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.membership-entry-note {
  color: #735b48;
  font-size: 11px;
  font-weight: 400;
}

.about-arrow {
  color: #895432;
  font-size: 21px;
  font-weight: 400;
}

.profile-topbar {
  display: flex;
  flex-direction: row;
  align-items: flex-start;
  justify-content: space-between;
}

.profile-kicker {
  display: block;
  font-family: 'Manrope', sans-serif;
  font-size: 6.5px;
  letter-spacing: 2.2px;
  color: #b18f71;
}

.profile-heading {
  display: block;
  margin-top: 5px;
  font-family: 'Noto Serif SC', 'Songti SC', 'SimSun', serif;
  font-size: 28px;
  font-weight: 500;
  letter-spacing: 3px;
  color: #2b211a;
}

.topbar-action {
  width: 31px;
  height: 31px;
  border-radius: 50%;
  border: 1px solid rgba(104, 76, 53, 0.16);
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 250, 243, 0.55);
}


.profile-card {
  position: relative;
  margin-top: 21px;
  padding: 18px 17px 16px;
  border-radius: 24px;
  overflow: hidden;
  background:
    radial-gradient(circle at 92% 4%, rgba(189, 143, 96, 0.3), transparent 33%),
    linear-gradient(145deg, #33261f 0%, #271d17 65%, #221913 100%);
  box-shadow: 0 15px 30px rgba(52, 32, 19, 0.18);
}

.profile-card-orb {
  position: absolute;
  border: 1px solid rgba(208, 169, 119, 0.16);
  border-radius: 50%;
  pointer-events: none;
}

.orb-one {
  width: 180px;
  height: 180px;
  right: -74px;
  top: -70px;
}

.orb-two {
  width: 110px;
  height: 110px;
  right: -25px;
  top: -25px;
}

.profile-card-top {
  position: relative;
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 11px;
}

.large-avatar {
  width: 52px;
  height: 52px;
  border-radius: 50%;
  flex: none;
  display: flex;
  align-items: center;
  justify-content: center;
  background:
    radial-gradient(circle at 30% 20%, rgba(255, 255, 255, 0.16), transparent 38%),
    #9d6f54;
  color: #f8ebdb;
  font-family: 'Noto Serif SC', 'Songti SC', serif;
  font-size: 20px;
  border: 1px solid rgba(255, 245, 231, 0.28);
  box-shadow: 0 5px 12px rgba(0, 0, 0, 0.18);
}

.profile-identity {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.name-row {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 8px;
}

.profile-name {
  font-family: 'Noto Serif SC', 'Songti SC', 'SimSun', serif;
  font-size: 20px;
  letter-spacing: 1.2px;
  color: #f6e9db;
}


.profile-handle {
  font-family: 'Manrope', 'Noto Sans SC', sans-serif;
  font-size: 7.5px;
  letter-spacing: 0.3px;
  color: #a9907a;
}

.edit-button {
  height: 27px;
  padding: 0 12px;
  border-radius: 14px;
  border: 1px solid rgba(237, 220, 199, 0.24);
  display: flex;
  align-items: center;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 7.5px;
  color: #dfc6a9;
}

.profile-bio {
  position: relative;
  display: block;
  margin-top: 15px;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 9px;
  line-height: 1.7;
  color: #c0ac97;
}

.profile-stats {
  position: relative;
  margin-top: 17px;
  padding-top: 14px;
  border-top: 1px solid rgba(235, 219, 200, 0.12);
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 19px;
}

.stat-item {
  display: flex;
  flex-direction: row;
  align-items: baseline;
  gap: 4px;
}

.stat-number {
  font-family: 'Manrope', 'Cormorant Garamond', Georgia, serif;
  font-size: 23px;
  font-weight: 500;
  line-height: 1;
  color: #f1dfcb;
}

.stat-label {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 7px;
  color: #a58c75;
}

.stat-divider {
  width: 1px;
  height: 16px;
  background: rgba(235, 219, 200, 0.12);
}



.section-block {
  margin-top: 26px;
}

.section-head {
  display: flex;
  flex-direction: row;
  align-items: flex-end;
  justify-content: space-between;
}

.section-heading-copy {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.section-kicker {
  font-family: 'Manrope', sans-serif;
  font-size: 5.8px;
  letter-spacing: 1.8px;
  color: #b49679;
}

.section-title {
  font-family: 'Noto Serif SC', 'Songti SC', 'SimSun', serif;
  font-size: 17px;
  letter-spacing: 0.8px;
  color: #3a2a20;
}

.section-action {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 5px;
  padding-bottom: 2px;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 7.5px;
  color: #a18165;
}

.section-arrow {
  font-family: Georgia, serif;
  font-size: 13px;
  color: #ab7d4f;
}

.section-count {
  padding-bottom: 2px;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 7.5px;
  color: #af957e;
}

.looks-grid {
  margin-top: 12px;
  display: flex;
  flex-direction: row;
  flex-wrap: wrap;
  gap: 9px;
}

.saved-look {
  flex: 0 0 calc(50% - 5px);
  min-width: 0;
}

.saved-cover {
  position: relative;
  width: 100%;
  height: 132px;
  border-radius: 17px;
  overflow: hidden;
  box-shadow: 0 5px 13px rgba(67, 45, 30, 0.07);
}

.status-badge {
  position: absolute;
  left: 8px;
  top: 8px;
  z-index: 2;
  padding: 4px 9px;
  border-radius: 10px;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 10px;
  line-height: 1.3;
  letter-spacing: 0.3px;
  backdrop-filter: blur(4px);
}

.badge-draft {
  background: rgba(252, 246, 237, 0.92);
  color: #8a6a4b;
}

.badge-published {
  background: rgba(43, 33, 27, 0.82);
  color: #f2e2cf;
}

/* 删除按钮：封面右上角深色实底，一眼可辨，不再藏在操作行末尾 */
.saved-remove {
  position: absolute;
  right: 8px;
  top: 8px;
  z-index: 3;
  height: 30px;
  padding: 0 13px;
  border-radius: 15px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(40, 29, 22, 0.82);
  border: 1px solid rgba(255, 248, 237, 0.32);
  box-shadow: 0 3px 9px rgba(30, 20, 14, 0.2);
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 11px;
  letter-spacing: 0.5px;
  color: #fffaf1;
}

.saved-actions {
  display: flex;
  flex-direction: row;
  gap: 7px;
  margin-top: 8px;
}

.saved-action {
  flex: 1;
  height: 32px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 11px;
  letter-spacing: 0.2px;
}

.saved-action.ghost {
  border: 1px solid rgba(120, 90, 64, 0.24);
  color: #7c604a;
  background: rgba(255, 250, 243, 0.5);
}

.saved-action.solid {
  background: #2e231c;
  color: #f7eadc;
}

.saved-cover-image {
  width: 100%;
  height: 100%;
}

.saved-overlay {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: flex-end;
  justify-content: flex-end;
  padding: 9px;
  background: linear-gradient(to top, rgba(45, 30, 20, 0.18), transparent 42%);
  opacity: 0;
  transition: opacity 160ms ease;
}

.saved-overlay text {
  height: 23px;
  padding: 0 9px;
  border-radius: 12px;
  background: rgba(252, 246, 237, 0.9);
  color: #5e4734;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 7px;
  display: flex;
  align-items: center;
}

.saved-look:active .saved-overlay {
  opacity: 1;
}

.saved-meta {
  padding: 6px 3px 2px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.saved-name {
  font-family: 'Noto Serif SC', 'Songti SC', serif;
  font-size: 13px;
  letter-spacing: 0.4px;
  color: #4b382a;
}

.saved-sub {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 10px;
  color: #a78f79;
}

.create-look {
  min-height: 186px;
  border: 1px dashed rgba(127, 96, 68, 0.25);
  border-radius: 17px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.create-look-inner {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.create-plus {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: rgba(237, 225, 212, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #987757;
  font-family: Arial, sans-serif;
  font-size: 15px;
  margin-bottom: 3px;
}

.create-label {
  font-family: 'Noto Serif SC', 'Songti SC', serif;
  font-size: 10px;
  color: #806650;
}

.create-sub {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 6.2px;
  color: #b09882;
}

.drafts-scroll {
  margin-top: 10px;
  width: 100%;
  white-space: nowrap;
}

.drafts-row {
  display: inline-flex;
  flex-direction: row;
  gap: 10px;
  padding: 2px 18px 2px;
}

.draft-card {
  width: 132px;
  flex: none;
  padding: 8px 8px 9px;
  border-radius: 16px;
  background: rgba(252, 247, 239, 0.82);
  border: 1px solid rgba(113, 83, 58, 0.1);
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.draft-cover {
  position: relative;
  height: 104px;
  border-radius: 11px;
  overflow: hidden;
  background: #eee2d3;
}

.draft-cover-image {
  width: 100%;
  height: 100%;
}

.draft-cover-empty {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #f2e7d8, #e6d6c2);
  color: #b09276;
  font-family: Georgia, serif;
  font-size: 18px;
}

.draft-count,
.draft-source {
  position: absolute;
  top: 6px;
  padding: 2px 6px;
  border-radius: 8px;
  background: rgba(32, 23, 17, 0.55);
  color: #fdf3e6;
  font-family: 'Manrope', sans-serif;
  font-size: 7px;
  letter-spacing: 0.3px;
}

.draft-count {
  right: 6px;
}

.draft-source {
  left: 6px;
}

.draft-pending {
  left: auto;
  right: 6px;
  top: 26px;
  background: rgba(160, 108, 62, 0.8);
}

.draft-title {
  font-family: 'Noto Serif SC', 'Songti SC', serif;
  font-size: 10px;
  line-height: 1.35;
  color: #3d2d22;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.draft-meta {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 7px;
  color: #a08772;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.draft-actions {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 4px;
  margin-top: 2px;
}

.draft-action {
  height: 22px;
  padding: 0 8px;
  border-radius: 11px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 7px;
}

.draft-action.ghost {
  border: 1px solid rgba(106, 78, 55, 0.2);
  color: #6b523e;
}

.draft-action.solid {
  background: #2f241d;
  color: #f7ebdd;
}

.draft-remove {
  margin-left: auto;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 10px;
  color: #a2897a;
  background: rgba(106, 78, 55, 0.08);
}

.draft-empty {
  margin-top: 10px;
  padding: 13px 14px;
  border-radius: 16px;
  border: 1px dashed rgba(113, 83, 58, 0.22);
  background: rgba(252, 247, 239, 0.55);
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 10px;
}

.draft-empty-mark {
  width: 30px;
  height: 30px;
  flex: none;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(233, 220, 204, 0.9);
  color: #97724c;
  font-size: 13px;
}

.draft-empty-copy {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.draft-empty-title {
  font-family: 'Noto Serif SC', 'Songti SC', serif;
  font-size: 10px;
  color: #4a3729;
}

.draft-empty-sub {
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 7px;
  line-height: 1.5;
  color: #a48a74;
}

.draft-empty-arrow {
  font-family: Georgia, serif;
  font-size: 13px;
  color: #b08a63;
}

.favorites-scroll {
  width: 100%;
  margin-top: 12px;
  white-space: nowrap;
}

.favorites-row {
  display: inline-flex;
  flex-direction: row;
  gap: 8px;
  padding: 1px 2px 3px;
}

.favorite-card {
  width: 139px;
  flex: none;
  padding: 6px;
  border-radius: 16px;
  background: rgba(252, 247, 239, 0.7);
  border: 1px solid rgba(108, 79, 55, 0.1);
  white-space: normal;
}

.favorite-art {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 108px;
  border-radius: 11px;
  overflow: hidden;
  background: #efe4d6;
}

.favorite-photo {
  display: block;
  width: 100%;
  height: 100%;
}

.favorite-no-photo {
  color: #785e48;
  font-size: 11px;
}

.favorite-title {
  display: block;
  margin-top: 6px;
  font-family: 'Noto Serif SC', 'Songti SC', serif;
  font-size: 13px;
  color: #4a3729;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.favorite-caption {
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  overflow: hidden;
  overflow-wrap: anywhere;
  margin-top: 4px;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 11px;
  line-height: 1.45;
  color: #735c48;
}

.empty-favorites {
  margin-top: 12px;
  height: 57px;
  padding: 0 14px;
  border: 1px dashed rgba(127, 96, 68, 0.22);
  border-radius: 15px;
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  font-family: 'Noto Sans SC', 'PingFang SC', sans-serif;
  font-size: 8px;
  color: #a18973;
}

.empty-arrow {
  font-family: Georgia, serif;
  font-size: 15px;
  color: #a77a4e;
}

.profile-identity,
.name-row {
  min-width: 0;
}

.profile-name,
.profile-handle {
  overflow-wrap: anywhere;
}

.saved-action,
.draft-action {
  min-height: 38px;
}

.saved-remove {
  min-height: 34px;
}

.section-count,
.saved-sub,
.draft-meta {
  color: var(--app-muted, #735b48);
}

/* #ifdef H5 */
@media (min-width: 900px) {
  .profile-card {
    min-height: 188px;
  }

  .profile-card-top {
    gap: 16px;
  }

  .looks-grid {
    gap: 14px;
  }

  .saved-look,
  .create-look {
    width: calc((100% - 28px) / 3);
  }

  .section-block {
    margin-top: 24px;
  }
}
/* #endif */

.profile-frame { position: relative; height: 100%; overflow: hidden; }
.large-avatar { flex: none; overflow: hidden; }
.large-avatar image { height: 100%; width: 100%; }

.topbar-action, .edit-button {
  width: auto;
  min-height: 36px;
  margin: 0;
  padding: 0 10px;
  flex-shrink: 0;
  font-size: 12px;
  line-height: 36px;
}

.profile-tabs {
  display: flex;
  gap: 6px;
  margin-top: 18px;
  padding: 4px;
  border-radius: 14px;
  background: #efe4d6;
}

.profile-tab {
  flex: 1;
  min-width: 0;
  margin: 0;
  padding: 0 4px;
  border-radius: 11px;
  color: #705442;
  background: transparent;
  font-size: 13px;
  line-height: 40px;
}

.profile-tab.selected { color: #3b281e; background: #fff9f2; font-weight: 600; }
.works-toolbar { display: flex; justify-content: space-between; gap: 8px; margin-top: 10px; }
.work-filters { display: flex; gap: 5px; flex-wrap: wrap; }
.work-filter, .sync-action {
  margin: 0;
  padding: 0 9px;
  border-radius: 9px;
  background: transparent;
  color: #73513c;
  font-size: 12px;
  line-height: 34px;
}
.work-filter.selected { color: #4a3124; background: #ebddcd; font-weight: 600; }
.works-hint { display: block; padding-top: 9px; color: #735b48; font-size: 12px; }
.sync-label { display: block; color: #8c5433; font-size: 11px; margin-top: 4px; }
.saved-remove { min-width: 52px; width: auto; margin: 0; padding: 0 8px; line-height: 1; }
.topbar-action::after, .edit-button::after, .profile-tab::after, .work-filter::after,
.sync-action::after, .saved-remove::after { border: 0; }
</style>

