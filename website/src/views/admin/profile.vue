<template>
  <div class="admin-page profile-page">
    <div class="admin-hero is-purple">
      <div class="admin-hero__main">
        <div class="admin-hero__icon">
          <el-icon><UserFilled /></el-icon>
        </div>
        <div>
          <h2 class="admin-hero__title">个人中心</h2>
          <p class="admin-hero__desc">查看个人账号信息并管理登录密码，保障后台账号安全</p>
        </div>
      </div>
      <div class="admin-hero__actions">
        <el-tag type="primary" effect="plain" round>{{ roleLabel }}</el-tag>
      </div>
    </div>

    <div class="profile-grid">
      <el-card shadow="never" class="admin-card profile-card">
        <div class="profile-banner">
          <div class="banner-title">课程思政素材管理系统</div>
          <div class="banner-subtitle">管理员个人资料</div>
        </div>
        <div class="profile-body">
          <div class="avatar-wrap">
            <el-avatar class="profile-avatar" :size="96" :src="circleUrl" />
          </div>
          <div class="profile-name">{{ userInfo.realname || userInfo.username || '用户' }}</div>
          <div class="profile-username">@{{ userInfo.username || '-' }}</div>
          <div class="profile-tags">
            <el-tag type="primary" effect="light" round>{{ roleLabel }}</el-tag>
            <el-tag type="info" effect="plain" round>{{ userInfo.department || '未设置部门' }}</el-tag>
          </div>
          <el-divider class="profile-divider" />
          <div class="info-list">
            <div class="info-row">
              <span class="info-label">
                <el-icon><User /></el-icon>
                用户名
              </span>
              <span class="info-value">{{ userInfo.username || '-' }}</span>
            </div>
            <div class="info-row">
              <span class="info-label">
                <el-icon><UserFilled /></el-icon>
                真实姓名
              </span>
              <span class="info-value">{{ userInfo.realname || '-' }}</span>
            </div>
            <div class="info-row">
              <span class="info-label">
                <el-icon><OfficeBuilding /></el-icon>
                所属部门
              </span>
              <span class="info-value">{{ userInfo.department || '-' }}</span>
            </div>
            <div class="info-row">
              <span class="info-label">
                <el-icon><Key /></el-icon>
                账号角色
              </span>
              <span class="info-value">{{ roleLabel }}</span>
            </div>
          </div>
        </div>
      </el-card>

      <el-card shadow="never" class="admin-card password-card">
        <div class="section-heading">
          <div class="section-icon">
            <el-icon><Lock /></el-icon>
          </div>
          <div>
            <h3 class="section-title">修改密码</h3>
            <p class="section-desc">为了账号安全，建议定期更换密码，密码长度至少 6 位</p>
          </div>
        </div>

        <el-form
          ref="passwordFormRef"
          class="password-form"
          label-position="top"
          :model="passwordForm"
          :rules="passwordRules"
        >
          <el-form-item label="旧密码：" prop="originalpassword">
            <el-input
              v-model="passwordForm.originalpassword"
              type="password"
              placeholder="请输入当前登录密码"
              show-password
              clearable
              :prefix-icon="Lock"
            />
          </el-form-item>
          <el-form-item label="新密码：" prop="newpassword">
            <el-input
              v-model="passwordForm.newpassword"
              type="password"
              placeholder="请输入新密码，至少 6 位"
              show-password
              clearable
              :prefix-icon="Key"
            />
          </el-form-item>
          <el-form-item label="确认新密码：" prop="newpassword1">
            <el-input
              v-model="passwordForm.newpassword1"
              type="password"
              placeholder="请再次输入新密码"
              show-password
              clearable
              :prefix-icon="Key"
            />
          </el-form-item>
          <el-form-item>
            <div class="form-actions">
              <el-button type="primary" :icon="Key" :loading="submitting" @click="onSubmit">
                确认修改密码
              </el-button>
              <el-button :icon="RefreshLeft" @click="resetPasswordForm">重置</el-button>
            </div>
          </el-form-item>
        </el-form>

        <div class="security-tips">
          <div class="tips-title">
            <el-icon><WarningFilled /></el-icon>
            密码安全提示
          </div>
          <ul>
            <li>请勿使用与其他网站相同的密码，也不要将密码告知他人。</li>
            <li>修改密码成功后需要使用新密码重新登录后台。</li>
            <li>如发现账号异常登录，请及时修改密码并联系系统管理员。</li>
          </ul>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import {
  Key,
  Lock,
  OfficeBuilding,
  RefreshLeft,
  User,
  UserFilled,
  WarningFilled,
} from '@element-plus/icons-vue'
import avatar from '@/assets/images/lngs.png'
import { getuserinfo, changepassword } from '@/api/user_api'

const circleUrl = ref(avatar)
const userInfo = ref({})
const submitting = ref(false)
const passwordFormRef = ref(null)

const passwordForm = reactive({
  newpassword1: '',
  newpassword: '',
  originalpassword: '',
})

const roleLabels = {
  Admin: '系统管理员',
  Ideological: '思政部',
  Party: '党办',
  Headman: '系部管理员',
}

