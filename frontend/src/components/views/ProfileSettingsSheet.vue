<template>
  <view class="settings-overlay" @tap="close">
    <view class="settings-sheet" @tap.stop>
      <view class="sheet-header">
        <button v-if="panel !== 'menu'" class="sheet-link" :disabled="busy" @tap="navigate('menu')">返回</button>
        <text class="sheet-title">{{ titles[panel] }}</text>
        <button class="sheet-link" :disabled="busy" @tap="close">关闭</button>
      </view>
      <scroll-view scroll-y class="settings-body">
        <view v-if="panel === 'menu'" class="settings-content">
          <button class="settings-row" @tap="navigate('edit')">
            <text>个人资料</text><text class="row-value">头像、昵称和简介 ›</text>
          </button>
          <view class="settings-row"><text>绑定手机号</text><text class="row-value">{{ s.phoneMasked || '未绑定' }}</text></view>
          <button v-if="s.phoneMasked" class="settings-row" @tap="navigate('password')">
            <text>{{ s.hasPassword ? '修改密码' : '设置密码' }}</text><text class="row-value">短信验证 ›</text>
          </button>
          <button class="logout" @tap="logout">退出登录</button>
        </view>

        <view v-else-if="panel === 'edit'" class="settings-content">
          <button class="avatar-picker" :disabled="busy" @tap="pickAvatar">
            <view class="avatar-circle" :style="{ background: app.user.tone }">
              <image v-if="avatarPreview || app.user.avatarUrl" :src="avatarPreview || app.user.avatarUrl" mode="aspectFill" />
              <text v-else>{{ nickname.trim()[0] || app.user.initial }}</text>
            </view>
            <view class="avatar-label"><text>更换头像</text><text class="hint">头像和资料会显示在作者主页。</text></view>
          </button>
          <label class="field-label" for="profile-nickname">昵称</label>
          <input id="profile-nickname" v-model="nickname" class="field" maxlength="40" :disabled="busy" />
          <label class="field-label" for="profile-bio">简介</label>
          <textarea id="profile-bio" v-model="bio" class="field bio" maxlength="200" :disabled="busy" />
          <text v-if="error" class="field-error" role="alert">{{ error }}</text>
          <button class="primary" :disabled="busy" @tap="saveProfile">{{ busy ? '正在保存…' : '保存资料' }}</button>
        </view>

        <view v-else class="settings-content">
          <text class="hint">验证码发送到 {{ s.phoneMasked }}。</text>
          <label class="field-label" for="profile-code">短信验证码</label>
          <view class="code-row">
            <input id="profile-code" v-model="code" class="field" type="number" maxlength="6" :disabled="busy" placeholder="六位验证码" />
            <button class="code-button" :disabled="busy || remaining > 0" @tap="sendCode">{{ remaining ? remaining + ' 秒后重发' : '发送验证码' }}</button>
          </view>
          <label class="field-label" for="profile-password">新密码</label>
          <input id="profile-password" v-model="password" class="field" :password="true" maxlength="128"
            :disabled="busy" placeholder="10 至 128 个字符" />
          <label class="field-label" for="profile-confirm">确认密码</label>
          <input id="profile-confirm" v-model="confirmation" class="field" :password="true" maxlength="128" :disabled="busy" />
          <text v-if="error" class="field-error" role="alert">{{ error }}</text>
          <text v-else-if="notice" class="hint" role="status">{{ notice }}</text>
          <button class="primary" :disabled="busy" @tap="savePassword">{{ busy ? '正在处理…' : '保存密码' }}</button>
        </view>
      </scroll-view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { onUnmounted, ref } from 'vue'
import { useAppStore } from '../../composables/useAppStore'
import { requestMyPasswordCode } from '../../services/api'
import { imageToDataUrl } from '../../utils/image'

type Panel = 'menu' | 'edit' | 'password'
const props = defineProps<{ initialPanel: 'menu' | 'edit' }>()
const emit = defineEmits<{ (event: 'close'): void }>()
const app = useAppStore()
const s = app.state
const panel = ref<Panel>(props.initialPanel)
const titles = { menu: '设置', edit: '编辑资料', password: '设置或修改密码' }
const nickname = ref(app.user.name)
const bio = ref(app.user.bio || '')
const avatarPreview = ref('')
const avatarData = ref<string>()
const error = ref('')
const notice = ref('')
const busy = ref(false)
const code = ref('')
const password = ref('')
const confirmation = ref('')
const remaining = ref(0)
let timer: ReturnType<typeof setInterval> | undefined

function navigate(next: Panel) {
  if (busy.value) return
  panel.value = next
  code.value = ''
  password.value = ''
  confirmation.value = ''
  error.value = ''
  notice.value = ''
}

function close() {
  if (!busy.value) emit('close')
}

async function run(action: () => Promise<void>, failure: string) {
  if (busy.value) return
  error.value = ''
  busy.value = true
  try {
    await action()
  } catch (err) {
    error.value = err instanceof Error ? err.message : failure
  } finally {
    busy.value = false
  }
}

function pickAvatar() {
  uni.chooseImage({
    count: 1,
    sizeType: ['compressed'],
    success: (result) => {
      const path = (Array.isArray(result.tempFilePaths) ? result.tempFilePaths : [result.tempFilePaths])[0]
      if (!path) return
      void run(async () => {
        avatarData.value = await imageToDataUrl(path, 640)
        avatarPreview.value = path
      }, '头像读取失败')
    },
  })
}

