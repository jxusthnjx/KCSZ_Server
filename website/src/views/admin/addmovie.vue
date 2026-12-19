<template>
  <div class="admin-page movie-upload-page">
    <div class="admin-hero is-red">
      <div class="admin-hero__main">
        <div class="admin-hero__icon">
          <el-icon><Film /></el-icon>
        </div>
        <div>
          <h2 class="admin-hero__title">电影上传</h2>
          <p class="admin-hero__desc">
            上传红色电影海报与视频文件，提交后进入思政部电影审核，审核通过后在前台“红色电影”栏目展示
          </p>
        </div>
      </div>
      <div class="admin-hero__actions">
        <el-button round @click="router.push('/movielist')">查看电影列表</el-button>
        <el-button v-if="isIdeological" type="primary" round @click="router.push('/admin/movieaudit')">
          电影审核
        </el-button>
      </div>
    </div>

    <div class="upload-layout">
      <el-card shadow="never" class="admin-card upload-card">
        <div class="card-heading">
          <span class="heading-icon"><el-icon><UploadFilled /></el-icon></span>
          <div>
            <h3>新增电影资源</h3>
            <p>请完善电影基本信息并上传文件，带 <em>*</em> 的项目为必填项</p>
          </div>
        </div>

        <el-form :model="form" label-position="top" class="movie-form">
          <section class="form-section">
            <div class="section-heading">
              <span class="section-step">01</span>
              <div>
                <h4>基本信息</h4>
                <p>填写电影标题、导演、主演、年份与简介</p>
              </div>
            </div>
            <div class="form-grid">
              <el-form-item label="电影标题" required class="span-2">
                <el-input
                  v-model="form.title"
                  placeholder="请输入电影标题"
                  maxlength="100"
                  show-word-limit
                />
              </el-form-item>
              <el-form-item label="导演">
                <el-input v-model="form.director" placeholder="请输入导演姓名" maxlength="50" />
              </el-form-item>
              <el-form-item label="主演">
                <el-input v-model="form.starring" placeholder="请输入主演姓名，多人用 / 分隔" maxlength="200" />
              </el-form-item>
              <el-form-item label="年份">
                <el-input v-model="form.year" placeholder="例如：2015" maxlength="4" />
              </el-form-item>
              <el-form-item label="时长">
                <el-input v-model="form.duration" placeholder="单位：分钟，例如：120" maxlength="6" />
              </el-form-item>
              <el-form-item label="剧情简介" class="span-2">
                <el-input
                  v-model="form.description"
                  type="textarea"
                  :autosize="{ minRows: 4, maxRows: 8 }"
                  placeholder="请输入电影剧情简介"
                  maxlength="2000"
                  show-word-limit
                />
              </el-form-item>
            </div>
          </section>

          <section class="form-section">
            <div class="section-heading">
              <span class="section-step">02</span>
              <div>
                <h4>海报与视频</h4>
                <p>上传电影海报（可选）和需要审核的电影视频文件（必填）</p>
              </div>
            </div>

            <el-form-item label="电影海报">
              <div class="upload-poster-wrap">
                <div v-if="form.poster_path" class="poster-preview">
                  <img :src="baseUrl + form.poster_path" class="preview-img" alt="海报预览" />
                  <div class="preview-mask">
                    <button type="button" class="re-upload-btn" @click="clearPoster">重新上传</button>
                  </div>
                </div>
                <el-upload
                  v-else
                  class="poster-uploader"
                  :http-request="uploadPosterRequest"
                  :show-file-list="false"
                  :before-upload="beforePosterUpload"
                  accept="image/jpeg,image/png,image/gif"
                  drag
                >
                  <div class="zone-inner">
                    <span class="zone-icon"><el-icon><PictureFilled /></el-icon></span>
                    <span class="zone-title">点击或拖拽上传海报</span>
                    <span class="zone-tip">支持 JPG / PNG / GIF，最大 10MB</span>
                  </div>
                </el-upload>
                <div v-if="posterUploading" class="poster-uploading">
                  <el-progress :percentage="posterProgress" :stroke-width="8" :color="progressColors" :show-text="false" />
                  <span class="uploading-text">图片上传中... {{ posterProgress }}%</span>
                </div>
              </div>
            </el-form-item>

            <el-form-item label="电影视频" required>
              <div class="upload-video-wrap">
                <div v-if="form.filename" class="video-uploaded">
                  <div class="video-done-icon"><el-icon><CircleCheckFilled /></el-icon></div>
                  <div class="video-done-info">
                    <div class="video-done-name">电影文件上传成功</div>
                    <div class="video-done-path">{{ form.filename }}</div>
                  </div>
                  <button type="button" class="re-upload-btn" @click="clearVideo">重新上传</button>
                </div>
                <div v-else-if="videoUploading" class="video-uploading">
                  <div class="uploading-header">
                    <span class="uploading-label">视频上传中，请勿关闭页面...</span>
                    <span class="uploading-percent">{{ videoProgress }}%</span>
                  </div>
                  <el-progress :percentage="videoProgress" :stroke-width="8" :color="progressColors" :show-text="false" />
                </div>
                <el-upload
                  v-else
                  class="video-uploader"
                  :http-request="uploadVideoRequest"
                  :show-file-list="false"
                  :before-upload="beforeVideoUpload"
                  accept="video/mp4,video/webm,video/ogg,video/x-matroska,.mp4,.webm,.ogv,.ogg,.mkv"
                  drag
                >
                  <div class="zone-inner zone-inner--wide">
                    <span class="zone-icon"><el-icon><VideoCameraFilled /></el-icon></span>
                    <span class="zone-title">点击或拖拽上传电影视频文件</span>
                    <span class="zone-tip">支持 MP4 / WebM / OGV / MKV，最大 20GB</span>
                  </div>
                </el-upload>
              </div>
            </el-form-item>
          </section>

          <div class="form-actions">
            <el-button round size="large" :disabled="submitting" @click="handleReset">重置</el-button>
            <el-button
              type="primary"
              round
              size="large"
              class="submit-btn"
              :loading="submitting"
              :disabled="!canSubmit || submitting"
              @click="handleSubmit"
            >
              提交电影
            </el-button>
          </div>
        </el-form>
      </el-card>

      <aside class="upload-side">
        <el-card shadow="never" class="admin-card side-card guide-card">
          <div class="side-title"><span class="side-mark"></span>上传说明</div>
          <ol class="guide-list">
            <li>电影标题与电影视频为必填写内容。</li>
            <li>请上传真实有效的电影海报和视频文件，避免包含敏感或违规内容。</li>
            <li>提交成功后电影进入待审核状态，需由思政部审核通过后才会在前台展示。</li>
            <li>视频上传耗时较长，上传期间请保持页面开启并耐心等待。</li>
          </ol>
        </el-card>

        <el-card shadow="never" class="admin-card side-card progress-card">
          <div class="side-title"><span class="side-mark"></span>填写进度</div>
          <div class="progress-item" :class="{ done: form.title.trim() }">
            <el-icon><CircleCheckFilled /></el-icon>
            <span>电影标题</span>
            <strong>{{ form.title.trim() ? '已填写' : '待填写' }}</strong>
          </div>
          <div class="progress-item" :class="{ done: form.poster_path }">
            <el-icon><CircleCheckFilled /></el-icon>
            <span>电影海报</span>
            <strong>{{ form.poster_path ? '已上传' : '可选' }}</strong>
          </div>
          <div class="progress-item" :class="{ done: form.filename }">
            <el-icon><CircleCheckFilled /></el-icon>
            <span>电影视频</span>
            <strong>{{ form.filename ? '已上传' : '待上传' }}</strong>
          </div>
          <div class="progress-tip">
            <el-icon><Film /></el-icon>
            <span>提交后可在“电影审核”中查看审核进度。</span>
          </div>
        </el-card>
      </aside>
    </div>
  </div>
