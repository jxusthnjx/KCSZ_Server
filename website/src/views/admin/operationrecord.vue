<template>
  <div class="admin-page operation-page">
    <div class="admin-hero is-teal">
      <div class="admin-hero__main">
        <div class="admin-hero__icon">
          <el-icon><List /></el-icon>
        </div>
        <div>
          <h2 class="admin-hero__title">操作日志</h2>
          <p class="admin-hero__desc">记录后台素材添加、更新、审核、上传与删除等操作，支持搜索、类型筛选、分页与导出</p>
        </div>
      </div>
      <div class="admin-hero__actions">
        <el-button type="primary" :icon="Download" :loading="exporting" @click="exportXlsx">
          导出 Excel
        </el-button>
      </div>
    </div>

    <div class="admin-stats">
      <div class="admin-stat is-blue">
        <div class="admin-stat__icon">
          <el-icon><Tickets /></el-icon>
        </div>
        <div>
          <div class="admin-stat__label">操作记录总数</div>
          <div class="admin-stat__value">{{ stats.total }}</div>
        </div>
      </div>
      <div class="admin-stat is-green">
        <div class="admin-stat__icon">
          <el-icon><Clock /></el-icon>
        </div>
        <div>
          <div class="admin-stat__label">今日操作数</div>
          <div class="admin-stat__value">{{ stats.today }}</div>
        </div>
      </div>
      <div class="admin-stat is-amber">
        <div class="admin-stat__icon">
          <el-icon><Collection /></el-icon>
        </div>
        <div>
          <div class="admin-stat__label">操作类型数</div>
          <div class="admin-stat__value">{{ stats.types }}</div>
        </div>
      </div>
      <div class="admin-stat is-purple">
        <div class="admin-stat__icon">
          <el-icon><UserFilled /></el-icon>
        </div>
        <div>
          <div class="admin-stat__label">操作人数</div>
          <div class="admin-stat__value">{{ stats.users }}</div>
        </div>
      </div>
    </div>

    <el-card shadow="never" class="admin-card">
      <div class="admin-toolbar">
        <div class="admin-toolbar__left">
          <el-input
            v-model="filters.keyword"
            class="admin-input"
            placeholder="搜索操作内容 / 操作人 / IP / 操作类型"
            clearable
            :prefix-icon="Search"
            @keyup.enter="handleSearch"
            @clear="handleSearch"
          />
          <el-select
            v-model="filters.operation_type"
            class="type-select"
            placeholder="操作类型"
            clearable
            @change="handleSearch"
          >
            <el-option v-for="item in operationTypes" :key="item" :label="item" :value="item" />
          </el-select>
          <el-button type="primary" :icon="Search" @click="handleSearch">查询</el-button>
          <el-button :icon="RefreshLeft" @click="resetFilters">重置</el-button>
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
        empty-text="暂无操作记录"
        :header-cell-style="{ background: '#f4faf9', color: '#606266', fontWeight: '600' }"
        style="width: 100%"
      >
        <el-table-column label="序号" width="78" align="center">
          <template #default="{ $index }">
            <span class="admin-index-badge">{{ (page.index - 1) * page.size + $index + 1 }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="operation_type" label="操作类型" width="130" align="center">
          <template #default="{ row }">
            <el-tag :type="typeTagType(row.operation_type)" effect="light" round>
              {{ row.operation_type || '-' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="operation_content" label="操作内容" min-width="320" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="content-text">{{ row.operation_content || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="operation_user" label="操作人" width="140" align="center">
          <template #default="{ row }">
            <span class="user-cell">
              <span class="admin-avatar is-teal">{{ getInitial(row.operation_user) }}</span>
              <span>{{ row.operation_user || '-' }}</span>
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="operation_ip" label="操作 IP" width="160" align="center">
          <template #default="{ row }">
            <span class="ip-text">{{ row.operation_ip || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="operation_date" label="操作时间" width="180" align="center">
          <template #default="{ row }">
            <div class="admin-time-cell">
              <span class="admin-time-date">{{ splitDateTime(row.operation_date).date }}</span>
              <span class="admin-time-clock">{{ splitDateTime(row.operation_date).time }}</span>
            </div>
          </template>
        </el-table-column>
      </el-table>

      <div class="admin-footer">
        <span class="admin-footer__tip">
          共 {{ total }} 条操作记录<span v-if="hasFilters">（已按条件筛选）</span>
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
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { vLoading } from '@/utils/loadingDirective'
import {
  Clock,
  Collection,
  Download,
  List,
  Refresh,
  RefreshLeft,
  Search,
  Tickets,
  UserFilled,
} from '@element-plus/icons-vue'
import { getoperation_records } from '@/api/manage_api'

const loading = ref(false)
const exporting = ref(false)
const tableData = ref([])
const total = ref(0)
const operationTypes = ref([])

const stats = reactive({
  total: 0,
  today: 0,
  types: 0,
  users: 0,
})

const filters = reactive({
  keyword: '',
  operation_type: '',
})

const page = reactive({
  index: 1,
  size: 10,
})

let requestSeq = 0

const hasFilters = computed(() => Boolean(filters.keyword.trim() || filters.operation_type))

const buildParams = (limit, offset = 0) => {
  const params = { limit, offset }
  const keyword = filters.keyword.trim()
  if (keyword) params.keyword = keyword
  if (filters.operation_type) params.operation_type = filters.operation_type
  return params
}

const fetchData = async () => {
  const seq = ++requestSeq
  loading.value = true
  try {
    const res = await getoperation_records(buildParams(page.size, (page.index - 1) * page.size))
    if (seq !== requestSeq) return
    if (res && res.code === 200) {
      tableData.value = Array.isArray(res.data) ? res.data : []
      total.value = Number(res.total ?? tableData.value.length)
      if (res.stats) {
        stats.total = Number(res.stats.total ?? 0)
        stats.today = Number(res.stats.today ?? 0)
        stats.types = Number(res.stats.types ?? 0)
        stats.users = Number(res.stats.users ?? 0)
      }
      if (Array.isArray(res.operation_types)) {
        operationTypes.value = res.operation_types
      }
      if (tableData.value.length === 0 && page.index > 1 && total.value > 0) {
        page.index = Math.max(1, Math.ceil(total.value / page.size))
        await fetchData()
      }
    } else {
      ElMessage.error((res && res.msg) || '获取操作记录失败')
      tableData.value = []
      total.value = 0
    }
  } catch (error) {
    if (seq !== requestSeq) return
    console.error('[operationrecord] 获取操作记录失败', error)
    if (!error?.isGloballyNotified) ElMessage.error('获取操作记录失败，请稍后重试')
    tableData.value = []
    total.value = 0
  } finally {
    if (seq === requestSeq) loading.value = false
  }
}

const handleSearch = () => {
  page.index = 1
  fetchData()
}

const resetFilters = () => {
  filters.keyword = ''
  filters.operation_type = ''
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

const typeTagType = (type) => {
  if (!type) return 'info'
  if (type.includes('删除')) return 'danger'
  if (type.includes('审核') || type.includes('驳回')) return 'warning'
  if (type.includes('上传') || type.includes('添加')) return 'success'
  return 'info'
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

const fetchAllForExport = async () => {
  const chunkSize = 500
  const allRows = []
  let offset = 0
  let expected = Number.POSITIVE_INFINITY
  while (allRows.length < expected) {
    const res = await getoperation_records(buildParams(chunkSize, offset))
    if (!res || res.code !== 200) {
      throw new Error((res && res.msg) || '导出获取数据失败')
    }
    const rows = Array.isArray(res.data) ? res.data : []
    expected = Number(res.total ?? rows.length)
    allRows.push(...rows)
    offset += rows.length
    if (rows.length === 0 || rows.length < chunkSize) break
  }
  return allRows
}

const exportXlsx = async () => {
  if (exporting.value) return
  exporting.value = true
  try {
    const allRows = await fetchAllForExport()
    if (allRows.length === 0) {
      ElMessage.warning('没有可导出的操作记录')
      return
    }
    const list = [['序号', '操作类型', '操作内容', '操作人', '操作IP', '操作时间']]
    allRows.forEach((item, index) => {
      const dateTime = splitDateTime(item.operation_date)
      list.push([
        index + 1,
        item.operation_type || '',
        item.operation_content || '',
        item.operation_user || '',
        item.operation_ip || '',
        `${dateTime.date} ${dateTime.time}`.trim(),
      ])
    })
    const columns = [
      { wch: 8 },
      { wch: 16 },
      { wch: 50 },
      { wch: 16 },
      { wch: 18 },
      { wch: 22 },
    ].map(({ wch }) => ({ width: wch }))
    const { default: writeXlsxFile } = await import('write-excel-file/browser')
    const today = new Date().toISOString().slice(0, 10)
    await writeXlsxFile(list, { sheet: '操作记录', columns }).toFile(`操作记录表_${today}.xlsx`)
    ElMessage.success(`已导出 ${allRows.length} 条操作记录`)
  } catch (error) {
    console.error('[operationrecord] 导出操作记录失败', error)
    if (!error?.isGloballyNotified) ElMessage.error(error.message || '导出失败，请稍后重试')
  } finally {
    exporting.value = false
  }
}

onMounted(fetchData)
</script>

<style scoped>
.type-select {
  width: 170px;
}

.content-text {
  color: #606266;
}

.user-cell {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.admin-avatar.is-teal {
  background: linear-gradient(135deg, #5fd1c2 0%, #20a09a 100%);
}

.ip-text {
  color: #606266;
  font-family: Consolas, Monaco, 'Courier New', monospace;
  font-size: 13px;
  background: #f4f4f5;
  padding: 2px 8px;
  border-radius: 4px;
}

@media (max-width: 768px) {
  .type-select {
    width: 100%;
  }
}
</style>
