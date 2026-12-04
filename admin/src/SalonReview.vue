<template>
  <section class="salon-review">
    <header><h2>入驻申请</h2><button type="button" :disabled="busy" @click="load">刷新</button></header>
    <p v-if="error" role="alert">{{ error }}</p>
    <p v-else-if="!rows.length && !busy">暂无申请</p>
    <article v-for="row in rows" :key="row.id">
      <header><h3>{{ row.name }}</h3><span>{{ statuses[row.status] }}</span></header>
      <p>{{ row.kind === 'store' ? '门店' : '独立美甲师' }} · {{ row.area }} · 用户 #{{ row.owner_id }}</p>
      <p v-if="row.specialties || row.price_note">{{ [row.specialties, row.price_note].filter(Boolean).join(' · ') }}</p>
      <p v-if="row.poi_id">高德地点 {{ row.poi_id }}</p>
      <a v-if="reviewImage(row.portfolio_url)" :href="reviewImage(row.portfolio_url)" target="_blank" rel="noopener noreferrer">查看实拍</a>
      <p v-if="row.review_note">上次审核意见 {{ row.review_note }}</p>
      <label :for="`salon-note-${row.id}`">本次审核备注</label>
      <input :id="`salon-note-${row.id}`" v-model="notes[row.id]" maxlength="200" />
      <div class="actions">
        <button v-if="row.status === 'pending' || row.status === 'disabled'" type="button" :disabled="busy"
          @click="review(row, 'approved')">{{ row.status === 'disabled' ? '恢复' : '通过' }}</button>
        <button v-if="row.status === 'pending'" type="button" :disabled="busy" @click="review(row, 'rejected')">驳回</button>
        <button v-if="row.status === 'approved'" type="button" :disabled="busy" @click="review(row, 'disabled')">停用</button>
      </div>
    </article>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { request, reviewImage } from './api'

const rows = ref([])
const notes = reactive({})
const busy = ref(false)
const error = ref('')
const statuses = { pending: '待审核', approved: '已入驻', rejected: '已驳回', disabled: '已停用' }

async function run(action) {
  if (busy.value) return
  busy.value = true
  error.value = ''
  try {
    await action()
  } catch (err) {
    error.value = err.message || '操作失败'
  } finally {
    busy.value = false
  }
}

const load = () => run(async () => { rows.value = await request('/admin/salon-merchants') })

function review(row, status) {
  if (status !== 'approved' && !notes[row.id]?.trim()) {
    error.value = '请填写驳回或停用的原因'
    return
  }
  return run(async () => {
    const updated = await request(`/admin/salon-merchants/${row.id}/review`, {
      method: 'POST', body: { status, note: notes[row.id] || '' },
    })
    rows.value = rows.value.map(item => item.id === row.id ? updated : item)
    notes[row.id] = ''
  })
}

onMounted(load)
</script>

<style scoped>
.salon-review { display: grid; gap: 12px; }
header { display: flex; justify-content: space-between; align-items: center; gap: 12px; }
h2, h3, p { margin: 0; overflow-wrap: anywhere; }
article { display: grid; gap: 10px; padding: 16px; border: 1px solid #e0cdbc; border-radius: 12px; background: #fff9f1; color: #412d24; }
button, input { padding: 8px 12px; border: 1px solid #b9a08c; border-radius: 6px; background: #fffdf9; color: #412d24; }
button { cursor: pointer; }
.actions { display: flex; gap: 8px; }
a { color: #7b4028; justify-self: start; }
</style>
