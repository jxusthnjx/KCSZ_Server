<template>
  <div class="pub-page search-page">
    <HeaderMenu title="站内搜索" />

    <section class="pub-hero">
      <span class="pub-hero__watermark" aria-hidden="true">★</span>
      <div class="pub-shell pub-hero__inner">
        <div class="pub-hero__main">
          <div class="pub-hero__eyebrow">全局检索 · 站内搜索</div>
          <h1 class="pub-hero__title">站内搜索</h1>
          <p class="pub-hero__desc">
            已查询到包含
            <strong class="search-keyword">“{{ searchInput || '全部' }}”</strong>
            的素材共 <strong class="search-highlight">{{ totalItems }}</strong> 条，查询总耗时
            <strong class="search-highlight">{{ searchTime }}</strong> 秒
          </p>
        </div>
        <div class="pub-hero__badge">共 {{ totalItems }} 条结果</div>
      </div>
    </section>

    <main class="pub-content">
      <div class="pub-shell">
        <div v-if="loading" class="pub-empty">正在搜索，请稍候...</div>
        <div v-else-if="searchResult.length === 0" class="pub-empty">
          没有找到包含“{{ searchInput }}”的素材，可以尝试更换关键词
        </div>
        <div v-else class="pub-list">
          <article v-for="item in searchResult" :key="item.id" class="pub-article-card">
            <a
              class="pub-article-title"
              :href="'/article/' + item.id"
              :title="item.title"
              target="_blank"
             rel="noopener noreferrer">
              <template
                v-for="(segment, index) in highlightSegments(item.title, searchInput)"
                :key="'title-' + index"
              >
                <mark v-if="segment.match" class="highlight">{{ segment.text }}</mark>
                <template v-else>{{ segment.text }}</template>
              </template>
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
            <p class="pub-summary">
              <template
                v-for="(segment, index) in highlightSegments(item.contentkey, searchInput)"
                :key="'summary-' + index"
              >
                <mark v-if="segment.match" class="highlight">{{ segment.text }}</mark>
                <template v-else>{{ segment.text }}</template>
              </template>
            </p>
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
import HeaderMenu from '@/components/web/HeaderMenu.vue'
import Footer from '@/components/web/Footer.vue'
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { searchfortitle } from '@/api/news_api'

const route = useRoute()
const searchResult = ref([])
const searchInput = ref('')
const currentPage = ref(1)
const totalPages = ref(1)
const totalItems = ref(0)
const searchTime = ref(0)
const loading = ref(false)

const escapeRegExp = (value) => value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')

// 返回纯文本片段，由 Vue 模板转义渲染，不再把搜索内容拼成 HTML
const highlightSegments = (text, keyword) => {
  const source = text === null || text === undefined ? '' : String(text)
  const key = keyword === null || keyword === undefined ? '' : String(keyword).trim()
  if (!source || !key) {
    return source ? [{ text: source, match: false }] : []
  }
  const keywords = [...new Set(key.split(/\s+/).filter(Boolean))].sort((a, b) => b.length - a.length)
  const regex = new RegExp(keywords.map(escapeRegExp).join('|'), 'gi')
  const segments = []
  let lastIndex = 0
  let match
  while ((match = regex.exec(source)) !== null) {
    if (match.index > lastIndex) {
      segments.push({ text: source.slice(lastIndex, match.index), match: false })
    }
    segments.push({ text: match[0], match: true })
    lastIndex = match.index + match[0].length
  }
  if (lastIndex < source.length) {
    segments.push({ text: source.slice(lastIndex), match: false })
  }
  return segments
}

const loadNewsList = async () => {
  loading.value = true
  try {
    const startTime = Date.now()
    const response = await searchfortitle({
      keyword: searchInput.value,
      limit: 10,
      offset: (currentPage.value - 1) * 10,
    })
    if (response && response.data) {
      searchResult.value = Array.isArray(response.data) ? response.data : []
      totalItems.value = Number(response.total) || 0
      totalPages.value = Math.ceil(totalItems.value / 10)
      searchTime.value = ((Date.now() - startTime) / 1000).toFixed(2)
    }
  } catch (error) {
    console.error('搜索失败:', error)
    searchResult.value = []
    totalItems.value = 0
    totalPages.value = 0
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

watch(
  () => route.query.searchInput,
  (newValue) => {
    if (newValue !== undefined) {
      searchInput.value = newValue
      currentPage.value = 1
      loadNewsList()
    }
  },
  { immediate: true },
)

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
.search-keyword {
  color: #ffdf9b;
  font-weight: 700;
}

.search-highlight {
  color: #ffe8b0;
  font-size: 16px;
}

.pub-readmore span {
  transition: transform 0.2s ease;
}

.pub-readmore:hover span {
  transform: translateX(2px);
}

.highlight {
  padding: 1px 3px;
  color: #b41620;
  font-weight: 700;
  background: #fff0cf;
  border-radius: 3px;
}
</style>