</template>

<script setup>
import { defineOptions } from 'vue'
defineOptions({ name: 'AddMoviePage' })

import { ref, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useRouter } from 'vue-router'
import { Service } from '@/services/service'
import { addmovie } from '@/api/movie_api'
import { webStore } from '@/stores/store'
import { Film, UploadFilled, PictureFilled, VideoCameraFilled, CircleCheckFilled } from '@element-plus/icons-vue'

const router = useRouter()
const webstore = webStore()
const isIdeological = computed(() => webstore.user.role === 'Ideological')
const baseUrl = import.meta.env.VITE_API_BASE_URL

const form = ref({
  title: '',
  director: '',
  starring: '',
  year: '',
  duration: '',
  description: '',
  poster_path: '',
  filename: ''
})

const posterUploading = ref(false)
const posterProgress = ref(0)
const videoUploading = ref(false)
const videoProgress = ref(0)
const submitting = ref(false)

const progressColors = [
  { color: '#d9a555', percentage: 30 },
  { color: '#c9232d', percentage: 70 },
  { color: '#8f0d18', percentage: 100 }
]

const canSubmit = computed(() =>
  form.value.title.trim() !== '' && form.value.filename !== ''
)

// ===== 海报上传 =====
const beforePosterUpload = (file) => {
  const allowed = ['image/jpeg', 'image/png', 'image/gif']
  if (!allowed.includes(file.type)) {
    ElMessage.error('仅支持 JPG / PNG / GIF 格式')
    return false
  }
  if (file.size > 10 * 1024 * 1024) {
    ElMessage.error('图片大小不能超过 10MB')
    return false
  }
  return true
}

