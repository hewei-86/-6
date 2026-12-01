<template>
  <scroll-view scroll-y class="login-screen">
    <view class="login-layout">
      <view class="login-panel">
        <view class="login-brand">
          <view class="brand-icon" aria-hidden="true">✦</view>
          <view class="brand-copy">
            <text class="brand-name">甲语</text>
            <text class="brand-label">NAILTALE</text>
          </view>
        </view>
        <text class="login-title">{{ modeCopy.title }}</text>

        <view v-if="app.session.status === 'checking'" class="login-state" role="status">
          正在验证登录状态…
        </view>
        <view v-else-if="app.session.status === 'unavailable'" class="login-state">
          <text>暂时无法连接甲语，请检查网络。</text>
          <button class="submit-button" @tap="app.bootstrapRemote">重新连接</button>
          <button class="text-button" @tap="app.logout">换个手机号登录</button>
        </view>
        <view v-else class="login-form">
          <view v-if="!settingPassword" class="login-modes">
            <button class="mode-button" :class="{ selected: mode === 'sms' }" :aria-pressed="mode === 'sms'"
              :disabled="sending || verifying" @tap="switchMode('sms')">短信登录</button>
            <button class="mode-button" :class="{ selected: mode === 'password' }" :aria-pressed="mode === 'password'"
              :disabled="sending || verifying" @tap="switchMode('password')">密码登录</button>
          </view>
          <text class="login-description">{{ modeCopy.description }}</text>
          <template v-if="mode === 'register'">
            <label class="field-label" for="register-nickname">昵称</label>
            <view class="field-box">
              <input id="register-nickname" v-model="nickname" class="field-input" maxlength="40"
                placeholder="请输入昵称" confirm-type="next" :disabled="verifying" />
            </view>
          </template>
          <label class="field-label" for="login-phone">手机号</label>
          <view class="field-box phone-box">
            <text class="country-code">+86</text>
            <input
              id="login-phone"
              v-model="phone"
              class="field-input"
              type="number"
              maxlength="11"
              placeholder="请输入中国大陆手机号"
              :disabled="sending || verifying"
            />
          </view>
          <template v-if="mode !== 'password'">
            <label class="field-label" for="login-code">短信验证码</label>
            <view class="field-box">
              <input id="login-code" v-model="code" class="field-input" type="number" maxlength="6"
                placeholder="请输入六位验证码" :confirm-type="settingPassword ? 'next' : 'done'"
                :disabled="verifying" @confirm="mode === 'sms' && verify()" />
              <button class="code-button" :disabled="sending || verifying || remaining > 0" @tap="send">
                {{ sending ? '发送中…' : remaining > 0 ? `${remaining} 秒后重发` : '获取验证码' }}
              </button>
            </view>
          </template>
          <template v-if="mode !== 'sms'">
            <label class="field-label" for="login-password">{{ mode === 'reset' ? '新密码' : '密码' }}</label>
            <view class="field-box">
              <input id="login-password" v-model="password" class="field-input" :password="true" maxlength="128"
                :placeholder="settingPassword ? '请输入 10 至 128 个字符' : '请输入密码'"
                :confirm-type="settingPassword ? 'next' : 'done'" :disabled="verifying"
                @confirm="mode === 'password' && verify()" />
            </view>
          </template>
          <template v-if="settingPassword">
            <label class="field-label" for="login-password-confirm">确认密码</label>
            <view class="field-box">
              <input id="login-password-confirm" v-model="confirmation" class="field-input" :password="true"
                maxlength="128" placeholder="再次输入密码" confirm-type="done" :disabled="verifying" @confirm="verify" />
            </view>
          </template>
          <text v-if="error" role="alert" class="message error">{{ error }}</text>
          <text v-else-if="notice" role="status" class="message">{{ notice }}</text>
          <button class="submit-button" :disabled="sending || verifying" @tap="verify">
            {{ verifying ? '正在验证…' : modeCopy.submit }}
          </button>
          <view class="login-links">
            <template v-if="!settingPassword">
              <button class="text-button register-entry" :disabled="sending || verifying"
                @tap="switchMode('register')">注册账号</button>
              <button class="text-button reset-entry" :disabled="sending || verifying"
                @tap="switchMode('reset')">设置或找回密码</button>
            </template>
            <button v-else class="text-button back-entry" :disabled="sending || verifying"
              @tap="switchMode(mode === 'reset' ? 'password' : 'sms')">返回登录</button>
          </view>
        </view>
      </view>
    </view>
  </scroll-view>
