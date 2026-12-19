<template>
  <div class="hero-grid">
    <div class="video-panel">
      <div class="video-frame">
      <div class="video-tag"><span>★</span> 推荐视频</div>
        <el-skeleton :loading="!options.src && !isVideoError" animated>
          <template #template>
            <div class="video-skeleton">
              <el-skeleton-item variant="image" class="skeleton-media" />
            </div>
          </template>
          <template #default>
            <div class="video-container" :class="{ error: isVideoError }">
      <Vue3VideoPlay v-if="!isVideoError" :key="playerKey" v-bind="options" />
              <div v-if="isVideoError" class="error-message">
                <el-icon><VideoCamera /></el-icon>
                <span>视频加载失败，请稍后再试</span>
              </div>
            </div>
          </template>
        </el-skeleton>
      </div>
    </div>

    <aside class="pick-panel">
      <div class="pick-head">
        <img class="pick-title-img" :src="baseUrl + '/static/uploads/indexsection/0.png'" alt="特别推荐" />
        <a class="pick-more" href="/newslist?articlekey=特别推荐">
          更多
          <span>→</span>
        </a>
      </div>
      <div class="pick-divider"><span></span><i>◆</i><span></span></div>

      <el-skeleton :loading="!data.indextop1article.id || data.tuijianList.length === 0" animated>
        <template #template>
          <el-skeleton-item variant="text" style="width: 100%; height: 52px; margin-bottom: 18px; border-radius: 8px" />
          <el-skeleton-item
            v-for="i in 5"
            :key="i"
            variant="text"
            style="width: 100%; height: 24px; margin-bottom: 16px"
          />
        </template>
        <template #default>
          <div class="pick-content">
            <a
              class="pick-top"
              :href="'/article/' + data.indextop1article.id"
              :title="data.indextop1article.title"
              target="_blank"
             rel="noopener noreferrer">
              <span class="pick-top-title">{{ data.indextop1article.title }}</span>
            </a>
            <ul class="pick-list">
              <li v-for="(item, index) in data.tuijianList" :key="item.id">
                <span class="pick-index" :class="{ 'is-first': index === 0 }">
                  {{ String(index + 1).padStart(2, '0') }}
                </span>
                <a class="pick-item-title" :href="'/article/' + item.id" :title="item.title" target="_blank" rel="noopener noreferrer">
                  {{ item.title }}
                </a>
              </li>
            </ul>
          </div>
        </template>
      </el-skeleton>
    </aside>
  </div>
</template>

<script setup>
defineOptions({
  name: 'CarouselComponent',
})

import { getnewslistsbyarticlekeys } from '@/api/news_api'
import { reactive, onMounted, ref, watch } from 'vue'
import { VideoCamera } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import Vue3VideoPlay from 'vue3-video-play'

const baseUrl = import.meta.env.VITE_API_BASE_URL

const playerKey = ref(0)
const isVideoError = ref(false)
const data = reactive({
  tuijianList: [],
  indextop1article: {},
})

const options = reactive({
  width: '100%',
  height: '100%',
  color: '#e4b45e',
  title: '',
  src: '',
  muted: false,
  webFullScreen: false,
  speedRate: ['0.75', '1.0', '1.25', '1.5', '2.0'],
  autoPlay: true,
  loop: true,
  mirror: false,
  ligthOff: false,
  volume: 0.9,
  control: true,
  controlBtns: ['audioTrack', 'quality', 'speedRate', 'volume', 'setting', 'pip', 'pageFullScreen', 'fullScreen'],
})

watch(
  () => options.src,
  () => {
    playerKey.value++
    isVideoError.value = false
  },
)

function toList(value) {
  return Array.isArray(value) ? value : value ? [value] : []
}

async function loadCarouselData() {
  try {
    const res = await getnewslistsbyarticlekeys({
      articlekeys: ['首页视频', 'top1', '特别推荐'],
      limit: 50,
    })
    if (res.code !== 200 || !res.data) {
      isVideoError.value = true
      ElMessage.error('获取首页推荐数据失败:' + (res.msg || '请稍后重试'))
      return
    }
    const videos = toList(res.data['首页视频']).filter((item) => item && item.video_url)
    if (videos.length) {
      const randomIndex = Math.floor(Math.random() * videos.length)
      options.src = baseUrl + videos[randomIndex].video_url
    } else {
      isVideoError.value = true
    }
    data.indextop1article = toList(res.data.top1)[0] || {}
    data.tuijianList = toList(res.data['特别推荐']).slice(0, 7)
  } catch (error) {
    isVideoError.value = true
    console.error('[carousel] 获取首页推荐数据失败:', error)
  }
}

onMounted(loadCarouselData)
</script>

<style scoped>
.hero-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.86fr) minmax(320px, 1fr);
  gap: 20px;
  align-items: stretch;
}

.video-panel {
  min-width: 0;
}

.video-frame {
  position: relative;
  width: 100%;
  overflow: hidden;
  aspect-ratio: 16 / 9;
  background: #150203;
  border: 1px solid rgba(244, 204, 122, 0.45);
  border-radius: 18px;
  box-shadow: 0 20px 50px rgba(22, 0, 0, 0.42);
}

.video-frame::after {
  position: absolute;
  inset: 0;
  z-index: 1;
  content: '';
  pointer-events: none;
  border: 1px solid rgba(255, 235, 192, 0.14);
  border-radius: 17px;
}

