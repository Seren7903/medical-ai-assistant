<template>
  <aside class="sidebar">
    <div class="brand">
      <el-icon :size="28" color="var(--brand)"><FirstAidKit /></el-icon>
      <span class="brand-text">MediAssist</span>
    </div>
    <nav class="nav">
      <router-link
        v-for="item in navItems"
        :key="item.name"
        :to="{ name: item.name }"
        class="nav-item"
        :class="{ active: $route.name === item.name }"
      >
        <el-icon :size="18"><component :is="item.icon" /></el-icon>
        <span>{{ item.label }}</span>
      </router-link>
    </nav>
    <div class="sidebar-footer">
      <p class="user">{{ username }}</p>
      <p>DeepSeek 辅助决策</p>
      <p class="muted">仅供医生参考</p>
      <el-button link type="danger" class="logout" @click="logout">
        退出登录
      </el-button>
    </div>
  </aside>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { House, User, FirstAidKit, Setting } from '@element-plus/icons-vue'

const router = useRouter()
const username = localStorage.getItem('username') || '医生'

const logout = () => {
  localStorage.removeItem('access_token')
  localStorage.removeItem('username')
  ElMessage.success('已退出登录')
  router.push({ name: 'Login' })
}

const navItems = [
  { name: 'Dashboard', label: '首页', icon: 'House' },
  { name: 'Patients', label: '患者管理', icon: 'User' },
  { name: 'DiagnosisAssistant', label: 'AI 辅助诊断', icon: 'FirstAidKit' },
  { name: 'Settings', label: '系统设置', icon: 'Setting' },
]
</script>

<style scoped>
.sidebar {
  position: fixed;
  top: 0;
  left: 0;
  width: var(--sidebar-width);
  height: 100vh;
  background: var(--surface);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  padding: 24px 16px;
  z-index: var(--z-sticky);
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 32px;
}

.brand-text {
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--ink);
  letter-spacing: -0.02em;
}

.nav {
  display: flex;
  flex-direction: column;
  gap: 8px;
  flex: 1;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 14px;
  border-radius: 10px;
  color: var(--ink-muted);
  transition: background 150ms ease, color 150ms ease;
}

.nav-item:hover {
  background: var(--surface-2);
  color: var(--ink);
}

.nav-item.active {
  background: var(--brand-bg);
  color: var(--brand-hover);
  border-left: 3px solid var(--brand);
  padding-left: 11px;
}

.sidebar-footer {
  font-size: 0.75rem;
  color: var(--ink-muted);
  text-align: center;
  line-height: 1.5;
}

.sidebar-footer .user {
  font-weight: 600;
  color: var(--ink);
  margin-bottom: 6px;
}

.sidebar-footer .muted {
  opacity: 0.7;
}

.sidebar-footer .logout {
  margin-top: 8px;
  font-size: 0.75rem;
}

@media (max-width: 768px) {
  .sidebar {
    transform: translateX(-100%);
  }
}
</style>
