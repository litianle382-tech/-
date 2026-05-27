<template>
  <div class="dashboard">
    <div class="kpi-grid">
      <div class="kpi-card" v-for="kpi in kpis" :key="kpi.label">
        <div class="kpi-icon" :style="{ color: kpi.color }">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" v-html="kpi.icon"></svg>
        </div>
        <div class="kpi-info">
          <div class="kpi-value">{{ kpi.value }}</div>
          <div class="kpi-label">{{ kpi.label }}</div>
        </div>
      </div>
    </div>

    <div class="charts-row">
      <div class="chart-card">
        <div class="chart-header"><span class="chart-title">威胁关联图谱</span></div>
        <div ref="graphRef" style="height:380px"></div>
      </div>
      <div class="chart-card">
        <div class="chart-header"><span class="chart-title">风险分布</span></div>
        <div ref="pieRef" style="height:200px"></div>
        <div class="chart-header" style="margin-top:12px"><span class="chart-title">近7天趋势</span></div>
        <div ref="lineRef" style="height:160px"></div>
      </div>
    </div>

    <div class="recent-alerts">
      <div class="chart-header">
        <span class="chart-title">最近告警</span>
        <span class="chart-hint clickable" @click="$router.push('/alerts')">查看全部</span>
      </div>
      <table class="mini-table">
        <thead><tr><th>时间</th><th>IOC值</th><th>类型</th><th>风险</th><th>评分</th></tr></thead>
        <tbody>
          <tr v-if="recentAlerts.length===0"><td colspan="5" style="text-align:center;color:#64748b;padding:20px">暂无数据</td></tr>
          <tr v-for="a in recentAlerts" :key="a.id" @click="$router.push('/alerts')">
            <td class="time">{{ (a.created_at||'').slice(5,16) || '-' }}</td>
            <td class="mono">{{ (a.ioc_value||'').slice(0,40) }}</td>
            <td>{{ (a.event_type||'').slice(0,20) }}</td>
            <td><span :class="['tag', a.risk_level==='高危'||a.risk_level==='严重'?'danger':a.risk_level==='中危'?'warn':'info']">{{ a.risk_level }}</span></td>
            <td><span :class="a.threat_score>=70?'score-red':a.threat_score>=40?'score-yellow':'score-green'">{{ a.threat_score }}</span></td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import * as echarts from 'echarts'
import api from '../api'

const kpis = ref([
  { icon: '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="4"/>', value: '--', label: '威胁总数', color: '#38bdf8' },
  { icon: '<polygon points="12 2 22 20 2 20"/>', value: '--', label: '高危未处理', color: '#f43f5e' },
  { icon: '<path d="M22 11.08V12a10 10 0 11-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/>', value: '--', label: '已处置', color: '#10b981' },
  { icon: '<rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/>', value: '--%', label: '处置率', color: '#f59e0b' },
])

const recentAlerts = ref([])
const graphRef = ref(null)
const pieRef = ref(null)
const lineRef = ref(null)

