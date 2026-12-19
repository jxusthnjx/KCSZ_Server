<template>
  <div class="admin-page log-page">
    <div class="admin-hero is-blue">
      <div class="admin-hero__main">
        <div class="admin-hero__icon">
          <el-icon><Document /></el-icon>
        </div>
        <div>
          <h2 class="admin-hero__title">系统日志</h2>
          <p class="admin-hero__desc">查看后端服务运行日志，支持关键字搜索、日志级别筛选与分页浏览</p>
        </div>
      </div>
      <div class="admin-hero__actions">
        <el-button :icon="Refresh" circle :loading="loading" @click="loadLogs" />
      </div>
    </div>

    <div class="admin-stats">
      <div class="admin-stat is-blue">
        <div class="admin-stat__icon">
          <el-icon><Tickets /></el-icon>
        </div>
        <div>
          <div class="admin-stat__label">日志总行数</div>
          <div class="admin-stat__value">{{ stats.total }}</div>
        </div>
      </div>
      <div class="admin-stat is-red">
        <div class="admin-stat__icon">
          <el-icon><CircleCloseFilled /></el-icon>
        </div>
        <div>
          <div class="admin-stat__label">ERROR 数量</div>
          <div class="admin-stat__value">{{ stats.error }}</div>
        </div>
      </div>
      <div class="admin-stat is-amber">
        <div class="admin-stat__icon">
          <el-icon><WarningFilled /></el-icon>
        </div>
        <div>
          <div class="admin-stat__label">WARNING 数量</div>
          <div class="admin-stat__value">{{ stats.warning }}</div>
        </div>
      </div>
      <div class="admin-stat is-gray">
        <div class="admin-stat__icon">
          <el-icon><Filter /></el-icon>
        </div>
        <div>
          <div class="admin-stat__label">当前筛选结果</div>
          <div class="admin-stat__value">{{ filteredLogs.length }}</div>
        </div>
      </div>
    </div>

    <el-card shadow="never" class="admin-card">
      <div class="admin-toolbar">
        <div class="admin-toolbar__left">
          <el-input
            v-model="keyword"
            class="admin-input"
            placeholder="搜索日志内容，例如：错误、接口、用户名等"
            clearable
            :prefix-icon="Search"
          />
          <el-select v-model="selectedLevel" class="level-select" placeholder="日志级别" clearable>
            <el-option label="ERROR" value="ERROR" />
            <el-option label="WARNING" value="WARNING" />
            <el-option label="INFO" value="INFO" />
            <el-option label="DEBUG" value="DEBUG" />
            <el-option label="CRITICAL" value="CRITICAL" />
          </el-select>
          <el-button :icon="RefreshLeft" @click="resetFilters">重置</el-button>
        </div>
        <div class="admin-toolbar__right">
          <span class="log-source-tip">数据来源：后端最新日志文件</span>
        </div>
      </div>

      <div v-if="loading" class="log-loading" v-loading="true" element-loading-text="正在加载系统日志..."></div>
      <el-empty v-else-if="errorMessage" :description="errorMessage">
        <el-button type="primary" :icon="Refresh" @click="loadLogs">重新加载</el-button>
      </el-empty>
      <el-empty v-else-if="filteredLogs.length === 0" description="没有符合条件的日志" />
      <div v-else class="log-panel">
        <div
          v-for="item in pagedLogs"
          :key="item.lineNo"
          class="log-line"
          :class="[`is-${item.level.toLowerCase()}`, { 'is-continuation': !item.isHeader }]"
        >
          <span class="log-no">{{ item.lineNo }}</span>
          <span class="log-level" :class="`is-${item.level.toLowerCase()}`">
            {{ item.isHeader ? item.level : '···' }}
          </span>
          <span class="log-text">{{ item.text }}</span>
        </div>
      </div>

      <div class="admin-footer">
        <span class="admin-footer__tip">
          共 {{ filteredLogs.length }} 行日志
          <span v-if="keyword.trim() || selectedLevel">（已筛选，原始日志共 {{ stats.total }} 行）</span>
        </span>
        <el-pagination
          background
          layout="sizes, prev, pager, next, jumper"
          :current-page="page.index"
          :page-size="page.size"
          :page-sizes="[10, 20, 50, 100]"
          :total="filteredLogs.length"
          @current-change="handlePageChange"
          @size-change="handleSizeChange"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import {
  CircleCloseFilled,
  Document,
  Filter,
  Refresh,
  RefreshLeft,
  Search,
  Tickets,
  WarningFilled,
} from '@element-plus/icons-vue'
import { getsystemlog } from '@/api/manage_api'
import { vLoading } from '@/utils/loadingDirective'

const loading = ref(false)
const errorMessage = ref('')
const logList = ref([])
const keyword = ref('')
const selectedLevel = ref('')

