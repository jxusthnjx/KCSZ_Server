<template>
  <div class="reviewed-page">
    <div class="page-hero">
      <div class="hero-left">
        <div class="hero-icon">
          <el-icon><DocumentChecked /></el-icon>
        </div>
        <div>
          <h2 class="page-title">已审核素材</h2>
          <p class="page-subtitle">这里汇总了各部门、思政部、党办均审核通过的素材，可修改审核时未发现的错误或补充关键词</p>
        </div>
      </div>
      <div class="hero-badge">
        <el-icon><CircleCheckFilled /></el-icon>
        <span>三审已通过</span>
      </div>
    </div>

    <div class="stats-grid">
      <div class="stat-card total">
        <div class="stat-icon">
          <el-icon><Collection /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-label">已审核素材总数</div>
          <div class="stat-value">{{ stats.total }}</div>
        </div>
      </div>
      <div class="stat-card departments">
        <div class="stat-icon">
          <el-icon><OfficeBuilding /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-label">覆盖部门数</div>
          <div class="stat-value">{{ stats.departments }}</div>
        </div>
      </div>
      <div class="stat-card categories">
        <div class="stat-icon">
          <el-icon><FolderOpened /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-label">覆盖一级分类数</div>
          <div class="stat-value">{{ stats.typeones }}</div>
        </div>
      </div>
      <div class="stat-card filtered">
        <div class="stat-icon">
          <el-icon><Filter /></el-icon>
        </div>
        <div class="stat-content">
          <div class="stat-label">当前搜索结果</div>
          <div class="stat-value">{{ total }}</div>
        </div>
      </div>
    </div>

    <el-card shadow="never" class="reviewed-card">
      <div class="filter-bar">
        <div class="filter-left">
          <el-input
            v-model="keyword"
            class="keyword-input"
            placeholder="输入素材标题关键词搜索"
            clearable
            :prefix-icon="Search"
            @keyup.enter="handleSearch"
            @clear="handleSearch"
          />
          <el-button type="primary" :icon="Search" @click="handleSearch">搜索</el-button>
          <el-button :icon="RefreshLeft" @click="resetSearch">重置</el-button>
        </div>
        <div class="filter-right">
          <span v-if="activeKeyword" class="search-tag">
            标题包含：<b>{{ activeKeyword }}</b>
          </span>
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
        class="reviewed-table"
        empty-text="暂无符合条件的已审核素材"
        :header-cell-style="{ background: '#f4faf6', color: '#606266', fontWeight: '600' }"
        style="width: 100%"
      >
        <el-table-column label="序号" width="78" align="center">
          <template #default="{ $index }">
            <span class="index-badge">{{ (page.index - 1) * page.size + $index + 1 }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="title" label="素材标题" min-width="260" show-overflow-tooltip>
          <template #default="{ row }">
            <a class="title-link" @click="handleTitleClick(row.id)">{{ row.title || '-' }}</a>
          </template>
        </el-table-column>
        <el-table-column prop="typeone" label="内容分类" min-width="210">
          <template #default="{ row }">
            <div class="category-cell">
              <el-tag type="success" effect="plain" size="small">{{ row.typeone || '未分类' }}</el-tag>
              <span class="category-sub">
                {{ [row.typetwo, row.typethree].filter(Boolean).join(' / ') || '-' }}
              </span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="applicablemajors" label="适用专业" min-width="150" show-overflow-tooltip>
          <template #default="{ row }">{{ row.applicablemajors || '-' }}</template>
        </el-table-column>
        <el-table-column prop="author" label="编辑者" width="125" align="center">
          <template #default="{ row }">
            <span class="author-cell">
              <span class="avatar">{{ getInitial(row.author) }}</span>
              <span>{{ row.author || '-' }}</span>
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="source" label="素材来源" width="140" align="center" show-overflow-tooltip>
          <template #default="{ row }">{{ row.source || '-' }}</template>
        </el-table-column>
        <el-table-column prop="department" label="二级学院" width="160" align="center">
          <template #default="{ row }">
            <el-tag type="info" effect="plain">{{ row.department || '-' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="createdate" label="提交时间" width="180" align="center">
          <template #default="{ row }">
            <div class="time-cell">
              <span class="time-date">{{ splitDateTime(row.createdate).date }}</span>
              <span class="time-clock">{{ splitDateTime(row.createdate).time }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" align="center" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" plain size="small" :icon="Edit" @click="editFunc(row)">
              修改
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="table-footer">
        <span class="footer-tip">
          共 {{ total }} 条已审核素材<span v-if="activeKeyword">（标题包含“{{ activeKeyword }}”）</span>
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
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { vLoading } from '@/utils/loadingDirective'
import {
  CircleCheckFilled,
  Collection,
  DocumentChecked,
  Edit,
  Filter,
  FolderOpened,
  OfficeBuilding,
  Refresh,
  RefreshLeft,
  Search,
} from '@element-plus/icons-vue'
import { getallreviewnews } from '@/api/news_api'

const loading = ref(false)
const keyword = ref('')
const activeKeyword = ref('')
const tableData = ref([])
const total = ref(0)

const stats = reactive({
  total: 0,
  departments: 0,
  typeones: 0,
})

const page = reactive({
  index: 1,
  size: 10,
})

let requestSeq = 0

const fetchData = async () => {
  const seq = ++requestSeq
  loading.value = true
  try {
    const params = {
      limit: page.size,
      offset: (page.index - 1) * page.size,
    }
    if (activeKeyword.value) {
      params.keyword = activeKeyword.value
    }
    const res = await getallreviewnews(params)
    if (seq !== requestSeq) return
    if (res && res.code === 200) {
      tableData.value = Array.isArray(res.data) ? res.data : []
      total.value = Number(res.total ?? tableData.value.length)
      if (res.stats) {
        stats.total = Number(res.stats.total ?? 0)
        stats.departments = Number(res.stats.departments ?? 0)
        stats.typeones = Number(res.stats.typeones ?? 0)
      }
      if (tableData.value.length === 0 && page.index > 1 && total.value > 0) {
        page.index = Math.max(1, Math.ceil(total.value / page.size))
        await fetchData()
      }
    } else {
      ElMessage.error((res && res.msg) || '获取已审核素材失败')
      tableData.value = []
      total.value = 0
    }
  } catch (error) {
    if (seq !== requestSeq) return
    console.error('[isreview] 获取已审核素材失败', error)
    if (!error?.isGloballyNotified) ElMessage.error('获取已审核素材失败，请稍后重试')
    tableData.value = []
    total.value = 0
  } finally {
    if (seq === requestSeq) {
      loading.value = false
    }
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

const handleTitleClick = (id) => {
  if (id) {
    window.open(`/article/${id}`, '_blank')
  }
}

const editFunc = (row) => {
  if (row && row.id) {
    window.open(`/editarticle/${row.id}`, '_blank')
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

onMounted(fetchData)
</script>

<style scoped>
.reviewed-page {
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
  background: linear-gradient(135deg, #f0f9eb 0%, #ffffff 58%, #eefaf5 100%);
  border: 1px solid #d8f0e1;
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
  background: linear-gradient(135deg, #67c23a 0%, #3f9e56 100%);
  border-radius: 14px;
  box-shadow: 0 6px 16px rgba(103, 194, 58, 0.24);
  flex-shrink: 0;
}

.page-title {
  margin: 0 0 6px;
  font-size: 24px;
  font-weight: 700;
  color: #2f6b42;
  letter-spacing: 1px;
}

.page-subtitle {
  max-width: 760px;
  margin: 0;
  color: #909399;
  font-size: 14px;
  line-height: 1.6;
}

.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  color: #529b2e;
  font-size: 14px;
  background: #fff;
  border: 1px solid #c2e7b0;
  border-radius: 20px;
  white-space: nowrap;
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
  color: #67c23a;
  background: #f0f9eb;
}

.stat-card.departments .stat-icon {
  color: #409eff;
  background: #ecf5ff;
}

.stat-card.categories .stat-icon {
  color: #9b78c9;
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

.reviewed-card {
  border-color: #ebeef5;
  border-radius: 12px;
}

.reviewed-card :deep(.el-card__body) {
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
  width: 360px;
  max-width: 100%;
}

.filter-right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.search-tag {
  padding: 5px 12px;
  color: #529b2e;
  font-size: 13px;
  background: #f0f9eb;
  border-radius: 16px;
}

.reviewed-table {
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

.avatar {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  color: #fff;
  font-size: 12px;
  background: linear-gradient(135deg, #95d475 0%, #67c23a 100%);
  border-radius: 50%;
  flex-shrink: 0;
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

  .keyword-input {
    width: 100%;
  }

  .table-footer {
    justify-content: center;
  }
}
</style>