const uploadPosterRequest = (options) => {
  const formData = new FormData()
  formData.append('file', options.file)
  posterUploading.value = true
  posterProgress.value = 0

  Service.post('movie/uploadimage', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: (e) => {
      if (e.total) posterProgress.value = Math.round(e.loaded * 100 / e.total)
    }
  }).then(res => {
    if (res.code === 200) {
      form.value.poster_path = res.location
      ElMessage.success('海报上传成功')
    } else {
      ElMessage.error('海报上传失败：' + (res.msg || ''))
    }
  }).catch(() => {
    ElMessage.error('海报上传失败，请重试')
  }).finally(() => {
    posterUploading.value = false
  })
}

const clearPoster = () => {
  form.value.poster_path = ''
}

// ===== 视频上传 =====
const beforeVideoUpload = (file) => {
  const ext = file.name.split('.').pop().toLowerCase()
  if (!['mp4', 'webm', 'ogv', 'ogg','mkv'].includes(ext)) {
    ElMessage.error('仅支持 MP4 / WebM 格式')
    return false
  }
  if (file.size > 20 * 1024 * 1024 * 1024) {
    ElMessage.error('文件大小不能超过 20GB')
    return false
  }
  return true
}

const uploadVideoRequest = (options) => {
  const formData = new FormData()
  formData.append('file', options.file)
  videoUploading.value = true
  videoProgress.value = 0

  Service.post('movie/uploadmovie', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 0,
    onUploadProgress: (e) => {
      if (e.total) videoProgress.value = Math.round(e.loaded * 100 / e.total)
    }
  }).then(res => {
    if (res.code === 200) {
      form.value.filename = res.url
      ElMessage.success('电影文件上传成功')
    } else {
      ElMessage.error('电影上传失败：' + (res.msg || ''))
      videoUploading.value = false
    }
  }).catch(() => {
    ElMessage.error('电影上传失败，请重试')
    videoUploading.value = false
  }).finally(() => {
    videoUploading.value = false
  })
}

const clearVideo = () => {
  form.value.filename = ''
  videoProgress.value = 0
}

// ===== 提交 =====
const handleSubmit = () => {
  if (!form.value.title.trim()) {
    ElMessage.warning('请填写电影标题')
    return
  }
  if (!form.value.filename) {
    ElMessage.warning('请上传电影文件')
    return
  }

  submitting.value = true
  const payload = {
    title: form.value.title.trim(),
    filename: form.value.filename,
    description: form.value.description.trim(),
    director: form.value.director.trim(),
    starring: form.value.starring.trim(),
    year: form.value.year.trim(),
    duration: form.value.duration.trim(),
    poster_path: form.value.poster_path
  }

  addmovie(payload).then(res => {
    if (res.code === 200) {
      ElMessageBox.confirm('电影添加成功，需等待思政部审核通过后才会在前台“红色电影”栏目展示。', '添加成功', {
        confirmButtonText: '继续上传',
        cancelButtonText: '查看电影列表',
        type: 'success',
        distinguishCancelAndClose: true
      }).then(() => {
        resetForm()
      }).catch((action) => {
        if (action === 'cancel') router.push('/movielist')
      })
    } else {
      ElMessage.error('添加失败：' + (res.msg || ''))
    }
  }).catch(() => {
    ElMessage.error('提交失败，请重试')
  }).finally(() => {
    submitting.value = false
  })
}

// ===== 重置 =====
const resetForm = () => {
  form.value = { title: '', director: '', starring: '', year: '', duration: '', description: '', poster_path: '', filename: '' }
  videoProgress.value = 0
  posterProgress.value = 0
}

const handleReset = () => {
  ElMessageBox.confirm('确定要重置所有内容吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    resetForm()
    ElMessage.success('已重置')
  }).catch(() => {})
}
</script>

<style scoped>
.movie-upload-page .admin-hero__actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.upload-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 300px;
  gap: 16px;
  align-items: start;
}