</template>

<script setup lang="ts">
import { computed, onUnmounted, ref } from 'vue'
import { useAppStore } from '../../composables/useAppStore'
import { sendPhoneCode } from '../../services/api'

const app = useAppStore()
type LoginMode = 'sms' | 'password' | 'reset' | 'register'
const mode = ref<LoginMode>('sms')
const copy = {
  sms: { title: '手机号登录', description: '首次验证成功后会自动创建账号。', submit: '验证并登录' },
  password: { title: '手机号登录', description: '使用已设置的密码登录。', submit: '登录' },
  reset: { title: '设置或找回密码', description: '验证手机号后设置新密码。', submit: '设置密码并登录' },
  register: { title: '注册账号', description: '验证手机号并创建你的甲语账号。', submit: '注册并登录' },
}
const modeCopy = computed(() => copy[mode.value])
const settingPassword = computed(() => mode.value === 'reset' || mode.value === 'register')
const nickname = ref('')
const phone = ref('')
const code = ref('')
const password = ref('')
const confirmation = ref('')
const sending = ref(false)
const verifying = ref(false)
const remaining = ref(0)
const error = ref('')
const notice = ref('')
let timer: ReturnType<typeof setInterval> | undefined

function switchMode(next: LoginMode) {
  if (mode.value === next || sending.value || verifying.value) return
  mode.value = next
  password.value = ''
  confirmation.value = ''
  error.value = ''
  notice.value = ''
}

function startCountdown(seconds: number) {
  const deadline = Date.now() + seconds * 1000
  remaining.value = seconds
  if (timer) clearInterval(timer)
  timer = setInterval(() => {
    remaining.value = Math.max(0, Math.ceil((deadline - Date.now()) / 1000))
    if (!remaining.value && timer) clearInterval(timer)
  }, 250)
}

function validPhone() {
  const value = String(phone.value).trim()
  if (/^1[3-9][0-9]{9}$/.test(value)) return value
  error.value = '请输入有效的中国大陆手机号'
  return ''
}

async function send() {
  if (sending.value || verifying.value || remaining.value) return
  error.value = ''
  notice.value = ''
  const number = validPhone()
  if (!number) return
  sending.value = true
  try {
    const result = await sendPhoneCode(number)
    code.value = ''
    startCountdown(result.retry_after)
    notice.value = '发送请求已提交，请查收短信。验证码 5 分钟内有效。'
  } catch (failure) {
    error.value = failure instanceof Error ? failure.message : '发送失败，请稍后重试'
  } finally {
    sending.value = false
  }
}

async function verify() {
  if (verifying.value || sending.value) return
  error.value = ''
  const number = validPhone()
  if (!number) return
  const name = nickname.value.trim()
  if (mode.value === 'register' && !name) {
    error.value = '请输入昵称'
    return
  }
  const value = String(code.value).trim()
  if (mode.value !== 'password' && !/^[0-9]{6}$/.test(value)) {
    error.value = '请输入六位验证码'
    return
  }
  if (mode.value !== 'sms' && (password.value.length < 10 || !password.value.trim())) {
    error.value = '请输入 10 至 128 个字符的密码'
    return
  }
  if (settingPassword.value && password.value !== confirmation.value) {
    error.value = '两次输入的密码不一致'
    return
  }
  verifying.value = true
  try {
    if (mode.value === 'password') {
      await app.loginWithPassword(number, password.value)
    } else if (mode.value === 'register') {
      await app.registerWithPhone(name, number, value, password.value)
    } else {
      await app.loginWithPhone(number, value, mode.value === 'reset' ? password.value : undefined)
    }
  } catch (failure) {
    error.value = failure instanceof Error ? failure.message : '登录失败，请稍后重试'
  } finally {
    verifying.value = false
  }
}