const page = reactive({
  index: 1,
  size: 10,
})

const parsedLogs = computed(() => {
  let currentLevel = 'INFO'
  return logList.value.map((line, index) => {
    const match = line.match(/^\[[^\]]+\]\s+(ERROR|WARNING|INFO|DEBUG|CRITICAL)\b/i)
    if (match) {
      currentLevel = match[1].toUpperCase()
    }
    return {
      lineNo: index + 1,
      text: line,
      level: currentLevel,
      isHeader: Boolean(match),
    }
  })
})

const stats = computed(() => {
  const counts = { total: parsedLogs.value.length, error: 0, warning: 0 }
  parsedLogs.value.forEach((item) => {
    if (!item.isHeader) return
    if (item.level === 'ERROR' || item.level === 'CRITICAL') counts.error += 1
    if (item.level === 'WARNING') counts.warning += 1
  })
  return counts
})

const filteredLogs = computed(() => {
  const kw = keyword.value.trim().toLowerCase()
  return parsedLogs.value.filter((item) => {
    if (selectedLevel.value && item.level !== selectedLevel.value) return false
    if (kw && !item.text.toLowerCase().includes(kw)) return false
    return true
  })
})

const pagedLogs = computed(() => {
  const start = (page.index - 1) * page.size
  return filteredLogs.value.slice(start, start + page.size)
})

const loadLogs = async () => {
  loading.value = true
  errorMessage.value = ''
  try {
    const res = await getsystemlog()
    if (res && res.code === 200 && Array.isArray(res.data)) {
      logList.value = res.data
    } else {
      logList.value = []
      errorMessage.value = (res && res.msg) || '获取系统日志失败'
    }
  } catch (error) {
    console.error('[log] 获取系统日志失败', error)
    logList.value = []
    errorMessage.value = '获取系统日志失败，请稍后重试'
  } finally {
    loading.value = false
  }
}

const resetFilters = () => {
  keyword.value = ''
  selectedLevel.value = ''
}

const handlePageChange = (newPage) => {
  page.index = newPage
}

const handleSizeChange = (newSize) => {
  page.size = newSize
  page.index = 1
}

watch([keyword, selectedLevel], () => {
  page.index = 1
})

watch(
  () => filteredLogs.value.length,
  (length) => {
    const maxPage = Math.max(1, Math.ceil(length / page.size))
    if (page.index > maxPage) page.index = maxPage
  },
)

onMounted(loadLogs)
</script>

<style scoped>
.level-select {
  width: 150px;
}

.log-source-tip {
  color: #909399;
  font-size: 13px;
}

.log-loading {
  min-height: 260px;
}

.log-panel {
  overflow: hidden;
  background: #f8fafc;
  border: 1px solid #e8eef5;
  border-radius: 10px;
}

.log-line {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 8px 14px;
  border-bottom: 1px solid #edf2f7;
  font-family: Consolas, Monaco, 'Courier New', monospace;
  font-size: 13px;
  line-height: 1.65;
}

.log-line:last-child {
  border-bottom: none;
}

.log-line.is-error {
  background: #fff7f7;
  box-shadow: inset 3px 0 0 #f56c6c;
}

.log-line.is-warning {
  background: #fffbf2;
  box-shadow: inset 3px 0 0 #e6a23c;
}

.log-line.is-critical {
  background: #fef0f0;
  box-shadow: inset 3px 0 0 #c03636;
}

.log-line.is-debug {
  color: #909399;
}

.log-no {
  width: 34px;
  flex-shrink: 0;
  color: #c0c4cc;
  text-align: right;
  user-select: none;
}

.log-level {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 66px;
  height: 20px;
  margin-top: 1px;
  color: #409eff;
  font-size: 11px;
  font-weight: 600;
  background: #ecf5ff;
  border-radius: 4px;
  flex-shrink: 0;
}

.log-level.is-error {
  color: #f56c6c;
  background: #fef0f0;
}

.log-level.is-warning {
  color: #e6a23c;
  background: #fdf6ec;
}

.log-level.is-critical {
  color: #fff;
  background: #c03636;
}

.log-level.is-debug {
  color: #909399;
  background: #f4f4f5;
}

.log-line.is-continuation .log-level {
  color: #c0c4cc;
  background: transparent;
}

.log-text {
  flex: 1;
  min-width: 0;
  color: #4b5563;
  white-space: pre-wrap;
  word-break: break-all;
}

.log-line.is-continuation .log-text {
  color: #909399;
}

@media (max-width: 768px) {
  .level-select {
    width: 100%;
  }

  .log-line {
    gap: 8px;
    padding: 8px 10px;
  }

  .log-level {
    width: 54px;
    font-size: 10px;
  }
}
</style>
