<template>
  <div class="pub-page movie-detail-page">
    <Header :title="'红色电影'"></Header>

    <section class="pub-hero movie-detail-hero">
      <span class="pub-hero__watermark" aria-hidden="true">★</span>
      <div class="pub-shell movie-detail-hero__inner">
        <div class="pub-hero__main">
          <div class="pub-hero__eyebrow">红色光影 · 电影详情</div>
          <div class="detail-breadcrumb">
            <a href="/">首页</a>
            <span>/</span>
            <a href="/movielist">红色电影</a>
            <span>/</span>
            <span class="is-current">{{ movie.title || '电影详情' }}</span>
          </div>
          <h1 class="pub-hero__title detail-hero-title">{{ movie.title || '电影详情' }}</h1>
          <p class="detail-hero-desc">重温峥嵘岁月 · 感悟信仰力量</p>
        </div>
        <div v-if="movie.id" class="hero-tags">
          <span v-if="movie.year">{{ movie.year }} 年</span>
          <span v-if="movie.duration">{{ movie.duration }} 分钟</span>
          <span v-if="movie.view_count !== undefined">播放量 {{ movie.view_count }}</span>
        </div>
      </div>
    </section>

    <main class="pub-content movie-detail-content">
      <div class="pub-shell">
        <div v-if="loading" class="skeleton-detail">
          <div class="sk-poster"></div>
          <div class="sk-info">
            <div class="sk-line w40"></div>
            <div class="sk-line w70"></div>
            <div class="sk-line w90"></div>
            <div class="sk-line w60"></div>
            <div class="sk-line w85"></div>
            <div class="sk-line w75"></div>
          </div>
        </div>

        <template v-else-if="movie.id">
          <section class="movie-info-card pub-card">
            <div class="poster-wrap">
              <div class="poster-frame">
                <img
                  v-if="movie.poster_path"
                  :src="baseUrl + movie.poster_path"
                  :alt="movie.title"
                  class="poster-img"
                  @error="movie.poster_path = ''"
                />
                <div v-else class="poster-placeholder">
                  <el-icon><Film /></el-icon>
                </div>
                <span class="poster-badge">红色电影</span>
              </div>
            </div>

            <div class="meta-wrap">
              <div class="meta-heading">
                <div>
                  <div class="meta-kicker">影片档案</div>
                  <h2 class="meta-title">影片信息</h2>
                </div>
                <div class="meta-actions">
                  <a v-if="movie.filename" href="#movie-player" class="watch-link">
                    <svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true">
                      <polygon points="8,5 19,12 8,19" fill="currentColor" />
                    </svg>
                    立即观看
                  </a>
                  <a href="/movielist" class="back-link">返回电影列表</a>
                </div>
              </div>

              <div class="meta-rows">
                <div v-if="movie.director" class="meta-row">
                  <span class="meta-label">导 演</span>
                  <span class="meta-value">{{ movie.director }}</span>
                </div>
                <div v-if="movie.starring" class="meta-row">
                  <span class="meta-label">主 演</span>
                  <span class="meta-value">{{ movie.starring }}</span>
                </div>
                <div v-if="movie.year" class="meta-row">
                  <span class="meta-label">上映年份</span>
                  <span class="meta-value">{{ movie.year }} 年</span>
                </div>
                <div v-if="movie.duration" class="meta-row">
                  <span class="meta-label">影片时长</span>
                  <span class="meta-value">{{ movie.duration }} 分钟</span>
                </div>
                <div v-if="movie.view_count !== undefined" class="meta-row">
                  <span class="meta-label">播放量</span>
                  <span class="meta-value">{{ movie.view_count }}</span>
                </div>
                <div v-if="movie.createdate" class="meta-row">
                  <span class="meta-label">添加时间</span>
                  <span class="meta-value">{{ formatDate(movie.createdate) }}</span>
                </div>
              </div>

              <div v-if="movie.description" class="description">
                <div class="desc-label">剧情简介</div>
                <p class="desc-text">{{ movie.description }}</p>
              </div>
            </div>
          </section>

          <section v-if="movie.filename" id="movie-player" class="player-section">
            <div class="player-heading">
              <div>
                <div class="heading-kicker">在线播放</div>
                <h2 class="heading-title">影片播放</h2>
              </div>
              <p class="player-tip">本视频仅供课程思政教学使用，请勿传播</p>
            </div>
            <div class="cinema-wrap">
              <div class="cinema-top-bar">
                <span class="cinema-dots"><i></i><i></i><i></i></span>
                <span class="cinema-film-title">{{ movie.title }}</span>
                <span class="cinema-label">★ 红色电影</span>
              </div>
              <div class="player-box">
                <Vue3VideoPlay v-bind="videoOptions" @play="handleVideoPlay" />
              </div>
              <div class="cinema-bottom-bar">
                <span class="cinema-tip">光影育人 · 红色经典</span>
              </div>
            </div>
          </section>
        </template>

        <div v-else class="pub-empty error-wrap">
          <div class="error-icon"><el-icon><Film /></el-icon></div>
          <div class="error-title">电影信息不存在或已下架</div>
          <p class="error-desc">该电影可能尚未通过审核，或已从资源库中移除。</p>
          <a href="/movielist" class="error-back">返回电影列表</a>
        </div>
      </div>
    </main>

    <Footer></Footer>
  </div>