.upload-card :deep(.el-card__body) {
  padding: 26px 28px 28px;
}

.card-heading {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-bottom: 17px;
  margin-bottom: 22px;
  border-bottom: 1px solid #ebeef5;
}

.heading-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 42px;
  height: 42px;
  color: #b41620;
  font-size: 20px;
  background: #fef0f0;
  border-radius: 10px;
  flex-shrink: 0;
}

.card-heading h3 {
  margin: 0 0 4px;
  color: #303133;
  font-size: 17px;
  font-weight: 700;
}

.card-heading p {
  margin: 0;
  color: #909399;
  font-size: 13px;
}

.card-heading p em {
  color: #d94848;
  font-style: normal;
}

.movie-form {
  --el-color-primary: #b41620;
  --el-color-primary-light-3: #cf4a52;
  --el-color-primary-light-5: #de7b81;
  --el-color-primary-light-7: #ebadb1;
  --el-color-primary-light-8: #f2c5c8;
  --el-color-primary-light-9: #f9e7e8;
  --el-color-primary-dark-2: #8d1018;
}

.movie-form :deep(.el-form-item) {
  margin-bottom: 19px;
}

.movie-form :deep(.el-form-item__label) {
  padding-bottom: 5px;
  color: #6b4a3d;
  font-size: 14px;
  font-weight: 600;
}

.movie-form :deep(.el-input__wrapper),
.movie-form :deep(.el-textarea__inner) {
  border-radius: 8px;
}

.movie-form :deep(.el-textarea__inner) {
  padding: 11px 13px;
  line-height: 1.8;
}

.form-section + .form-section {
  padding-top: 25px;
  margin-top: 10px;
  border-top: 1px dashed #eadbc5;
}

.section-heading {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 18px;
}

.section-step {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 38px;
  height: 38px;
  color: #fff6e7;
  font-family: Georgia, 'Times New Roman', serif;
  font-size: 14px;
  font-weight: 700;
  background: linear-gradient(135deg, #c9232d, #8f0d16);
  border-radius: 11px;
  box-shadow: 0 5px 12px rgba(150, 20, 28, 0.2);
  flex-shrink: 0;
}

.section-heading h4 {
  margin: 0 0 3px;
  color: #4d2a28;
  font-size: 17px;
  font-weight: 700;
}

.section-heading p {
  margin: 0;
  color: #a38a7c;
  font-size: 12.5px;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  column-gap: 20px;
}

.span-2 {
  grid-column: 1 / -1;
}

.upload-poster-wrap,
.upload-video-wrap {
  width: 100%;
}

.poster-uploader :deep(.el-upload),
.video-uploader :deep(.el-upload) {
  width: 100%;
}

.poster-uploader :deep(.el-upload-dragger) {
  width: 100%;
  padding: 26px 20px;
  background: #fffaf4;
  border: 1.5px dashed #d9bf99;
  border-radius: 14px;
  transition: border-color 0.2s, background 0.2s;
}

.video-uploader :deep(.el-upload-dragger) {
  width: 100%;
  padding: 32px 20px;
  background: linear-gradient(135deg, #fffaf4 0%, #fff5e9 100%);
  border: 1.5px dashed #d9bf99;
  border-radius: 14px;
  transition: border-color 0.2s, background 0.2s;
}

.poster-uploader :deep(.el-upload-dragger:hover),
.video-uploader :deep(.el-upload-dragger:hover) {
  background: #fff4e6;
  border-color: #b41620;
}

.zone-inner {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  color: inherit;
}

.zone-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 58px;
  height: 58px;
  margin-bottom: 4px;
  color: #b41620;
  font-size: 34px;
  background: #fff0e8;
  border-radius: 16px;
}

.zone-title {
  color: #5b2b27;
  font-size: 14px;
  font-weight: 600;
}

.zone-tip {
  color: #a08776;
  font-size: 12px;
}

.poster-preview {
  position: relative;
  width: 196px;
  height: 264px;
  overflow: hidden;
  background: #fff5e9;
  border: 1px solid #ecd9bd;
  border-radius: 14px;
  box-shadow: 0 6px 18px rgba(90, 22, 18, 0.1);
}

.preview-img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.preview-mask {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(32, 6, 8, 0.56);
  opacity: 0;
  transition: opacity 0.2s;
}

.poster-preview:hover .preview-mask {
  opacity: 1;
}

.re-upload-btn {
  padding: 7px 17px;
  color: #b41620;
  font-size: 13px;
  cursor: pointer;
  background: #fff;
  border: 1px solid #f0d3d3;
  border-radius: 999px;
  transition: background 0.2s, color 0.2s;
}

.re-upload-btn:hover {
  color: #fff;
  background: #b41620;
  border-color: #b41620;
}

.preview-mask .re-upload-btn {
  color: #7c1d20;
  background: #fff8ec;
  border-color: #f0dfc1;
}

.poster-uploading {
  width: 100%;
  max-width: 520px;
  padding: 12px 14px;
  margin-top: 12px;
  background: #fff7ea;
  border: 1px solid #f0dfc1;
  border-radius: 10px;
}

.uploading-text {
  display: block;
  margin-top: 7px;
  color: #9a7e68;
  font-size: 12px;
}

.video-uploaded {
  display: flex;
  align-items: center;
  gap: 13px;
  width: 100%;
  padding: 16px 18px;
  background: #f0f9eb;
  border: 1px solid #c2e7b0;
  border-radius: 12px;
}

.video-done-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: #67c23a;
  font-size: 30px;
  flex-shrink: 0;
}

