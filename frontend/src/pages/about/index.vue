<template>
  <scroll-view scroll-y class="about-scroll">
    <view class="about-page">
      <view class="about-intro">
        <text class="about-name">甲语 NAILTALE</text>
        <text class="about-description">在这里设计指尖作品、体验 AI 试戴，也可以发现附近的美甲店。</text>
      </view>

      <text class="stack-heading">技术栈</text>
      <view class="stack-list">
        <view v-for="group in stack" :key="group.title" class="stack-group">
          <text class="stack-label">{{ group.title }}</text>
          <view class="stack-details">
            <view v-for="tool in group.tools" :key="tool.name" class="tool-row">
              <text class="tool-name">{{ tool.name }}</text>
              <text class="tool-description">{{ tool.description }}</text>
            </view>
          </view>
        </view>
      </view>
    </view>
  </scroll-view>
</template>

<script setup lang="ts">
const stack = [
  {
    title: '用户端',
    tools: [
      { name: 'uni-app · Vue 3 · TypeScript · Vite', description: '网页和微信小程序共用的界面与交互。' },
    ],
  },
  {
    title: '管理后台',
    tools: [
      { name: 'Vue 3 · Vite', description: '管理社区内容、用户和颜色库。' },
    ],
  },
  {
    title: '后端与数据',
    tools: [
      { name: 'Python · FastAPI · SQLAlchemy · MySQL', description: '提供接口并保存账号、作品和社区数据。' },
    ],
  },
  {
    title: 'AI 能力',
    tools: [
      { name: '通义千问 Qwen3.8-Max', description: 'AI 美甲顾问，结合社区作品给出搭配建议。' },
      { name: '即梦 Seedream 4.0', description: '根据手照和参考款生成美甲试戴图。' },
      { name: 'LangChain', description: '为美甲顾问检索公开作品，按对话中的偏好和卡片顺序选款。' },
      { name: 'LangGraph', description: '组织试戴生成与构图检查，构图明显偏离时再试一次。' },
    ],
  },
  {
    title: '位置与验证',
    tools: [
      { name: '高德开放平台', description: '展示地图并查询当前位置附近的真实美甲店。' },
      { name: 'Spug 短信 · JWT', description: '发送手机号验证码并验证登录身份。' },
    ],
  },
]
</script>

<style scoped>
.about-scroll {
  height: 100vh;
  background: #f8f1e7;
  color: #2c211a;
}

/* #ifdef H5 */
.about-scroll {
  height: calc(100vh - var(--window-top, 44px) - var(--window-bottom, 0px));
  height: calc(100dvh - var(--window-top, 44px) - var(--window-bottom, 0px));
}
/* #endif */

.about-page {
  max-width: 720px;
  margin: 0 auto;
  padding: 24px 18px 32px;
}

.about-intro {
  display: flex;
  flex-direction: column;
  gap: 9px;
  padding: 24px 20px;
  border-radius: 18px;
  background: linear-gradient(135deg, #f0e0cd, #fff9f2);
}

.about-name {
  font-size: 28px;
  font-weight: 700;
  line-height: 1.25;
}

.about-description,
.tool-description {
  color: #6f5542;
  font-size: 13px;
  line-height: 1.55;
}

.stack-heading {
  display: block;
  margin: 24px 0 10px;
  font-size: 18px;
  font-weight: 700;
}

.stack-list {
  padding: 0 15px;
  border: 1px solid #e9d9c9;
  border-radius: 16px;
  background: #fffbf6;
}

.stack-group {
  display: flex;
  gap: 12px;
  padding: 14px 0;
}

.stack-group + .stack-group {
  border-top: 1px solid #eee1d4;
}

.stack-label {
  flex: 0 0 70px;
  color: #895432;
  font-size: 13px;
  font-weight: 700;
  line-height: 1.5;
}

.stack-details {
  flex: 1;
  min-width: 0;
}

.tool-row {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.tool-row + .tool-row {
  margin-top: 12px;
}

.tool-name {
  font-size: 14px;
  font-weight: 700;
  line-height: 1.5;
  overflow-wrap: anywhere;
}
</style>
