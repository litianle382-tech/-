<template>
  <div class="login-page">
    <canvas ref="particleCanvas"></canvas>
    <div class="login-container">
      <div class="login-brand">
        <div class="brand-icon">
          <svg width="48" height="48" viewBox="0 0 48 48" fill="none">
            <path d="M24 4L6 14v14c0 10.4 7.7 20.1 18 22.4C34.3 48.1 42 38.4 42 28V14L24 4z" fill="rgba(56,189,248,0.15)" stroke="#38bdf8" stroke-width="2"/>
            <path d="M24 16v12m0-12l-8 4m8-4l8 4" stroke="#38bdf8" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </div>
        <h1>TIX 威胁情报中心</h1>
        <p>Threat Intelligence eXchange Platform</p>
      </div>
      <div class="login-card">
        <div class="card-header">
          <span :class="['tab', { active: mode === 'login' }]" @click="switchMode('login')">用户登录</span>
          <span :class="['tab', { active: mode === 'register' }]" @click="switchMode('register')">账号注册</span>
        </div>
        <div class="input-group">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="input-icon"><path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
          <input v-model="form.username" placeholder="请输入用户名" @keyup.enter="handleSubmit" />
        </div>
        <div class="input-group">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="input-icon"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0110 0v4"/></svg>
          <input v-model="form.password" type="password" placeholder="请输入密码" @keyup.enter="handleSubmit" />
        </div>
        <button class="btn-submit" @click="handleSubmit" :disabled="loading">
          <span v-if="!loading">{{ mode === 'login' ? '登 录' : '注 册' }}</span>
          <span v-else class="spinner"></span>
        </button>
        <div class="form-extra" v-if="mode === 'login'">
          <label class="remember"><input type="checkbox" /> 记住账号</label>
          <a class="forgot" @click="msg='请联系管理员重置密码'; msgType='info'">忘记密码？</a>
        </div>
        <div v-if="msg" :class="['msg', msgType]">{{ msg }}</div>
      </div>
      <div class="login-footer">
        <span>STIX 2.1</span><span class="dot"></span>
        <span>MITRE ATT&CK</span><span class="dot"></span>
        <span>多源聚合引擎</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import { useUserStore } from '../store'

const router = useRouter()
const store = useUserStore()
const mode = ref('login')
const loading = ref(false)
const msg = ref('')
const msgType = ref('')
const form = reactive({ username: '', password: '' })
const particleCanvas = ref(null)
let animId = null

function switchMode(m) { mode.value = m; msg.value = ''; form.username = ''; form.password = '' }

async function handleSubmit() {
  if (!form.username || !form.password) { msg.value = '请填写用户名和密码'; msgType.value = 'error'; return }
  loading.value = true; msg.value = ''
  try {
    const endpoint = mode.value === 'login' ? '/api/auth/login' : '/api/auth/register'
    const { data } = await api.post(endpoint, form)
    if (mode.value === 'login') {
      store.setAuth(data.access_token, data.username, data.role)
      msg.value = '登录成功，正在进入系统...'; msgType.value = 'success'
      setTimeout(() => router.push('/dashboard'), 600)
    } else {
      msg.value = '注册成功，请登录'; msgType.value = 'success'
      switchMode('login')
    }
  } catch (e) {
    if (e.response?.data?.detail) {
      msg.value = e.response.data.detail
    } else if (e.code === 'ERR_NETWORK' || !e.response) {
      msg.value = '无法连接到服务器，请检查后端是否已启动'
    } else {
      msg.value = '操作失败，请稍后重试'
    }
    msgType.value = 'error'
  } finally { loading.value = false }
}

