<template>
  <div class="page">
    <header class="page-header">
      <div>
        <h1>患者管理</h1>
        <p class="subtitle">所有敏感信息已加密存储，列表中显示脱敏后的内容</p>
      </div>
      <el-button type="primary" @click="openDialog()">
        <el-icon class="mr-8"><Plus /></el-icon> 新建患者
      </el-button>
    </header>

    <el-table :data="patients" v-loading="loading" stripe style="width: 100%" class="data-table">
      <el-table-column prop="pseudonym_id" label="假名 ID" width="120" />
      <el-table-column prop="display_name" label="姓名" width="120" />
      <el-table-column prop="gender" label="性别" width="80" />
      <el-table-column prop="age" label="年龄" width="80" />
      <el-table-column prop="display_phone" label="联系电话" width="140" />
      <el-table-column prop="data_level" label="数据分级" width="110">
        <template #default="{ row }">
          <el-tag :type="levelType(row.data_level)" size="small">{{ row.data_level }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="informed_consent" label="知情同意" width="100">
        <template #default="{ row }">
          <el-tag :type="row.informed_consent ? 'success' : 'danger'" size="small">
            {{ row.informed_consent ? '已签署' : '未签署' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="past_history" label="既往史" show-overflow-tooltip />
      <el-table-column label="操作" width="240" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="viewDetail(row)">详情</el-button>
          <el-button link @click="openDialog(row)">编辑</el-button>
          <el-button link type="warning" @click="decrypt(row)">解密查看</el-button>
          <el-button link type="danger" @click="remove(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑患者' : '新建患者'" width="640px">
      <el-form :model="form" :rules="rules" ref="formRef" label-position="top">
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="姓名" prop="name">
              <el-input v-model="form.name" placeholder="患者真实姓名" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="性别" prop="gender">
              <el-select v-model="form.gender" placeholder="请选择" style="width: 100%">
                <el-option label="男" value="男" />
                <el-option label="女" value="女" />
                <el-option label="其他" value="其他" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="年龄" prop="age">
              <el-input-number v-model="form.age" :min="0" :max="150" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="联系电话">
              <el-input v-model="form.phone" placeholder="加密存储" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="身份证号">
              <el-input v-model="form.id_card" placeholder="加密存储" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="医保号">
              <el-input v-model="form.medical_insurance" placeholder="加密存储" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="数据分级" prop="data_level">
              <el-select v-model="form.data_level" placeholder="请选择" style="width: 100%">
                <el-option label="普通" value="普通" />
                <el-option label="重症" value="重症" />
                <el-option label="传染病" value="传染病" />
                <el-option label="妇幼特殊" value="妇幼特殊" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="知情同意书">
              <el-checkbox v-model="form.informed_consent">已签署知情同意书</el-checkbox>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="过敏史">
          <el-input v-model="form.allergy_history" type="textarea" :rows="3" placeholder="药物、食物或其他过敏史" />
        </el-form-item>
        <el-form-item label="既往史">
          <el-input v-model="form.past_history" type="textarea" :rows="3" placeholder="高血压、糖尿病、手术史等" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit" :loading="saving">保存</el-button>
      </template>
    </el-dialog>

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
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { listPatients, createPatient, updatePatient, deletePatient, decryptPatient } from '@/api'

const router = useRouter()
const loading = ref(false)
const patients = ref([])
const dialogVisible = ref(false)
const decryptVisible = ref(false)
const decryptData = ref(null)
const isEdit = ref(false)
const saving = ref(false)
const formRef = ref(null)
const currentId = ref(null)

const defaultForm = {
  name: '',
  gender: '',
  age: 30,
  phone: '',
  id_card: '',
  medical_insurance: '',
  data_level: '普通',
  informed_consent: false,
  allergy_history: '',
  past_history: '',
}

const form = reactive({ ...defaultForm })

const rules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  gender: [{ required: true, message: '请选择性别', trigger: 'change' }],
  age: [{ required: true, message: '请输入年龄', trigger: 'change' }],
  data_level: [{ required: true, message: '请选择数据分级', trigger: 'change' }],
}

const levelType = (level) => {
  const map = { '普通': 'info', '重症': 'warning', '传染病': 'danger', '妇幼特殊': 'danger' }
  return map[level] || 'info'
}

const loadPatients = async () => {
  loading.value = true
  try {
    patients.value = await listPatients()
  } catch (err) {
    // 错误已由拦截器处理
  } finally {
    loading.value = false
  }
}

const openDialog = (row = null) => {
  isEdit.value = !!row
  currentId.value = row?.id || null
  Object.assign(form, row ? { ...defaultForm, ...row } : { ...defaultForm })
  dialogVisible.value = true
}

const decrypt = async (row) => {
  try {
    decryptData.value = await decryptPatient(row.id)
    decryptVisible.value = true
  } catch (err) {
    // 错误已由拦截器处理
  }
}

const submit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  saving.value = true
  try {
    if (isEdit.value) {
      await updatePatient(currentId.value, form)
      ElMessage.success('更新成功')
    } else {
      await createPatient(form)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    await loadPatients()
  } catch (err) {
    // 错误已由拦截器处理
  } finally {
    saving.value = false
  }
}

const remove = async (row) => {
  try {
    await ElMessageBox.confirm(`确定删除患者「${row.display_name}」吗？相关病例也会被删除。`, '提示', { type: 'warning' })
    await deletePatient(row.id)
    ElMessage.success('删除成功')
    await loadPatients()
  } catch (err) {
    if (err !== 'cancel') {
      // 错误已由拦截器处理
    }
  }
}

const viewDetail = (row) => {
  router.push({ name: 'PatientDetail', params: { id: row.id } })
}

onMounted(loadPatients)
</script>

<style scoped>
.page {
  max-width: var(--max-content-width);
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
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

.data-table {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-card);
  overflow: hidden;
}

.mr-8 {
  margin-right: 8px;
}
</style>
