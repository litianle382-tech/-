<template>
  <div class="alerts-page">
    <!-- 工具栏 -->
    <div class="toolbar">
      <div class="toolbar-left">
        <div class="search-box">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
          <input v-model="filters.keyword" placeholder="搜索 IP / 域名 / 事件描述..." @keyup.enter="refresh" />
        </div>
        <select v-model="filters.risk_level" @change="refresh">
          <option value="">全部等级</option>
          <option value="严重">严重</option><option value="高危">高危</option>
          <option value="中危">中危</option><option value="低危">低危</option>
        </select>
        <select v-model="filters.status" @change="refresh">
          <option value="">全部状态</option>
          <option value="待处理">待处理</option><option value="已处置">已处置</option><option value="误报">误报</option>
        </select>
        <select v-model="filters.source" @change="refresh">
          <option value="">全部来源</option>
          <option v-for="s in sourceList" :key="s.source_name" :value="s.source_name">{{ s.display_name || s.source_name }}</option>
        </select>
      </div>
      <div class="toolbar-right">
        <button class="btn-refresh" @click="refresh" :disabled="loading">刷新</button>
        <button v-if="store.role === 'admin'" class="btn-danger" @click="batchResolve" :disabled="!selected.length">
          批量处置 ({{ selected.length }})
        </button>
      </div>
    </div>

    <!-- 数据表格 -->
    <div class="table-wrap">
      <table class="data-table">
        <thead>
          <tr>
            <th style="width:40px"><input type="checkbox" @change="toggleAll" :checked="allSelected" /></th>
            <th style="width:140px">发现时间</th>
            <th style="width:180px">IOC值</th>
            <th>情报类型</th>
            <th style="width:80px">风险等级</th>
            <th style="width:100px">威胁评分</th>
            <th style="width:80px">来源</th>
            <th style="width:70px">状态</th>
            <th style="width:160px">操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="loading"><td colspan="9" class="empty">加载中...</td></tr>
          <tr v-else-if="!tableData.length"><td colspan="9" class="empty">暂无数据</td></tr>
          <tr v-for="a in tableData" :key="a.id">
            <td><input type="checkbox" :checked="selected.includes(a.id)" @change="toggleOne(a.id)" /></td>
            <td class="time-col">{{ a.created_at?.slice(0,16) }}</td>
            <td class="ioc-col"><code>{{ a.ioc_value?.slice(0,40) }}</code><span class="ioc-type">{{ a.ioc_type }}</span></td>
            <td>{{ a.event_type?.slice(0,30) }}</td>
            <td><span :class="['badge', getRiskClass(a.risk_level)]">{{ a.risk_level }}</span></td>
            <td>
              <div class="score-bar">
                <div class="score-fill" :style="{ width: a.threat_score + '%', background: getScoreColor(a.threat_score) }"></div>
                <span class="score-num">{{ a.threat_score }}</span>
              </div>
            </td>
            <td><span class="src-tag">{{ a.source }}</span></td>
            <td><span :class="['badge', a.status==='已处置'?'ok':a.status==='误报'?'fp':'warn']">{{ a.status }}</span></td>
            <td>
              <div class="actions">
                <button v-if="showProfileBtn(a.ioc_type)" class="act-btn" @click="showProfile(a.ioc_type, a.ioc_value)" title="画像">画像</button>
                <button v-if="a.status==='待处理' && isOperator" class="act-btn danger" @click="resolveAlert(a.id)" title="封禁">封禁</button>
                <button v-if="isOperator" class="act-btn" @click="mapAttack(a.id)" title="ATT&CK">映射</button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 分页 -->
    <div class="pager">
      <span class="total">共 {{ total }} 条</span>
      <div class="pager-btns">
        <button :disabled="page<=1" @click="page--; refresh()">上一页</button>
        <span class="page-num">{{ page }} / {{ Math.ceil(total/pageSize) || 1 }}</span>
        <button :disabled="page*pageSize>=total" @click="page++; refresh()">下一页</button>
      </div>
      <select v-model="pageSize" @change="refresh" class="ps-select">
        <option :value="10">10条</option><option :value="20">20条</option>
        <option :value="50">50条</option><option :value="100">100条</option>
      </select>
    </div>

    <!-- 威胁画像弹窗 -->
    <div v-if="profileVisible" class="modal-overlay" @click.self="profileVisible=false">
      <div class="modal">
        <div class="modal-header">
          <span>{{ profileTitle }}</span>
          <svg @click="profileVisible=false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
        </div>
        <div v-if="profileData" class="modal-body">
          <!-- IP 类型 -->
          <template v-if="profileType === 'ipv4'">
            <div class="pf-row"><span>IP 地址</span><code>{{ profileData.ip }}</code></div>
            <div class="pf-row"><span>国家/地区</span>{{ profileData.country || '-' }}</div>
            <div class="pf-row"><span>省份/城市</span>{{ profileData.region || '-' }} {{ profileData.city || '-' }}</div>
            <div class="pf-row"><span>运营商</span>{{ profileData.isp || '-' }}</div>
            <div class="pf-row"><span>ASN</span>{{ profileData.as_info || profileData.org || '-' }}</div>
            <div class="pf-row"><span>坐标</span>{{ profileData.lat || '-' }}, {{ profileData.lon || '-' }}</div>
          </template>
          <!-- domain/url 类型 -->
          <template v-else>
            <div class="pf-row"><span>查询域名</span><code>{{ profileValue }}</code></div>
            <div class="pf-row"><span>DNS状态</span>{{ profileData.Status !== undefined ? '正常解析' : '查询中' }}</div>
            <div v-if="profileData.Answer" class="pf-row"><span>A 记录</span>{{ profileData.Answer?.map(a=>a.data).join(', ') || '无' }}</div>
            <div v-if="profileData.Question" class="pf-row"><span>查询类型</span>{{ profileData.Question?.[0]?.name || '-' }}</div>
          </template>
          <div v-if="!profileType && !profileData.ip" class="pf-row" style="color:#f59e0b">该类型暂不支持详细画像</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import api from '../api'