</template>

<script setup>
import { defineOptions } from 'vue'
defineOptions({ name: 'MovieDetailPage' })

import Header from '@/components/web/HeaderMenu.vue'
import Footer from '@/components/web/Footer.vue'
import Vue3VideoPlay from 'vue3-video-play'
import { Film } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { ref, reactive, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getmoviebyid } from '@/api/movie_api'
import { recordMoviePlay } from '@/utils/viewTracker'

const route = useRoute()
const baseUrl = import.meta.env.VITE_API_BASE_URL
const id = route.params.id
const movie = ref({})
const loading = ref(true)

const videoOptions = reactive({
  width: '100%',
  height: '100%',
  color: '#d8a650',
  title: '',
  src: '',
  muted: false,
  webFullScreen: false,
  speedRate: ['0.75', '1.0', '1.25', '1.5', '2.0'],
  autoPlay: false,
  loop: false,
  mirror: false,
  ligthOff: true,
  volume: 0.7,
  control: true,
  controlBtns: window.innerWidth <= 640
    ? ['speedRate', 'volume', 'fullScreen']
    : ['audioTrack', 'quality', 'speedRate', 'volume', 'setting', 'pip', 'pageFullScreen', 'fullScreen']
})

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  if (isNaN(d.getTime())) return String(dateStr).slice(0, 10)
  return `${d.getFullYear()}年${d.getMonth() + 1}月${d.getDate()}日`
}

// 每次播放器触发原生 play 事件都记录一次播放，不去重
const handleVideoPlay = () => {
  recordMoviePlay(route, movie.value).then((recordRes) => {
    if (recordRes && recordRes.code === 200 && recordRes.data && recordRes.data.view_count !== undefined) {
      movie.value.view_count = recordRes.data.view_count
    }
  })
}

