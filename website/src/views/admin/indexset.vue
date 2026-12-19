<template>
  <div class="admin-page indexset-page">
    <div class="admin-hero is-amber">
      <div class="admin-hero__main">
        <div class="admin-hero__icon">
          <el-icon><Setting /></el-icon>
        </div>
        <div>
          <h2 class="admin-hero__title">首页设置</h2>
          <p class="admin-hero__desc">配置首页特别推荐、专题卡片的关键词与专题图片，仅思政部账号拥有修改权限</p>
        </div>
      </div>
      <div class="admin-hero__actions">
        <el-tag :type="flag ? 'info' : 'success'" effect="plain" round>
          {{ flag ? '只读模式' : '思政部可编辑' }}
        </el-tag>
      </div>
    </div>

    <el-card shadow="never" class="admin-card is-spaced guide-card">
      <div class="guide-content">
        <div class="guide-icon">
          <el-icon><VideoCameraFilled /></el-icon>
        </div>
        <div>
          <h3 class="guide-title">首页视频设置说明</h3>
          <p class="guide-desc">要更改首页视频，只需在含有视频的素材中，将关键词打上“首页视频”标签即可。</p>
          <div class="guide-warning">
            <el-icon><WarningFilled /></el-icon>
            <span>为保证首页视频正常显示，请删除原首页视频素材的“首页视频”关键词，整个数据库中只保留一个素材带有“首页视频”标签。</span>
          </div>
        </div>
      </div>
    </el-card>

    <div class="section-grid">
      <el-card
        v-for="section in sections"
        :key="section.id"
        shadow="never"
        class="admin-card section-card"
        :class="{ 'is-fixed': section.fixed }"
      >
        <div class="section-head">
          <div class="section-index">{{ section.id === '0' ? '荐' : section.id }}</div>
          <div class="section-heading-text">
            <h3 class="section-title">{{ section.title }}</h3>
            <p class="section-subtitle">{{ section.subtitle }}</p>
          </div>
          <el-tag :type="section.fixed ? 'warning' : 'primary'" effect="plain" round size="small">
            {{ section.fixed ? '固定关键词' : '专题 ' + section.id }}
          </el-tag>
        </div>

        <div class="field-block">
          <div class="field-label">关键词</div>
          <div class="keyword-row">
            <el-input
              v-model="section.keyword"
              :disabled="section.fixed || flag"
              placeholder="请输入专题关键词"
              clearable
            />
            <el-tooltip
              v-if="!section.fixed"
              effect="dark"
              content="先更改关键词，再点击此按钮提交"
              placement="top"
            >
              <span>
                <el-button type="primary" :icon="Edit" :disabled="flag" @click="changearticlekey(section)">
                  提交更改
                </el-button>
              </span>
            </el-tooltip>
          </div>
          <div class="field-help">
            {{ section.fixed ? '特别推荐关键词固定，不能修改' : '修改关键词会影响首页对应专题展示，请确认后提交' }}
          </div>
        </div>

        <div class="field-block">
          <div class="field-label">专题图片</div>
          <div class="image-row">
            <div class="image-preview">
              <el-image :src="section.image" fit="contain" class="section-image">
                <template #error>
                  <div class="image-error">暂无图片</div>
                </template>
              </el-image>
            </div>
            <div class="image-side">
              <el-upload
                class="upload-demo"
                :action="baseUrl + '/v1/manage/setindexsectionimage'"
                :disabled="flag"
                :headers="headers"
                :data="{ name: section.id }"
                :limit="1"
                :show-file-list="false"
                :on-success="(response) => handleImageSuccess(section, response)"
                :before-upload="beforeAvatarUpload"
              >
                <el-button type="primary" :icon="Upload" :disabled="flag">更换图片</el-button>
              </el-upload>
              <div class="image-help">仅支持 png 格式，大小不超过 1MB，建议尺寸 94 × 35px</div>
            </div>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Edit,
  Setting,
  Upload,
  VideoCameraFilled,
  WarningFilled,
} from '@element-plus/icons-vue'
import { getindexsection, setindexsectiontitle } from '@/api/manage_api'
import { getuserscope } from '@/api/user_api'

const flag = ref(true)
const headers = ref({})
const baseUrl = import.meta.env.VITE_API_BASE_URL

const imageUrl = (id, cacheKey = '') => {
  return `${baseUrl}/static/uploads/indexsection/${id}.png${cacheKey ? `?t=${cacheKey}` : ''}`
}

const sections = reactive([
  {
    id: '0',
    title: '特别推荐',
    subtitle: '首页特别推荐专题位',
    keyword: '特别推荐',
    fixed: true,
    image: imageUrl('0'),
  },
  {
    id: '1',
    title: '专题 1（左上）',
    subtitle: '首页左侧第一专题位',
    keyword: '',
    fixed: false,
    image: imageUrl('1'),
  },
  {
    id: '2',
    title: '专题 2（右上）',
    subtitle: '首页右侧第一专题位',
    keyword: '',
    fixed: false,
    image: imageUrl('2'),
  },
  {
    id: '3',
    title: '专题 3（左下）',
    subtitle: '首页左侧第二专题位',
    keyword: '',
    fixed: false,
    image: imageUrl('3'),
  },
  {
    id: '4',
    title: '专题 4（右下）',
    subtitle: '首页右侧第二专题位',
    keyword: '',
    fixed: false,
    image: imageUrl('4'),
  },
])

