<template>
  <div class="admin-page submission-setting-page">
    <div class="admin-hero is-red">
      <div class="admin-hero__main">
        <div class="admin-hero__icon">
          <el-icon><Promotion /></el-icon>
        </div>
        <div>
          <h2 class="admin-hero__title">投稿设置</h2>
          <p class="admin-hero__desc">
            控制前台“在线投稿”功能是否开放，关闭后用户将无法进入投稿页面，后端也会同步拦截投稿提交
          </p>
        </div>
      </div>
      <div class="admin-hero__actions">
        <el-tag :type="formEnabled ? 'success' : 'danger'" effect="plain" round>
          {{ formEnabled ? '当前状态：已开启' : '当前状态：已关闭' }}
        </el-tag>
      </div>
    </div>

    <div class="submission-grid">
      <el-card shadow="never" class="admin-card setting-card" v-loading="loading">
        <div class="card-heading">
          <div class="heading-icon">
            <el-icon><Promotion /></el-icon>
          </div>
          <div>
            <h3 class="heading-title">在线投稿功能开关</h3>
            <p class="heading-desc">默认关闭。开启后，前台用户可通过“在线投稿”菜单提交素材。</p>
          </div>
        </div>

        <div class="status-panel" :class="formEnabled ? 'is-on' : 'is-off'">
          <div class="status-icon">
            <el-icon>
              <CircleCheckFilled v-if="formEnabled" />
              <CircleCloseFilled v-else />
            </el-icon>
          </div>
          <div class="status-text">
            <div class="status-title">
              {{ formEnabled ? '在线投稿功能已开启' : '在线投稿功能已关闭' }}
            </div>
            <p class="status-desc">
              {{
                formEnabled
                  ? '前台用户点击“在线投稿”菜单可以正常进入投稿页面并提交素材。'
                  : '前台用户点击“在线投稿”菜单时，将提示：功能暂时关闭，需要联系思政部门！'
              }}
            </p>
          </div>
          <div class="switch-wrap">
            <span class="switch-label">{{ formEnabled ? '开启' : '关闭' }}</span>
            <el-switch
              v-model="formEnabled"
              size="large"
              :disabled="saving || loading"
              style="--el-switch-on-color: #67c23a; --el-switch-off-color: #c0c4cc"
            />
          </div>
        </div>

        <el-alert type="warning" :closable="false" show-icon class="setting-alert">
          <template #title>设置说明</template>
          <div class="alert-text">
            <p>开启后，在线投稿菜单可正常打开投稿页面，投稿接口恢复正常提交。</p>
            <p>关闭后，前台菜单点击会弹出关闭提示；即使直接访问投稿页面或调用接口，也无法提交素材。</p>
            <p>该功能默认关闭，仅思政部（Ideological）角色可以修改设置。</p>
          </div>
        </el-alert>

        <div class="save-row">
          <div class="last-updated">
            <template v-if="updatedAt">最近更新：{{ updatedAt }}</template>
            <template v-else>尚未修改过该设置</template>
          </div>
          <div class="save-actions">
            <el-button :icon="Refresh" :loading="loading" :disabled="saving" @click="loadStatus">
              刷新
            </el-button>
            <el-button
              type="primary"
              :icon="CircleCheck"
              :loading="saving"
              :disabled="!dirty || loading"
              @click="saveStatus"
            >
              保存设置
            </el-button>
          </div>
        </div>
      </el-card>

      <el-card shadow="never" class="admin-card preview-card">
        <div class="preview-heading">
          <div class="preview-title">前台效果预览</div>
          <p class="preview-subtitle">保存设置后，前台“在线投稿”菜单的访问效果</p>
        </div>
        <div class="preview-window">
          <div class="preview-nav">
            <span class="preview-menu-item">首页</span>
            <span class="preview-menu-item">国家意识</span>
            <span class="preview-menu-item">职业素养</span>
            <span class="preview-menu-item is-target">在线投稿</span>
            <span class="preview-menu-item">站内搜索</span>
          </div>
          <div class="preview-body">
            <template v-if="formEnabled">
              <div class="preview-state is-open">
                <el-icon><CircleCheckFilled /></el-icon>
                <strong>可以正常投稿</strong>
                <p>点击“在线投稿”将打开在线投稿表单页面，填写完成后可提交素材进入三级审核。</p>
              </div>
            </template>
            <template v-else>
              <div class="preview-state is-closed">
                <el-icon><WarningFilled /></el-icon>
                <strong>功能暂时关闭，需要联系思政部门！</strong>
                <p>用户点击导航菜单中的“在线投稿”时，会收到上述提示并阻止进入投稿页面。</p>
              </div>
            </template>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { vLoading } from '@/utils/loadingDirective'
import {
  CircleCheck,
  CircleCheckFilled,
  CircleCloseFilled,
  Promotion,
  Refresh,
  WarningFilled,
} from '@element-plus/icons-vue'
import { getsubmissionstatus, setsubmissionstatus } from '@/api/manage_api'
import { setSubmissionStatusCache } from '@/utils/submissionStatus'

const loading = ref(false)
const saving = ref(false)
const formEnabled = ref(false)
const originalEnabled = ref(false)
const updatedAt = ref('')

const dirty = computed(() => formEnabled.value !== originalEnabled.value)

