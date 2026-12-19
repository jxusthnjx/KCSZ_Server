<template>
  <div class="party-page">
    <div v-if="permissionDenied" class="permission-box">
      <el-result
        icon="warning"
        title="无权限访问"
        sub-title="只有思政部（Ideological）角色可以查看党办驳回素材"
      />
    </div>

    <template v-else>
      <div class="page-hero">
        <div class="hero-left">
          <div class="hero-icon">
            <el-icon><WarningFilled /></el-icon>
          </div>
          <div>
            <h2 class="page-title">党办驳回</h2>
            <p class="page-subtitle">查看党办审核未通过的素材，可预览、修改，并由思政部重新提交党办审核</p>
          </div>
        </div>
        <div class="hero-badge">
          <span class="badge-dot"></span>
          <span>待重新提交</span>
        </div>
      </div>

      <div class="stats-grid">
        <div class="stat-card total">
          <div class="stat-icon">
            <el-icon><CircleCloseFilled /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">驳回素材总数</div>
            <div class="stat-value">{{ stats.total }}</div>
          </div>
        </div>
        <div class="stat-card departments">
          <div class="stat-icon">
            <el-icon><OfficeBuilding /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">涉及部门数</div>
            <div class="stat-value">{{ stats.departments }}</div>
          </div>
        </div>
        <div class="stat-card authors">
          <div class="stat-icon">
            <el-icon><UserFilled /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">涉及编辑者数</div>
            <div class="stat-value">{{ stats.authors }}</div>
          </div>
        </div>
        <div class="stat-card filtered">
          <div class="stat-icon">
            <el-icon><Filter /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-label">当前筛选结果</div>
            <div class="stat-value">{{ total }}</div>
          </div>
        </div>
      </div>

      <el-card shadow="never" class="party-card">
        <div class="filter-bar">
          <div class="filter-left">
            <el-input
              v-model="filters.keyword"
              class="keyword-input"
              placeholder="搜索素材标题 / 编辑者 / 驳回原因"
              clearable
              :prefix-icon="Search"
              @keyup.enter="handleSearch"
              @clear="handleSearch"
            />
            <el-select
              v-model="filters.department"
              class="filter-select"
              placeholder="所属部门"
              clearable
              filterable
              @change="handleSearch"
            >
              <el-option v-for="item in departments" :key="item" :label="item" :value="item" />
            </el-select>
            <el-button type="primary" :icon="Search" @click="handleSearch">查询</el-button>
            <el-button :icon="RefreshLeft" @click="resetFilters">重置</el-button>
          </div>
          <div class="filter-right">
            <el-tooltip effect="dark" content="刷新数据" placement="top">
              <el-button :icon="Refresh" circle :loading="loading" @click="fetchData" />
            </el-tooltip>
          </div>
        </div>

        <el-table
          v-loading="loading"
          :data="tableData"
          row-key="id"
          border
          stripe
          class="party-table"
          empty-text="暂无党办驳回素材"
          :header-cell-style="{ background: '#fcf7f7', color: '#606266', fontWeight: '600' }"
          style="width: 100%"
        >
          <el-table-column label="序号" width="78" align="center">
            <template #default="{ $index }">
              <span class="index-badge">{{ (page.index - 1) * page.size + $index + 1 }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="title" label="素材标题" min-width="250" show-overflow-tooltip>
            <template #default="{ row }">
              <a class="title-link" @click="viewFunc(row.id)">{{ row.title || '-' }}</a>
            </template>
          </el-table-column>
          <el-table-column prop="author" label="编辑者" width="130" align="center">
            <template #default="{ row }">
              <span class="author-cell">
                <span class="avatar">{{ getInitial(row.author) }}</span>
                <span>{{ row.author || '-' }}</span>
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="source" label="素材来源" width="130" align="center" show-overflow-tooltip>
            <template #default="{ row }">{{ row.source || '-' }}</template>
          </el-table-column>
          <el-table-column prop="department" label="二级学院" width="160" align="center">
            <template #default="{ row }">
              <el-tag type="info" effect="plain">{{ row.department || '-' }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="rejectreason" label="驳回原因" min-width="280" show-overflow-tooltip>
            <template #default="{ row }">
              <div class="reason-cell">
                <el-icon class="reason-icon"><WarningFilled /></el-icon>
                <span class="reason-text">{{ row.rejectreason || '未填写驳回原因' }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="createdate" label="创建时间" width="180" align="center">
            <template #default="{ row }">
              <div class="time-cell">
                <span class="time-date">{{ splitDateTime(row.createdate).date }}</span>
                <span class="time-clock">{{ splitDateTime(row.createdate).time }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="290" align="center" fixed="right">
            <template #default="{ row }">
              <div class="action-buttons">
                <el-button type="success" plain size="small" :icon="View" @click="viewFunc(row.id)">
                  预览
                </el-button>
                <el-button type="primary" plain size="small" :icon="Edit" @click="editFunc(row.id)">
                  修改
                </el-button>
                <el-button
                  type="warning"
                  size="small"
                  :icon="Stamp"
                  :loading="resettingId === row.id"
                  :disabled="!!resettingId"
                  @click="handleStamp(row)"
                >
                  重新提交
                </el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>

        <div class="table-footer">
          <span class="footer-tip">
            共 {{ total }} 条驳回记录<span v-if="hasFilters">（已按条件筛选）</span>
          </span>
          <el-pagination
            background
            layout="sizes, prev, pager, next, jumper"
            :current-page="page.index"
            :page-size="page.size"
            :page-sizes="[10, 20, 50, 100]"
            :total="total"
            @current-change="handlePageChange"
            @size-change="handleSizeChange"
          />
        </div>
      </el-card>
    </template>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { vLoading } from '@/utils/loadingDirective'
import {
  CircleCloseFilled,
  Edit,
  Filter,
  OfficeBuilding,
  Refresh,
  RefreshLeft,
  Search,
  Stamp,
  UserFilled,
  View,
  WarningFilled,
} from '@element-plus/icons-vue'
import { getpartyrejectnews, resetpartyreview } from '@/api/manage_api'
import { getuserinfo } from '@/api/user_api'
import { webStore } from '@/stores/store'

const store = webStore()
const loading = ref(false)
const permissionDenied = ref(false)
const role = ref(store.user.role || '')
const resettingId = ref('')
const tableData = ref([])
const total = ref(0)
const departments = ref([])

const stats = reactive({
  total: 0,
  departments: 0,
  authors: 0,
})

const filters = reactive({
  keyword: '',
  department: '',
})

const page = reactive({
  index: 1,
  size: 10,
})

let requestSeq = 0

const hasFilters = computed(() => Boolean(filters.keyword.trim() || filters.department))

const buildParams = (limit, offset = 0) => {
  const params = { limit, offset }
  const keyword = filters.keyword.trim()
  if (keyword) params.keyword = keyword
  if (filters.department) params.department = filters.department
  return params
}

const ensureRole = async () => {
  if (role.value) return role.value
  try {
    const res = await getuserinfo()
    if (res && res.code === 200 && res.data) {
      store.setUser({
        username: res.data.username || '',
        realname: res.data.realname || '',
        department: res.data.department || '',
        role: res.data.role || '',
      })
      role.value = res.data.role || ''
    }
  } catch (error) {
    console.error('[partyreject] 获取用户信息失败', error)
  }
  return role.value
}

const fetchData = async () => {
  if (permissionDenied.value) return
  const seq = ++requestSeq
  loading.value = true
  try {
    const res = await getpartyrejectnews(buildParams(page.size, (page.index - 1) * page.size))
    if (seq !== requestSeq) return
    if (res && res.code === 200) {
      tableData.value = Array.isArray(res.data) ? res.data : []
      total.value = Number(res.total ?? tableData.value.length)
      if (res.stats) {
        stats.total = Number(res.stats.total ?? 0)
        stats.departments = Number(res.stats.departments ?? 0)
        stats.authors = Number(res.stats.authors ?? 0)
      }
      if (Array.isArray(res.departments)) {
        departments.value = res.departments
      }
      if (tableData.value.length === 0 && page.index > 1 && total.value > 0) {
        page.index = Math.max(1, Math.ceil(total.value / page.size))
        await fetchData()
      }
    } else if (res && res.code === 403) {
      permissionDenied.value = true
    } else {
      ElMessage.error((res && res.msg) || '获取党办驳回素材失败')
      tableData.value = []
      total.value = 0
    }
  } catch (error) {
    if (seq !== requestSeq) return
    console.error('[partyreject] 获取党办驳回素材失败', error)
    if (!error?.isGloballyNotified) ElMessage.error('获取党办驳回素材失败，请稍后重试')
    tableData.value = []
    total.value = 0
  } finally {
    if (seq === requestSeq) {
      loading.value = false
    }
  }
}

const handleSearch = () => {
  page.index = 1
  fetchData()
}

const resetFilters = () => {
  filters.keyword = ''
  filters.department = ''
  page.index = 1
  fetchData()
}

const handlePageChange = (newPage) => {
  if (newPage === page.index) return
  page.index = newPage
  fetchData()
}

const handleSizeChange = (newSize) => {
  page.size = newSize
  page.index = 1
  fetchData()
}

const viewFunc = (id) => {
  if (id) {
    window.open(`/preview/${id}`, '_blank')
  }
}

const editFunc = (id) => {
  if (id) {
    window.open(`/editarticle/${id}`, '_blank')
  }
}

const handleStamp = async (row) => {
  const currentRole = await ensureRole()
  if (currentRole !== 'Ideological') {
    ElMessage.warning('无权限操作')
    return
  }
  try {
    await ElMessageBox.confirm(
      `确定将《${row.title}》重新提交给党办审核吗？提交后将进入党办审核流程。`,
      '重新提交审核',
      {
        confirmButtonText: '确定提交',
        cancelButtonText: '取消',
        type: 'warning',
      },
    )
  } catch {
    return
  }

  resettingId.value = row.id
  try {
    const res = await resetpartyreview({ id: row.id })
    if (res && res.code === 200) {
      ElMessage.success('已重新提交给党办审核')
      if (tableData.value.length === 1 && page.index > 1) {
        page.index -= 1
      }
      await fetchData()
    } else {
      ElMessage.error((res && res.msg) || '重新提交失败')
    }
  } catch (error) {
    console.error('[partyreject] 重新提交审核失败', error)
    if (!error?.isGloballyNotified) ElMessage.error('重新提交失败，请稍后重试')
  } finally {
    resettingId.value = ''
  }
}

const getInitial = (name) => {
  if (!name) return '?'
  return Array.from(String(name).trim())[0] || '?'
}

const splitDateTime = (value) => {
  if (!value) return { date: '-', time: '' }
  const text = String(value).replace('T', ' ')
  const parts = text.split(' ')
  return {
    date: parts[0] || '-',
    time: (parts[1] || '').slice(0, 8),
  }
}

const initPage = async () => {
  const currentRole = await ensureRole()
  if (currentRole && currentRole !== 'Ideological') {
    permissionDenied.value = true
    return
  }
  await fetchData()
}

onMounted(initPage)
</script>

<style scoped>
.party-page {
  min-height: 100%;
  color: #303133;
}

.permission-box {
  padding: 40px 0;
  background: #fff;
  border-radius: 12px;
}

.page-hero {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding: 24px 28px;
  margin-bottom: 16px;
  background: linear-gradient(135deg, #fff5f5 0%, #ffffff 58%, #fff8ef 100%);
  border: 1px solid #fde2e2;
  border-radius: 12px;
}

.hero-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.hero-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 54px;
  height: 54px;
  color: #fff;
  font-size: 27px;
  background: linear-gradient(135deg, #f89898 0%, #e05252 100%);
  border-radius: 14px;
  box-shadow: 0 6px 16px rgba(224, 82, 82, 0.24);
  flex-shrink: 0;
}

.page-title {
  margin: 0 0 6px;
  font-size: 24px;
  font-weight: 700;
  color: #7a2121;
  letter-spacing: 1px;
}

.page-subtitle {
  margin: 0;
  color: #909399;
  font-size: 14px;
}

.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  color: #c45656;
  font-size: 14px;
  background: #fff;
  border: 1px solid #fbc4c4;
  border-radius: 20px;
  white-space: nowrap;
}

.badge-dot {
  width: 8px;
  height: 8px;
  background: #f56c6c;
  border-radius: 50%;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  margin-bottom: 16px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 18px 20px;
  background: #fff;
  border: 1px solid #ebeef5;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(31, 45, 61, 0.04);
  transition: transform 0.2s, box-shadow 0.2s;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 18px rgba(31, 45, 61, 0.08);
}

.stat-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 46px;
  height: 46px;
  font-size: 25px;
  border-radius: 12px;
  flex-shrink: 0;
}

.stat-card.total .stat-icon {
  color: #f56c6c;
  background: #fef0f0;
}

.stat-card.departments .stat-icon {
  color: #e6a23c;
  background: #fdf6ec;
}

.stat-card.authors .stat-icon {
  color: #8b6bb8;
  background: #f4f0ff;
}

.stat-card.filtered .stat-icon {
  color: #606266;
  background: #f4f4f5;
}

.stat-label {
  margin-bottom: 4px;
  color: #909399;
  font-size: 13px;
}

.stat-value {
  color: #303133;
  font-size: 24px;
  font-weight: 700;
  line-height: 1.1;
}

.party-card {
  border-color: #ebeef5;
  border-radius: 12px;
}

.party-card :deep(.el-card__body) {
  padding: 20px;
}

.filter-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 16px;
}

.filter-left {
  display: flex;
  align-items: center;
  gap: 10px;
  flex: 1;
  flex-wrap: wrap;
}

.keyword-input {
  width: 320px;
  max-width: 100%;
}

.filter-select {
  width: 180px;
}

.filter-right {
  display: flex;
  align-items: center;
}

.party-table {
  border-radius: 8px;
  overflow: hidden;
}

.index-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 26px;
  height: 24px;
  padding: 0 6px;
  color: #606266;
  font-size: 12px;
  background: #f4f4f5;
  border-radius: 6px;
}

.title-link {
  overflow: hidden;
  color: #409eff;
  font-weight: 600;
  text-decoration: none;
  text-overflow: ellipsis;
  white-space: nowrap;
  cursor: pointer;
  transition: color 0.2s;
}

.title-link:hover {
  color: #66b1ff;
  text-decoration: underline;
}

.author-cell {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.avatar {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  color: #fff;
  font-size: 12px;
  background: linear-gradient(135deg, #f0a0a0 0%, #e06c6c 100%);
  border-radius: 50%;
  flex-shrink: 0;
}

.reason-cell {
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 0;
}

.reason-icon {
  color: #e6a23c;
  flex-shrink: 0;
}

.reason-text {
  overflow: hidden;
  color: #b04a4a;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.time-cell {
  display: flex;
  flex-direction: column;
  align-items: center;
  line-height: 1.45;
}

.time-date {
  color: #303133;
  font-size: 13px;
}

.time-clock {
  color: #909399;
  font-size: 12px;
}

.action-buttons {
  display: flex;
  justify-content: center;
  gap: 4px;
  flex-wrap: wrap;
}

.action-buttons .el-button + .el-button {
  margin-left: 0;
}

.table-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  margin-top: 18px;
}

.footer-tip {
  color: #909399;
  font-size: 13px;
}

@media (max-width: 1200px) {
  .stats-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .keyword-input {
    width: 260px;
  }
}

@media (max-width: 768px) {
  .page-hero {
    flex-direction: column;
    align-items: flex-start;
    padding: 20px;
  }

  .stats-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .filter-bar {
    align-items: stretch;
    flex-direction: column;
  }

  .filter-left {
    align-items: stretch;
  }

  .keyword-input,
  .filter-select {
    width: 100%;
  }

  .table-footer {
    justify-content: center;
  }
}
</style>