onMounted(async () => {
  try {
    const res = await getmoviebyid({ id })
    if (res.code === 200) {
      movie.value = res.data
      videoOptions.title = res.data.title || ''
      if (res.data.filename) {
        videoOptions.src = baseUrl + res.data.filename
      }
    } else {
      ElMessage.error('获取电影信息失败：' + (res.msg || ''))
    }
  } catch (error) {
    if (!error?.isGloballyNotified) ElMessage.error('请求失败，请稍后重试')
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.movie-detail-hero {
  padding: 28px 0 32px;
}

.movie-detail-hero__inner {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24px;
  flex-wrap: wrap;
}

.detail-breadcrumb {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 10px;
  color: rgba(255, 231, 198, 0.58);
  font-size: 13px;
}

.detail-breadcrumb a {
  color: #f0d6a4;
  text-decoration: none;
  transition: color 0.2s;
}

.detail-breadcrumb a:hover {
  color: #ffe9bd;
  text-decoration: underline;
}

.detail-breadcrumb .is-current {
  max-width: 520px;
  overflow: hidden;
  color: #f6dfb4;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.detail-hero-title {
  max-width: 940px;
  margin-bottom: 10px;
  font-size: clamp(25px, 3.2vw, 40px);
  line-height: 1.4;
  letter-spacing: 1.5px;
}

.detail-hero-desc {
  margin: 0;
  color: rgba(255, 236, 214, 0.72);
  font-size: 14px;
  letter-spacing: 1px;
}

.hero-tags {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  padding-bottom: 4px;
}

.hero-tags span {
  padding: 6px 13px;
  color: #f7e3bd;
  font-size: 13px;
  white-space: nowrap;
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(246, 220, 165, 0.28);
  border-radius: 999px;
}

.movie-detail-content {
  padding-top: 28px;
}

.movie-info-card {
  position: relative;
  display: grid;
  grid-template-columns: 230px minmax(0, 1fr);
  gap: 30px;
  padding: 28px 32px;
  overflow: hidden;
}

.movie-info-card::after {
  position: absolute;
  right: 10px;
  bottom: -42px;
  content: '★';
  color: rgba(185, 35, 35, 0.03);
  font-family: Georgia, serif;
  font-size: 170px;
  line-height: 1;
  pointer-events: none;
}

.poster-wrap {
  position: relative;
  z-index: 1;
}

.poster-frame {
  position: relative;
  aspect-ratio: 2 / 3;
  overflow: hidden;
  background: #2a0a0b;
  border: 1px solid #e7c98f;
  border-radius: 14px;
  box-shadow: 0 12px 28px rgba(70, 20, 12, 0.18);
}

.poster-img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.poster-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100%;
  color: rgba(255, 231, 183, 0.75);
  font-size: 64px;
  background:
    radial-gradient(circle at 50% 28%, rgba(242, 198, 111, 0.2), transparent 60%),
    linear-gradient(160deg, #7c141b, #3c0609);
}

.poster-badge {
  position: absolute;
  top: 12px;
  left: 12px;
  padding: 4px 11px;
  color: #5a0a0f;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 1px;
  background: linear-gradient(135deg, #f7dca1 0%, #dda94d 100%);
  border-radius: 999px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}

.meta-wrap {
  position: relative;
  z-index: 1;
  min-width: 0;
}

.meta-heading {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 14px;
}

.meta-kicker {
  margin-bottom: 4px;
  color: #b08748;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 3px;
}

.meta-title {
  margin: 0;
  color: #5b1516;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 24px;
  font-weight: 800;
  letter-spacing: 2px;
}

.meta-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.watch-link,
.back-link {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 8px 18px;
  font-size: 13px;
  font-weight: 600;
  text-decoration: none;
  border-radius: 999px;
  transition: transform 0.2s ease, box-shadow 0.2s ease, background 0.2s ease;
}

.watch-link {
  color: #fff;
  background: linear-gradient(135deg, #b41620, #850b13);
  box-shadow: 0 5px 14px rgba(150, 20, 28, 0.2);
}

.watch-link:hover {
  box-shadow: 0 8px 18px rgba(150, 20, 28, 0.28);
  transform: translateY(-1px);
}

.back-link {
  color: #9d5533;
  background: #fff1df;
  border: 1px solid #f2d8b8;
}

.back-link:hover {
  color: #b41620;
  border-color: #e6bd89;
  transform: translateY(-1px);
}

.meta-rows {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0 24px;
  margin-bottom: 16px;
}

.meta-row {
  display: flex;
  align-items: baseline;
  gap: 12px;
  padding: 11px 0;
  border-bottom: 1px dashed #eadbc5;
}

.meta-label {
  width: 62px;
  color: #9b8375;
  font-size: 13px;
  letter-spacing: 1px;
  flex-shrink: 0;
}

.meta-value {
  color: #4e332c;
  font-size: 14px;
  font-weight: 500;
  line-height: 1.65;
  word-break: break-word;
}

.description {
  padding: 16px 20px;
  background: linear-gradient(135deg, #fff8e9 0%, #fff1e2 100%);
  border: 1px solid #f0dfc1;
  border-left: 4px solid #d2a052;
  border-radius: 12px;
}

.desc-label {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  color: #8b4e28;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 16px;
  font-weight: 700;
  letter-spacing: 1px;
}

.desc-label::before {
  display: inline-block;
  width: 4px;
  height: 16px;
  content: '';
  background: linear-gradient(180deg, #d9a555, #b41620);
  border-radius: 3px;
}

.desc-text {
  margin: 0;
  color: #6d5243;
  font-size: 15px;
  line-height: 1.9;
  white-space: pre-wrap;
  word-break: break-word;
}

.player-section {
  padding: 34px 0 8px;
  scroll-margin-top: 150px;
}

.player-heading {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
  padding-bottom: 16px;
  margin-bottom: 18px;
  border-bottom: 1px solid #eadbc5;
}

.heading-kicker {
  margin-bottom: 5px;
  color: #b08748;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 3px;
}

.heading-title {
  margin: 0;
  color: #5b1516;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 26px;
  font-weight: 800;
  letter-spacing: 2px;
}

.player-tip {
  margin: 0 0 4px;
  color: #9b8375;
  font-size: 13px;
}

.cinema-wrap {
  overflow: hidden;
  background: #2a0709;
  border: 1px solid #d6ae6d;
  border-radius: 18px;
  box-shadow: 0 18px 46px rgba(82, 10, 14, 0.24), 0 4px 10px rgba(0, 0, 0, 0.12);
}

.cinema-top-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  height: 44px;
  padding: 0 18px;
  background: linear-gradient(90deg, #400609, #6f0b12 50%, #400609);
  border-bottom: 1px solid rgba(245, 212, 150, 0.18);
}

.cinema-dots {
  display: flex;
  gap: 6px;
  flex-shrink: 0;
}

.cinema-dots i {
  display: block;
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: rgba(255, 236, 207, 0.22);
}

.cinema-dots i:first-child {
  background: #e4b45e;
}

.cinema-dots i:nth-child(2) {
  background: #d97753;
}

.cinema-dots i:last-child {
  background: #c9232d;
}

.cinema-film-title {
  flex: 1;
  overflow: hidden;
  color: rgba(255, 236, 205, 0.78);
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 13px;
  letter-spacing: 1px;
  text-align: center;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.cinema-label {
  color: #f0cc87;
  font-size: 12px;
  letter-spacing: 2px;
  white-space: nowrap;
  flex-shrink: 0;
}

.player-box {
  position: relative;
  width: 100%;
  aspect-ratio: 16 / 9;
  overflow: hidden;
  background: #000;
}

.player-box :deep(.vue3-video-player) {
  width: 100% !important;
  height: 100% !important;
}

.player-box :deep(.progress-bar) {
  background: #d8a650 !important;
}

.player-box :deep(.player-current-time-bar) {
  background: #f3d38c !important;
}

.player-box :deep(.d-player-controller-mask) {
  background: linear-gradient(to top, rgba(0, 0, 0, 0.72) 0%, transparent 100%) !important;
}

.cinema-bottom-bar {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 38px;
  background: #1b0305;
  border-top: 1px solid rgba(245, 212, 150, 0.14);
}

.cinema-tip {
  color: rgba(255, 231, 197, 0.52);
  font-size: 12px;
  letter-spacing: 1.5px;
}

.skeleton-detail {
  display: grid;
  grid-template-columns: 230px minmax(0, 1fr);
  gap: 30px;
  padding: 28px 32px;
  background: #fffaf4;
  border: 1px solid #f0e2cf;
  border-radius: 18px;
}

.sk-poster {
  width: 100%;
  aspect-ratio: 2 / 3;
  border-radius: 14px;
  background: linear-gradient(90deg, #f7ecdd 25%, #fff8ed 50%, #f7ecdd 75%);
  background-size: 200% 100%;
  animation: shimmer 1.4s infinite;
}

.sk-info {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding-top: 8px;
}

.sk-line {
  height: 15px;
  border-radius: 5px;
  background: linear-gradient(90deg, #f7ecdd 25%, #fff8ed 50%, #f7ecdd 75%);
  background-size: 200% 100%;
  animation: shimmer 1.4s infinite;
}

.sk-line.w40 { width: 40%; }
.sk-line.w60 { width: 60%; }
.sk-line.w70 { width: 70%; }
.sk-line.w75 { width: 75%; }
.sk-line.w85 { width: 85%; }
.sk-line.w90 { width: 90%; }

.error-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 70px 20px;
}

.error-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 74px;
  height: 74px;
  margin-bottom: 8px;
  color: #b41620;
  font-size: 36px;
  background: #fff0e0;
  border: 1px solid #f1d9bc;
  border-radius: 50%;
}

.error-title {
  color: #5b2524;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 22px;
  font-weight: 700;
}

.error-desc {
  margin: 0 0 12px;
  color: #9a8477;
  font-size: 13.5px;
  text-align: center;
}

.error-back {
  display: inline-flex;
  align-items: center;
  padding: 8px 20px;
  color: #fff;
  font-size: 13px;
  text-decoration: none;
  background: linear-gradient(135deg, #b41620, #850b13);
  border-radius: 999px;
  box-shadow: 0 5px 14px rgba(150, 20, 28, 0.2);
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.error-back:hover {
  box-shadow: 0 8px 18px rgba(150, 20, 28, 0.28);
  transform: translateY(-1px);
}

@keyframes shimmer {
  0% {
    background-position: 200% 0;
  }
  100% {
    background-position: -200% 0;
  }
}

@media (max-width: 900px) {
  .movie-info-card {
    grid-template-columns: 200px minmax(0, 1fr);
    gap: 22px;
    padding: 24px;
  }

  .meta-rows {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 760px) {
  .movie-detail-hero__inner {
    align-items: flex-start;
    flex-direction: column;
    gap: 14px;
  }

  .movie-info-card {
    grid-template-columns: 1fr;
    gap: 22px;
  }

  .poster-wrap {
    width: 190px;
    max-width: 100%;
  }

  .skeleton-detail {
    grid-template-columns: 160px minmax(0, 1fr);
    gap: 20px;
    padding: 22px;
  }

  .detail-breadcrumb .is-current {
    max-width: 260px;
  }
}

@media (max-width: 640px) {
  .movie-detail-hero {
    padding: 24px 0 26px;
  }

  .detail-hero-title {
    font-size: 25px;
  }

  .movie-detail-content {
    padding-top: 20px;
  }

  .movie-info-card {
    padding: 20px 16px;
  }

  .poster-wrap {
    width: 168px;
  }

  .meta-title {
    font-size: 22px;
  }

  .description {
    padding: 14px 16px;
  }

  .player-section {
    padding-top: 28px;
  }

  .heading-title {
    font-size: 23px;
  }

  .cinema-top-bar {
    height: 38px;
    padding: 0 12px;
  }

  .cinema-label {
    display: none;
  }

  .cinema-bottom-bar {
    height: 34px;
  }

  .skeleton-detail {
    grid-template-columns: 1fr;
  }

  .sk-poster {
    width: 160px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .sk-poster,
  .sk-line {
    animation: none;
  }

  .watch-link,
  .back-link,
  .error-back {
    transition: none;
  }
}
</style>
