<template>
  <div class="pub-page movie-list-page">
    <Header :title="'红色电影'"></Header>

    <section class="pub-hero movie-hero">
      <span class="pub-hero__watermark" aria-hidden="true">★</span>
      <div class="pub-shell movie-hero__inner">
        <div class="pub-hero__main">
          <div class="pub-hero__eyebrow">红色光影 · 经典永存</div>
          <h1 class="pub-hero__title">红色电影</h1>
          <p class="pub-hero__desc">弘扬革命精神 · 传承红色文化 · 坚定理想信念</p>
        </div>
        <div class="movie-search">
          <el-input
            v-model="keyword"
            placeholder="搜索电影名称..."
            size="large"
            clearable
            class="movie-search__input"
            @keyup.enter="handleSearch"
            @clear="clearSearch"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
          <el-button type="primary" class="movie-search__btn" @click="handleSearch">搜索</el-button>
        </div>
      </div>
    </section>

    <main class="pub-content movie-content">
      <div class="pub-shell">
        <div class="movie-heading">
          <div class="movie-heading__main">
            <div class="heading-kicker">{{ keyword && searched ? 'SEARCH RESULT' : 'RED CINEMA' }}</div>
            <h2 class="heading-title">{{ keyword && searched ? '搜索结果' : '电影展播' }}</h2>
            <p class="heading-desc">
              {{
                keyword && searched
                  ? `正在展示与“${keyword}”相关的影片`
                  : '在光影中重温峥嵘岁月，从经典中汲取奋进力量'
              }}
            </p>
          </div>
          <div v-if="!loading" class="movie-count">
            共 <strong>{{ totalCount }}</strong> 部电影
          </div>
        </div>

        <div v-if="loading" class="skeleton-grid">
          <div v-for="i in 10" :key="i" class="skeleton-card">
            <div class="skeleton-cover"></div>
            <div class="skeleton-line"></div>
            <div class="skeleton-line short"></div>
          </div>
        </div>

        <div v-else-if="movies.length === 0" class="pub-empty movie-empty">
          <div class="empty-icon"><el-icon><Film /></el-icon></div>
          <div class="empty-title">暂无电影资源</div>
          <p class="empty-desc">
            {{ searched ? '没有找到相关电影，可以尝试更换关键词' : '电影资源正在整理中，敬请期待' }}
          </p>
          <el-button v-if="searched" type="primary" round @click="clearSearch">返回全部电影</el-button>
        </div>

        <div v-else class="movie-grid">
          <article
            v-for="(item, index) in movies"
            :key="item.id"
            class="movie-card"
            :style="{ '--delay': `${Math.min(index, 9) * 35}ms` }"
            tabindex="0"
            @click="goDetail(item.id)"
            @keydown.enter="goDetail(item.id)"
          >
            <div class="card-cover">
              <img
                v-if="item.poster_path"
                :src="baseUrl + item.poster_path"
                :alt="item.title"
                class="card-img"
                loading="lazy"
                @error="item.poster_path = ''"
              />
              <div v-else class="card-no-img">
                <el-icon><Film /></el-icon>
                <span>暂无海报</span>
              </div>
              <span v-if="item.createdate" class="card-date">{{ formatDate(item.createdate) }}</span>
              <div class="card-mask">
                <span class="play-btn">
                  <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
                    <polygon points="8,5 19,12 8,19" fill="currentColor" />
                  </svg>
                </span>
                <span class="card-mask-text">查看详情</span>
              </div>
            </div>
            <div class="card-info">
              <h3 class="card-title" :title="item.title">{{ item.title }}</h3>
              <div class="card-meta">
                <span class="card-category">红色电影</span>
                <span class="card-more">立即观看 <span>→</span></span>
              </div>
            </div>
          </article>
        </div>

        <div
          v-if="!loading && movies.length > 0 && page.total > page.size"
          class="pub-pagination-wrap movie-pagination"
        >
          <el-pagination
            v-model:current-page="page.index"
            background
            :page-size="page.size"
            :total="page.total"
            layout="total, prev, pager, next"
            @current-change="changePage"
          />
        </div>
      </div>
    </main>

    <Footer></Footer>
  </div>
