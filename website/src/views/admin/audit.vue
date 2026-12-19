<template>
  <div class="admin-page audit-page">
    <div v-if="permissionDenied" class="permission-box">
      <el-result icon="warning" title="无权限访问" sub-title="当前角色没有素材审核权限" />
    </div>

    <template v-else>
      <div class="admin-hero is-amber">
        <div class="admin-hero__main">
          <div class="admin-hero__icon">
            <el-icon><Stamp /></el-icon>
          </div>
          <div>
            <h2 class="admin-hero__title">素材审核</h2>
            <p class="admin-hero__desc">{{ roleDescription }}</p>
          </div>
        </div>
        <div class="admin-hero__actions">
          <el-tag type="warning" effect="plain" round>{{ stageLabel }}</el-tag>
        </div>
      </div>

      <div class="admin-stats is-3">
        <div class="admin-stat is-amber">
          <div class="admin-stat__icon">
            <el-icon><Stamp /></el-icon>
          </div>
          <div>
            <div class="admin-stat__label">待处理素材总数</div>
            <div class="admin-stat__value">{{ overallTotal }}</div>
          </div>
        </div>
        <div class="admin-stat is-blue">
          <div class="admin-stat__icon">
            <el-icon><Filter /></el-icon>
          </div>
          <div>
            <div class="admin-stat__label">当前搜索结果</div>
            <div class="admin-stat__value">{{ total }}</div>
          </div>
        </div>
        <div class="admin-stat is-purple">
          <div class="admin-stat__icon">
            <el-icon><UserFilled /></el-icon>
          </div>
          <div>
            <div class="admin-stat__label">当前审核角色</div>
            <div class="admin-stat__value is-text">{{ roleLabel }}</div>
          </div>
        </div>
      </div>

      <el-card shadow="never" class="admin-card">
        <div class="admin-toolbar">
          <div class="admin-toolbar__left">
            <el-input
              v-model="keyword"
              class="admin-input"
              placeholder="搜索素材标题 / 编辑者 / 素材来源 / 部门"
              clearable
              :prefix-icon="Search"
              @keyup.enter="handleSearch"
              @clear="handleSearch"
            />
            <el-button type="primary" :icon="Search" @click="handleSearch">查询</el-button>
            <el-button :icon="RefreshLeft" @click="resetSearch">重置</el-button>
          </div>
          <div class="admin-toolbar__right">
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
          class="admin-table"
          empty-text="暂无待审核素材"
          :header-cell-style="{ background: '#fdf9f1', color: '#606266', fontWeight: '600' }"
          style="width: 100%"
        >
          <el-table-column label="序号" width="76" align="center">
            <template #default="{ $index }">
              <span class="admin-index-badge">{{ (page.index - 1) * page.size + $index + 1 }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="title" label="素材标题" min-width="250" show-overflow-tooltip>
            <template #default="{ row }">
              <a class="admin-title-link" @click="viewFunc(row)">{{ row.title || '-' }}</a>
            </template>
          </el-table-column>
          <el-table-column prop="typeone" label="素材分类" min-width="190">
            <template #default="{ row }">
              <div class="category-cell">
                <el-tag type="warning" effect="plain" size="small">{{ row.typeone || '未分类' }}</el-tag>
                <span class="category-sub">
                  {{ [row.typetwo, row.typethree].filter(Boolean).join(' / ') || '-' }}
                </span>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="applicablemajors" label="适用专业" min-width="140" show-overflow-tooltip>
            <template #default="{ row }">{{ row.applicablemajors || '-' }}</template>
          </el-table-column>
          <el-table-column prop="author" label="编辑者" width="125" align="center">
            <template #default="{ row }">
              <span class="author-cell">
                <span class="admin-avatar is-amber">{{ getInitial(row.author) }}</span>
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
          <el-table-column prop="createdate" label="提交时间" width="180" align="center">
            <template #default="{ row }">
              <div class="admin-time-cell">
                <span class="admin-time-date">{{ splitDateTime(row.createdate).date }}</span>
                <span class="admin-time-clock">{{ splitDateTime(row.createdate).time }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="260" align="center" fixed="right">
            <template #default="{ row }">
              <div class="action-buttons">
                <el-button type="success" plain size="small" :icon="View" @click="viewFunc(row)">
                  预览
                </el-button>
                <el-button type="primary" plain size="small" :icon="Edit" @click="editFunc(row)">
                  修改
                </el-button>
                <el-button
                  type="warning"
                  size="small"
                  :icon="Stamp"
                  :loading="busyId === row.id && busyAction === 'review'"
                  :disabled="!!busyId"
                  @click="handleStamp(row)"
                >
                  审核
                </el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>

        <div class="admin-footer">
          <span class="admin-footer__tip">
            共 {{ total }} 条待审核素材<span v-if="activeKeyword">（已按“{{ activeKeyword }}”筛选）</span>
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
  Edit,
  Filter,
  Refresh,
  RefreshLeft,
  Search,
  Stamp,
  UserFilled,
  View,
} from '@element-plus/icons-vue'
import { getunreviewnewsbydepartment, reviewarticle, deletearticlebyid } from '@/api/manage_api'
import { getuserinfo } from '@/api/user_api'
import { webStore } from '@/stores/store'

const store = webStore()
const loading = ref(false)
const permissionDenied = ref(false)
const role = ref(store.user.role || '')
const keyword = ref('')
const activeKeyword = ref('')
const tableData = ref([])
const total = ref(0)
const overallTotal = ref(0)
const busyId = ref('')
const busyAction = ref('')

const page = reactive({
  index: 1,
  size: 10,
})

const roleLabels = {
  Party: '党办',
  Ideological: '思政部',
  Headman: '系部管理员',
}

const roleLabel = computed(() => roleLabels[role.value] || role.value || '未识别角色')
const stageLabel = computed(() => {
  if (role.value === 'Party') return '党办终审'
  if (role.value === 'Ideological') return '思政部复审'
  if (role.value === 'Headman') return '系部初审'
  return '素材审核'
})
const roleDescription = computed(() => {
  if (role.value === 'Party') return '党办审核思政部审核通过的素材，可审核通过或填写原因退回修改'
  if (role.value === 'Ideological') return '思政部审核系部初审通过的素材，可审核通过或删除不符合要求的素材'
  if (role.value === 'Headman') return '系部管理员审核本部门提交的素材，可审核通过或删除不符合要求的素材'
  return '查看并处理待审核素材'
})

let requestSeq = 0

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
    console.error('[audit] 获取用户角色失败', error)
  }
  return role.value
}