const getarticlekey = async () => {
  try {
    const res = await getindexsection()
    if (res && res.code === 200 && Array.isArray(res.data)) {
      res.data.forEach((item) => {
        const section = sections.find((sec) => sec.id === String(item.section_name))
        if (section && !section.fixed) {
          section.keyword = item.section_title || ''
        }
      })
    } else {
      ElMessage.error('获取专题关键词失败：' + ((res && res.msg) || '未知错误'))
    }
  } catch (error) {
    console.error('[indexset] 获取专题关键词失败', error)
    if (!error?.isGloballyNotified) ElMessage.error('获取专题关键词失败，请稍后重试')
  }
}

const handleImageSuccess = (section, response) => {
  if (response && response.code === 200) {
    section.image = imageUrl(section.id, Date.now())
    ElMessage.success('图片更新成功！')
  } else {
    ElMessage.error((response && response.msg) || '图片更新失败')
  }
}

const beforeAvatarUpload = (rawFile) => {
  if (rawFile.type !== 'image/png') {
    ElMessage.error('图像只支持 png 格式!')
    return false
  }
  if (rawFile.size / 1024 / 1024 > 1) {
    ElMessage.error('图像大小不能超过 1MB!')
    return false
  }
  return true
}

const changearticlekey = async (section) => {
  const title = (section.keyword || '').trim()
  if (!title) {
    ElMessage.warning('专题关键词不能为空')
    return
  }
  try {
    await ElMessageBox.confirm(
      `确定将「${section.title}」的关键词更新为“${title}”吗？更新后会影响首页展示。`,
      '更新专题关键词',
      {
        confirmButtonText: '确定修改',
        cancelButtonText: '取消',
        type: 'warning',
      },
    )
  } catch {
    return
  }
  try {
    const res = await setindexsectiontitle({ name: section.id, title })
    if (res && res.code === 200) {
      section.keyword = title
      ElMessage.success('专题关键词更新成功！')
    } else {
      ElMessage.error('专题关键词更新失败：' + ((res && res.msg) || '未知错误'))
    }
  } catch (error) {
    console.error('[indexset] 更新专题关键词失败', error)
    if (!error?.isGloballyNotified) ElMessage.error('请求失败，请稍后重试')
  }
}

onMounted(async () => {
  await getarticlekey()
  const token = localStorage.getItem('token')
  if (token) {
    try {
      const res = await getuserscope()
      if (res && res.code === 200 && res.role === 'Ideological') {
        flag.value = false
        headers.value = { Authorization: 'Basic ' + btoa(token + ':') }
      } else {
        ElMessage.warning('当前账号为只读模式，只有思政部账号可以修改首页设置')
      }
    } catch (error) {
      console.error('[indexset] 获取用户权限失败', error)
    }
  } else {
    ElMessage.error('请先登录')
  }
})
</script>

<style scoped>
.guide-card :deep(.el-card__body) {
  padding: 20px 24px;
}

.guide-content {
  display: flex;
  align-items: flex-start;
  gap: 16px;
}

.guide-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 46px;
  height: 46px;
  color: #d99a2b;
  font-size: 24px;
  background: #fdf6ec;
  border-radius: 12px;
  flex-shrink: 0;
}

.guide-title {
  margin: 0 0 6px;
  color: #303133;
  font-size: 16px;
}

.guide-desc {
  margin: 0;
  color: #606266;
  font-size: 14px;
  line-height: 1.7;
}

.guide-warning {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  margin-top: 10px;
  padding: 10px 12px;
  color: #b88230;
  font-size: 13px;
  line-height: 1.6;
  background: #fdf9f1;
  border-radius: 8px;
}

.guide-warning .el-icon {
  margin-top: 2px;
  flex-shrink: 0;
}

.section-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}

.section-card :deep(.el-card__body) {
  padding: 22px;
}

.section-card.is-fixed {
  border-color: #faecd0;
}

.section-head {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-bottom: 16px;
  margin-bottom: 18px;
  border-bottom: 1px solid #ebeef5;
}

.section-index {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  color: #fff;
  font-size: 17px;
  font-weight: 700;
  background: linear-gradient(135deg, #f3c26b 0%, #d99a2b 100%);
  border-radius: 10px;
  flex-shrink: 0;
}

.section-heading-text {
  flex: 1;
  min-width: 0;
}

.section-title {
  margin: 0 0 3px;
  color: #303133;
  font-size: 16px;
}

.section-subtitle {
  margin: 0;
  color: #909399;
  font-size: 12px;
}

.field-block + .field-block {
  margin-top: 18px;
}

.field-label {
  margin-bottom: 8px;
  color: #606266;
  font-size: 15px;
  font-weight: 600;
}

.keyword-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.keyword-row .el-input {
  flex: 1;
}

.field-help,
.image-help {
  margin-top: 8px;
  color: #909399;
  font-size: 12px;
  line-height: 1.6;
}

.image-row {
  display: flex;
  align-items: center;
  gap: 18px;
}

.image-preview {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 188px;
  height: 70px;
  background: #f8f9fb;
  border: 1px dashed #dcdfe6;
  border-radius: 8px;
  flex-shrink: 0;
}

.section-image {
  width: 188px;
  height: 70px;
}

.image-error {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 188px;
  height: 70px;
  color: #c0c4cc;
  font-size: 12px;
}

.image-side {
  min-width: 0;
}

@media (max-width: 1200px) {
  .section-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .keyword-row,
  .image-row {
    align-items: stretch;
    flex-direction: column;
  }

  .image-preview {
    width: 100%;
  }
}
</style>
