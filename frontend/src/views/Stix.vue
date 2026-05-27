<template>
  <div class="stix-page">
    <div class="page-title">STIX 2.1 威胁情报交换</div>

    <div class="stix-grid">
      <!-- 导出 -->
      <div class="stix-card">
        <div class="card-icon export">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
        </div>
        <h3>导出 STIX Bundle</h3>
        <p>将数据库情报导出为 STIX 2.1 Bundle JSON，支持与 MISP、OpenCTI 互通</p>
        <div class="stix-form">
          <select v-model="exportFilter">
            <option value="">全部状态</option><option value="待处理">待处理</option><option value="已处置">已处置</option>
          </select>
          <select v-model="exportLimit">
            <option :value="20">20条</option><option :value="50">50条</option><option :value="100">100条</option><option :value="200">200条</option>
          </select>
        </div>
        <button class="stix-btn" @click="exportStix" :disabled="exporting">
          {{ exporting ? '导出中...' : '导出 Bundle JSON' }}
        </button>
      </div>

      <!-- 导入 (仅管理员) -->
      <div v-if="store.role === 'admin'" class="stix-card">
        <div class="card-icon import">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
        </div>
        <h3>导入 STIX Bundle</h3>
        <p>导入外部 STIX Bundle JSON，自动解析 Indicator 并入库</p>
        <label class="file-upload">
          <input type="file" accept=".json" @change="handleFile" />
          <span>{{ importFileName || '点击选择文件 (.json)' }}</span>
        </label>
        <button class="stix-btn import" @click="importStix" :disabled="importing || !importFile">
          {{ importing ? '导入中...' : '导入情报' }}
        </button>
      </div>
    </div>

    <!-- JSON 预览 -->
    <div class="page-title" style="margin-top:24px">Bundle 预览</div>
    <div class="json-preview">
      <pre>{{ previewText || '导出 STIX Bundle 后此处预览 JSON ...' }}</pre>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import api from '../api'
import { useUserStore } from '../store'
const store = useUserStore()

const exportFilter = ref('')
const exportLimit = ref(50)
const exporting = ref(false)
const importFile = ref(null)
const importFileName = ref('')
const importing = ref(false)
const previewText = ref('')

async function exportStix() {
  exporting.value = true
  try {
    const params = { limit: exportLimit.value }
    if (exportFilter.value) params.status = exportFilter.value
    const { data } = await api.get('/api/stix/export', { params })
    previewText.value = JSON.stringify(data, null, 2)
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url; a.download = 'tix_stix_bundle.json'; a.click()
    URL.revokeObjectURL(url)
    alert(`导出成功: ${data.objects?.length || 0} 个 STIX 对象`)
  } catch (e) { alert('导出失败'); }
  finally { exporting.value = false }
}

function handleFile(e) {
  importFile.value = e.target.files[0]
  importFileName.value = e.target.files[0]?.name || ''
}

async function importStix() {
  if (!importFile.value) return
  importing.value = true
  try {
    const text = await importFile.value.text()
    const bundle = JSON.parse(text)
    const { data } = await api.post('/api/stix/import', bundle)
    alert(data.message)
    importFile.value = null; importFileName.value = ''
  } catch (e) { alert('导入失败: ' + (e.response?.data?.detail || e.message)); }
  finally { importing.value = false }
}
</script>

<style scoped>
.page-title { font-size: 16px; font-weight: 600; color: #e2e8f0; margin-bottom: 16px; }
.stix-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.stix-card {
  background: rgba(15,23,42,0.7); border: 1px solid rgba(255,255,255,0.04);
  border-radius: 14px; padding: 24px; text-align: center;
}
.card-icon { width: 48px; height: 48px; border-radius: 12px; display: inline-grid; place-items: center; margin-bottom: 14px; }
.card-icon svg { width: 24px; height: 24px; }
.card-icon.export { background: rgba(56,189,248,0.1); color: #38bdf8; }
.card-icon.import { background: rgba(16,185,129,0.1); color: #10b981; }
.stix-card h3 { font-size: 16px; font-weight: 600; color: #e2e8f0; margin-bottom: 6px; }
.stix-card p { font-size: 12px; color: #64748b; margin-bottom: 16px; line-height: 1.6; }
.stix-form { display: flex; gap: 8px; justify-content: center; margin-bottom: 14px; }
.stix-form select {
  padding: 8px 12px; background: rgba(15,23,42,0.8); border: 1px solid rgba(255,255,255,0.06);
  border-radius: 8px; color: #94a3b8; font-size: 13px; outline: none; cursor: pointer;
}
.stix-btn {
  padding: 10px 32px; font-size: 14px; font-weight: 600; border-radius: 8px; cursor: pointer; transition: all 0.2s;
  background: rgba(56,189,248,0.1); border: 1px solid rgba(56,189,248,0.25); color: #38bdf8;
}
.stix-btn:hover:not(:disabled) { background: rgba(56,189,248,0.2); box-shadow: 0 0 16px rgba(56,189,248,0.1); }
.stix-btn.import { background: rgba(16,185,129,0.1); border-color: rgba(16,185,129,0.25); color: #10b981; }
.stix-btn.import:hover:not(:disabled) { background: rgba(16,185,129,0.2); box-shadow: 0 0 16px rgba(16,185,129,0.1); }
.stix-btn:disabled { opacity: 0.4; cursor: not-allowed; }

.file-upload {
  display: block; padding: 12px; margin-bottom: 14px; border-radius: 8px; cursor: pointer; transition: all 0.2s;
  background: rgba(15,23,42,0.8); border: 1px dashed rgba(255,255,255,0.08);
}
.file-upload:hover { border-color: rgba(16,185,129,0.3); }
.file-upload input { display: none; }
.file-upload span { font-size: 13px; color: #64748b; }

.json-preview { background: rgba(8,12,20,0.8); border: 1px solid rgba(255,255,255,0.04); border-radius: 10px; padding: 16px; max-height: 400px; overflow: auto; }
.json-preview pre { font-family: 'SF Mono', 'Fira Code', monospace; font-size: 12px; color: #94a3b8; white-space: pre-wrap; word-break: break-all; }
</style>