</template>

<script setup>
import { defineOptions } from 'vue'
defineOptions({ name: 'MovieListPage' })

import Header from '@/components/web/HeaderMenu.vue'
import Footer from '@/components/web/Footer.vue'
import { Film, Search } from '@element-plus/icons-vue'
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getmovielistsbycreatedate, searchformovietitle } from '@/api/movie_api'

const router = useRouter()
const movies = ref([])
const loading = ref(false)
const keyword = ref('')
const searched = ref(false)
const totalCount = ref(0)
const baseUrl = import.meta.env.VITE_API_BASE_URL

const page = reactive({
  index: 1,
  size: 24,
  total: 0,
})

const loadMovies = () => {
  loading.value = true
  searched.value = false
  const offset = (page.index - 1) * page.size
  getmovielistsbycreatedate({ limit: page.size, offset }).then(res => {
    if (res.code === 200) {
      movies.value = res.data || []
      page.total = res.total || 0
      totalCount.value = res.total || 0
    } else {
      ElMessage.error('获取电影列表失败：' + res.msg)
    }
  }).finally(() => {
    loading.value = false
  })
}

const changePage = (val) => {
  page.index = val
  loadMovies()
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

const handleSearch = () => {
  const kw = keyword.value.trim()
  if (!kw) {
    clearSearch()
    return
  }
  loading.value = true
  searched.value = true
  searchformovietitle({ keyword: kw }).then(res => {
    if (res.code === 200) {
      movies.value = res.data || []
      totalCount.value = res.total || (res.data || []).length
    } else {
      ElMessage.error('搜索失败：' + res.msg)
    }
  }).finally(() => {
    loading.value = false
  })
}

const clearSearch = () => {
  keyword.value = ''
  searched.value = false
  page.index = 1
  loadMovies()
}

const goDetail = (id) => {
  router.push(`/movie/${id}`)
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  return String(dateStr).slice(0, 10)
}

onMounted(() => {
  loadMovies()
})
</script>

<style scoped>
.movie-hero {
  padding: 32px 0 36px;
}

.movie-hero__inner {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 28px;
  flex-wrap: wrap;
}

.movie-search {
  display: flex;
  align-items: center;
  gap: 8px;
  width: min(460px, 100%);
  padding: 5px;
  background: rgba(255, 255, 255, 0.09);
  border: 1px solid rgba(245, 212, 150, 0.36);
  border-radius: 999px;
  box-shadow: 0 8px 22px rgba(40, 0, 0, 0.18);
  backdrop-filter: blur(6px);
  flex-shrink: 1;
}

.movie-search__input {
  flex: 1;
  min-width: 0;
}

.movie-search :deep(.el-input__wrapper) {
  padding-left: 15px;
  background: transparent;
  border-radius: 999px;
  box-shadow: none !important;
}

.movie-search :deep(.el-input__wrapper.is-focus) {
  background: rgba(255, 255, 255, 0.06);
}

.movie-search :deep(.el-input__inner) {
  color: #fff8ec;
}

.movie-search :deep(.el-input__inner::placeholder) {
  color: rgba(255, 236, 214, 0.58);
}

.movie-search :deep(.el-input__prefix),
.movie-search :deep(.el-input__suffix) {
  color: #ecc780;
}

.movie-search__btn {
  height: 40px;
  padding: 0 26px;
  margin-left: 0 !important;
  color: #5d090f;
  font-weight: 700;
  letter-spacing: 1px;
  border: none;
  border-radius: 999px;
  background: linear-gradient(135deg, #f7dca1 0%, #dda94d 100%);
  box-shadow: 0 5px 14px rgba(0, 0, 0, 0.18);
  flex-shrink: 0;
}

.movie-search__btn:hover,
.movie-search__btn:focus {
  color: #5d090f;
  background: linear-gradient(135deg, #ffe6b1 0%, #e7b65e 100%);
}

.movie-content {
  padding-top: 32px;
}

.movie-heading {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
  padding-bottom: 18px;
  margin-bottom: 24px;
  border-bottom: 1px solid #eadbc5;
}

.heading-kicker {
  margin-bottom: 6px;
  color: #b08748;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 3px;
}

.heading-title {
  margin: 0 0 6px;
  color: #5b1516;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 28px;
  font-weight: 800;
  letter-spacing: 2px;
}

.heading-desc {
  margin: 0;
  color: #927b6e;
  font-size: 14px;
  line-height: 1.7;
}

.movie-count {
  padding: 8px 18px;
  color: #8d7568;
  font-size: 13px;
  white-space: nowrap;
  background: #fffaf3;
  border: 1px solid #f0dfc1;
  border-radius: 999px;
  flex-shrink: 0;
}

.movie-count strong {
  margin: 0 3px;
  color: #b41620;
  font-family: Georgia, 'Times New Roman', serif;
  font-size: 19px;
}

.movie-grid,
.skeleton-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 24px 20px;
}

.movie-card {
  position: relative;
  overflow: hidden;
  cursor: pointer;
  background: #fffaf4;
  border: 1px solid #efdfc8;
  border-radius: 16px;
  box-shadow: 0 6px 18px rgba(100, 30, 20, 0.06);
  outline: none;
  transition: transform 0.28s ease, box-shadow 0.28s ease, border-color 0.28s ease;
  animation: cardIn 0.48s both;
  animation-delay: var(--delay, 0ms);
}

.movie-card:hover,
.movie-card:focus-visible {
  border-color: #e5c089;
  box-shadow: 0 18px 34px rgba(110, 20, 20, 0.16);
  transform: translateY(-6px);
}

.card-cover {
  position: relative;
  aspect-ratio: 2 / 3;
  overflow: hidden;
  background: linear-gradient(160deg, #7c141b, #3c0609);
}

.card-img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.45s ease;
}

.movie-card:hover .card-img {
  transform: scale(1.045);
}

.card-no-img {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
  width: 100%;
  height: 100%;
  color: rgba(255, 238, 208, 0.76);
  font-size: 42px;
  background:
    radial-gradient(circle at 50% 30%, rgba(242, 198, 111, 0.2), transparent 60%),
    linear-gradient(160deg, #7c141b, #3c0609);
}

.card-no-img span {
  font-size: 12px;
  letter-spacing: 2px;
}

.card-date {
  position: absolute;
  top: 10px;
  left: 10px;
  z-index: 2;
  padding: 3px 9px;
  color: #ffe1a0;
  font-size: 11px;
  letter-spacing: 0.5px;
  background: rgba(35, 4, 6, 0.68);
  border: 1px solid rgba(245, 212, 150, 0.32);
  border-radius: 999px;
  backdrop-filter: blur(4px);
}

.card-mask {
  position: absolute;
  inset: 0;
  z-index: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 9px;
  opacity: 0;
  background: linear-gradient(to top, rgba(30, 3, 5, 0.8) 0%, rgba(30, 3, 5, 0.12) 58%, transparent 100%);
  transition: opacity 0.28s ease;
}

.movie-card:hover .card-mask,
.movie-card:focus-visible .card-mask {
  opacity: 1;
}

.play-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 52px;
  height: 52px;
  color: #5a0a0f;
  background: linear-gradient(135deg, #f7d993, #dda748);
  border-radius: 50%;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.35);
  transform: scale(0.85);
  transition: transform 0.28s ease;
}

.play-btn svg {
  margin-left: 3px;
}

.movie-card:hover .play-btn,
.movie-card:focus-visible .play-btn {
  transform: scale(1);
}

.card-mask-text {
  color: #fff3dd;
  font-size: 12px;
  letter-spacing: 1.5px;
}

.card-info {
  padding: 14px 15px 15px;
  background: linear-gradient(180deg, #fffdf9 0%, #fff8ef 100%);
}

.card-title {
  display: -webkit-box;
  min-height: 3.1em;
  margin: 0 0 10px;
  overflow: hidden;
  color: #462321;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 16px;
  font-weight: 700;
  line-height: 1.55;
  letter-spacing: 0.3px;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

.card-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.card-category {
  display: inline-flex;
  align-items: center;
  padding: 2px 9px;
  color: #9a5a35;
  font-size: 11px;
  background: #fff0df;
  border: 1px solid #f1d9bc;
  border-radius: 999px;
}

.card-more {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  color: #b41620;
  font-size: 12px;
  font-weight: 600;
}

.card-more span {
  transition: transform 0.2s ease;
}

.movie-card:hover .card-more span {
  transform: translateX(3px);
}

.skeleton-card {
  padding-bottom: 16px;
  overflow: hidden;
  background: #fffaf4;
  border: 1px solid #f2e6d5;
  border-radius: 16px;
}

.skeleton-cover {
  width: 100%;
  aspect-ratio: 2 / 3;
  background: linear-gradient(90deg, #f7ecdd 25%, #fff8ed 50%, #f7ecdd 75%);
  background-size: 200% 100%;
  animation: shimmer 1.4s infinite;
}

.skeleton-line {
  width: 72%;
  height: 12px;
  margin: 14px 14px 0;
  background: linear-gradient(90deg, #f7ecdd 25%, #fff8ed 50%, #f7ecdd 75%);
  background-size: 200% 100%;
  border-radius: 4px;
  animation: shimmer 1.4s infinite;
}

.skeleton-line.short {
  width: 42%;
  margin-top: 9px;
}

.movie-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 7px;
  padding: 64px 20px;
}

.empty-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 72px;
  height: 72px;
  margin-bottom: 8px;
  color: #b41620;
  font-size: 34px;
  background: #fff0e0;
  border: 1px solid #f1d9bc;
  border-radius: 50%;
}

.empty-title {
  color: #5b2524;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 21px;
  font-weight: 700;
}

.empty-desc {
  margin: 0 0 10px;
  color: #9a8477;
  font-size: 13.5px;
}

.movie-empty :deep(.el-button) {
  --el-color-primary: #b41620;
  --el-color-primary-light-3: #cf4a52;
  --el-color-primary-dark-2: #8d1018;
}

.movie-pagination {
  padding-top: 30px;
}

.movie-pagination :deep(.el-pagination) {
  --el-color-primary: #b41620;
}

.movie-pagination :deep(.el-pagination.is-background .el-pager li.is-active) {
  background-color: #b41620;
}

@keyframes cardIn {
  from {
    opacity: 0;
    transform: translateY(14px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes shimmer {
  0% {
    background-position: 200% 0;
  }
  100% {
    background-position: -200% 0;
  }
}

@media (max-width: 1180px) {
  .movie-grid,
  .skeleton-grid {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }
}

@media (max-width: 900px) {
  .movie-grid,
  .skeleton-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }

  .movie-heading {
    align-items: flex-start;
    flex-direction: column;
    gap: 10px;
  }
}

@media (max-width: 720px) {
  .movie-hero {
    padding: 25px 0 28px;
  }

  .movie-hero__inner {
    align-items: flex-start;
    flex-direction: column;
    gap: 18px;
  }

  .movie-search {
    width: 100%;
  }
}

@media (max-width: 620px) {
  .movie-content {
    padding-top: 22px;
  }

  .heading-title {
    font-size: 24px;
  }

  .movie-grid,
  .skeleton-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 16px 12px;
  }

  .card-info {
    padding: 11px 11px 12px;
  }

  .card-title {
    font-size: 14.5px;
  }

  .card-category {
    padding: 2px 7px;
    font-size: 10px;
  }

  .card-more {
    font-size: 11px;
  }

  .movie-search__btn {
    padding: 0 18px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .movie-card,
  .skeleton-cover,
  .skeleton-line {
    animation: none;
  }

  .movie-card,
  .card-img,
  .card-mask,
  .play-btn {
    transition: none;
  }
}
</style>
