<template>
  <div class="records-page">
    <div class="page-hero">
      <div class="hero-left">
        <div class="hero-icon">
          <el-icon><Document /></el-icon>
        </div>
        <div>
          <h2 class="page-title">审核记录</h2>
          <p class="page-subtitle">查看素材审核历史，支持关键字搜索、条件筛选、分页浏览与导出</p>
        </div>
      </div>
      <el-button
        type="primary"
        size="large"
        :icon="Download"
        :loading="exporting"
        @click="exportXlsx"
      >
        导出 Excel
      </el-button>
    </div>

    <div class="stats-grid">
      <div class="stat-card total">
        <div class="stat-icon">
          <el-icon><Tickets /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-label">审核记录总数</div>
          <div class="stat-value">{{ stats.total }}</div>
        </div>
      </div>
      <div class="stat-card passed">
        <div class="stat-icon">
          <el-icon><CircleCheckFilled /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-label">审核通过</div>
          <div class="stat-value">{{ stats.passed }}</div>
        </div>
      </div>
      <div class="stat-card other">
        <div class="stat-icon">
          <el-icon><WarningFilled /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-label">其他审核结果</div>
          <div class="stat-value">{{ stats.other }}</div>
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

    <el-card shadow="never" class="records-card">
      <div class="filter-bar">
        <div class="filter-left">
          <el-input
            v-model="filters.keyword"
            class="keyword-input"
            placeholder="搜索文章标题 / 审核人 / 审核意见 / 编辑人"
            clearable
            :prefix-icon="Search"
            @keyup.enter="handleSearch"
            @clear="handleSearch"
          />
          <el-select
            v-model="filters.review_result"
            class="filter-select"
            placeholder="审核结果"
            clearable
            @change="handleSearch"
          >
            <el-option v-for="item in reviewResults" :key="item" :label="item" :value="item" />
          </el-select>
          <el-select
            v-model="filters.review_type"
            class="filter-select"
            placeholder="审核角色 / 部门"
            clearable
            filterable
            @change="handleSearch"
          >
            <el-option v-for="item in reviewTypes" :key="item" :label="item" :value="item" />
          </el-select>
          <el-button type="primary" :icon="Search" @click="handleSearch">查询</el-button>
          <el-button :icon="RefreshLeft" @click="resetFilters">重置</el-button>
        </div>
        <div class="filter-right">
          <el-tooltip effect="dark" content="刷新数据" placement="top">
            <el-button :icon="Refresh" circle :loading="loading" @click="getData" />
          </el-tooltip>
        </div>
      </div>

      <el-table
        v-loading="loading"
        :data="tableData"
        row-key="id"
        border
        stripe
        class="records-table"
        empty-text="暂无审核记录"
        :header-cell-style="{ background: '#f7f9fc', color: '#606266', fontWeight: '600' }"
        style="width: 100%"
      >
        <el-table-column label="序号" width="80" align="center">
          <template #default="{ $index }">
            <span class="index-badge">{{ (page.index - 1) * page.size + $index + 1 }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="article_title" label="文章标题" min-width="260" show-overflow-tooltip>
          <template #default="{ row }">
            <div class="title-cell">
              <span class="title-dot"></span>
              <span class="title-text">{{ row.article_title || '-' }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="review_result" label="审核结果" width="120" align="center">
          <template #default="{ row }">
            <el-tag :type="resultTagType(row.review_result)" effect="light" round>
              {{ row.review_result || '-' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="reviewer" label="审核人" width="140" align="center">
          <template #default="{ row }">
            <span class="reviewer-cell">
              <span class="avatar">{{ getInitial(row.reviewer) }}</span>
              <span>{{ row.reviewer || '-' }}</span>
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="review_type" label="审核角色" width="160" align="center">
          <template #default="{ row }">
            <el-tag type="info" effect="plain">{{ row.review_type || '-' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="review_content" label="审核意见" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="opinion-text">{{ row.review_content || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="author" label="素材编辑人" width="130" align="center">
          <template #default="{ row }">{{ row.author || '-' }}</template>
        </el-table-column>
        <el-table-column prop="review_date" label="审核时间" width="180" align="center">
          <template #default="{ row }">
            <div class="time-cell">
              <span class="time-date">{{ splitDateTime(row.review_date).date }}</span>
              <span class="time-clock">{{ splitDateTime(row.review_date).time }}</span>
            </div>
          </template>
        </el-table-column>
      </el-table>

      <div class="table-footer">
        <span class="footer-tip">
          共 {{ total }} 条审核记录<span v-if="hasFilters">（已按条件筛选）</span>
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
  CircleCheckFilled,
  Document,
  Download,
  Filter,
  Refresh,
  RefreshLeft,
  Search,
  Tickets,
  WarningFilled,
} from '@element-plus/icons-vue'
import { getreviewrecords } from '@/api/manage_api'

const loading = ref(false)
const exporting = ref(false)
const tableData = ref([])
const total = ref(0)
const reviewTypes = ref([])
const reviewResults = ref([])

const stats = reactive({
  total: 0,
  passed: 0,
  other: 0,
})

const filters = reactive({
  keyword: '',
  review_result: '',
  review_type: '',
})

const page = reactive({
  index: 1,
  size: 10,
})

let requestSeq = 0

const hasFilters = computed(() => {
  return Boolean(filters.keyword.trim() || filters.review_result || filters.review_type)
})

const buildParams = (limit, offset = 0) => {
  const params = { limit, offset }
  const keyword = filters.keyword.trim()
  if (keyword) params.keyword = keyword
  if (filters.review_result) params.review_result = filters.review_result
  if (filters.review_type) params.review_type = filters.review_type
  return params
}

const getData = async () => {
  const seq = ++requestSeq
  loading.value = true
  try {
    const res = await getreviewrecords(buildParams(page.size, (page.index - 1) * page.size))
    if (seq !== requestSeq) return
    if (res && res.code === 200) {
      tableData.value = Array.isArray(res.data) ? res.data : []
      total.value = Number(res.total ?? tableData.value.length)
      if (res.stats) {
        stats.total = Number(res.stats.total ?? 0)
        stats.passed = Number(res.stats.passed ?? 0)
        stats.other = Number(res.stats.other ?? 0)
      }
      if (Array.isArray(res.review_types)) {
        reviewTypes.value = res.review_types
      }
      if (Array.isArray(res.review_results)) {
        reviewResults.value = res.review_results
      }
      if (tableData.value.length === 0 && page.index > 1 && total.value > 0) {
        page.index = Math.max(1, Math.ceil(total.value / page.size))
        await getData()
      }
    } else {
      ElMessage.error((res && res.msg) || '获取审核记录失败')
      tableData.value = []
      total.value = 0
    }
  } catch (error) {
    if (seq !== requestSeq) return
    console.error('[records] 获取审核记录失败', error)
    if (!error?.isGloballyNotified) ElMessage.error('获取审核记录失败，请稍后重试')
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
  getData()
}

const resetFilters = () => {
  filters.keyword = ''
  filters.review_result = ''
  filters.review_type = ''
  page.index = 1
  getData()
}

const handlePageChange = (newPage) => {
  if (newPage === page.index) return
  page.index = newPage
  getData()
}

const handleSizeChange = (newSize) => {
  page.size = newSize
  page.index = 1
  getData()
}

const resultTagType = (result) => {
  if (!result) return 'info'
  if (result.includes('通过')) return 'success'
  if (result.includes('删除') || result.includes('不通过')) return 'danger'
  if (result.includes('驳回')) return 'warning'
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
    const res = await getreviewrecords(buildParams(chunkSize, offset))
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
      ElMessage.warning('没有可导出的审核记录')
      return
    }
    const list = [['序号', '文章标题', '审核结果', '审核人', '审核角色', '审核意见', '素材编辑人', '审核时间']]
    allRows.forEach((item, index) => {
      const dateTime = splitDateTime(item.review_date)
      list.push([
        index + 1,
        item.article_title || '',
        item.review_result || '',
        item.reviewer || '',
        item.review_type || '',
        item.review_content || '',
        item.author || '',
        `${dateTime.date} ${dateTime.time}`.trim(),
      ])
    })
    const columns = [
      { wch: 8 },
      { wch: 40 },
      { wch: 14 },
      { wch: 14 },
      { wch: 18 },
      { wch: 30 },
      { wch: 16 },
      { wch: 22 },
    ].map(({ wch }) => ({ width: wch }))
    const { default: writeXlsxFile } = await import('write-excel-file/browser')
    const today = new Date().toISOString().slice(0, 10)
    await writeXlsxFile(list, { sheet: '审核记录', columns }).toFile(`审核记录表_${today}.xlsx`)
    ElMessage.success(`已导出 ${allRows.length} 条审核记录`)
  } catch (error) {
    console.error('[records] 导出审核记录失败', error)
    if (!error?.isGloballyNotified) ElMessage.error(error.message || '导出失败，请稍后重试')
  } finally {
    exporting.value = false
  }
}

onMounted(getData)
</script>

<style scoped>
.records-page {
  min-height: 100%;
  color: #303133;
}

.page-hero {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding: 24px 28px;
  margin-bottom: 16px;
  background: linear-gradient(135deg, #f0f7ff 0%, #ffffff 58%, #eef4ff 100%);
  border: 1px solid #d9e8ff;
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
  background: linear-gradient(135deg, #409eff 0%, #337ecc 100%);
  border-radius: 14px;
  box-shadow: 0 6px 16px rgba(64, 158, 255, 0.25);
  flex-shrink: 0;
}

.page-title {
  margin: 0 0 6px;
  font-size: 24px;
  font-weight: 700;
  color: #1f2d3d;
  letter-spacing: 1px;
}

.page-subtitle {
  margin: 0;
  color: #909399;
  font-size: 14px;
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
  color: #409eff;
  background: #ecf5ff;
}

.stat-card.passed .stat-icon {
  color: #67c23a;
  background: #f0f9eb;
}

.stat-card.other .stat-icon {
  color: #e6a23c;
  background: #fdf6ec;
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

.records-card {
  border-color: #ebeef5;
  border-radius: 12px;
}

.records-card :deep(.el-card__body) {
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
  width: 330px;
  max-width: 100%;
}

.filter-select {
  width: 170px;
}

.filter-right {
  display: flex;
  align-items: center;
}

.records-table {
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

.title-cell {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}

.title-dot {
  width: 6px;
  height: 6px;
  background: #409eff;
  border-radius: 50%;
  flex-shrink: 0;
}

.title-text {
  overflow: hidden;
  color: #303133;
  font-weight: 600;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.reviewer-cell {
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
  background: linear-gradient(135deg, #79bbff 0%, #409eff 100%);
  border-radius: 50%;
  flex-shrink: 0;
}

.opinion-text {
  color: #606266;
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