// 粒子背景动画
onMounted(() => {
  const cvs = particleCanvas.value
  if (!cvs) return
  const ctx = cvs.getContext('2d')
  const resize = () => { cvs.width = window.innerWidth; cvs.height = window.innerHeight }
  resize(); window.addEventListener('resize', resize)
  const particles = Array.from({ length: 50 }, () => ({
    x: Math.random() * cvs.width, y: Math.random() * cvs.height,
    r: Math.random() * 1.5 + 0.5,
    vx: (Math.random() - 0.5) * 0.3, vy: (Math.random() - 0.5) * 0.3,
  }))
  function animate() {
    ctx.clearRect(0, 0, cvs.width, cvs.height)
    particles.forEach(p => {
      p.x += p.vx; p.y += p.vy
      if (p.x < 0 || p.x > cvs.width) p.vx *= -1
      if (p.y < 0 || p.y > cvs.height) p.vy *= -1
      ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2)
      ctx.fillStyle = 'rgba(56,189,248,0.3)'; ctx.fill()
    })
    // 连线
    for (let i = 0; i < particles.length; i++) {
      for (let j = i + 1; j < particles.length; j++) {
        const dx = particles[i].x - particles[j].x
        const dy = particles[i].y - particles[j].y
        const dist = Math.sqrt(dx * dx + dy * dy)
        if (dist < 120) {
          ctx.beginPath(); ctx.moveTo(particles[i].x, particles[i].y)
          ctx.lineTo(particles[j].x, particles[j].y)
          ctx.strokeStyle = `rgba(56,189,248,${0.08 * (1 - dist / 120)})`
          ctx.stroke()
        }
      }
    }
    animId = requestAnimationFrame(animate)
  }
  animate()
})
onUnmounted(() => { if (animId) cancelAnimationFrame(animId) })
</script>

<style scoped>
.login-page { min-height: 100vh; display: flex; align-items: center; justify-content: center; background: #060b14; position: relative; }
canvas { position: absolute; inset: 0; pointer-events: none; }
.login-container { position: relative; z-index: 2; text-align: center; }
.login-brand { margin-bottom: 32px; }
.login-brand h1 { font-size: 28px; font-weight: 700; color: #f1f5f9; letter-spacing: 2px; margin-top: 12px; }
.login-brand p { font-size: 13px; color: #64748b; margin-top: 6px; letter-spacing: 1px; text-transform: uppercase; }
.brand-icon { display: inline-block; }

.login-card {
  width: 380px; margin: 0 auto;
  background: rgba(15, 23, 42, 0.9); border: 1px solid rgba(56, 189, 248, 0.12);
  border-radius: 16px; padding: 32px; backdrop-filter: blur(20px);
}
.card-header { display: flex; gap: 0; margin-bottom: 28px; border-bottom: 1px solid rgba(255,255,255,0.05); }
.tab { flex: 1; padding: 10px; font-size: 15px; color: #64748b; cursor: pointer; border-bottom: 2px solid transparent; transition: all 0.3s; }
.tab.active { color: #38bdf8; border-bottom-color: #38bdf8; }
.input-group { position: relative; margin-bottom: 18px; }
.input-icon { position: absolute; left: 14px; top: 50%; transform: translateY(-50%); width: 18px; height: 18px; color: #475569; pointer-events: none; z-index: 1; }
.input-group input {
  width: 100%; padding: 12px 14px 12px 40px; background: rgba(15, 23, 42, 0.8);
  border: 1px solid rgba(255,255,255,0.06); border-radius: 8px; color: #f1f5f9;
  font-size: 14px; outline: none; transition: border-color 0.3s;
}
.input-group input:focus { border-color: rgba(56, 189, 248, 0.5); }
.input-group input::placeholder { color: #475569; }
.btn-submit {
  width: 100%; padding: 12px; margin-top: 8px; background: linear-gradient(135deg, #38bdf8, #0ea5e9);
  color: #0f172a; border: none; border-radius: 8px; font-size: 16px; font-weight: 600;
  cursor: pointer; transition: all 0.3s; letter-spacing: 4px;
}
.btn-submit:hover:not(:disabled) { box-shadow: 0 0 24px rgba(56, 189, 248, 0.4); transform: translateY(-1px); }
.btn-submit:disabled { opacity: 0.5; cursor: not-allowed; }
.spinner { display: inline-block; width: 20px; height: 20px; border: 2px solid #0f172a; border-top-color: transparent; border-radius: 50%; animation: spin 0.6s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
.msg { margin-top: 14px; font-size: 13px; text-align: center; }
.msg.error { color: #f43f5e; }
.msg.success { color: #10b981; }
.msg.info { color: #38bdf8; }
.form-extra { display: flex; justify-content: space-between; align-items: center; margin-top: 14px; }
.remember { font-size: 12px; color: #64748b; display: flex; align-items: center; gap: 4px; cursor: pointer; }
.remember input { accent-color: #38bdf8; }
.forgot { font-size: 12px; color: #475569; cursor: pointer; text-decoration: none; transition: color 0.2s; }
.forgot:hover { color: #38bdf8; }
.login-footer { margin-top: 28px; display: flex; align-items: center; justify-content: center; gap: 10px; font-size: 11px; color: #475569; }
.dot { width: 3px; height: 3px; background: #334155; border-radius: 50%; }
</style>
