<template>
  <div class="movie-audit-page">
    <div v-if="initializing" class="loading-box" v-loading="true" element-loading-text="正在验证权限..."></div>

    <template v-else-if="authorized">
      <div class="page-header">
        <div>
          <h2 class="page-title">电影审核</h2>
          <p class="page-desc">审核通过后电影将在前台展示；审核不通过将删除电影记录、视频文件和海报图片。</p>
        </div>
        <el-tag type="warning" effect="plain" size="large">待审核 {{ page.total }} 部</el-tag>
      </div>

      <el-card shadow="never" class="table-card">
        <div class="table-toolbar">
          <span class="toolbar-title">待审核电影列表</span>
          <el-tooltip effect="dark" content="刷新" placement="top">
            <el-button :icon="Refresh" circle :loading="loading" @click="fetchData" />
          </el-tooltip>
        </div>

        <el-table
          v-loading="loading"
          :data="tableData"
          border
          stripe
          row-key="id"
          empty-text="暂无待审核电影"
          :header-cell-style="{ background: '#f5f7fa', color: '#606266', fontWeight: 'bold' }"
          style="width: 100%"
        >
          <el-table-column type="index" label="序号" width="70" align="center">
            <template #default="scope">{{ getIndex(scope.$index) }}</template>
          </el-table-column>
          <el-table-column prop="title" label="电影名称" min-width="220" show-overflow-tooltip>
            <template #default="{ row }">
              <a class="title-link" @click="openPreview(row)">{{ row.title }}</a>
            </template>
          </el-table-column>
          <el-table-column prop="director" label="导演" min-width="140" show-overflow-tooltip>
            <template #default="{ row }">{{ row.director || '-' }}</template>
          </el-table-column>
          <el-table-column prop="starring" label="主演" min-width="180" show-overflow-tooltip>
            <template #default="{ row }">{{ row.starring || '-' }}</template>
          </el-table-column>
          <el-table-column prop="year" label="年份" width="80" align="center">
            <template #default="{ row }">{{ row.year || '-' }}</template>
          </el-table-column>
          <el-table-column prop="duration" label="时长" width="100" align="center">
            <template #default="{ row }">{{ row.duration ? row.duration + ' 分钟' : '-' }}</template>
          </el-table-column>
          <el-table-column prop="createdate" label="提交时间" width="180" align="center">
            <template #default="{ row }">{{ formatDateTime(row.createdate) }}</template>
          </el-table-column>
          <el-table-column label="状态" width="100" align="center">
            <template #default>
              <el-tag type="warning" effect="light">待审核</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="330" align="center" fixed="right">
            <template #default="{ row }">
              <el-button type="success" size="small" :icon="View" :disabled="!!busyId" @click="openPreview(row)">
                预览
              </el-button>
              <el-button
                type="primary"
                size="small"
                :icon="CircleCheck"
                :loading="busyId === row.id && busyAction === 'approve'"
                :disabled="!!busyId"
                @click="approveMovie(row)"
              >
                通过
              </el-button>
              <el-button
                type="danger"
                size="small"
                :icon="Delete"
                :loading="busyId === row.id && busyAction === 'reject'"
                :disabled="!!busyId"
                @click="rejectMovie(row)"
              >
                不通过
              </el-button>
            </template>
          </el-table-column>
        </el-table>

        <div v-if="page.total > 0" class="pagination-wrap">
          <el-pagination
            background
            layout="total, prev, pager, next"
            :current-page="page.index"
            :page-size="page.size"
            :total="page.total"
            @current-change="changePage"
          />
        </div>
      </el-card>
    </template>

    <el-result
      v-else
      icon="warning"
      title="无权限访问"
      sub-title="只有思政部（Ideological）角色可以审核电影"
    >
      <template #extra>
        <el-button type="primary" @click="router.replace('/admin/dashboard')">返回数据大屏</el-button>
      </template>
    </el-result>

    <el-dialog
      v-model="previewVisible"
      :title="'电影预览 - ' + (previewMovie.title || '')"
      width="920px"
      top="5vh"
      destroy-on-close
    >
      <div v-if="previewMovie.id" class="preview-body">
        <div class="preview-info">
          <div class="poster-wrap">
            <el-image
              v-if="previewMovie.poster_path"
              :src="baseUrl + previewMovie.poster_path"
              fit="cover"
              class="poster-img"
            >
              <template #error>
                <div class="poster-fallback">海报加载失败</div>
              </template>
            </el-image>
            <div v-else class="poster-fallback">暂无海报</div>
          </div>
          <el-descriptions :column="1" border class="movie-info">
            <el-descriptions-item label="电影名称">{{ previewMovie.title || '-' }}</el-descriptions-item>
            <el-descriptions-item label="导演">{{ previewMovie.director || '-' }}</el-descriptions-item>
            <el-descriptions-item label="主演">{{ previewMovie.starring || '-' }}</el-descriptions-item>
            <el-descriptions-item label="年份">{{ previewMovie.year || '-' }}</el-descriptions-item>
            <el-descriptions-item label="时长">
              {{ previewMovie.duration ? previewMovie.duration + ' 分钟' : '-' }}
            </el-descriptions-item>
            <el-descriptions-item label="提交时间">{{ formatDateTime(previewMovie.createdate) }}</el-descriptions-item>
            <el-descriptions-item label="剧情简介">
              <div class="description-text">{{ previewMovie.description || '暂无简介' }}</div>
            </el-descriptions-item>
          </el-descriptions>
        </div>

        <div v-if="previewMovie.filename" class="video-wrap">
          <div class="video-title">视频预览</div>
          <video
            :key="previewMovie.filename"
            class="preview-video"
            :src="baseUrl + previewMovie.filename"
            controls
            preload="metadata"
          >
            您的浏览器不支持视频播放。
          </video>
        </div>
        <div v-else class="video-missing">未找到视频文件</div>

        <div class="preview-actions">
          <el-button
            type="primary"
            :icon="CircleCheck"
            :loading="busyId === previewMovie.id && busyAction === 'approve'"
            :disabled="!!busyId"
            @click="approveMovie(previewMovie)"
          >
            审核通过
          </el-button>
          <el-button
            type="danger"
            :icon="Delete"
            :loading="busyId === previewMovie.id && busyAction === 'reject'"
            :disabled="!!busyId"
            @click="rejectMovie(previewMovie)"
          >
            不通过并删除
          </el-button>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { vLoading } from '@/utils/loadingDirective'
