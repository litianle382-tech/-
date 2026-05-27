<template>
  <div class="app-layout">
    <!-- 移动端遮罩 -->
    <div v-if="sidebarOpen" class="overlay" @click="sidebarOpen = false"></div>

    <aside :class="['sidebar', { open: sidebarOpen }]">
      <div class="sidebar-brand" @click="$router.push('/dashboard')" style="cursor:pointer">
        <svg width="32" height="32" viewBox="0 0 48 48" fill="none">
          <path d="M24 4L6 14v14c0 10.4 7.7 20.1 18 22.4C34.3 48.1 42 38.4 42 28V14L24 4z" fill="rgba(56,189,248,0.12)" stroke="#38bdf8" stroke-width="2"/>
          <path d="M24 16v12m0-12l-8 4m8-4l8 4" stroke="#38bdf8" stroke-width="2" stroke-linecap="round"/>
        </svg>
        <div>
          <span class="brand-name">TIX</span>
          <span class="brand-sub">威胁情报平台</span>
        </div>
      </div>

      <nav class="sidebar-nav">
        <router-link to="/dashboard" class="nav-item" @click="closeSidebar">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg>
          <span>态势感知</span>
        </router-link>
        <router-link to="/alerts" class="nav-item" @click="closeSidebar">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="4"/><line x1="12" y1="2" x2="12" y2="4"/><line x1="12" y1="20" x2="12" y2="22"/><line x1="2" y1="12" x2="4" y2="12"/><line x1="20" y1="12" x2="22" y2="12"/></svg>
          <span>告警研判</span>
        </router-link>
        <router-link v-if="store.role === 'admin'" to="/intelligence" class="nav-item" @click="closeSidebar">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 16V8a2 2 0 00-1-1.73l-7-4a2 2 0 00-2 0l-7 4A2 2 0 003 8v8a2 2 0 001 1.73l7 4a2 2 0 002 0l7-4A2 2 0 0021 16z"/></svg>
          <span>情报采集</span>
        </router-link>
        <router-link to="/attack" class="nav-item" @click="closeSidebar">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><circle cx="12" cy="17" r="0.5" fill="currentColor"/></svg>
          <span>ATT&CK矩阵</span>
        </router-link>
        <router-link to="/stix" class="nav-item" @click="closeSidebar">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>
          <span>STIX管理</span>
        </router-link>
        <router-link to="/reports" class="nav-item" @click="closeSidebar">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/></svg>
          <span>审计报表</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <div class="status-row"><span class="dot online"></span>系统运行中</div>
        <div class="status-row"><span class="dot sync"></span>{{ store.role === 'admin' ? '手动采集模式 (管理员)' : '只读模式' }}</div>
        <div class="user-row">
          <span class="avatar">{{ store.username?.[0]?.toUpperCase() }}</span>
          <span class="user-name">{{ store.username }}</span>
          <svg @click="handleLogout" class="logout-btn" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 21H5a2 2 0 01-2-2V5a2 2 0 012-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>
        </div>
      </div>
    </aside>

    <main class="main-area">
      <header class="topbar">
        <div class="topbar-left">
          <button class="hamburger" @click="sidebarOpen = !sidebarOpen">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
          </button>
          <div class="breadcrumb">
            <span class="sep">/</span>
            <span class="current">{{ route.meta.title }}</span>
          </div>
        </div>
        <div class="topbar-meta" v-if="timeNow">{{ timeNow }}</div>
      </header>
      <div class="content">
        <router-view />
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../store'

const route = useRoute()
const router = useRouter()
const store = useUserStore()
const timeNow = ref('')
const sidebarOpen = ref(false)
let timer = null

function closeSidebar() { sidebarOpen.value = false }
function handleLogout() { store.logout(); router.push('/login') }

onMounted(() => {
  const update = () => {
    const d = new Date()
    timeNow.value = d.toLocaleString('zh-CN', { year:'numeric', month:'2-digit', day:'2-digit', hour:'2-digit', minute:'2-digit', second:'2-digit' })
  }
  update(); timer = setInterval(update, 1000)
})
onUnmounted(() => { if (timer) clearInterval(timer) })
</script>

