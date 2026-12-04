<template>
  <section class="tryon-ops" aria-labelledby="tryon-ops-title">
    <header>
      <h2 id="tryon-ops-title">任务记录</h2>
      <p v-if="loaded" role="status">共 {{ total }} 条</p>
    </header>
    <form class="filters" @submit.prevent="search">
      <label>任务编号<input v-model="draft.job_id" inputmode="numeric" pattern="[1-9][0-9]*" placeholder="例如 128" /></label>
      <label>用户 ID<input v-model="draft.user_id" inputmode="numeric" pattern="[1-9][0-9]*" placeholder="从用户列表查看" /></label>
      <label>任务状态
        <select v-model="draft.status">
          <option value="">全部</option>
          <option v-for="(label, status) in statuses" :key="status" :value="status">{{ label }}</option>
        </select>
      </label>
      <label>开始日期（北京时间）<input v-model="draft.start_date" type="date" /></label>
      <label>结束日期（北京时间）<input v-model="draft.end_date" type="date" /></label>
      <label class="checkbox"><input v-model="draft.feedback_only" type="checkbox" />仅查看用户反馈</label>
      <button type="submit" :disabled="busy" class="primary">查询</button>
      <button type="button" :disabled="busy" @click="clear">清空筛选</button>
    </form>
    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <p v-if="busy && !loaded" class="message">正在加载试戴任务…</p>
    <div v-else-if="rows.length" class="record-panel">
      <div class="table-scroll">
        <table>
          <thead><tr><th scope="col">任务 / 用户</th><th scope="col">状态</th><th scope="col">提交时间</th>
            <th scope="col">耗时 / 调用</th><th scope="col">额度</th><th scope="col">失败原因 / 用户反馈</th></tr></thead>
          <tbody>
            <tr v-for="job in rows" :key="job.id">
              <td><strong>#{{ job.id }}</strong><span>{{ job.nickname }} · #{{ job.user_id }}</span></td>
              <td><span class="status" :data-status="job.status">{{ statuses[job.status] || job.status }}</span><span>{{ job.provider === 'jimeng' ? '即梦' : job.provider }}</span></td>
              <td>{{ formatDate(job.created_at) }}</td>
              <td>
                <template v-if="job.duration_seconds !== null">{{ duration(job.duration_seconds) }}</template>
                <template v-else-if="job.pending_seconds !== null">提交后 {{ duration(job.pending_seconds) }}</template>
                <template v-else>耗时未记录</template>
                <span v-if="job.attempts === null">调用未记录</span>
                <span v-else>{{ job.attempts }} 次调用<template v-if="job.attempts > 1"> · 已重试</template></span>
              </td>
              <td>
                {{ quota[job.quota_state] }}
                <span v-if="job.quota_source">{{ job.quota_source === 'membership' ? '会员额度' : '免费额度' }}</span>
                <span v-if="job.refunded_at">{{ formatDate(job.refunded_at) }}</span>
              </td>
              <td>
                <span v-if="job.status === 'failed'" class="reason">{{ failures[job.failure_code] || '失败原因未记录' }}</span>
                <span v-if="job.feedback" class="reason">{{ feedbackLabels[job.feedback.reason] }} · {{ formatDate(job.feedback.created_at) }}</span>
                <span v-if="job.status !== 'failed' && !job.feedback" aria-label="无失败或反馈">—</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <PageControls :page="page" :limit="limit" :total="total" :busy="busy" @change="load" />
    </div>
    <p v-else-if="loaded" class="message">没有符合条件的试戴任务</p>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { request } from './api'
import PageControls from './PageControls.vue'