import { useUserStore } from '../store'

const store = useUserStore()
const isOperator = computed(() => store.role === 'admin' || store.role === 'analyst')

const loading = ref(false)
const tableData = ref([])
const selected = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const filters = reactive({ keyword: '', risk_level: '', status: '', source: '' })
const sourceList = ref([])

const profileVisible = ref(false)
const profileData = ref(null)
const profileTitle = ref('威胁画像')
const profileType = ref('')
const profileValue = ref('')

const allSelected = computed(() => tableData.value.length > 0 && selected.value.length === tableData.value.length)

function getRiskClass(l) { return l==='严重'||l==='高危'?'danger':l==='中危'?'warn':'info' }
function getScoreColor(s) { return s>=70?'#f43f5e':s>=40?'#f59e0b':'#10b981' }

function showProfileBtn(iocType) {
  return ['ipv4', 'domain', 'url'].includes(iocType)
}

async function refresh() {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize.value }
    Object.entries(filters).forEach(([k,v]) => { if (v) params[k] = v })
    const { data } = await api.get('/api/alerts', { params })
    tableData.value = data.data; total.value = data.total; selected.value = []
  } finally { loading.value = false }
}

function toggleAll(e) { selected.value = e.target.checked ? tableData.value.map(r => r.id) : [] }
function toggleOne(id) {
  const idx = selected.value.indexOf(id)
  idx >= 0 ? selected.value.splice(idx, 1) : selected.value.push(id)
}

async function resolveAlert(id) {
  if (!confirm('确认封禁该告警，联动防火墙拦截？')) return
  await api.post(`/api/alerts/${id}/resolve`); refresh()
}