const loadStatus = async () => {
  loading.value = true
  try {
    const res = await getsubmissionstatus()
    if (res && res.code === 200 && res.data) {
      formEnabled.value = Boolean(res.data.submission_enabled)
      originalEnabled.value = formEnabled.value
      updatedAt.value = res.data.updated_at || ''
      setSubmissionStatusCache(formEnabled.value)
    } else {
      ElMessage.error((res && res.msg) || '获取投稿设置失败')
    }
  } catch (error) {
    console.error('[submissionsetting] 获取投稿设置失败', error)
    if (!error?.isGloballyNotified) ElMessage.error('获取投稿设置失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

const saveStatus = async () => {
  if (!dirty.value || saving.value) return
  saving.value = true
  try {
    const res = await setsubmissionstatus({ enabled: formEnabled.value })
    if (res && res.code === 200) {
      const enabled = Boolean(res.data?.submission_enabled ?? formEnabled.value)
      formEnabled.value = enabled
      originalEnabled.value = enabled
      setSubmissionStatusCache(enabled)
      if (res.data?.updated_at) updatedAt.value = res.data.updated_at
      ElMessage.success(enabled ? '在线投稿功能已开启' : '在线投稿功能已关闭')
    } else {
      ElMessage.error((res && res.msg) || '保存设置失败')
    }
  } catch (error) {
    console.error('[submissionsetting] 保存投稿设置失败', error)
    if (!error?.isGloballyNotified) ElMessage.error('保存设置失败，请稍后重试')
  } finally {
    saving.value = false
  }
}

onMounted(loadStatus)
</script>

<style scoped>
.submission-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.85fr);
  gap: 16px;
  align-items: start;
}

.card-heading {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-bottom: 18px;
  margin-bottom: 20px;
  border-bottom: 1px solid #ebeef5;
}

.heading-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 42px;
  height: 42px;
  color: #f56c6c;
  font-size: 20px;
  background: #fef0f0;
  border-radius: 10px;
  flex-shrink: 0;
}

.heading-title {
  margin: 0 0 4px;
  color: #303133;
  font-size: 17px;
}

.heading-desc {
  margin: 0;
  color: #909399;
  font-size: 13px;
}

.status-panel {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px 22px;
  border-radius: 14px;
  border: 1px solid #ebeef5;
  transition: background 0.25s, border-color 0.25s;
}

.status-panel.is-on {
  background: linear-gradient(135deg, #f0f9eb 0%, #ffffff 100%);
  border-color: #c2e7b0;
}

.status-panel.is-off {
  background: linear-gradient(135deg, #fef0f0 0%, #ffffff 100%);
  border-color: #fbc4c4;
}

.status-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 52px;
  height: 52px;
  font-size: 30px;
  border-radius: 14px;
  flex-shrink: 0;
}

.is-on .status-icon {
  color: #67c23a;
  background: #e1f3d8;
}

.is-off .status-icon {
  color: #f56c6c;
  background: #fde2e2;
}

.status-text {
  flex: 1;
  min-width: 0;
}

.status-title {
  margin-bottom: 5px;
  color: #303133;
  font-size: 18px;
  font-weight: 700;
}

.status-desc {
  margin: 0;
  color: #606266;
  font-size: 13.5px;
  line-height: 1.7;
}

.switch-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  flex-shrink: 0;
}

.switch-label {
  color: #606266;
  font-size: 13px;
  font-weight: 600;
}

.setting-alert {
  margin-top: 18px;
  border-radius: 10px;
}

.alert-text {
  color: #8a6d3b;
  font-size: 13px;
  line-height: 1.8;
}

.alert-text p {
  margin: 0;
}

.save-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  flex-wrap: wrap;
  padding-top: 20px;
  margin-top: 20px;
  border-top: 1px dashed #e6dccf;
}

.last-updated {
  color: #909399;
  font-size: 13px;
}

.save-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.preview-card {
  overflow: hidden;
}

.preview-heading {
  padding-bottom: 16px;
  margin-bottom: 18px;
  border-bottom: 1px solid #ebeef5;
}

.preview-title {
  margin-bottom: 4px;
  color: #303133;
  font-size: 17px;
  font-weight: 700;
}

.preview-subtitle {
  margin: 0;
  color: #909399;
  font-size: 13px;
}

.preview-window {
  overflow: hidden;
  border: 1px solid #e8e0d6;
  border-radius: 12px;
  box-shadow: 0 6px 18px rgba(70, 22, 15, 0.06);
}

.preview-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 4px;
  padding: 0 12px;
  overflow: hidden;
  background: linear-gradient(120deg, #740b12 0%, #a10f18 75%, #8b0b13 100%);
}

.preview-menu-item {
  padding: 11px 4px;
  color: rgba(255, 246, 235, 0.82);
  font-size: 11px;
  white-space: nowrap;
}

.preview-menu-item.is-target {
  color: #ffdf9b;
  font-weight: 600;
  border-bottom: 2px solid #f2c66f;
}

.preview-body {
  padding: 24px 18px;
  background: #fffaf4;
}

.preview-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  text-align: center;
}

.preview-state .el-icon {
  font-size: 42px;
}

.preview-state.is-open .el-icon {
  color: #67c23a;
}

.preview-state.is-closed .el-icon {
  color: #e6a23c;
}

.preview-state strong {
  color: #4b2d28;
  font-size: 14px;
  line-height: 1.6;
}

.preview-state p {
  margin: 0;
  color: #9a8477;
  font-size: 12.5px;
  line-height: 1.75;
}

@media (max-width: 1100px) {
  .submission-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 680px) {
  .status-panel {
    align-items: flex-start;
    flex-wrap: wrap;
  }

  .switch-wrap {
    flex-direction: row;
    width: 100%;
    justify-content: flex-end;
  }

  .save-row {
    align-items: flex-start;
    flex-direction: column;
  }
}
</style>
