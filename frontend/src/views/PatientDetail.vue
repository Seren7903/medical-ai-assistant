<template>
  <div class="page" v-loading="loading">
    <header class="page-header">
      <div>
        <h1>{{ patient.display_name || '患者详情' }}</h1>
        <p class="subtitle">
          假名 ID：{{ patient.pseudonym_id }} · {{ patient.gender }} · {{ patient.age }}岁 · {{ patient.display_phone }}
        </p>
      </div>
      <div class="actions">
        <el-button @click="$router.push({ name: 'Patients' })">返回列表</el-button>
        <el-button type="warning" @click="decrypt">解密查看</el-button>
        <el-button type="primary" @click="createCase">
          <el-icon class="mr-8"><Plus /></el-icon> 新增病例
        </el-button>
      </div>
    </header>

    <el-row :gutter="24">
      <el-col :xs="24" :md="8">
        <section class="card">
          <h2>基本信息</h2>
          <div class="info-row">
            <span class="label">数据分级</span>
            <el-tag :type="levelType(patient.data_level)" size="small">{{ patient.data_level }}</el-tag>
          </div>
          <div class="info-row">
            <span class="label">知情同意</span>
            <el-tag :type="patient.informed_consent ? 'success' : 'danger'" size="small">
              {{ patient.informed_consent ? '已签署' : '未签署' }}
            </el-tag>
          </div>
          <div class="info-row">
            <span class="label">过敏史</span>
            <p class="value">{{ patient.allergy_history || '无' }}</p>
          </div>
          <div class="info-row">
            <span class="label">既往史</span>
            <p class="value">{{ patient.past_history || '无' }}</p>
          </div>
        </section>
      </el-col>

      <el-col :xs="24" :md="16">
        <section class="card">
          <h2>病例记录</h2>
          <el-empty v-if="cases.length === 0" description="暂无病例，点击右上角新增" />
          <div v-else class="case-list">
            <div v-for="c in cases" :key="c.id" class="case-item">
              <div class="case-header">
                <span class="case-time">{{ formatDate(c.created_at) }}</span>
                <div>
                  <el-button link type="primary" @click="editCase(c)">编辑</el-button>
                  <el-button link type="danger" @click="removeCase(c)">删除</el-button>
                </div>
              </div>
              <p><strong>主诉：</strong>{{ c.chief_complaint }}</p>
              <p v-if="c.icd10_code"><strong>ICD-10：</strong>{{ c.icd10_code }} {{ c.icd10_name }}</p>
              <p v-if="c.present_illness"><strong>现病史：</strong>{{ c.present_illness }}</p>
              <p v-if="c.vital_signs"><strong>生命体征：</strong>{{ c.vital_signs }}</p>
              <p v-if="c.physical_exam"><strong>体格检查：</strong>{{ c.physical_exam }}</p>
              <p v-if="c.auxiliary_exam"><strong>辅助检查：</strong>{{ c.auxiliary_exam }}</p>

              <div v-if="c.ai_suggestion" class="ai-box">
                <div class="ai-label">AI 辅助建议（{{ c.model_source }} / {{ c.model_name }}）</div>
                <pre>{{ c.ai_suggestion }}</pre>
              </div>

              <el-button v-else link type="primary" @click="goDiagnose(c)">
                获取 AI 辅助建议
              </el-button>
            </div>
          </div>
        </section>
      </el-col>
    </el-row>

    <el-dialog v-model="decryptVisible" title="解密查看完整信息" width="520px">
      <el-descriptions :column="1" border v-if="decryptData">
        <el-descriptions-item label="假名 ID">{{ decryptData.pseudonym_id }}</el-descriptions-item>
        <el-descriptions-item label="真实姓名">{{ decryptData.name }}</el-descriptions-item>
        <el-descriptions-item label="联系电话">{{ decryptData.phone }}</el-descriptions-item>
        <el-descriptions-item label="身份证号">{{ decryptData.id_card }}</el-descriptions-item>
        <el-descriptions-item label="医保号">{{ decryptData.medical_insurance }}</el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="decryptVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { getPatient, listCases, deleteCase, decryptPatient } from '@/api'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const patient = ref({})
const cases = ref([])
const decryptVisible = ref(false)
const decryptData = ref(null)

const formatDate = (value) => {
  if (!value) return '-'
  return new Date(value).toLocaleString('zh-CN')
}

const levelType = (level) => {
  const map = { '普通': 'info', '重症': 'warning', '传染病': 'danger', '妇幼特殊': 'danger' }
  return map[level] || 'info'
}

const loadData = async () => {
  loading.value = true
  try {
    const id = route.params.id
    const [p, c] = await Promise.all([getPatient(id), listCases({ patient_id: id })])
    patient.value = p
    cases.value = c
  } catch (err) {
    // 错误已由拦截器处理
  } finally {
    loading.value = false
  }
}

const decrypt = async () => {
  try {
    decryptData.value = await decryptPatient(patient.value.id)
    decryptVisible.value = true
  } catch (err) {
    // 错误已由拦截器处理
  }
}

const createCase = () => {
  router.push({ name: 'NewCase', params: { patientId: patient.value.id } })
}

const editCase = (c) => {
  router.push({ name: 'EditCase', params: { id: c.id } })
}

const removeCase = async (c) => {
  try {
    await ElMessageBox.confirm('确定删除这条病例记录吗？', '提示', { type: 'warning' })
    await deleteCase(c.id)
    ElMessage.success('删除成功')
    await loadData()
  } catch (err) {
    if (err !== 'cancel') {
      // 错误已由拦截器处理
    }
  }
}

const goDiagnose = (c) => {
  router.push({
    name: 'DiagnosisAssistant',
    query: {
      patient_id: patient.value.id,
      case_id: c.id,
      chief_complaint: c.chief_complaint,
      present_illness: c.present_illness || '',
      vital_signs: c.vital_signs || '',
      physical_exam: c.physical_exam || '',
      auxiliary_exam: c.auxiliary_exam || '',
    },
  })
}

onMounted(loadData)
</script>

<style scoped>
.page {
  max-width: var(--max-content-width);
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
}

.page-header h1 {
  font-size: 1.75rem;
  font-weight: 700;
  letter-spacing: -0.02em;
}

.subtitle {
  color: var(--ink-muted);
  margin-top: 4px;
}

.actions {
  display: flex;
  gap: 12px;
}

.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-card);
  padding: 24px;
  margin-bottom: 24px;
}

.card h2 {
  font-size: 1.125rem;
  font-weight: 600;
  margin-bottom: 16px;
}

.info-row {
  margin-bottom: 16px;
}

.label {
  display: block;
  color: var(--ink-muted);
  font-size: 0.875rem;
  margin-bottom: 4px;
}

.value {
  color: var(--ink);
  white-space: pre-wrap;
}

.case-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.case-item {
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 16px;
  background: #fff;
}

.case-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.case-time {
  color: var(--ink-muted);
  font-size: 0.875rem;
}

.case-item p {
  margin: 6px 0;
  color: var(--ink);
}

.ai-box {
  margin-top: 12px;
  background: var(--brand-bg);
  border-left: 4px solid var(--brand);
  border-radius: 8px;
  padding: 12px;
}

.ai-label {
  font-weight: 600;
  color: var(--brand-hover);
  margin-bottom: 8px;
}

.ai-box pre {
  margin: 0;
  white-space: pre-wrap;
  font-family: inherit;
  color: var(--ink);
  line-height: 1.7;
}

.mr-8 {
  margin-right: 8px;
}
</style>