const props = defineProps({ initialUserId: Number })
const emit = defineEmits(['session-error'])
const rows = ref([])
const total = ref(0)
const page = ref(1)
const busy = ref(false)
const loaded = ref(false)
const error = ref('')
const limit = 20
const blank = { job_id: '', user_id: '', status: '', start_date: '', end_date: '', feedback_only: false }
const draft = reactive({ ...blank, user_id: props.initialUserId ? String(props.initialUserId) : '' })
const filters = reactive({ ...draft })
const statuses = { pending: '待处理', submitted: '已提交', processing: '生成中', succeeded: '已完成', failed: '失败' }
const quota = { charged: '已扣次', refunded: '已退次', unknown: '未记录' }
const failures = {
  configuration: '服务端缺少模型配置',
  missing_input: '缺少输入图片',
  invalid_input: '输入图片无法使用',
  provider_not_activated: '即梦模型未开通',
  provider_model_missing: '即梦模型不可用',
  provider_auth: '即梦鉴权失败',
  provider_quota: '即梦账户额度不足',
  provider_timeout: '即梦服务请求超时',
  provider_error: '即梦服务返回错误',
  missing_output: '即梦未返回图片',
  framing_mismatch: '两次结果构图均明显偏离',
  internal: '后台处理异常',
  unknown: '生成失败，未分类',
}
const feedbackLabels = { hand_changed: '用户反馈：手部变化明显', design_mismatch: '用户反馈：款式不符', other: '用户反馈：其他效果问题' }
const dateFormat = new Intl.DateTimeFormat('zh-CN', { dateStyle: 'short', timeStyle: 'medium', timeZone: 'Asia/Shanghai' })
const formatDate = value => value ? dateFormat.format(new Date(value)) : '—'
const duration = seconds => seconds < 60 ? `${seconds} 秒` : `${Math.floor(seconds / 60)} 分 ${seconds % 60} 秒`

async function load(target = page.value) {
  if (busy.value) return
  busy.value = true
  error.value = ''
  try {
    const params = new URLSearchParams({ limit, offset: (target - 1) * limit })
    for (const [key, value] of Object.entries(filters)) {
      if (value) params.set(key, value)
    }
    const data = await request(`/admin/tryon-jobs?${params}`)
    rows.value = data.jobs
    total.value = data.total
    page.value = target
    loaded.value = true
  } catch (err) {
    if ([401, 403].includes(err.status)) emit('session-error', err)
    else error.value = err.message || '任务查询失败'
  } finally {
    busy.value = false
  }
}

function search() {
  Object.assign(filters, draft)
  return load(1)
}

function clear() {
  Object.assign(draft, blank)
  return search()
}

defineExpose({ refresh: () => load() })
onMounted(() => load())
</script>

<style scoped>
.tryon-ops { display: grid; gap: 12px; }
header { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
h2, p { margin: 0; }
header p, td > span:not(.status) { color: #755b4d; font-size: 12px; }
.filters { display: flex; align-items: end; gap: 9px; flex-wrap: wrap; }
.filters label { display: grid; gap: 4px; font-size: 12px; }
.filters label.checkbox { display: flex; align-items: center; gap: 5px; padding: 8px 4px; }
button, select, input:not([type="checkbox"]) { min-height: 36px; box-sizing: border-box; border: 1px solid var(--line); border-radius: 8px; background: var(--paper); padding: 6px 9px; color: var(--ink); font: inherit; }
.filters input:not([type="checkbox"]) { width: min(140px, 100%); }
button { cursor: pointer; }
button:disabled { opacity: .55; cursor: default; }
.primary { background: #54382c; border-color: #54382c; color: #fff5eb; }
.error { color: #96363f; }
.record-panel, .message { padding: 10px; border: 1px solid var(--line); border-radius: 12px; background: var(--paper); }
.table-scroll { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; text-align: left; font-size: 13px; }
th, td { padding: 10px 8px; vertical-align: top; border-bottom: 1px solid var(--line); }
th { white-space: nowrap; }
td > span:not(.status) { display: block; margin-top: 3px; }
.status { display: inline-block; padding: 3px 7px; border-radius: 999px; background: #ece1d7; white-space: nowrap; }
.status[data-status="succeeded"] { background: #e8eee2; color: #365533; }
.status[data-status="failed"] { background: #f8e5e3; color: #8d343a; }
.reason { min-width: 105px; }
:deep(.list-pages) { padding: 8px; }
</style>