async function batchResolve() {
  if (!confirm(`确认批量处置 ${selected.value.length} 条告警？`)) return
  await api.post('/api/alerts/batch-resolve', selected.value); refresh()
}

async function showProfile(iocType, iocValue) {
  profileVisible.value = true; profileData.value = null
  profileType.value = iocType; profileValue.value = iocValue
  let endpoint = ''
  if (iocType === 'ipv4') {
    profileTitle.value = 'IP 威胁画像'
    endpoint = `/api/enrichment/ip/${iocValue}`
  } else if (iocType === 'domain') {
    profileTitle.value = '域名查询'
    endpoint = `/api/enrichment/domain/${iocValue}`
  } else if (iocType === 'url') {
    profileTitle.value = 'URL 主机查询'
    try { const u = new URL(iocValue); profileValue.value = u.hostname } catch(e) {}
    endpoint = `/api/enrichment/domain/${profileValue.value}`
  } else {
    profileData.value = { error: '该IOC类型不支持画像查询' }
    return
  }
  try {
    const { data } = await api.get(endpoint)
    profileData.value = data.data || data
  } catch (e) { profileData.value = { error: '查询失败' } }
}

async function mapAttack(id) {
  const { data } = await api.post(`/api/attack/map/${id}`)
  if (data.success && data.data.matched.length) {
    alert(`已映射到 ATT&CK ${data.data.matched[0].technique_id}`)
    refresh()
  } else { alert('未匹配到对应技战术') }
}

onMounted(() => {
  refresh()
  api.get('/api/intelligence/sources').then(({ data }) => {
    if (data.success) sourceList.value = data.data
  }).catch(() => {})
})
</script>