const roleLabel = computed(() => {
  return roleLabels[userInfo.value.role] || userInfo.value.role || '未设置角色'
})

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== passwordForm.newpassword) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const passwordRules = reactive({
  newpassword1: [
    { required: true, message: '请再次输入新密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' },
  ],
  newpassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    {
      pattern: /^(?=.*[A-Za-z])(?=.*\d).{8,64}$/,
      message: '密码需为8-64位，且同时包含字母和数字',
      trigger: 'blur',
    },
  ],
  originalpassword: [{ required: true, message: '请输入旧密码', trigger: 'blur' }],
})

const resetPasswordForm = () => {
  passwordFormRef.value?.resetFields()
}

const onSubmit = async () => {
  if (!passwordFormRef.value) return
  try {
    await passwordFormRef.value.validate()
  } catch {
    return
  }
  if (passwordForm.newpassword !== passwordForm.newpassword1) {
    ElMessage.error('两次输入的密码不一致')
    return
  }
  if (!/^(?=.*[A-Za-z])(?=.*\d).{8,64}$/.test(passwordForm.newpassword)) {
    ElMessage.error('密码需为8-64位，且同时包含字母和数字')
    return
  }

  submitting.value = true
  try {
    const res = await changepassword({
      originalpassword: passwordForm.originalpassword,
      newpassword: passwordForm.newpassword,
    })
    if (res && res.code === 200) {
      ElMessage.success('密码修改成功，请重新登录')
      localStorage.removeItem('token')
      localStorage.removeItem('user_name')
      localStorage.removeItem('login-param')
      window.location.href = '/login'
      window.history.pushState(null, null, '/login')
      window.onpopstate = () => {
        window.location.href = '/login'
      }
    } else {
      ElMessage.error((res && res.msg) || '密码修改失败')
    }
  } catch (error) {
    console.error('[profile] 修改密码失败', error)
    if (!error?.isGloballyNotified) ElMessage.error('修改密码失败，请稍后重试')
  } finally {
    submitting.value = false
  }
}

onMounted(async () => {
  try {
    const res = await getuserinfo()
    if (res && res.code === 200 && res.data) {
      userInfo.value = res.data
    }
  } catch (error) {
    console.error('[profile] 获取个人信息失败', error)
  }
})
</script>

<style scoped>
.profile-grid {
  display: grid;
  grid-template-columns: 360px minmax(0, 1fr);
  gap: 16px;
  align-items: start;
}

.profile-card {
  overflow: hidden;
}

.profile-card :deep(.el-card__body) {
  padding: 0;
}

.profile-banner {
  display: flex;
  flex-direction: column;
  justify-content: center;
  height: 140px;
  padding: 0 24px;
  color: #fff;
  background:
    linear-gradient(135deg, rgba(98, 74, 165, 0.9) 0%, rgba(64, 158, 255, 0.78) 100%),
    url('../../assets/images/user-bg.jpg') center / cover no-repeat;
}

.banner-title {
  font-size: 19px;
  font-weight: 700;
  letter-spacing: 1px;
}

.banner-subtitle {
  margin-top: 6px;
  font-size: 13px;
  opacity: 0.85;
}

.profile-body {
  position: relative;
  z-index: 2;
  padding: 0 24px 28px;
  text-align: center;
}

.avatar-wrap {
  position: relative;
  z-index: 3;
  display: flex;
  justify-content: center;
  margin-top: -54px;
}

.profile-avatar {
  border: 4px solid #fff;
  box-shadow: 0 8px 20px rgba(62, 57, 107, 0.22);
  background: #fff;
}

.profile-name {
  margin-top: 12px;
  color: #303133;
  font-size: 22px;
  font-weight: 700;
}

.profile-username {
  margin-top: 4px;
  color: #909399;
  font-size: 14px;
}

.profile-tags {
  display: flex;
  justify-content: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-top: 14px;
}

.profile-divider {
  margin: 22px 0 16px;
}

.info-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.info-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: 11px 14px;
  background: #f8f9fb;
  border-radius: 8px;
  font-size: 14px;
}

.info-label {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: #909399;
  flex-shrink: 0;
}

.info-value {
  overflow: hidden;
  color: #303133;
  font-weight: 600;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.password-card :deep(.el-card__body) {
  padding: 28px 32px;
}

.section-heading {
  display: flex;
  align-items: center;
  gap: 14px;
  padding-bottom: 20px;
  margin-bottom: 20px;
  border-bottom: 1px solid #ebeef5;
}

.section-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 46px;
  height: 46px;
  color: #7b5cc4;
  font-size: 22px;
  background: #f4f0ff;
  border-radius: 12px;
  flex-shrink: 0;
}

.section-title {
  margin: 0 0 4px;
  color: #303133;
  font-size: 18px;
}

.section-desc {
  margin: 0;
  color: #909399;
  font-size: 13px;
}

.password-form {
  max-width: 520px;
}

.password-form :deep(.el-form-item__label) {
  color: #606266;
  font-weight: 600;
}

.password-form :deep(.el-input__wrapper) {
  border-radius: 8px;
}

.form-actions {
  display: flex;
  gap: 10px;
}

.security-tips {
  margin-top: 22px;
  padding: 16px 18px;
  background: #fdf9f1;
  border: 1px solid #faecd0;
  border-radius: 10px;
}

.tips-title {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #b88230;
  font-size: 14px;
  font-weight: 600;
}

.security-tips ul {
  margin: 10px 0 0;
  padding-left: 20px;
  color: #8a7a62;
  font-size: 13px;
  line-height: 1.9;
}

@media (max-width: 1100px) {
  .profile-grid {
    grid-template-columns: 1fr;
  }
}
</style>
