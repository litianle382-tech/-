<template>
  <div class="reports-page">
    <div class="page-title">安全审计报表</div>
    <div class="reports-grid">
      <div class="report-card">
        <h3>导出安全审计报告</h3>
        <p>将数据库内真实威胁情报导出为 CSV 格式，可直接导入防火墙/IDS/SIEM 规则</p>
        <div class="stats-row">
          <div class="stat-item"><div class="stat-num">{{ stats.total }}</div><div class="stat-label">可导出告警总数</div></div>
          <div class="stat-item danger"><div class="stat-num">{{ stats.high_risk }}</div><div class="stat-label">高危/严重</div></div>
          <div class="stat-item ok"><div class="stat-num">{{ stats.resolution_rate }}%</div><div class="stat-label">处置率</div></div>
        </div>
        <button v-if="isOperator" class="report-btn" @click="exportCsv" :disabled="exporting">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
          {{ exporting ? '导出中...' : '导出 CSV 报表' }}
        </button>
      </div>
      <div class="report-card">
        <h3>系统运行概览</h3>
        <table class="info-table">
          <tr><td class="k">系统版本</td><td class="v">TIX v2.0</td></tr>
          <tr><td class="k">数据库</td><td class="v">MySQL 8.0</td></tr>
          <tr><td class="k">情报标准</td><td class="v">STIX 2.1</td></tr>
          <tr><td class="k">ATT&CK</td><td class="v">Enterprise v16</td></tr>
          <tr><td class="k">活跃情报源</td><td class="v">3个 (Abuse.ch)</td></tr>
          <tr><td class="k">采集模式</td><td class="v">默认手动采集，可在 ENABLE_SCHEDULER=true 后启用 2 小时定时采集</td></tr>
        </table>
      </div>
    </div>
    <div class="page-title" style="margin-top:24px">情报源贡献占比</div>
    <div class="chart-wrap"><div ref="sourceChart" style="height:260px"></div></div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import * as echarts from 'echarts'
import api from '../api'
import { useUserStore } from '../store'

const store = useUserStore()
const isOperator = computed(() => store.role === 'admin' || store.role === 'analyst')
const stats = ref({ total: 0, high_risk: 0, resolved: 0, resolution_rate: 0 })
const exporting = ref(false)
const sourceChart = ref(null)

onMounted(async () => {
  try {
    const { data } = await api.get('/api/dashboard/stats')
    stats.value = data.data
    const srcRes = await api.get('/api/dashboard/top-sources')
    if (sourceChart.value) {
      const c = echarts.init(sourceChart.value)
      c.setOption({
        tooltip: { trigger: 'item' },
        series: [{
          type: 'pie', radius: ['55%', '78%'], label: { show: false },
          itemStyle: { borderColor: '#0b101b', borderWidth: 2 },
          data: srcRes.data.data.map((s, i) => ({
            name: s.source, value: s.count,
            itemStyle: { color: ['#38bdf8','#f43f5e','#f59e0b','#10b981'][i%4] }
          }))
        }]
      })
    }
  } catch (e) { console.error('Reports error:', e) }
})

async function exportCsv() {
  exporting.value = true
  try {
    const resp = await api.get('/api/alerts/export/csv', { responseType: 'blob' })
    const url = URL.createObjectURL(new Blob([resp.data]))
    const a = document.createElement('a')
    a.href = url; a.download = 'TIX_Security_Audit_Report.csv'; a.click()
    URL.revokeObjectURL(url)
    alert('报表导出成功')
  } catch (e) { alert('导出失败'); }
  finally { exporting.value = false }
}
</script>

<style scoped>
.page-title { font-size: 16px; font-weight: 600; color: #e2e8f0; margin-bottom: 16px; }
.reports-grid { display: grid; grid-template-columns: 1.2fr 1fr; gap: 16px; }
.report-card { background: rgba(15,23,42,0.7); border: 1px solid rgba(255,255,255,0.04); border-radius: 14px; padding: 24px; }
.report-card h3 { font-size: 17px; font-weight: 600; color: #e2e8f0; margin-bottom: 6px; }
.report-card p { font-size: 12px; color: #64748b; margin-bottom: 20px; line-height: 1.6; }
.stats-row { display: flex; gap: 14px; margin-bottom: 20px; }
.stat-item { flex: 1; text-align: center; padding: 14px 8px; background: rgba(15,23,42,0.5); border-radius: 10px; }
.stat-num { font-size: 24px; font-weight: 700; color: #38bdf8; }
.stat-item.danger .stat-num { color: #f43f5e; }
.stat-item.ok .stat-num { color: #10b981; }
.stat-label { font-size: 11px; color: #64748b; margin-top: 2px; }
.report-btn { width: 100%; padding: 12px; font-size: 14px; font-weight: 600; border-radius: 10px; cursor: pointer; transition: all 0.2s; background: rgba(56,189,248,0.1); border: 1px solid rgba(56,189,248,0.25); color: #38bdf8; display: flex; align-items: center; justify-content: center; gap: 8px; }
.report-btn:hover:not(:disabled) { background: rgba(56,189,248,0.2); }
.report-btn:disabled { opacity: 0.4; cursor: not-allowed; }
.info-table { width: 100%; border-collapse: collapse; }
.info-table td { padding: 8px 0; font-size: 13px; border-bottom: 1px solid rgba(255,255,255,0.02); }
.k { color: #64748b; width: 100px; }
.v { color: #94a3b8; font-family: monospace; }
.chart-wrap { background: rgba(15,23,42,0.7); border: 1px solid rgba(255,255,255,0.04); border-radius: 14px; padding: 20px; }
</style>