<style scoped>
.toolbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; gap: 12px; }
.toolbar-left { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
.search-box { position: relative; }
.search-box svg { position: absolute; left: 10px; top: 50%; transform: translateY(-50%); width: 16px; height: 16px; color: #475569; pointer-events: none; }
.search-box input {
  padding: 8px 12px 8px 32px; width: 260px;
  background: rgba(15,23,42,0.8); border: 1px solid rgba(255,255,255,0.06);
  border-radius: 8px; color: #e2e8f0; font-size: 13px; outline: none;
  transition: border-color 0.2s;
}
.search-box input:focus { border-color: rgba(56,189,248,0.4); }
select {
  padding: 8px 12px; background: rgba(15,23,42,0.8); border: 1px solid rgba(255,255,255,0.06);
  border-radius: 8px; color: #94a3b8; font-size: 13px; outline: none; cursor: pointer;
}
.toolbar-right { display: flex; gap: 8px; }
.btn-refresh {
  padding: 8px 20px; background: rgba(56,189,248,0.1); border: 1px solid rgba(56,189,248,0.3);
  border-radius: 8px; color: #38bdf8; font-size: 13px; cursor: pointer; transition: all 0.2s;
}
.btn-refresh:hover { background: rgba(56,189,248,0.2); }
.btn-danger {
  padding: 8px 20px; background: rgba(244,63,94,0.1); border: 1px solid rgba(244,63,94,0.3);
  border-radius: 8px; color: #f43f5e; font-size: 13px; cursor: pointer; transition: all 0.2s;
}
.btn-danger:hover:not(:disabled) { background: rgba(244,63,94,0.2); }
.btn-danger:disabled { opacity: 0.3; cursor: not-allowed; }

.table-wrap { overflow-x: auto; background: rgba(15,23,42,0.6); border: 1px solid rgba(255,255,255,0.04); border-radius: 12px; }
.data-table { width: 100%; border-collapse: collapse; }
.data-table th { text-align: left; padding: 10px 12px; font-size: 12px; font-weight: 500; color: #475569; background: rgba(15,23,42,0.4); border-bottom: 1px solid rgba(255,255,255,0.04); }
.data-table td { padding: 10px 12px; font-size: 13px; color: #94a3b8; border-bottom: 1px solid rgba(255,255,255,0.02); }
.data-table tr:hover td { background: rgba(56,189,248,0.02); }
.empty { text-align: center; padding: 40px !important; color: #475569 !important; }
.time-col { font-size: 12px !important; color: #64748b !important; }
.ioc-col code { font-family: 'SF Mono', monospace; color: #e2e8f0; font-size: 13px; background: rgba(56,189,248,0.06); padding: 2px 6px; border-radius: 3px; }
.ioc-type { margin-left: 6px; font-size: 10px; color: #475569; background: rgba(255,255,255,0.03); padding: 1px 4px; border-radius: 2px; }

.badge { padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: 600; display: inline-block; }
.badge.danger { background: rgba(244,63,94,0.12); color: #fda4af; }
.badge.warn { background: rgba(245,158,11,0.12); color: #fcd34d; }
.badge.info { background: rgba(56,189,248,0.12); color: #7dd3fc; }
.badge.ok { background: rgba(16,185,129,0.12); color: #6ee7b7; }
.badge.fp { background: rgba(100,116,139,0.12); color: #94a3b8; }

.score-bar { display: flex; align-items: center; gap: 6px; }
.score-fill { height: 4px; border-radius: 2px; min-width: 0; transition: width 0.5s; }
.score-num { font-size: 12px; font-weight: 600; color: #cbd5e1; min-width: 24px; }

.src-tag { font-size: 11px; color: #64748b; background: rgba(255,255,255,0.03); padding: 2px 6px; border-radius: 3px; }

.actions { display: flex; gap: 4px; }
.act-btn {
  padding: 4px 10px; font-size: 11px; border-radius: 5px; cursor: pointer; transition: all 0.2s;
  background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.06); color: #94a3b8;
}
.act-btn:hover { background: rgba(255,255,255,0.06); color: #e2e8f0; }
.act-btn.danger { color: #fda4af; }
.act-btn.danger:hover { background: rgba(244,63,94,0.1); border-color: rgba(244,63,94,0.3); }

.pager { display: flex; align-items: center; justify-content: flex-end; gap: 12px; margin-top: 14px; }
.total { font-size: 12px; color: #64748b; }
.pager-btns { display: flex; align-items: center; gap: 8px; }
.pager-btns button {
  padding: 6px 12px; font-size: 12px; background: rgba(15,23,42,0.8); border: 1px solid rgba(255,255,255,0.06);
  border-radius: 6px; color: #94a3b8; cursor: pointer; transition: all 0.2s;
}
.pager-btns button:hover:not(:disabled) { border-color: rgba(56,189,248,0.3); color: #e2e8f0; }
.pager-btns button:disabled { opacity: 0.3; cursor: not-allowed; }
.page-num { font-size: 12px; color: #64748b; }
.ps-select { padding: 6px 8px; font-size: 12px; background: rgba(15,23,42,0.8); border: 1px solid rgba(255,255,255,0.06); border-radius: 6px; color: #94a3b8; }

/* Modal */
.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.6); display: flex; align-items: center; justify-content: center; z-index: 100; }
.modal { width: 460px; background: #111827; border: 1px solid rgba(56,189,248,0.15); border-radius: 14px; overflow: hidden; }
.modal-header { display: flex; justify-content: space-between; align-items: center; padding: 16px 20px; border-bottom: 1px solid rgba(255,255,255,0.04); font-size: 15px; font-weight: 600; color: #e2e8f0; }
.modal-header svg { width: 18px; height: 18px; color: #64748b; cursor: pointer; }
.modal-body { padding: 20px; }
.pf-row { display: flex; justify-content: space-between; align-items: center; padding: 8px 0; border-bottom: 1px solid rgba(255,255,255,0.02); font-size: 13px; color: #94a3b8; }
.pf-row span { color: #64748b; }
.pf-row code { font-family: monospace; color: #38bdf8; font-size: 14px; background: rgba(56,189,248,0.06); padding: 3px 8px; border-radius: 4px; }
</style>
