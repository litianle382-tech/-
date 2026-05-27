<template>
  <div class="intel-page">
    <div class="page-title">情报采集引擎</div>

    <div class="source-grid">
      <div v-for="src in sources" :key="src.name" :class="['source-card', src.status]">
        <div class="sc-top">
          <div class="sc-name">{{ src.display }}</div>
          <span :class="['sc-status', src.status]">{{ src.status==='active'?'在线':'离线' }}</span>
        </div>
        <div class="sc-desc">{{ src.desc }}</div>
        <div class="sc-meta">最近采集: {{ src.last_crawl || '从未' }}</div>
        <button class="sc-btn" @click="crawlSource(src.name)" :disabled="crawling[src.name]">
          <span v-if="!crawling[src.name]">立即采集</span>
          <span v-else>采集中...</span>
        </button>
      </div>
    </div>

    <button class="crawl-all-btn" @click="crawlAll" :disabled="crawlingAll">
      {{ crawlingAll ? '全量采集中...' : '全量采集所有情报源' }}
    </button>

    <div class="page-title" style="margin-top:28px">爬取日志</div>
    <div class="log-table-wrap">
      <table class="log-table">
        <thead><tr><th>情报源</th><th>状态</th><th>新增</th><th>重复</th><th>开始时间</th></tr></thead>
        <tbody>
          <tr v-for="l in logs" :key="l.id">
            <td>{{ l.source_name }}</td>
            <td><span :class="['badge', l.status==='success'?'ok':l.status==='failed'?'danger':'warn']">{{ l.status }}</span></td>
            <td>{{ l.iocs_new }}</td>
            <td>{{ l.iocs_duplicate }}</td>
            <td class="time">{{ l.start_time?.slice(0,19) }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import api from '../api'

const sources = ref([
  { name: 'feodo', display: 'Feodo Tracker', desc: 'C&C Botnet IP 黑名单', status: 'active', last_crawl: '' },
  { name: 'urlhaus', display: 'URLhaus', desc: '恶意 URL 分发站点', status: 'active', last_crawl: '' },
  { name: 'threatfox', display: 'ThreatFox', desc: '多类型 IOC 聚合平台', status: 'active', last_crawl: '' },
  { name: 'alienvault_otx', display: 'OTX', desc: '社区威胁情报 (需Key)', status: 'active', last_crawl: '' },
])

const crawling = reactive({})
const crawlingAll = ref(false)
const logs = ref([])

async function loadStatus() {
  try {
    const { data } = await api.get('/api/intelligence/sources')
    data.data.forEach(s => {
      const src = sources.value.find(x => x.name === s.source_name)
      if (src) { src.status = s.status; src.last_crawl = s.last_crawl?.slice(0,16) || '' }
    })
  } catch (e) { /* */ }
}
async function loadLogs() {
  try {
    const { data } = await api.get('/api/intelligence/logs?limit=20')
    logs.value = data.data
  } catch (e) { /* */ }
}
async function crawlSource(name) {
  crawling[name] = true
  try { await api.post(`/api/intelligence/crawl/${name}`); loadStatus(); loadLogs() } catch (e) { /* */ }
  finally { crawling[name] = false }
}
async function crawlAll() {
  crawlingAll.value = true
  try { await api.post('/api/intelligence/crawl/all'); loadStatus(); loadLogs() } catch (e) { /* */ }
  finally { crawlingAll.value = false }
}

onMounted(() => { loadStatus(); loadLogs() })
</script>

<style scoped>
.page-title { font-size: 16px; font-weight: 600; color: #e2e8f0; margin-bottom: 16px; }
.source-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; }
.source-card {
  background: rgba(15,23,42,0.7); border: 1px solid rgba(255,255,255,0.04);
  border-radius: 12px; padding: 18px; border-left: 3px solid transparent;
  transition: border-color 0.3s;
}
.source-card.active { border-left-color: #10b981; }
.source-card.error { border-left-color: #f43f5e; }
.sc-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
.sc-name { font-size: 15px; font-weight: 600; color: #e2e8f0; }
.sc-status { font-size: 11px; padding: 3px 8px; border-radius: 4px; }
.sc-status.active { background: rgba(16,185,129,0.1); color: #6ee7b7; }
.sc-status.error { background: rgba(244,63,94,0.1); color: #fda4af; }
.sc-desc { font-size: 12px; color: #64748b; margin-bottom: 8px; }
.sc-meta { font-size: 11px; color: #475569; margin-bottom: 12px; }
.sc-btn {
  width: 100%; padding: 8px; font-size: 13px; border-radius: 8px; cursor: pointer; transition: all 0.2s;
  background: rgba(56,189,248,0.06); border: 1px solid rgba(56,189,248,0.15); color: #7dd3fc;
}
.sc-btn:hover:not(:disabled) { background: rgba(56,189,248,0.12); border-color: rgba(56,189,248,0.3); }
.sc-btn:disabled { opacity: 0.4; cursor: not-allowed; }

.crawl-all-btn {
  width: 100%; margin-top: 16px; padding: 12px; font-size: 15px; font-weight: 600; border-radius: 10px; cursor: pointer; transition: all 0.2s;
  background: linear-gradient(135deg, rgba(56,189,248,0.1), rgba(14,165,233,0.1));
  border: 1px solid rgba(56,189,248,0.25); color: #38bdf8; letter-spacing: 1px;
}
.crawl-all-btn:hover:not(:disabled) { background: linear-gradient(135deg, rgba(56,189,248,0.2), rgba(14,165,233,0.2)); box-shadow: 0 0 20px rgba(56,189,248,0.1); }
.crawl-all-btn:disabled { opacity: 0.4; cursor: not-allowed; }

.log-table-wrap { background: rgba(15,23,42,0.6); border: 1px solid rgba(255,255,255,0.04); border-radius: 12px; overflow: hidden; }
.log-table { width: 100%; border-collapse: collapse; }
.log-table th { text-align: left; padding: 10px 14px; font-size: 12px; font-weight: 500; color: #475569; background: rgba(15,23,42,0.4); border-bottom: 1px solid rgba(255,255,255,0.04); }
.log-table td { padding: 10px 14px; font-size: 13px; color: #94a3b8; border-bottom: 1px solid rgba(255,255,255,0.02); }
.log-table tr:hover td { background: rgba(56,189,248,0.02); }
.time { font-size: 12px !important; color: #64748b !important; }
.badge { padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: 600; }
.badge.ok { background: rgba(16,185,129,0.12); color: #6ee7b7; }
.badge.danger { background: rgba(244,63,94,0.12); color: #fda4af; }
.badge.warn { background: rgba(245,158,11,0.12); color: #fcd34d; }
</style>
