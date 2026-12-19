<template>
  <div class="pub-page newslist-page">
    <Header :title="title"></Header>

    <section class="pub-hero">
      <span class="pub-hero__watermark" aria-hidden="true">★</span>
      <div class="pub-shell pub-hero__inner">
        <div class="pub-hero__main">
          <div class="pub-hero__eyebrow">思政资源 · 分类列表</div>
          <h1 class="pub-hero__title">{{ heroTitle }}</h1>
          <p class="pub-hero__desc">
            汇聚「{{ heroTitle }}」相关优质课程思政素材，分类清晰，便于查阅与教学使用
          </p>
        </div>
        <div class="pub-hero__badge">共 {{ totalItems }} 条素材</div>
      </div>
    </section>

    <main class="pub-content">
      <div class="pub-shell">
        <div v-if="loading" class="pub-empty">正在加载素材...</div>
        <div v-else-if="newsList.length === 0" class="pub-empty">暂无相关素材</div>
        <div v-else class="pub-list">
          <article v-for="item in newsList" :key="item.id" class="pub-article-card">
            <a
              class="pub-article-title"
              :href="'/article/' + item.id"
              :title="item.title"
              target="_blank"
             rel="noopener noreferrer">
              {{ item.title }}
            </a>
            <div class="pub-meta">
              <span class="pub-tag is-red">{{ item.typeone || '未分类' }}</span>
              <span v-if="item.typetwo" class="pub-tag">{{ item.typetwo }}</span>
              <span v-if="item.typethree" class="pub-tag is-green">{{ item.typethree }}</span>
              <span>素材来源：{{ item.source || '未知' }}</span>
              <span>适用专业：{{ item.applicablemajors || '不限' }}</span>
              <span>浏览量：{{ item.view_count || 0 }}</span>
              <span>发表日期：{{ getFormatDate(item.createdate) }}</span>
            </div>
            <p class="pub-summary">{{ item.contentkey || '暂无内容简介' }}</p>
            <a :href="'/article/' + item.id" target="_blank" class="pub-readmore" rel="noopener noreferrer">
              阅读全文 <span>→</span>
            </a>
          </article>
        </div>

        <div v-if="totalItems > 0" class="pub-pagination-wrap">
          <el-pagination
            background
            layout="total, prev, pager, next, jumper"
            :current-page="currentPage"
            :page-size="10"
            :total="totalItems"
            @current-change="handlePageChange"
          />
        </div>
      </div>
    </main>

    <Footer></Footer>
  </div>
</template>

<script setup>
import Header from '@/components/web/HeaderMenu.vue'
import Footer from '@/components/web/Footer.vue'
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { getnewslistsbytype, getnewslistsbyarticlekey } from '@/api/news_api'
import { webStore } from '@/stores/store'

const route = useRoute()
const title = ref('')
const newstype = ref('')
const articlekey = ref('')
const newsList = ref([])
const currentPage = ref(1)
const totalPages = ref(1)
const totalItems = ref(0)
const loading = ref(false)
const store = webStore()

const heroTitle = computed(() => {
  return route.query.title || title.value || articlekey.value || '全部素材'
})

onMounted(() => {
  title.value = store.gettypeone(route.query.title) || ''
  newstype.value = route.query.newstype || 'typeone'
  articlekey.value = route.query.articlekey || ''
  loadNewsList()
})

const loadNewsList = async () => {
  loading.value = true
  try {
    if (articlekey.value !== '') {
      const res = await getnewslistsbyarticlekey({
        articlekey: articlekey.value,
        page: currentPage.value,
        limit: 10,
        offset: (currentPage.value - 1) * 10,
      })
      newsList.value = Array.isArray(res.data) ? res.data : res.data ? [res.data] : []
      totalItems.value = Number(res.total) || 0
      totalPages.value = Math.ceil(totalItems.value / 10) || 1
    } else {
      const res = await getnewslistsbytype({
        str: route.query.title,
        newstype: newstype.value,
        page: currentPage.value,
        limit: 10,
        offset: (currentPage.value - 1) * 10,
      })
      newsList.value = Array.isArray(res.data) ? res.data : []
      totalItems.value = Number(res.total) || 0
      totalPages.value = Math.ceil(totalItems.value / 10) || 1
    }
  } catch (error) {
    console.error('[newslist] 加载素材列表失败', error)
    newsList.value = []
    totalItems.value = 0
  } finally {
    loading.value = false
  }
}

const handlePageChange = (page) => {
  if (page === currentPage.value) return
  currentPage.value = page
  loadNewsList()
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

function getFormatDate(dateStr) {
  if (!dateStr) return '-'
  const raw = String(dateStr).trim()
  const date = new Date(raw)
  if (Number.isNaN(date.getTime())) return raw.slice(0, 10)
  const pad = (num) => String(num).padStart(2, '0')
  const useUtc = /(?:GMT|UTC)\s*$/i.test(raw)
  const year = useUtc ? date.getUTCFullYear() : date.getFullYear()
  const month = useUtc ? date.getUTCMonth() + 1 : date.getMonth() + 1
  const day = useUtc ? date.getUTCDate() : date.getDate()
  return `${year}-${pad(month)}-${pad(day)}`
}
</script>

<style scoped>
.newslist-page {
  padding-bottom: 1px;
}

.pub-readmore span {
  transition: transform 0.2s ease;
}

.pub-readmore:hover span {
  transform: translateX(2px);
}
</style>
