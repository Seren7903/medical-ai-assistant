<template>
  <div class="page">
    <header class="page-header">
      <h1>AI 辅助诊断</h1>
      <p class="subtitle">输入病例信息，获取 DeepSeek 大模型的结构化建议</p>
    </header>

    <el-row :gutter="24">
      <el-col :xs="24" :md="10">
        <section class="card">
          <h2>病例信息</h2>
          <el-form :model="form" :rules="rules" ref="formRef" label-position="top">
            <el-form-item label="选择患者" prop="patient_id">
              <el-select-v2
                v-model="form.patient_id"
                :options="patientOptions"
                placeholder="选择患者"
                style="width: 100%"
                filterable
                @change="onPatientChange"
              />
            </el-form-item>

            <el-form-item label="模型来源">
              <el-radio-group v-model="form.model_source">
                <el-radio label="local">本地模型（数据不出院）</el-radio>
                <el-radio label="cloud">云端 DeepSeek</el-radio>
              </el-radio-group>
            </el-form-item>

            <el-form-item label="主诉" prop="chief_complaint">
              <el-input v-model="form.chief_complaint" type="textarea" :rows="2" />
            </el-form-item>
            <el-form-item label="现病史">
              <el-input v-model="form.present_illness" type="textarea" :rows="3" />
            </el-form-item>
            <el-form-item label="生命体征">
              <el-input v-model="form.vital_signs" type="textarea" :rows="2" />
            </el-form-item>
            <el-form-item label="体格检查">
              <el-input v-model="form.physical_exam" type="textarea" :rows="3" />
            </el-form-item>
            <el-form-item label="辅助检查">
              <el-input v-model="form.auxiliary_exam" type="textarea" :rows="2" />
            </el-form-item>

            <el-form-item>
              <el-button type="primary" @click="runDiagnosis" :loading="loading" size="large" style="width: 100%">
                <el-icon class="mr-8"><FirstAidKit /></el-icon> 获取 AI 辅助建议
              </el-button>
            </el-form-item>
          </el-form>
        </section>
      </el-col>

      <el-col :xs="24" :md="14">
        <section class="card result-card">
          <h2>AI 建议结果</h2>
          <el-empty v-if="!result && !loading" description="左侧填写信息后点击按钮生成建议" />
          <div v-if="loading" class="loading-box">
            <el-icon class="is-loading" :size="28"><Loading /></el-icon>
            <p>正在调用本地大模型，请稍候…</p>
          </div>
          <div v-else-if="result" class="result-body">
            <el-alert
              :title="`辅助建议（来源：${result.model_source} / ${result.model_name}），仅供医生参考`"
              type="warning"
              :closable="false"
              show-icon
              style="margin-bottom: 16px"
            />

            <div class="result-section">
              <h3>鉴别诊断</h3>
              <p>{{ result.differential_diagnosis }}</p>
            </div>
            <div class="result-section">
              <h3>建议检查</h3>
              <p>{{ result.suggested_exams }}</p>
            </div>
            <div class="result-section">
              <h3>处理建议</h3>
              <p>{{ result.treatment_advice }}</p>
            </div>
            <div class="result-section danger">
              <h3>警示信号</h3>
              <p>{{ result.warning_signs }}</p>
            </div>
          </div>
        </section>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { FirstAidKit, Loading } from '@element-plus/icons-vue'
import { listPatients, getPatient, diagnose } from '@/api'

const route = useRoute()
const loading = ref(false)
const formRef = ref(null)
const patients = ref([])
const result = ref(null)

const form = reactive({
  patient_id: null,
  case_id: null,
  model_source: 'local',
  chief_complaint: '',
  present_illness: '',
  vital_signs: '',
  physical_exam: '',
  auxiliary_exam: '',
})

const patientOptions = computed(() =>
  patients.value.map((p) => ({ value: p.id, label: `${p.display_name} (${p.gender}, ${p.age}岁)` }))
)

const rules = {
  patient_id: [{ required: true, message: '请选择患者', trigger: 'change' }],
  chief_complaint: [{ required: true, message: '请输入主诉', trigger: 'blur' }],
}

const onPatientChange = async (pid) => {
  const p = await getPatient(pid)
  if (p) {
    // 患者既往史/过敏史已在后端处理，无需前端显式拼接
  }
}

const runDiagnosis = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  loading.value = true
  result.value = null
  try {
    result.value = await diagnose(form)
    ElMessage.success('建议已生成')
  } catch (err) {
    ElMessage.error(err.message)
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  try {
    patients.value = await listPatients()
    const q = route.query
    if (q.patient_id) form.patient_id = Number(q.patient_id)
    if (q.case_id) form.case_id = Number(q.case_id)
    if (q.chief_complaint) form.chief_complaint = q.chief_complaint
    if (q.present_illness) form.present_illness = q.present_illness
    if (q.vital_signs) form.vital_signs = q.vital_signs
    if (q.physical_exam) form.physical_exam = q.physical_exam
    if (q.auxiliary_exam) form.auxiliary_exam = q.auxiliary_exam
  } catch (err) {
    ElMessage.error(err.message)
  }
})
</script>

<style scoped>
.page {
  max-width: var(--max-content-width);
  margin: 0 auto;
}

.page-header {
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

.loading-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48px;
  color: var(--ink-muted);
}

.result-section {
  margin-bottom: 20px;
}

.result-section h3 {
  font-size: 1rem;
  font-weight: 600;
  color: var(--brand-hover);
  margin-bottom: 8px;
}

.result-section p {
  color: var(--ink);
  white-space: pre-wrap;
  line-height: 1.7;
}

.result-section.danger h3 {
  color: var(--danger);
}

.mr-8 {
  margin-right: 8px;
}
</style>