.video-done-info {
  flex: 1;
  min-width: 0;
}

.video-done-name {
  margin-bottom: 4px;
  color: #3d6b2a;
  font-size: 14px;
  font-weight: 700;
}

.video-done-path {
  overflow: hidden;
  color: #779b69;
  font-family: Consolas, monospace;
  font-size: 12px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.video-uploading {
  padding: 18px 20px;
  background: #fff7ea;
  border: 1px solid #f0dfc1;
  border-radius: 12px;
}

.uploading-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 9px;
  color: #8b5d42;
  font-size: 13px;
}

.uploading-percent {
  color: #b41620;
  font-weight: 700;
}

.form-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 12px;
  padding-top: 22px;
  margin-top: 8px;
  border-top: 1px dashed #eadbc5;
}

.submit-btn {
  min-width: 190px;
  border: none;
  background: linear-gradient(135deg, #c9232d 0%, #8f0d16 100%);
  box-shadow: 0 8px 18px rgba(150, 20, 28, 0.22);
}

.submit-btn:hover {
  background: linear-gradient(135deg, #d93640 0%, #a1121c 100%);
}

.upload-side {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.side-card :deep(.el-card__body) {
  padding: 20px 22px;
}

.side-title {
  display: flex;
  align-items: center;
  gap: 8px;
  padding-bottom: 13px;
  margin-bottom: 14px;
  color: #5b2524;
  font-size: 16px;
  font-weight: 700;
  border-bottom: 1px dashed #eadbc5;
}

.side-mark {
  display: inline-block;
  width: 4px;
  height: 16px;
  background: linear-gradient(180deg, #d9a555, #b41620);
  border-radius: 3px;
}

.guide-list {
  padding-left: 19px;
  margin: 0;
  color: #7e6556;
  font-size: 13px;
  line-height: 1.9;
}

.guide-list li + li {
  margin-top: 7px;
}

.progress-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 0;
  color: #9b8779;
  font-size: 13px;
  border-bottom: 1px dashed #f0e3d1;
}

.progress-item .el-icon {
  color: #c8c4c0;
  font-size: 17px;
}

.progress-item.done {
  color: #5b3b32;
}

.progress-item.done .el-icon {
  color: #67c23a;
}

.progress-item strong {
  margin-left: auto;
  color: inherit;
  font-size: 12px;
  font-weight: 600;
}

.progress-tip {
  display: flex;
  align-items: flex-start;
  gap: 7px;
  padding: 11px 12px;
  margin-top: 14px;
  color: #a08060;
  font-size: 12px;
  line-height: 1.7;
  background: #fff7ea;
  border: 1px solid #f0dfc1;
  border-radius: 10px;
}

.progress-tip .el-icon {
  margin-top: 2px;
  color: #c59445;
  flex-shrink: 0;
}

@media (max-width: 1100px) {
  .upload-layout {
    grid-template-columns: 1fr;
  }

  .upload-side {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    align-items: start;
  }
}

@media (max-width: 720px) {
  .form-grid {
    grid-template-columns: 1fr;
  }

  .span-2 {
    grid-column: auto;
  }

  .upload-card :deep(.el-card__body) {
    padding: 20px 16px 22px;
  }

  .upload-side {
    grid-template-columns: 1fr;
  }

  .form-actions {
    justify-content: stretch;
  }

  .form-actions .el-button {
    flex: 1;
  }

  .video-uploaded {
    align-items: flex-start;
    flex-wrap: wrap;
  }
}
</style>