<style scoped>
.app-layout { display: flex; width: 100%; min-width: 0; min-height: 100vh; background: #080c14; }

.overlay { display: none; }

/* ---- 侧边栏 ---- */
.sidebar {
  width: 220px; display: flex; flex-direction: column; flex-shrink: 0;
  background: #0b101b; border-right: 1px solid rgba(255,255,255,0.04);
  user-select: none; z-index: 50; transition: transform 0.25s;
}
.sidebar-brand { display: flex; align-items: center; gap: 12px; padding: 20px 18px; border-bottom: 1px solid rgba(255,255,255,0.04); }
.brand-name { font-size: 20px; font-weight: 800; color: #f1f5f9; letter-spacing: 1px; }
.brand-sub { display: block; font-size: 11px; color: #64748b; letter-spacing: 1px; }
.sidebar-nav { flex: 1; padding: 12px 10px; display: flex; flex-direction: column; gap: 2px; }
.nav-item {
  display: flex; align-items: center; gap: 12px; padding: 10px 12px;
  border-radius: 8px; color: #64748b; text-decoration: none; font-size: 14px;
  transition: all 0.2s;
}
.nav-item svg { width: 20px; height: 20px; flex-shrink: 0; }
.nav-item:hover { background: rgba(255,255,255,0.03); color: #cbd5e1; }
.nav-item.router-link-active { background: rgba(56, 189, 248, 0.08); color: #38bdf8; }
.nav-item.router-link-active svg { filter: drop-shadow(0 0 4px rgba(56,189,248,0.4)); }

.sidebar-footer { padding: 14px 18px; border-top: 1px solid rgba(255,255,255,0.04); }
.status-row { display: flex; align-items: center; gap: 8px; font-size: 11px; color: #475569; margin-bottom: 6px; }
.dot { width: 6px; height: 6px; border-radius: 50%; }
.dot.online { background: #10b981; box-shadow: 0 0 6px #10b981; }
.dot.sync { background: #38bdf8; }
.user-row { display: flex; align-items: center; gap: 8px; margin-top: 10px; padding-top: 10px; border-top: 1px solid rgba(255,255,255,0.04); }
.avatar { width: 26px; height: 26px; border-radius: 6px; background: linear-gradient(135deg, #38bdf8, #0ea5e9); color: #080c14; display: grid; place-items: center; font-size: 12px; font-weight: 700; flex-shrink: 0; }
.user-name { font-size: 13px; color: #94a3b8; flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.logout-btn { width: 18px; height: 18px; color: #475569; cursor: pointer; transition: color 0.2s; flex-shrink: 0; }
.logout-btn:hover { color: #f43f5e; }

/* ---- 主区域 ---- */
.main-area { flex: 1; display: flex; flex-direction: column; overflow: hidden; min-width: 0; }
.topbar {
  height: 52px; display: flex; align-items: center; justify-content: space-between;
  padding: 0 20px; border-bottom: 1px solid rgba(255,255,255,0.04);
  background: rgba(11, 16, 27, 0.7); backdrop-filter: blur(8px); flex-shrink: 0;
}
.topbar-left { display: flex; align-items: center; gap: 12px; min-width: 0; }
.hamburger {
  display: none; width: 32px; height: 32px; padding: 4px; cursor: pointer;
  background: none; border: none; color: #64748b; border-radius: 6px;
}
.hamburger:hover { background: rgba(255,255,255,0.04); color: #cbd5e1; }
.hamburger svg { width: 20px; height: 20px; }
.breadcrumb { font-size: 13px; color: #64748b; }
.breadcrumb .sep { margin-right: 6px; color: #334155; }
.breadcrumb .current { color: #94a3b8; }
.topbar-meta { font-size: 12px; color: #475569; font-family: monospace; }
.content { flex: 1; min-width: 0; min-height: 0; padding: 20px 24px; overflow: auto; }

/* ---- 响应式 ---- */
@media (max-width: 768px) {
  .hamburger { display: block; }

  .sidebar {
    position: fixed; left: 0; top: 0; bottom: 0;
    transform: translateX(-100%);
  }
  .sidebar.open { transform: translateX(0); }

  .overlay {
    display: block; position: fixed; inset: 0; background: rgba(0,0,0,0.5);
    z-index: 40;
  }

  .content { padding: 14px 12px; }
  .topbar-meta { display: none; }
}
</style>
