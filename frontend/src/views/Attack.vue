<template>
  <div class="attack-page">
    <div class="page-title">MITRE ATT&CK 技战术矩阵 <span class="ver">Enterprise v16</span></div>

    <!-- 战术Tab -->
    <div class="tactic-tabs">
      <button v-for="t in tactics" :key="t.id" :class="['tactic-tab', { active: activeTactic === t.id }]" @click="selectTactic(t.id)">
        <span class="tt-cn">{{ t.cn_name }}</span>
        <span class="tt-en">{{ t.name }}</span>
      </button>
    </div>

    <!-- 技术列表 -->
    <div class="tech-list">
      <table class="tech-table">
        <thead><tr><th style="width:100px">ID</th><th style="width:220px">技术名称</th><th>描述</th><th style="width:100px">关联告警</th></tr></thead>
        <tbody>
          <tr v-for="t in techniques" :key="t.technique_id" @click="showDetail(t)" class="clickable">
            <td><code>{{ t.technique_id }}</code></td>
            <td>{{ t.name }}</td>
            <td class="desc">{{ t.description?.slice(0,80) }}...</td>
            <td><span :class="['count-badge', t.alert_count>0?'hot':'']">{{ t.alert_count || 0 }}</span></td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 热力图 -->
    <div class="page-title" style="margin-top:24px">技战术活跃度热力图</div>
    <div class="heatmap">
      <div v-for="tac in tactics" :key="tac.id" class="hm-col">
        <div class="hm-header">{{ tac.cn_name }}</div>
        <div v-for="tech in heatmapData.filter(h=>h.tactic===tac.id).slice(0,6)" :key="tech.technique_id"
             :class="['hm-cell', tech.alert_count>5?'hot':tech.alert_count>0?'warm':'cold']"
             :title="tech.technique_id + ' ' + tech.name">
          {{ tech.technique_id }}
        </div>
      </div>
    </div>

    <!-- 详情弹窗 -->
    <div v-if="detailVisible" class="modal-overlay" @click.self="detailVisible=false">
      <div class="modal">
        <div class="modal-header">
          <span>{{ detailTech?.technique_id }} {{ detailTech?.name }}</span>
          <svg @click="detailVisible=false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
        </div>
        <div class="modal-body" v-if="detailTech">
          <p><b>战术阶段：</b>{{ detailTech.tactic }}</p>
          <p><b>描述：</b>{{ detailTech.description }}</p>
          <p><b>关联告警数：</b><span class="count-badge hot">{{ detailTech.alert_count }}</span></p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'

const tactics = ref([])
const techniques = ref([])
const heatmapData = ref([])
const activeTactic = ref('')
const detailVisible = ref(false)
const detailTech = ref(null)

async function loadData() {
  try {
    const [tRes, mRes] = await Promise.all([api.get('/api/attack/tactics'), api.get('/api/attack/matrix')])
    tactics.value = tRes.data.data
    heatmapData.value = mRes.data.data
    if (tactics.value[0]) selectTactic(tactics.value[0].id)
  } catch (e) { /* */ }
}

async function selectTactic(id) {
  activeTactic.value = id
  try {
    const { data } = await api.get(`/api/attack/techniques?tactic=${id}`)
    techniques.value = data.data.map(t => ({ ...t, alert_count: heatmapData.value.find(h => h.technique_id === t.technique_id)?.alert_count || 0 }))
  } catch (e) { /* */ }
}

function showDetail(t) { detailTech.value = t; detailVisible.value = true }

onMounted(loadData)
</script>

<style scoped>
.page-title { font-size: 16px; font-weight: 600; color: #e2e8f0; margin-bottom: 16px; }
.ver { font-size: 11px; color: #f43f5e; background: rgba(244,63,94,0.1); padding: 2px 6px; border-radius: 3px; margin-left: 8px; }
.tactic-tabs { display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 16px; }
.tactic-tab {
  padding: 8px 12px; border-radius: 8px; cursor: pointer; transition: all 0.2s; text-align: center;
  background: rgba(15,23,42,0.6); border: 1px solid rgba(255,255,255,0.04); min-width: 80px;
}
.tactic-tab:hover { border-color: rgba(56,189,248,0.2); }
.tactic-tab.active { background: rgba(56,189,248,0.08); border-color: rgba(56,189,248,0.3); }
.tt-cn { display: block; font-size: 13px; color: #cbd5e1; }
.tt-en { display: block; font-size: 10px; color: #64748b; }
.tactic-tab.active .tt-cn { color: #38bdf8; }

.tech-table { width: 100%; border-collapse: collapse; background: rgba(15,23,42,0.4); border: 1px solid rgba(255,255,255,0.04); border-radius: 10px; overflow: hidden; }
.tech-table th { text-align: left; padding: 10px 14px; font-size: 12px; font-weight: 500; color: #475569; background: rgba(15,23,42,0.3); border-bottom: 1px solid rgba(255,255,255,0.04); }
.tech-table td { padding: 10px 14px; font-size: 13px; color: #94a3b8; border-bottom: 1px solid rgba(255,255,255,0.02); }
.tech-table code { font-family: monospace; color: #38bdf8; font-size: 12px; }
.desc { color: #64748b !important; font-size: 12px !important; }
.clickable { cursor: pointer; }
.clickable:hover td { background: rgba(56,189,248,0.03); }
.count-badge { display: inline-block; padding: 2px 10px; border-radius: 10px; font-size: 12px; font-weight: 600; background: rgba(255,255,255,0.03); color: #64748b; }
.count-badge.hot { background: rgba(244,63,94,0.15); color: #fda4af; }

.heatmap { display: flex; gap: 4px; overflow-x: auto; padding-bottom: 8px; }
.hm-col { flex: 1; min-width: 100px; }
.hm-header { font-size: 11px; color: #475569; text-align: center; padding: 6px 2px; border-bottom: 1px solid rgba(255,255,255,0.04); margin-bottom: 4px; }
.hm-cell { padding: 5px 4px; margin: 2px 0; border-radius: 4px; font-size: 10px; text-align: center; font-family: monospace; cursor: pointer; transition: all 0.2s; }
.hm-cell.hot { background: rgba(244,63,94,0.25); color: #fda4af; }
.hm-cell.warm { background: rgba(245,158,11,0.15); color: #fcd34d; }
.hm-cell.cold { background: rgba(255,255,255,0.02); color: #475569; }
.hm-cell:hover { box-shadow: 0 0 8px rgba(56,189,248,0.2); }

.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.6); display: flex; align-items: center; justify-content: center; z-index: 100; }
.modal { width: 500px; background: #111827; border: 1px solid rgba(56,189,248,0.15); border-radius: 14px; }
.modal-header { display: flex; justify-content: space-between; align-items: center; padding: 16px 20px; border-bottom: 1px solid rgba(255,255,255,0.04); font-size: 15px; font-weight: 600; color: #e2e8f0; }
.modal-header svg { width: 18px; height: 18px; color: #64748b; cursor: pointer; }
.modal-body { padding: 20px; font-size: 13px; color: #94a3b8; line-height: 1.8; }
.modal-body b { color: #cbd5e1; }
</style>
