<template>
  <div class="page">
    <header class="page-header">
      <h1>{{ isEdit ? '编辑病例' : '新增病例' }}</h1>
    </header>

    <section class="card">
      <el-form :model="form" :rules="rules" ref="formRef" label-position="top">
        <el-form-item label="患者" prop="patient_id" v-if="!isEdit">
          <el-select-v2
            v-model="form.patient_id"
            :options="patientOptions"
            placeholder="选择患者"
            style="width: 100%"
            filterable
          />
        </el-form-item>

        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="ICD-10 编码">
              <el-input v-model="form.icd10_code" placeholder="如 J44.1" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="ICD-10 名称">
              <el-input v-model="form.icd10_name" placeholder="如 慢性阻塞性肺病" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="主诉" prop="chief_complaint">
          <el-input
            v-model="form.chief_complaint"
            type="textarea"
            :rows="2"
            placeholder="患者最主要的痛苦或症状，如：反复胸痛 3 天"
          />
        </el-form-item>

        <el-form-item label="现病史">
          <el-input
            v-model="form.present_illness"
            type="textarea"
            :rows="4"
            placeholder="症状发生时间、诱因、性质、伴随症状、诊疗经过等"
          />
        </el-form-item>

        <el-form-item label="生命体征">
          <el-input
            v-model="form.vital_signs"
            type="textarea"
            :rows="2"
            placeholder="体温、脉搏、呼吸、血压、血氧等"
          />
        </el-form-item>

        <el-form-item label="体格检查">
          <el-input
            v-model="form.physical_exam"
            type="textarea"
            :rows="4"
            placeholder="视触叩听等阳性体征与重要阴性体征"
          />
        </el-form-item>

        <el-form-item label="辅助检查">
          <el-input
            v-model="form.auxiliary_exam"
            type="textarea"
            :rows="3"
            placeholder="血常规、影像、心电图等已做检查结果"
          />
        </el-form-item>

        <el-form-item>
          <el-button @click="goBack">取消</el-button>
          <el-button type="primary" @click="submit" :loading="saving">保存病例</el-button>
          <el-button v-if="!isEdit" type="success" @click="submitThenDiagnose" :loading="saving">
            保存并获取 AI 建议
          </el-button>
        </el-form-item>
      </el-form>
    </section>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { listPatients, createCase, getCase, updateCase } from '@/api'

const route = useRoute()
const router = useRouter()
const isEdit = computed(() => !!route.params.id)
const formRef = ref(null)
const saving = ref(false)
const patients = ref([])

const form = reactive({
  patient_id: null,
  icd10_code: '',
  icd10_name: '',
  chief_complaint: '',
  present_illness: '',
  vital_signs: '',
  physical_exam: '',
  auxiliary_exam: '',
})

const patientOptions = computed(() =>
  patients.value.map((p) => ({ value: p.id, label: `${p.name} (${p.gender}, ${p.age}岁)` }))
)

const rules = {
  patient_id: [{ required: true, message: '请选择患者', trigger: 'change' }],
  chief_complaint: [{ required: true, message: '请输入主诉', trigger: 'blur' }],
}

const loadData = async () => {
  try {
    patients.value = await listPatients()
    if (isEdit.value) {
      const c = await getCase(route.params.id)
      Object.assign(form, c)
      form.patient_id = c.patient_id
    } else if (route.params.patientId) {
      form.patient_id = Number(route.params.patientId)
    }
  } catch (err) {
    ElMessage.error(err.message)
  }
}

const submit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  saving.value = true
  try {
    if (isEdit.value) {
      await updateCase(route.params.id, form)
      ElMessage.success('更新成功')
    } else {
      await createCase(form, form.patient_id)
      ElMessage.success('创建成功')
    }
    goBack()
  } catch (err) {
    ElMessage.error(err.message)
  } finally {
    saving.value = false
  }
}

const submitThenDiagnose = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  saving.value = true
  try {
    const c = await createCase(form, form.patient_id)
    ElMessage.success('保存成功，正在生成 AI 建议')
    router.push({
      name: 'DiagnosisAssistant',
      query: {
        patient_id: form.patient_id,
        case_id: c.id,
        ...form,
      },
    })
  } catch (err) {
    ElMessage.error(err.message)
  } finally {
    saving.value = false
  }
}

const goBack = () => {
  if (isEdit.value) {
    router.push({ name: 'PatientDetail', params: { id: form.patient_id } })
  } else if (form.patient_id) {
    router.push({ name: 'PatientDetail', params: { id: form.patient_id } })
  } else {
    router.push({ name: 'Patients' })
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
  margin-bottom: 24px;
}

.page-header h1 {
  font-size: 1.75rem;
  font-weight: 700;
  letter-spacing: -0.02em;
}

.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-card);
  padding: 24px;
}
</style>
