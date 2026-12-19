<template>
  <div class="admin-page user-page">
    <div class="admin-hero is-blue">
      <div class="admin-hero__main">
        <div class="admin-hero__icon">
          <el-icon><UserFilled /></el-icon>
        </div>
        <div>
          <h2 class="admin-hero__title">用户管理</h2>
          <p class="admin-hero__desc">管理系统登录账号，可按用户名、姓名、部门搜索筛选，支持分页浏览与新账号创建</p>
        </div>
      </div>
      <div class="admin-hero__actions">
        <el-tag type="primary" effect="plain" round>{{ roleLabelOf(currentRole) }}</el-tag>
      </div>
    </div>

    <div class="admin-stats">
      <div class="admin-stat is-blue">
        <div class="admin-stat__icon">
          <el-icon><UserFilled /></el-icon>
        </div>
        <div>
          <div class="admin-stat__label">用户总数</div>
          <div class="admin-stat__value">{{ stats.total }}</div>
        </div>
      </div>
      <div class="admin-stat is-green">
        <div class="admin-stat__icon">
          <el-icon><OfficeBuilding /></el-icon>
        </div>
        <div>
          <div class="admin-stat__label">系部账号</div>
          <div class="admin-stat__value">{{ stats.headman }}</div>
        </div>
      </div>
      <div class="admin-stat is-amber">
        <div class="admin-stat__icon">
          <el-icon><CircleCheckFilled /></el-icon>
        </div>
        <div>
          <div class="admin-stat__label">思政部账号</div>
          <div class="admin-stat__value">{{ stats.ideological }}</div>
        </div>
      </div>
      <div class="admin-stat is-red">
        <div class="admin-stat__icon">
          <el-icon><Flag /></el-icon>
        </div>
        <div>
          <div class="admin-stat__label">党办账号</div>
          <div class="admin-stat__value">{{ stats.party }}</div>
        </div>
      </div>
    </div>

    <div class="user-layout">
      <el-card shadow="never" class="admin-card form-card">
        <div class="card-heading">
          <div class="heading-icon">
            <el-icon><Plus /></el-icon>
          </div>
          <div>
            <h3 class="heading-title">添加用户</h3>
            <p class="heading-desc">创建新的后台管理账号</p>
          </div>
        </div>

        <el-form
          ref="userFormRef"
          :model="userForm"
          :rules="formRules"
          label-position="top"
          size="default"
          class="user-form"
        >
          <el-form-item label="用户名" prop="username">
            <el-input
              v-model="userForm.username"
              placeholder="请输入用户名"
              clearable
              :prefix-icon="User"
            />
          </el-form-item>
          <el-form-item label="密码" prop="password">
            <el-input
              v-model="userForm.password"
              type="password"
              placeholder="请输入密码"
              show-password
              clearable
              :prefix-icon="Lock"
            />
          </el-form-item>
          <el-form-item label="真实姓名" prop="realname">
            <el-input
              v-model="userForm.realname"
              placeholder="请输入真实姓名"
              clearable
              :prefix-icon="User"
            />
          </el-form-item>
          <el-form-item label="系部" prop="department">
            <el-select
              v-model="userForm.department"
              placeholder="请选择系部"
              clearable
              filterable
              style="width: 100%"
            >
              <el-option
                v-for="dept in departments"
                :key="dept.value"
                :label="dept.label"
                :value="dept.value"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="角色" prop="role">
            <el-select
              v-model="userForm.role"
              placeholder="请选择角色"
              clearable
              style="width: 100%"
            >
              <el-option
                v-for="role in roles"
                :key="role.value"
                :label="role.label"
                :value="role.value"
              />
            </el-select>
          </el-form-item>
          <el-form-item>
            <div class="button-group">
              <el-button type="primary" :icon="Plus" :loading="loading" @click="submitForm">
                创建用户
              </el-button>
              <el-button :icon="Refresh" @click="resetForm">重置</el-button>
            </div>
          </el-form-item>
        </el-form>
      </el-card>

      <el-card shadow="never" class="admin-card list-card">
        <div class="admin-toolbar">
          <div class="admin-toolbar__left">
            <el-input
              v-model="keyword"
              class="admin-input"
              placeholder="搜索用户名 / 真实姓名 / 部门"
              clearable
              :prefix-icon="Search"
            />
            <el-select v-model="roleFilter" class="role-select" placeholder="角色" clearable>
              <el-option v-for="role in roles" :key="role.value" :label="role.label" :value="role.value" />
            </el-select>
            <el-button :icon="RefreshLeft" @click="resetFilters">重置</el-button>
          </div>
          <div class="admin-toolbar__right">
            <el-tooltip effect="dark" content="刷新用户列表" placement="top">
              <el-button :icon="Refresh" circle :loading="tableLoading" @click="getusers" />
            </el-tooltip>
          </div>
        </div>

        <el-table
          v-loading="tableLoading"
          :data="pagedUsers"
          row-key="username"
          border
          stripe
          class="admin-table"
          empty-text="暂无符合条件的用户"
          :header-cell-style="{ background: '#f0f7ff', color: '#606266', fontWeight: '600' }"
          style="width: 100%"
        >
          <el-table-column label="序号" width="72" align="center">
            <template #default="{ $index }">
              <span class="admin-index-badge">{{ (page.index - 1) * page.size + $index + 1 }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="username" label="用户名" min-width="140">
            <template #default="{ row }">
              <span class="username-cell">
                <span class="admin-avatar">{{ getInitial(row.realname || row.username) }}</span>
                <span class="username-text">{{ row.username || '-' }}</span>
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="realname" label="真实姓名" min-width="120" align="center">
            <template #default="{ row }">{{ row.realname || '-' }}</template>
          </el-table-column>
          <el-table-column prop="department" label="系部" min-width="170" align="center">
            <template #default="{ row }">
              <el-tag type="info" effect="plain">{{ row.department || '-' }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="role" label="角色" width="120" align="center">
            <template #default="{ row }">
              <el-tag :type="roleTagType(row.role)" effect="light" round>
                {{ roleLabelOf(row.role) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="createdate" label="创建时间" width="180" align="center">
            <template #default="{ row }">
              <div class="admin-time-cell">
                <span class="admin-time-date">{{ splitServerDateTime(row.createdate).date }}</span>
                <span class="admin-time-clock">{{ splitServerDateTime(row.createdate).time }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="100" align="center" fixed="right">
            <template #default="{ row }">
              <el-button
                type="danger"
                plain
                size="small"
                :icon="Delete"
                :disabled="!canDelete || !!deletingUser"
                :loading="deletingUser === row.username"
                @click="handleDelete(row)"
              >
                删除
              </el-button>
            </template>
          </el-table-column>
        </el-table>

        <div class="admin-footer">
          <span class="admin-footer__tip">
            共 {{ filteredUsers.length }} 个用户<span v-if="keyword.trim() || roleFilter">（已按条件筛选）</span>
          </span>
          <el-pagination
            background
            layout="sizes, prev, pager, next, jumper"
            :current-page="page.index"
            :page-size="page.size"
            :page-sizes="[10, 20, 50]"
            :total="filteredUsers.length"
            @current-change="handlePageChange"
            @size-change="handleSizeChange"
          />
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { vLoading } from '@/utils/loadingDirective'
import {
  CircleCheckFilled,
  Delete,
  Flag,
  Lock,
  OfficeBuilding,
  Plus,
  Refresh,
  RefreshLeft,
  Search,
  User,
  UserFilled,
} from '@element-plus/icons-vue'
import { getuserlist, adduser, deluser, getuserscope } from '@/api/user_api'
import { webStore } from '@/stores/store'

const store = webStore()
const userFormRef = ref()
const loading = ref(false)
const tableLoading = ref(false)
const tableData = ref([])
const keyword = ref('')
const roleFilter = ref('')
const currentRole = ref(store.user.role || '')
const deletingUser = ref('')

const page = reactive({
  index: 1,
  size: 10,
})

const userForm = reactive({
  username: '',
  password: '',
  realname: '',
  department: '',
  role: '',
})

const departments = store.departments

const roles = [
  { value: 'Headman', label: '系部' },
  { value: 'Ideological', label: '思政部' },
  { value: 'Party', label: '党办' },
]

const roleLabels = {
  Admin: '系统管理员',
  Headman: '系部',
  Ideological: '思政部',
  Party: '党办',
}

const roleLabelOf = (role) => roleLabels[role] || role || '未知角色'

const roleTagType = (role) => {
  if (role === 'Ideological') return 'success'
  if (role === 'Party') return 'warning'
  if (role === 'Admin') return 'danger'
  return 'info'
}

const canDelete = computed(() => currentRole.value === 'Ideological')
const canManage = computed(() => ['Admin', 'Ideological'].includes(currentRole.value))

const formRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' },
    { pattern: /^[a-zA-Z0-9_]+$/, message: '用户名只能包含字母、数字和下划线', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    {
      pattern: /^(?=.*[A-Za-z])(?=.*\d).{8,64}$/,
      message: '密码需为8-64位，且同时包含字母和数字',
      trigger: 'blur',
    },
  ],
  realname: [
    { required: true, message: '请输入真实姓名', trigger: 'blur' },
    { min: 2, max: 10, message: '姓名长度在 2 到 10 个字符', trigger: 'blur' },
  ],
  department: [{ required: true, message: '请选择系部', trigger: 'change' }],
  role: [{ required: true, message: '请选择角色', trigger: 'change' }],
}

const stats = computed(() => {
  const all = tableData.value
  return {
    total: all.length,
    headman: all.filter((item) => item.role === 'Headman').length,
    ideological: all.filter((item) => item.role === 'Ideological').length,
    party: all.filter((item) => item.role === 'Party').length,
  }
})

const filteredUsers = computed(() => {
  const kw = keyword.value.trim().toLowerCase()
  return tableData.value.filter((item) => {
    if (roleFilter.value && item.role !== roleFilter.value) return false
    if (!kw) return true
    return [item.username, item.realname, item.department, roleLabelOf(item.role)]
      .filter(Boolean)
      .some((value) => String(value).toLowerCase().includes(kw))
  })
})

const pagedUsers = computed(() => {
  const start = (page.index - 1) * page.size
  return filteredUsers.value.slice(start, start + page.size)
})

const getusers = async () => {
  tableLoading.value = true
  try {
    const res = await getuserlist()
    if (res && res.code === 200) {
      tableData.value = Array.isArray(res.data) ? res.data : []
    } else {
      ElMessage.error((res && res.msg) || '获取用户列表失败')
      tableData.value = []
    }
  } catch (error) {
    console.error('[usermanage] 获取用户列表失败', error)
    if (!error?.isGloballyNotified) ElMessage.error('获取用户列表失败，请稍后重试')
    tableData.value = []
  } finally {
    tableLoading.value = false
  }
}

const resetFilters = () => {
  keyword.value = ''
  roleFilter.value = ''
}

const handlePageChange = (newPage) => {
  page.index = newPage
}

const handleSizeChange = (newSize) => {
  page.size = newSize
  page.index = 1
}

const submitForm = async () => {
  if (!userFormRef.value) return
  if (!canManage.value) {
    ElMessage.warning('当前角色无添加用户权限')
    return
  }
  try {
    await userFormRef.value.validate()
  } catch {
    return
  }
  loading.value = true
  try {
    const res = await adduser(userForm)
    if (res && res.code === 200) {
      ElMessage.success('用户创建成功！')
      userFormRef.value.resetFields()
      await getusers()
    } else {
      ElMessage.error((res && res.msg) || '用户创建失败')
    }
  } catch (error) {
    console.error('[usermanage] 创建用户失败', error)
    if (!error?.isGloballyNotified) ElMessage.error('创建用户失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  userFormRef.value?.resetFields()
}

const handleDelete = async (row) => {
  if (!canDelete.value) {
    ElMessage.warning('当前角色无删除用户权限')
    return
  }
  try {
    await ElMessageBox.confirm(
      `确定要删除用户“${row.realname || row.username}”吗？此操作不可恢复。`,
      '删除用户',
      {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'warning',
        confirmButtonClass: 'el-button--danger',
      },
    )
  } catch {
    return
  }
  deletingUser.value = row.username
  try {
    const res = await deluser({ username: row.username })
    if (res && res.code === 200) {
      ElMessage.success('用户删除成功！')
      await getusers()
    } else {
      ElMessage.error((res && res.msg) || '用户删除失败')
    }
  } catch (error) {
    console.error('[usermanage] 删除用户失败', error)
    if (!error?.isGloballyNotified) ElMessage.error('删除用户失败，请稍后重试')
  } finally {
    deletingUser.value = ''
  }
}

const getInitial = (name) => {
  if (!name) return '?'
  return Array.from(String(name).trim())[0] || '?'
}

const splitServerDateTime = (value) => {
  if (!value) return { date: '-', time: '' }
  const raw = String(value).trim()
  const pad = (num) => String(num).padStart(2, '0')
  if (/(?:GMT|UTC)\s*$/i.test(raw)) {
    const date = new Date(raw)
    if (!Number.isNaN(date.getTime())) {
      return {
        date: `${date.getUTCFullYear()}-${pad(date.getUTCMonth() + 1)}-${pad(date.getUTCDate())}`,
        time: `${pad(date.getUTCHours())}:${pad(date.getUTCMinutes())}:${pad(date.getUTCSeconds())}`,
      }
    }
  }
  const text = raw.replace('T', ' ').split('.')[0]
  const parts = text.split(' ')
  return {
    date: parts[0] || '-',
    time: (parts[1] || '').slice(0, 8),
  }
}

watch([keyword, roleFilter], () => {
  page.index = 1
})

watch(
  () => filteredUsers.value.length,
  (length) => {
    const maxPage = Math.max(1, Math.ceil(length / page.size))
    if (page.index > maxPage) page.index = maxPage
  },
)

onMounted(async () => {
  const token = localStorage.getItem('token')
  if (token) {
    try {
      const res = await getuserscope()
      if (res && res.code === 200) {
        currentRole.value = res.role || ''
        if (!canManage.value) {
          ElMessage.warning('当前角色无操作权限')
        }
      }
    } catch (error) {
      console.error('[usermanage] 获取用户角色失败', error)
    }
  } else {
    ElMessage.error('请先登录')
  }
  await getusers()
})
</script>

<style scoped>
.user-layout {
  display: grid;
  grid-template-columns: 380px minmax(0, 1fr);
  gap: 16px;
  align-items: start;
}

.form-card :deep(.el-card__body) {
  padding: 24px;
}

.card-heading {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-bottom: 18px;
  margin-bottom: 18px;
  border-bottom: 1px solid #ebeef5;
}

.heading-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 42px;
  height: 42px;
  color: #409eff;
  font-size: 20px;
  background: #ecf5ff;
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

.user-form :deep(.el-form-item__label) {
  color: #606266;
  font-weight: 600;
}

.user-form :deep(.el-input__wrapper),
.user-form :deep(.el-select__wrapper) {
  border-radius: 8px;
}

.user-form :deep(.el-form-item) {
  margin-bottom: 20px;
}

.button-group {
  display: flex;
  gap: 10px;
  width: 100%;
}

.button-group .el-button {
  flex: 1;
}

.role-select {
  width: 130px;
}

.username-cell {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}

.username-text {
  color: #303133;
  font-weight: 600;
}

@media (max-width: 1200px) {
  .user-layout {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .role-select {
    width: 100%;
  }
}
</style>