.video-tag {
  position: absolute;
  top: 14px;
  left: 14px;
  z-index: 5;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 12px;
  color: #ffe2a0;
  font-size: 12px;
  letter-spacing: 1px;
  background: rgba(73, 4, 8, 0.62);
  border: 1px solid rgba(244, 204, 122, 0.38);
  border-radius: 999px;
  backdrop-filter: blur(6px);
}

.video-tag span {
  font-size: 10px;
}

.video-frame :deep(.el-skeleton) {
  width: 100%;
  height: 100%;
  margin: 0;
}

.video-skeleton {
  width: 100%;
  height: 100%;
  background: #200506;
}

.skeleton-media {
  width: 100% !important;
  height: 100% !important;
  margin: 0 !important;
  background: linear-gradient(90deg, #2a0809 25%, #3d0c0e 50%, #2a0809 75%);
  background-size: 200% 100%;
}

.video-container {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
  background: #000;
}

.video-container :deep(.vue3-video-player) {
  width: 100% !important;
  height: 100% !important;
}

.video-container.error {
  display: flex;
  align-items: center;
  justify-content: center;
  background:
    radial-gradient(circle at center, rgba(197, 32, 42, 0.28), transparent 65%),
    #180304;
}

.error-message {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
  width: 100%;
  height: 100%;
  color: #f7e6c6;
  font-size: 15px;
  text-align: center;
}

.error-message .el-icon {
  font-size: 46px;
  color: #e6bb6a;
}

.pick-panel {
  position: relative;
  display: flex;
  flex-direction: column;
  min-width: 0;
  padding: 20px 22px 16px;
  overflow: hidden;
  background: linear-gradient(160deg, #fffdf7 0%, #fff5e2 100%);
  border: 1px solid rgba(230, 182, 104, 0.62);
  border-radius: 18px;
  box-shadow: 0 20px 42px rgba(24, 0, 0, 0.25);
}

.pick-panel::before {
  position: absolute;
  top: -32px;
  right: -32px;
  width: 104px;
  height: 104px;
  content: '';
  background: radial-gradient(circle, rgba(218, 167, 82, 0.16), transparent 68%);
  border-radius: 50%;
}

.pick-panel::after {
  position: absolute;
  right: -8px;
  bottom: -32px;
  content: '★';
  color: rgba(171, 33, 38, 0.04);
  font-family: Georgia, serif;
  font-size: 140px;
  line-height: 1;
  pointer-events: none;
}

.pick-head {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.pick-title-img {
  display: block;
  width: auto;
  height: 34px;
  max-width: 190px;
  object-fit: contain;
}

.pick-more {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 5px 12px;
  color: #a2643f;
  font-size: 12px;
  text-decoration: none;
  background: rgba(255, 255, 255, 0.58);
  border: 1px solid #ecd4b3;
  border-radius: 999px;
  transition: all 0.2s;
  flex-shrink: 0;
}

.pick-more span {
  transition: transform 0.2s;
}

.pick-more:hover {
  color: #fff;
  background: #b41620;
  border-color: #b41620;
}

.pick-more:hover span {
  transform: translateX(2px);
}

.pick-divider {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 12px 0 8px;
  color: #d8ac62;
}

.pick-divider span {
  flex: 1;
  height: 1px;
  background: linear-gradient(90deg, transparent, #e5cca5);
}

.pick-divider span:last-child {
  background: linear-gradient(90deg, #e5cca5, transparent);
}

.pick-divider i {
  font-size: 8px;
  font-style: normal;
}

.pick-content {
  position: relative;
  z-index: 1;
  display: flex;
  flex: 1;
  flex-direction: column;
  min-height: 0;
}

.pick-top {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 11px 12px;
  margin-bottom: 8px;
  color: #8b1119;
  text-decoration: none;
  background: linear-gradient(135deg, #fff2d7 0%, #ffe6df 100%);
  border-left: 3px solid #d3a04a;
  border-radius: 8px;
  transition: box-shadow 0.2s, transform 0.2s;
}

.pick-top:hover {
  box-shadow: 0 5px 14px rgba(168, 104, 43, 0.15);
  transform: translateY(-1px);
}

.pick-top-title {
  display: -webkit-box;
  overflow: hidden;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 17px;
  font-weight: 700;
  line-height: 1.55;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  word-break: break-word;
}

.pick-list {
  display: flex;
  flex: 1;
  flex-direction: column;
  min-height: 0;
  padding: 0;
  margin: 0;
  overflow-y: auto;
  list-style: none;
  scrollbar-width: thin;
  scrollbar-color: #e7d4b7 transparent;
}

.pick-list li {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 7px 0;
  border-bottom: 1px dashed #eadbc5;
}

.pick-list li:last-child {
  border-bottom: none;
}

.pick-index {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 22px;
  color: #a08366;
  font-family: Georgia, serif;
  font-size: 11px;
  font-weight: 700;
  background: #f8eddd;
  border-radius: 6px;
  flex-shrink: 0;
}

.pick-index.is-first {
  color: #fff6e8;
  background: linear-gradient(135deg, #d1a04e, #b77d2f);
}

.pick-item-title {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  color: #49342e;
  font-size: 14px;
  line-height: 1.6;
  text-decoration: none;
  text-overflow: ellipsis;
  white-space: nowrap;
  transition: color 0.2s;
}

.pick-item-title:hover {
  color: #b41620;
}

@media (max-width: 1020px) {
  .hero-grid {
    grid-template-columns: 1fr;
  }

  .pick-panel {
    min-height: 240px;
  }
}
</style>