function saveProfile() {
  const name = nickname.value.trim()
  if (!name) {
    error.value = '请输入昵称'
    return
  }
  void run(async () => {
    await app.saveMyProfile({ nickname: name, bio: bio.value.trim(), avatar_data: avatarData.value })
    app.showToast('资料已保存')
    emit('close')
  }, '资料保存失败，请重试')
}

function sendCode() {
  if (remaining.value) return
  void run(async () => {
    const result = await requestMyPasswordCode()
    const deadline = Date.now() + result.retry_after * 1000
    remaining.value = result.retry_after
    if (timer) clearInterval(timer)
    timer = setInterval(() => {
      remaining.value = Math.max(0, Math.ceil((deadline - Date.now()) / 1000))
      if (remaining.value === 0 && timer) clearInterval(timer)
    }, 250)
    notice.value = '短信发送请求已提交。'
  }, '发送验证码失败')
}

function savePassword() {
  const value = String(code.value).trim()
  if (!/^[0-9]{6}$/.test(value)) {
    error.value = '请输入六位验证码'
    return
  }
  const length = Array.from(password.value).length
  if (length < 10 || length > 128 || !password.value.trim()) {
    error.value = '请输入 10 至 128 个字符的密码'
    return
  }
  if (password.value !== confirmation.value) {
    error.value = '两次输入的密码不一致'
    return
  }
  void run(async () => {
    await app.saveNewPassword(value, password.value)
    app.showToast('密码已保存')
    emit('close')
  }, '密码保存失败，请重试')
}

function logout() {
  uni.showModal({
    title: '退出登录？',
    content: '退出后需要重新登录才能管理你的作品。',
    confirmText: '退出',
    success: (result) => {
      if (result.confirm) app.logout()
    },
  })
}

onUnmounted(() => {
  if (timer) clearInterval(timer)
})
</script>

<style scoped>
.settings-overlay {
  position: absolute;
  inset: 0;
  z-index: 65;
  display: flex;
  justify-content: center;
  align-items: flex-end;
  background: rgba(37, 25, 19, 0.44);
}

.settings-sheet {
  width: min(100%, 495px);
  height: min(89%, 620px);
  display: flex;
  flex-direction: column;
  border-radius: 24px 24px 0 0;
  background: #fffaf3;
  color: #302219;
}

.sheet-header {
  min-height: 54px;
  padding: 0 16px;
  display: flex;
  align-items: center;
  gap: 10px;
  border-bottom: 1px solid #e9dacb;
}

.sheet-title {
  flex: 1;
  font-family: 'Noto Serif SC', 'Songti SC', serif;
  font-size: 19px;
}

.sheet-link {
  flex: none;
  margin: 0;
  padding: 0 8px;
  min-height: 44px;
  background: transparent;
  color: #75513b;
  font-size: 13px;
  line-height: 44px;
}

.settings-body { flex: 1; height: 0; }
.settings-content { padding: 18px 19px calc(20px + env(safe-area-inset-bottom)); }

.settings-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  width: 100%;
  min-height: 51px;
  margin: 0;
  padding: 0 10px;
  border-bottom: 1px solid #f1e6d8;
  background: transparent;
  color: #39291f;
  font-size: 14px;
}

.row-value, .hint { color: #735a47; font-size: 12px; }
.avatar-picker {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  margin: 0 0 12px;
  padding: 0;
  background: transparent;
  color: #39291f;
  font-size: 14px;
  text-align: left;
}

.avatar-circle {
  width: 56px;
  height: 56px;
  flex: none;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  overflow: hidden;
  color: #fffaf3;
}

.avatar-circle image { width: 100%; height: 100%; }
.avatar-label { display: flex; flex-direction: column; gap: 5px; line-height: 1.35; }

.field-label { display: block; margin: 15px 0 6px; font-size: 13px; font-weight: 600; }
.field {
  width: 100%;
  min-width: 0;
  height: 46px;
  padding: 0 12px;
  border: 1px solid #e4d2c0;
  border-radius: 11px;
  background: #fbf3e8;
  font-size: 16px;
}

.bio { height: 95px; padding: 10px 12px; }
.code-row { display: flex; align-items: center; gap: 8px; }
.code-row .field { flex: 1; }
.code-button { flex: none; padding: 0 9px; font-size: 12px; line-height: 44px; color: #78503a; background: #f3e5d7; }
.field-error { display: block; margin-top: 12px; color: #9d3c32; font-size: 13px; }
.settings-content > .hint { display: block; margin-top: 6px; }
.primary, .logout { margin: 18px 0 0; border-radius: 12px; font-size: 14px; line-height: 45px; }
.primary { background: #3b2a21; color: #fff7ec; }
.logout { background: #f5e8df; color: #922f2b; }

.sheet-link::after, .settings-row::after, .avatar-picker::after,
.code-button::after, .primary::after, .logout::after { border: 0; }

/* #ifdef H5 */
@media (min-width: 900px) {
  .settings-overlay { align-items: center; padding: 14px; }
  .settings-sheet { border-radius: 24px; }
}
/* #endif */
</style>