import { CircleCheck, Delete, Refresh, View } from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'
import { getuserinfo } from '@/api/user_api'
import { getunreviewmoviesbyIdeological, reviewmovie } from '@/api/movie_api'
import { webStore } from '@/stores/store'

const router = useRouter()
const store = webStore()
const baseUrl = import.meta.env.VITE_API_BASE_URL

const initializing = ref(true)
const authorized = ref(false)
const loading = ref(false)
const tableData = ref([])
const busyId = ref('')
const busyAction = ref('')
const previewVisible = ref(false)
const previewMovie = ref({})

const page = reactive({
  index: 1,
  size: 10,
  total: 0,
})

const getIndex = (index) => {
  return index + 1 + (page.index - 1) * page.size
}

const formatDateTime = (value) => {
  if (!value) return '-'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return String(value).slice(0, 19).replace('T', ' ')
  const pad = (num) => String(num).padStart(2, '0')
  // 后端把数据库中的本地时间以 RFC1123 GMT 格式返回，这里按字面时间展示
  const useUtc = typeof value === 'string' && /(?:GMT|UTC)\s*$/i.test(value)
  const year = useUtc ? date.getUTCFullYear() : date.getFullYear()
  const month = (useUtc ? date.getUTCMonth() : date.getMonth()) + 1
  const day = useUtc ? date.getUTCDate() : date.getDate()
  const hours = useUtc ? date.getUTCHours() : date.getHours()
  const minutes = useUtc ? date.getUTCMinutes() : date.getMinutes()
  const seconds = useUtc ? date.getUTCSeconds() : date.getSeconds()
  return `${year}-${pad(month)}-${pad(day)} ${pad(hours)}:${pad(minutes)}:${pad(seconds)}`
}

