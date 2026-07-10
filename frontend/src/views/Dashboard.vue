<template>
  <div class="page">
    <header class="page-header">
      <h1>工作台</h1>
      <p class="subtitle">基于 DeepSeek 大模型的智慧医疗辅助决策系统</p>
    </header>

    <section class="stats-grid">
      <div class="stat-card">
        <div class="stat-value">{{ stats.patientCount }}</div>
        <div class="stat-label">患者总数</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{{ stats.caseCount }}</div>
        <div class="stat-label">病例总数</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{{ stats.todayCaseCount }}</div>
        <div class="stat-label">今日病例</div>
      </div>
      <div class="stat-card">
        <div class="stat-value brand">{{ settings.default_model_source === 'local' ? settings.ollama_model : settings.deepseek_model }}</div>
        <div class="stat-label">当前模型</div>
      </div>
    </section>

    <section class="quick-actions">
      <h2>快捷操作</h2>
      <div class="actions">
        <el-button type="primary" size="large" @click="$router.push({ name: 'Patients' })">
          <el-icon class="mr-8"><Plus /></el-icon> 新建患者
        </el-button>
        <el-button size="large" @click="$router.push({ name: 'DiagnosisAssistant' })">
          <el-icon class="mr-8"><FirstAidKit /></el-icon> AI 辅助诊断
        </el-button>
        <el-button size="large" @click="$router.push({ name: 'Settings' })">
          <el-icon class="mr-8"><Setting /></el-icon> 模型设置
        </el-button>
      </div>
    </section>

    <section class="recent-cases">
      <h2>最近病例</h2>
      <el-table :data="recentCases" v-loading="loading" stripe style="width: 100%">
        <el-table-column prop="chief_complaint" label="主诉" show-overflow-tooltip />
        <el-table-column prop="icd10_code" label="ICD-10" width="120" />
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button link type="primary" @click="viewCase(row)">查看</el-button>
          </template>
        </el-table-column>
      </el-table>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Plus, FirstAidKit, Setting } from '@element-plus/icons-vue'
import { listPatients, listCases, getSettings } from '@/api'

const router = useRouter()
const loading = ref(false)
const stats = ref({ patientCount: 0, caseCount: 0, todayCaseCount: 0 })
const recentCases = ref([])
const settings = ref({
  default_model_source: 'local',
  ollama_model: '',
  deepseek_model: '',
})

const formatDate = (value) => {
  if (!value) return '-'
  return new Date(value).toLocaleString('zh-CN')
}

const viewCase = (row) => {
  router.push({ name: 'PatientDetail', params: { id: row.patient_id } })
}

const loadData = async () => {
  loading.value = true
  try {
    const [patients, cases, cfg] = await Promise.all([
      listPatients(),
      listCases(),
      getSettings(),
    ])
    stats.value.patientCount = patients.length
    stats.value.caseCount = cases.length

    const today = new Date().toDateString()
    stats.value.todayCaseCount = cases.filter((c) => new Date(c.created_at).toDateString() === today).length

    recentCases.value = cases.slice(0, 5)
    settings.value = cfg
  } catch (err) {
    ElMessage.error(err.message)
  } finally {
    loading.value = false
  }
}

onMounted(loadData)
</script>

<style scoped>
.page {
  max-width: var(--max-content-width);
  margin: 0 auto;
}

.page-header {
  margin-bottom: 32px;
}

.page-header h1 {
  font-size: 2rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  margin-bottom: 8px;
}

.subtitle {
  color: var(--ink-muted);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 32px;
}

.stat-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-card);
  padding: 20px;
}

.stat-value {
  font-size: 1.75rem;
  font-weight: 700;
  color: var(--ink);
  margin-bottom: 4px;
}

.stat-value.brand {
  color: var(--brand);
  font-size: 1.25rem;
}

.stat-label {
  color: var(--ink-muted);
  font-size: 0.875rem;
}

.quick-actions,
.recent-cases {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-card);
  padding: 24px;
  margin-bottom: 24px;
}

.quick-actions h2,
.recent-cases h2 {
  font-size: 1.125rem;
  font-weight: 600;
  margin-bottom: 16px;
}

.actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.mr-8 {
  margin-right: 8px;
}
</style>
