<template>
  <div class="page">
    <header class="page-header">
      <h1>系统设置</h1>
      <p class="subtitle">配置本地模型与云端模型参数，默认优先本地模型以保障数据不出院</p>
    </header>

    <section class="card">
      <h2>本地模型（推荐，数据不出院）</h2>
      <el-form :model="form" label-position="top" style="max-width: 600px">
        <el-form-item label="启用本地模型">
          <el-switch v-model="form.local_model_enabled" active-text="启用" inactive-text="禁用" />
        </el-form-item>
        <el-form-item label="Ollama 服务地址">
          <el-input v-model="form.ollama_base_url" placeholder="http://localhost:11434" />
          <div class="hint">需要在本地安装 Ollama 并下载模型</div>
        </el-form-item>
        <el-form-item label="本地模型名称">
          <el-input v-model="form.ollama_model" placeholder="qwen2.5:7b" />
        </el-form-item>
      </el-form>
    </section>

    <section class="card">
      <h2>云端模型（数据会发送到公网，仅作备用）</h2>
      <el-form :model="form" label-position="top" style="max-width: 600px">
        <el-form-item label="启用云端模型">
          <el-switch v-model="form.cloud_model_enabled" active-text="启用" inactive-text="禁用" />
        </el-form-item>
        <el-form-item label="DeepSeek API Key">
          <el-input v-model="form.deepseek_api_key" type="password" show-password placeholder="sk-xxxxxxxx" />
          <div class="hint">当前已保存：{{ settings.deepseek_api_key_masked }}</div>
        </el-form-item>
        <el-form-item label="DeepSeek 服务地址">
          <el-input v-model="form.deepseek_base_url" placeholder="https://api.deepseek.com" />
        </el-form-item>
        <el-form-item label="云端模型名称">
          <el-input v-model="form.deepseek_model" placeholder="deepseek-chat" />
        </el-form-item>
      </el-form>
    </section>

    <section class="card">
      <h2>默认模型来源</h2>
      <el-form :model="form" label-position="top" style="max-width: 600px">
        <el-form-item>
          <el-radio-group v-model="form.default_model_source">
            <el-radio label="local">优先本地模型</el-radio>
            <el-radio label="cloud">优先云端模型</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="save" :loading="saving">保存设置</el-button>
        </el-form-item>
      </el-form>
    </section>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getSettings, updateSettings } from '@/api'

const saving = ref(false)
const settings = ref({ deepseek_api_key_masked: '' })

const form = reactive({
  local_model_enabled: true,
  ollama_base_url: 'http://localhost:11434',
  ollama_model: 'qwen2.5:7b',
  cloud_model_enabled: false,
  deepseek_api_key: '',
  deepseek_base_url: 'https://api.deepseek.com',
  deepseek_model: 'deepseek-chat',
  default_model_source: 'local',
})

const loadSettings = async () => {
  try {
    const s = await getSettings()
    Object.assign(form, s)
    settings.value = s
  } catch (err) {
    // 错误已由拦截器处理
  }
}

const save = async () => {
  saving.value = true
  try {
    await updateSettings(form)
    ElMessage.success('保存成功')
    await loadSettings()
    form.deepseek_api_key = ''
  } catch (err) {
    // 错误已由拦截器处理
  } finally {
    saving.value = false
  }
}

onMounted(loadSettings)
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

.hint {
  font-size: 0.75rem;
  color: var(--ink-muted);
  margin-top: 4px;
}
</style>