const fetchData = async () => {
  if (!authorized.value) return
  loading.value = true
  try {
    const res = await getunreviewmoviesbyIdeological({
      limit: page.size,
      offset: (page.index - 1) * page.size,
    })
    if (res && res.code === 200) {
      tableData.value = Array.isArray(res.data) ? res.data : []
      page.total = Number(res.total) || 0
      if (tableData.value.length === 0 && page.index > 1 && page.total > 0) {
        page.index = Math.max(1, Math.ceil(page.total / page.size))
        await fetchData()
      }
    } else if (res && res.code === 403) {
      authorized.value = false
      ElMessage.error(res.msg || '无权限访问')
    } else {
      ElMessage.error((res && res.msg) || '获取待审核电影失败')
    }
  } catch (error) {
    console.error('[movieaudit] 获取待审核电影失败', error)
    if (!error?.isGloballyNotified) ElMessage.error('获取待审核电影失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

const changePage = (newPage) => {
  if (!newPage || newPage === page.index) return
  page.index = newPage
  fetchData()
}

const openPreview = (row) => {
  previewMovie.value = { ...row }
  previewVisible.value = true
}

const refreshAfterReview = async () => {
  previewVisible.value = false
  if (tableData.value.length === 1 && page.index > 1) {
    page.index -= 1
  }
  await fetchData()
}

const approveMovie = async (row) => {
  if (!authorized.value || busyId.value) return
  try {
    await ElMessageBox.confirm(
      `确定审核通过电影《${row.title}》吗？通过后将在前台展示。`,
      '审核通过',
      {
        confirmButtonText: '确认通过',
        cancelButtonText: '取消',
        type: 'success',
      },
    )
  } catch {
    return
  }
  busyId.value = row.id
  busyAction.value = 'approve'
  try {
    const res = await reviewmovie({ id: row.id, flag: true })
    if (res && res.code === 200) {
      ElMessage.success('审核通过成功')
      await refreshAfterReview()
    } else {
      ElMessage.error((res && res.msg) || '审核失败')
    }
  } catch (error) {
    console.error('[movieaudit] 审核通过失败', error)
    if (!error?.isGloballyNotified) ElMessage.error('审核请求失败，请稍后重试')
  } finally {
    busyId.value = ''
    busyAction.value = ''
  }
}

const rejectMovie = async (row) => {
  if (!authorized.value || busyId.value) return
  try {
    await ElMessageBox.confirm(
      `审核不通过将删除电影《${row.title}》的数据库记录，并同时永久删除对应的视频文件和海报图片，删除后无法恢复。确定继续吗？`,
      '删除电影',
      {
        confirmButtonText: '确认删除',
        cancelButtonText: '取消',
        type: 'warning',
        confirmButtonClass: 'el-button--danger',
      },
    )
  } catch {
    return
  }
  busyId.value = row.id
  busyAction.value = 'reject'
  try {
    const res = await reviewmovie({ id: row.id, flag: false })
    if (res && res.code === 200) {
      ElMessage.success('已删除该电影及对应的视频、图片文件')
      await refreshAfterReview()
    } else {
      ElMessage.error((res && res.msg) || '删除失败')
    }
  } catch (error) {
    console.error('[movieaudit] 审核不通过删除失败', error)
    if (!error?.isGloballyNotified) ElMessage.error('删除请求失败，请稍后重试')
  } finally {
    busyId.value = ''
    busyAction.value = ''
  }
}

const initPage = async () => {
  try {
    let role = store.user.role
    if (!role) {
      const res = await getuserinfo()
      if (res && res.code === 200 && res.data) {
        store.setUser({
          username: res.data.username || '',
          realname: res.data.realname || '',
          department: res.data.department || '',
          role: res.data.role || '',
        })
        role = res.data.role || ''
      }
    }
    authorized.value = role === 'Ideological'
    if (authorized.value) {
      await fetchData()
    }
  } catch (error) {
    console.error('[movieaudit] 初始化失败', error)
    authorized.value = false
  } finally {
    initializing.value = false
  }
}

onMounted(initPage)
</script>

<style scoped>
.movie-audit-page {
  min-height: 100%;
  color: #303133;
}

.loading-box {
  min-height: 420px;
  background: #fff;
  border-radius: 8px;
}

.page-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20px;
  padding: 24px 28px;
  margin-bottom: 16px;
  background: linear-gradient(135deg, #ffffff 0%, #fff8ee 100%);
  border: 1px solid #f2e2c8;
  border-radius: 8px;
}

.page-title {
  margin: 0 0 8px;
  font-size: 22px;
  color: #a52a2a;
}

.page-desc {
  margin: 0;
  color: #909399;
  font-size: 14px;
}

.table-card {
  border-radius: 8px;
  border-color: #ebeef5;
}

.table-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 14px;
}

.toolbar-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.title-link {
  color: #409eff;
  cursor: pointer;
  text-decoration: underline;
}

.title-link:hover {
  color: #66b1ff;
}

.pagination-wrap {
  display: flex;
  justify-content: center;
  margin-top: 18px;
}

.preview-body {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.preview-info {
  display: flex;
  align-items: flex-start;
  gap: 20px;
}

.poster-wrap {
  flex: 0 0 180px;
  width: 180px;
  min-height: 240px;
  overflow: hidden;
  border: 1px solid #ebeef5;
  border-radius: 6px;
  background: #f5f7fa;
}

.poster-img {
  display: block;
  width: 180px;
  height: 240px;
}

.poster-fallback {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 180px;
  height: 240px;
  color: #c0c4cc;
  font-size: 14px;
  background: #f5f7fa;
}

.movie-info {
  flex: 1;
  min-width: 0;
}

.description-text {
  max-height: 120px;
  overflow-y: auto;
  line-height: 24px;
  white-space: pre-wrap;
  word-break: break-word;
}

.video-title {
  margin-bottom: 8px;
  font-size: 15px;
  font-weight: 600;
  color: #303133;
}

.video-wrap {
  padding-top: 4px;
  border-top: 1px solid #ebeef5;
}

.preview-video {
  display: block;
  width: 100%;
  max-height: 460px;
  background: #000;
  border-radius: 6px;
}

.video-missing {
  padding: 18px;
  color: #e6a23c;
  text-align: center;
  background: #fdf6ec;
  border-radius: 6px;
}

.preview-actions {
  display: flex;
  justify-content: center;
  gap: 16px;
  padding-top: 4px;
}
</style>