const fetchData = async () => {
  if (permissionDenied.value) return
  const seq = ++requestSeq
  loading.value = true
  try {
    const params = {
      limit: page.size,
      offset: (page.index - 1) * page.size,
    }
    if (activeKeyword.value) params.keyword = activeKeyword.value
    const res = await getunreviewnewsbydepartment(params)
    if (seq !== requestSeq) return
    if (res && res.code === 200) {
      tableData.value = Array.isArray(res.data) ? res.data : []
      total.value = Number(res.total ?? tableData.value.length)
      overallTotal.value = Number(res.overall_total ?? total.value)
      if (tableData.value.length === 0 && page.index > 1 && total.value > 0) {
        page.index = Math.max(1, Math.ceil(total.value / page.size))
        await fetchData()
      }
    } else if (res && (res.code === 403 || res.code === 401)) {
      permissionDenied.value = true
    } else {
      ElMessage.error((res && res.msg) || '获取待审核素材失败')
      tableData.value = []
      total.value = 0
    }
  } catch (error) {
    if (seq !== requestSeq) return
    console.error('[audit] 获取待审核素材失败', error)
    if (!error?.isGloballyNotified) ElMessage.error('获取待审核素材失败，请稍后重试')
    tableData.value = []
    total.value = 0
  } finally {
    if (seq === requestSeq) loading.value = false
  }
}

const handleSearch = () => {
  activeKeyword.value = keyword.value.trim()
  page.index = 1
  fetchData()
}