onMounted(async () => {
  try {
    const [statsRes, trendRes, alertsRes] = await Promise.all([
      api.get('/api/dashboard/stats'),
      api.get('/api/dashboard/trend?days=7'),
      api.get('/api/alerts?page=1&page_size=20'),
    ])
    const s = statsRes.data.data
    kpis.value[0].value = s.total
    kpis.value[1].value = s.high_risk
    kpis.value[2].value = s.resolved
    kpis.value[3].value = s.resolution_rate + '%'

    recentAlerts.value = alertsRes.data.data.slice(0, 6)

    // 趋势图
    if (lineRef.value) {
      const trend = trendRes.data.data
      const lc = echarts.init(lineRef.value)
      lc.setOption({
        tooltip: { trigger: 'axis' },
        grid: { left: 0, right: 8, top: 6, bottom: 0 },
        xAxis: { type: 'category', data: trend.map(t => (t.date||'').slice(5)), show: false },
        yAxis: { type: 'value', show: false },
        series: [{ type: 'line', data: trend.map(t => t.count), smooth: true, lineStyle: { color: '#38bdf8', width: 2 }, areaStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: 'rgba(56,189,248,0.2)' }, { offset: 1, color: 'rgba(56,189,248,0)' }] } }, symbol: 'none' }]
      })
    }

    // 饼图
    if (pieRef.value) {
      const pc = echarts.init(pieRef.value)
      pc.setOption({
        tooltip: { trigger: 'item' },
        series: [{ type: 'pie', radius: ['55%', '78%'], label: { show: false }, itemStyle: { borderColor: '#0b101b', borderWidth: 2 }, data: [
          { value: s.unresolved || 1, name: '未阻断', itemStyle: { color: '#f43f5e' } },
          { value: Math.max(s.resolved, 0), name: '已拦截', itemStyle: { color: '#10b981' } },
          { value: Math.max(s.false_positive, 0), name: '误报', itemStyle: { color: '#64748b' } },
        ]}]
      })
    }

    // 关系图
    if (graphRef.value) {
      const nodes = [{ name: '内网', symbol: 'roundRect', itemStyle: { color: '#10b981' }, symbolSize: 50, fixed: true, x: 300, y: 200 }]
      const links = []
      const colors = ['#f43f5e', '#f59e0b', '#8b5cf6', '#38bdf8', '#ec4899', '#14b8a6']
      const alerts = alertsRes.data.data
      alerts.filter(a => a.status === '待处理').slice(0, 8).forEach((a, i) => {
        const label = (a.ioc_value||'').slice(0, 18)
        nodes.push({ name: label, itemStyle: { color: colors[i % colors.length] }, symbolSize: 30 })
        links.push({ source: label, target: '内网', lineStyle: { color: 'rgba(244,63,94,0.4)', width: 1.5 } })
      })
      const gc = echarts.init(graphRef.value)
      gc.setOption({
        tooltip: {},
        series: [{ type: 'graph', layout: 'force', roam: true, draggable: true, label: { show: true, color: '#cbd5e1', fontSize: 11 }, force: { repulsion: 800, edgeLength: [80, 200], gravity: 0.1 }, lineStyle: { color: 'rgba(56,189,248,0.2)', curveness: 0.3 }, data: nodes, links: links }]
      })
    }
  } catch (e) {
    console.error('Dashboard load error:', e)
  }
})
</script>

<style scoped>
.kpi-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 20px; }
.kpi-card { background: rgba(15,23,42,0.7); border: 1px solid rgba(255,255,255,0.04); border-radius: 12px; padding: 20px; display: flex; align-items: center; gap: 16px; }
.kpi-card:hover { border-color: rgba(56,189,248,0.2); }
.kpi-icon { width: 44px; height: 44px; border-radius: 10px; display: grid; place-items: center; background: rgba(255,255,255,0.03); }
.kpi-icon svg { width: 22px; height: 22px; }
.kpi-value { font-size: 26px; font-weight: 700; color: #f1f5f9; }
.kpi-label { font-size: 12px; color: #64748b; margin-top: 2px; }
.charts-row { display: grid; grid-template-columns: 1.5fr 1fr; gap: 16px; margin-bottom: 20px; }
.chart-card { background: rgba(15,23,42,0.7); border: 1px solid rgba(255,255,255,0.04); border-radius: 12px; padding: 20px; }
.chart-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
.chart-title { font-size: 14px; font-weight: 600; color: #94a3b8; }
.chart-hint { font-size: 11px; color: #475569; }
.chart-hint.clickable { cursor: pointer; color: #38bdf8; }
.recent-alerts { background: rgba(15,23,42,0.7); border: 1px solid rgba(255,255,255,0.04); border-radius: 12px; padding: 20px; }
.mini-table { width: 100%; border-collapse: collapse; }
.mini-table th { text-align: left; padding: 8px 12px; font-size: 12px; font-weight: 500; color: #475569; border-bottom: 1px solid rgba(255,255,255,0.04); }
.mini-table td { padding: 8px 12px; font-size: 13px; color: #94a3b8; border-bottom: 1px solid rgba(255,255,255,0.02); }
.mini-table tr:hover td { background: rgba(255,255,255,0.01); cursor: pointer; }
.mono { font-family: monospace; color: #cbd5e1; }
.time { color: #64748b; font-size: 12px; }
.tag { padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: 600; }
.tag.danger { background: rgba(244,63,94,0.12); color: #fda4af; }
.tag.warn { background: rgba(245,158,11,0.12); color: #fcd34d; }
.tag.info { background: rgba(56,189,248,0.12); color: #7dd3fc; }
.score-red { font-weight: 700; color: #f43f5e; }
.score-yellow { font-weight: 700; color: #f59e0b; }
.score-green { font-weight: 700; color: #10b981; }
</style>