onUnmounted(() => {
  if (timer) clearInterval(timer)
})
</script>

<style scoped>
.login-screen {
  height: 100vh;
  height: 100dvh;
  color: #302219;
  background: radial-gradient(ellipse at 75% 12%, #f7dfca, #f9f3ea 68%);
}

.login-layout {
  min-height: 100vh;
  min-height: 100dvh;
  padding: calc(24px + env(safe-area-inset-top, 0px)) 18px calc(24px + env(safe-area-inset-bottom, 0px));
  display: flex;
  align-items: center;
  justify-content: center;
}

.login-panel {
  width: 100%;
  max-width: 430px;
  padding: 28px 24px;
  border: 1px solid #e8dac9;
  border-radius: 26px;
  background: #fffaf3;
  box-shadow: 0 16px 48px rgba(83, 50, 31, 0.12);
}

.login-brand {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 24px;
}

.brand-icon {
  display: flex;
  width: 42px;
  height: 42px;
  align-items: center;
  justify-content: center;
  border-radius: 14px;
  color: #f2cc9c;
  background: #3b2a21;
}

.brand-copy {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.brand-name,
.login-title {
  font-family: 'Noto Serif SC', 'Songti SC', serif;
}

.brand-name {
  font-size: 20px;
  letter-spacing: 0.1em;
}

.brand-label {
  color: #76533a;
  font-size: 10px;
  letter-spacing: 0.2em;
}

.login-title {
  display: block;
  margin-bottom: 7px;
  font-size: 28px;
}

.login-description,
.login-state {
  color: #725a48;
  font-size: 14px;
  line-height: 1.6;
}

.login-modes {
  display: flex;
  gap: 4px;
  margin: 14px 0 12px;
  padding: 4px;
  border-radius: 14px;
  background: #f2e7db;
}

.mode-button {
  flex: 1;
  margin: 0;
  padding: 0 6px;
  border-radius: 10px;
  background: transparent;
  color: #735641;
  font-size: 14px;
  line-height: 40px;
}

.mode-button.selected {
  color: #39291f;
  background: #fffaf3;
  font-weight: 600;
}

.login-links {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 12px;
  margin-top: 6px;
}

.login-links .text-button {
  margin: 0;
}

.register-entry {
  font-weight: 600;
}

.field-label {
  display: block;
  margin: 20px 0 7px;
  font-size: 13px;
  font-weight: 600;
}

.field-box {
  display: flex;
  align-items: center;
  gap: 8px;
  min-height: 50px;
  padding: 0 12px;
  border: 1px solid #dbc7b4;
  border-radius: 14px;
  background: #fbf4ea;
}

.country-code {
  flex: none;
  padding-right: 10px;
  border-right: 1px solid #dbc7b4;
  font-size: 14px;
}

.field-input {
  flex: 1;
  min-width: 0;
  height: 48px;
  font-size: 16px;
}

.code-button,
.text-button {
  flex: none;
  margin: 0;
  padding: 0 7px;
  background: transparent;
  color: #784528;
  font-size: 12px;
  line-height: 44px;
}

.submit-button {
  margin: 22px 0 0;
  border-radius: 15px;
  background: #3b2a21;
  color: #fff7ec;
  font-size: 15px;
  line-height: 48px;
}

.code-button::after,
.mode-button::after,
.submit-button::after,
.text-button::after {
  border: 0;
}

.code-button[disabled],
.submit-button[disabled] {
  opacity: 0.6;
}

.message {
  display: block;
  margin-top: 12px;
  color: #725a48;
  font-size: 12px;
  line-height: 1.5;
}

.message.error {
  color: #9d3c32;
}

@media (max-width: 360px) {
  .login-panel {
    padding: 24px 15px;
  }

  .field-box {
    padding-inline: 9px;
  }
}
</style>