const resetSearch = () => {
  keyword.value = ''
  activeKeyword.value = ''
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

const viewFunc = (row) => {
  if (row && row.id) window.open(`/preview/${row.id}`, '_blank')
}

const editFunc = (row) => {
  if (row && row.id) window.open(`/editarticle/${row.id}`, '_blank')
}

const refreshAfterReview = async () => {
  if (tableData.value.length === 1 && page.index > 1) {
    page.index -= 1
  }
  await fetchData()
}

const runReviewAction = async (row, action, request) => {
  busyId.value = row.id
  busyAction.value = action
  try {
    const res = await request
    if (res && res.code === 200) {
      ElMessage.success(action === 'approve' ? '审核通过成功' : action === 'delete' ? '删除成功' : '操作成功')
      await refreshAfterReview()
    } else {
      ElMessage.error((res && res.msg) || '操作失败')
    }
  } catch (error) {
    console.error('[audit] 审核操作失败', error)
    if (!error?.isGloballyNotified) ElMessage.error('操作请求失败，请稍后重试')
  } finally {
    busyId.value = ''
    busyAction.value = ''
  }
}

const handleStamp = async (row) => {
  if (busyId.value) return
  if (role.value === 'Party') {
    let decision = 'confirm'
    try {
      await ElMessageBox.confirm(`请对素材《${row.title}》选择审核结果`, '党办审核', {
        confirmButtonText: '审核通过',
        cancelButtonText: '审核不通过',
        type: 'warning',
        distinguishCancelAndClose: true,
      })
    } catch (action) {
      if (action !== 'cancel') return
      decision = 'cancel'
    }
    if (decision === 'confirm') {
      await runReviewAction(row, 'approve', reviewarticle({ id: row.id, flag: true }))
      return
    }
    try {
      const { value } = await ElMessageBox.prompt('请输入不通过原因', '审核不通过', {
        confirmButtonText: '提交',
        cancelButtonText: '取消',
        inputType: 'textarea',
        inputPlaceholder: '请输入不通过原因',
        inputValidator: (value) => (value && value.trim() ? true : '请输入不通过原因'),
      })
      await runReviewAction(
        row,
        'reject',
        reviewarticle({ id: row.id, flag: false, reason: value.trim() }),
      )
    } catch (action) {
      if (action === 'cancel' || action === 'close') return
    }
    return
  }

  if (role.value === 'Ideological' || role.value === 'Headman') {
    let decision = 'confirm'
    try {
      await ElMessageBox.confirm(`确定审核通过素材《${row.title}》吗？`, '审核通过', {
        confirmButtonText: '审核通过',
        cancelButtonText: '删除素材',
        type: 'info',
        distinguishCancelAndClose: true,
      })
    } catch (action) {
      if (action !== 'cancel') return
      decision = 'cancel'
    }
    if (decision === 'confirm') {
      await runReviewAction(row, 'approve', reviewarticle({ id: row.id, flag: true }))
      return
    }
    try {
      await ElMessageBox.confirm(
        `确定删除素材《${row.title}》吗？删除后无法恢复。`,
        '警告',
        {
          confirmButtonText: '确定删除',
          cancelButtonText: '取消',
          type: 'warning',
          confirmButtonClass: 'el-button--danger',
        },
      )
      await runReviewAction(row, 'delete', deletearticlebyid({ id: row.id }))
    } catch (action) {
      if (action === 'cancel' || action === 'close') return
    }
    return
  }

  ElMessageBox.alert('您没有权限审核', '提示', { type: 'warning' })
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
  if (!['Party', 'Ideological', 'Headman'].includes(currentRole)) {
    permissionDenied.value = true
    return
  }
  await fetchData()
}

onMounted(initPage)
</script>

<style scoped>
.permission-box {
  padding: 40px 0;
  background: #fff;
  border-radius: 12px;
}

.category-cell {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}

.category-sub {
  overflow: hidden;
  color: #909399;
  font-size: 12px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.author-cell {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.admin-avatar.is-amber {
  background: linear-gradient(135deg, #f3c26b 0%, #d99a2b 100%);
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
</style>
