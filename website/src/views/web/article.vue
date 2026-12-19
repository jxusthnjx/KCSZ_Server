<template>
  <div class="pub-page article-page">
    <Header :title="data.article.typeone || '文章详情'"></Header>

    <section class="pub-hero article-hero">
      <span class="pub-hero__watermark" aria-hidden="true">★</span>
      <div class="pub-shell pub-hero__inner">
        <div class="pub-hero__main">
          <div class="pub-hero__eyebrow">思政素材 · 文章详情</div>
          <div class="article-breadcrumb">
            <a href="/">首页</a>
            <template v-if="data.article.typeone">
              <span>/</span>
              <a :href="'/newslist?title=' + data.article.typeone + '&newstype=typeone'" target="_blank" rel="noopener noreferrer">
                {{ data.article.typeone }}
              </a>
            </template>
            <template v-if="data.article.typetwo">
              <span>/</span>
              <a :href="'/newslist?title=' + data.article.typetwo + '&newstype=typetwo'" target="_blank" rel="noopener noreferrer">
                {{ data.article.typetwo }}
              </a>
            </template>
            <template v-if="data.article.typethree">
              <span>/</span>
              <a :href="'/newslist?title=' + data.article.typethree + '&newstype=typethree'" target="_blank" rel="noopener noreferrer">
                {{ data.article.typethree }}
              </a>
            </template>
          </div>
          <h1 class="pub-hero__title article-title">{{ data.article.title || '正在加载文章内容...' }}</h1>
          <div v-if="data.article.title" class="article-meta">
            <span class="article-meta-chip">素材来源：{{ data.article.source || '未知' }}</span>
            <span class="article-meta-chip">适用专业：{{ data.article.applicablemajors || '不限' }}</span>
            <span class="article-meta-chip">阅读量：{{ data.article.view_count || 0 }}</span>
            <span class="article-meta-chip">发布时间：{{ getFormatDate(data.article.createdate) }}</span>
          </div>
        </div>
      </div>
    </section>

    <main class="pub-content article-content">
      <div class="pub-shell">
        <div v-if="!data.article.id" class="pub-empty">正在加载文章内容，请稍候...</div>
        <div v-else class="article-layout">
          <article class="article-main-card pub-card">
            <section v-if="data.article.contentkey" class="article-intro">
              <div class="article-section-title">
                <span class="title-mark"></span>
                内容介绍
              </div>
              <p>{{ data.article.contentkey }}</p>
            </section>

            <section v-if="data.hasVideo" class="article-video-section">
              <div class="article-section-title">
                <span class="title-mark"></span>
                相关视频
              </div>
              <div class="article-video-frame">
            <Vue3VideoPlay v-bind="options" />
              </div>
              <div class="download-bar">
                <a class="download-btn" :href="options.src" :download="videoFileName" target="_blank" rel="noopener noreferrer">
                  <svg viewBox="0 0 20 20" width="16" height="16" fill="none" style="flex-shrink:0">
                    <path d="M10 3v9M6 9l4 4 4-4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />
                    <path d="M4 15h12" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
                  </svg>
                  下载视频
                </a>
                <span class="download-tip">若浏览器直接播放，请右键视频 → 另存为</span>
              </div>
            </section>

            <section class="article-body-section">
              <div class="article-section-title">
                <span class="title-mark"></span>
                正文内容
              </div>
              <div class="html-output" v-html="safeContents"></div>
              <div class="article-author">
                <span class="author-avatar">{{ getInitial(data.article.author) }}</span>
                <div class="author-text">
                  <span>素材上传者</span>
                  <strong>{{ data.article.author || '未知' }}</strong>
                </div>
              </div>
            </section>
          </article>

          <aside class="article-side">
            <div class="pub-card side-card">
              <div class="side-title">素材信息</div>
              <div class="side-list">
                <div class="side-row">
                  <span>一级分类</span>
                  <strong>{{ data.article.typeone || '-' }}</strong>
                </div>
                <div class="side-row">
                  <span>二级分类</span>
                  <strong>{{ data.article.typetwo || '-' }}</strong>
                </div>
                <div class="side-row">
                  <span>三级分类</span>
                  <strong>{{ data.article.typethree || '-' }}</strong>
                </div>
                <div class="side-row">
                  <span>素材来源</span>
                  <strong>{{ data.article.source || '-' }}</strong>
                </div>
                <div class="side-row">
                  <span>适用专业</span>
                  <strong>{{ data.article.applicablemajors || '不限' }}</strong>
                </div>
                <div class="side-row">
                  <span>所属院系</span>
                  <strong>{{ data.article.department || '-' }}</strong>
                </div>
                <div class="side-row">
                  <span>素材上传者</span>
                  <strong>{{ data.article.author || '-' }}</strong>
                </div>
              </div>
              <div v-if="Array.isArray(data.article.articlekey) && data.article.articlekey.length" class="side-keywords">
                <span v-for="keyword in data.article.articlekey" :key="keyword" class="side-keyword">
                  {{ keyword }}
                </span>
              </div>
            </div>

            <div class="side-tip-card">
              <div class="side-tip-title">学习提示</div>
              <p>本素材仅供课程思政教学与学习使用，请尊重原作者版权并注明来源。</p>
            </div>
          </aside>
        </div>
      </div>
    </main>

    <Footer></Footer>
  </div>
</template>

<script setup>
import { useRoute, useRouter } from 'vue-router'
import { computed, onMounted, reactive } from 'vue'
import { getnewsbyid } from '@/api/news_api'
import Footer from '@/components/web/Footer.vue'
import Header from '@/components/web/HeaderMenu.vue'
import { recordArticleView } from '@/utils/viewTracker'
import { sanitizeArticleHtml } from '@/utils/sanitize'
import Vue3VideoPlay from 'vue3-video-play'

const route = useRoute()
const router = useRouter()
const id = route.params.id

const options = reactive({
  width: '100%',
  height: '100%',
  color: '#c59a4d',
  title: '',
  src: '',
  muted: false,
  webFullScreen: false,
  speedRate: ['0.75', '1.0', '1.25', '1.5', '2.0'],
  autoPlay: false,
  loop: false,
  mirror: false,
  ligthOff: false,
  volume: 1,
  control: true,
  controlBtns: [
    'audioTrack',
    'quality',
    'speedRate',
    'volume',
    'setting',
    'pip',
    'pageFullScreen',
    'fullScreen',
  ],
})

const data = reactive({
  article: {},
  hasVideo: false,
})

onMounted(async () => {
  try {
    const res = await getnewsbyid({ id })
    if (res.code === 200) {
      data.article = res.data
      if (data.article.video_url) {
        options.src = baseUrl + data.article.video_url
        data.hasVideo = true
      } else {
        data.hasVideo = false
      }
      recordArticleView(route, data.article).then((recordRes) => {
        if (recordRes && recordRes.code === 200 && recordRes.data && recordRes.data.view_count !== undefined) {
          data.article.view_count = recordRes.data.view_count
        }
      })
    } else {
      router.push('/404')
    }
  } catch {
    router.push('/404')
  }
})

const baseUrl = import.meta.env.VITE_API_BASE_URL

const videoFileName = computed(() => {
  const title = data.article.title || '视频'
  return title + '.mp4'
})

const safeContents = computed(() => sanitizeArticleHtml(data.article.contents))

function getInitial(name) {
  if (!name) return '?'
  return Array.from(String(name).trim())[0] || '?'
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
.article-hero {
  padding: 26px 0 32px;
}

.article-breadcrumb {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 12px;
  color: rgba(255, 231, 198, 0.58);
  font-size: 13px;
}

.article-breadcrumb a {
  color: #f0d6a4;
  text-decoration: none;
  transition: color 0.2s;
}

.article-breadcrumb a:hover {
  color: #ffe9bd;
  text-decoration: underline;
}

.article-title {
  max-width: 980px;
  margin-bottom: 15px;
  font-size: clamp(23px, 2.7vw, 33px);
  line-height: 1.55;
  letter-spacing: 1px;
}

.article-meta {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px 10px;
}

.article-meta-chip {
  display: inline-flex;
  align-items: center;
  padding: 4px 12px;
  color: #f7e7ca;
  font-size: 12.5px;
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(246, 220, 165, 0.24);
  border-radius: 999px;
}

.article-content {
  padding-top: 28px;
}

.article-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 288px;
  gap: 20px;
  align-items: start;
}

.article-main-card {
  padding: 30px 34px 34px;
  overflow: hidden;
}

.article-section-title {
  display: flex;
  align-items: center;
  gap: 9px;
  margin-bottom: 16px;
  color: #6d2325;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 20px;
  font-weight: 700;
  letter-spacing: 1px;
}

.title-mark {
  display: inline-block;
  width: 4px;
  height: 19px;
  background: linear-gradient(180deg, #e0ad57, #b2131c);
  border-radius: 3px;
}

.article-intro {
  padding: 18px 22px;
  margin-bottom: 26px;
  background: linear-gradient(135deg, #fff8e9 0%, #fff1e2 100%);
  border: 1px solid #f0dfc1;
  border-left: 4px solid #d2a052;
  border-radius: 12px;
}

.article-intro .article-section-title {
  margin-bottom: 10px;
  color: #8b4e28;
  font-size: 17px;
}

.article-intro p {
  margin: 0;
  color: #6d5243;
  font-size: 15.5px;
  line-height: 1.9;
  white-space: pre-wrap;
  word-break: break-word;
}

.article-video-section {
  margin-bottom: 28px;
}

.article-video-frame {
  position: relative;
  width: 100%;
  max-width: 960px;
  aspect-ratio: 16 / 9;
  margin: 0 auto;
  overflow: hidden;
  background: #000;
  border: 1px solid #e1c58f;
  border-radius: 14px 14px 0 0;
  box-shadow: 0 10px 26px rgba(70, 22, 15, 0.16);
}

.article-video-frame :deep(.vue3-video-player) {
  width: 100% !important;
  height: 100% !important;
}

.download-bar {
  display: flex;
  align-items: center;
  gap: 14px;
  max-width: 960px;
  padding: 10px 14px;
  margin: 0 auto;
  background: #fff5e7;
  border: 1px solid #f0dfc1;
  border-top: none;
  border-radius: 0 0 12px 12px;
}

.download-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 18px;
  color: #fff;
  font-size: 13px;
  text-decoration: none;
  white-space: nowrap;
  background: linear-gradient(135deg, #b41620, #850b13);
  border-radius: 999px;
  transition: transform 0.2s, box-shadow 0.2s;
}

.download-btn:hover {
  color: #fff;
  box-shadow: 0 5px 14px rgba(150, 20, 28, 0.24);
  transform: translateY(-1px);
}

.download-tip {
  color: #9b8171;
  font-size: 12px;
}

.article-body-section {
  padding-top: 24px;
  border-top: 1px dashed #eadbc5;
}

.html-output {
  color: #4b3932;
  font-family: 'Microsoft YaHei', '微软雅黑', sans-serif;
  font-size: 17px;
  line-height: 1.95;
  word-break: break-word;
}

.html-output :deep(p) {
  margin: 0 0 16px;
  line-height: 1.95;
}

.html-output :deep(h1),
.html-output :deep(h2),
.html-output :deep(h3),
.html-output :deep(h4) {
  margin: 24px 0 14px;
  color: #7c1d20;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-weight: 700;
  line-height: 1.5;
}

.html-output :deep(h1) {
  font-size: 26px;
}

.html-output :deep(h2) {
  font-size: 23px;
}

.html-output :deep(h3) {
  font-size: 20px;
}

.html-output :deep(img) {
  display: block;
  max-width: 100%;
  height: auto;
  margin: 16px auto;
  border-radius: 10px;
}

.html-output :deep(a) {
  color: #b41620;
  text-decoration: underline;
}

.html-output :deep(blockquote) {
  padding: 14px 18px;
  margin: 18px 0;
  color: #7b5c4a;
  background: #fff6e8;
  border-left: 4px solid #d4a34b;
  border-radius: 0 8px 8px 0;
}

.html-output :deep(ul),
.html-output :deep(ol) {
  padding-left: 1.5em;
  margin: 0 0 16px;
}

.html-output :deep(li) {
  margin: 6px 0;
}

.html-output :deep(table) {
  width: 100%;
  max-width: 100%;
  margin: 16px 0;
  border-collapse: collapse;
}

.html-output :deep(th),
.html-output :deep(td) {
  padding: 9px 12px;
  border: 1px solid #eadbc5;
}

.html-output :deep(th) {
  color: #6d2325;
  background: #fff4e2;
}

.html-output :deep(video),
.html-output :deep(iframe) {
  max-width: 100%;
}

.article-author {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 10px;
  padding-top: 20px;
  margin-top: 28px;
  border-top: 1px dashed #eadbc5;
}

.author-avatar {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  color: #fff6e7;
  font-size: 14px;
  font-weight: 600;
  background: linear-gradient(135deg, #c9232d, #960d17);
  border-radius: 50%;
  box-shadow: 0 4px 10px rgba(150, 20, 28, 0.2);
}

.author-text {
  display: flex;
  flex-direction: column;
  line-height: 1.45;
}

.author-text span {
  color: #a38a7c;
  font-size: 12px;
}

.author-text strong {
  color: #5b2b27;
  font-size: 14px;
}

.article-side {
  position: sticky;
  top: 158px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.side-card {
  padding: 20px 22px;
}

.side-title {
  display: flex;
  align-items: center;
  gap: 8px;
  padding-bottom: 13px;
  margin-bottom: 6px;
  color: #6d2325;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 17px;
  font-weight: 700;
  border-bottom: 1px dashed #eadbc5;
}

.side-title::before {
  display: inline-block;
  width: 4px;
  height: 16px;
  content: '';
  background: linear-gradient(180deg, #e0ad57, #b2131c);
  border-radius: 3px;
}

.side-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  padding: 9px 0;
  font-size: 13px;
  border-bottom: 1px dashed #f0e3d1;
}

.side-row:last-child {
  border-bottom: none;
}

.side-row span {
  color: #9a8477;
  flex-shrink: 0;
}

.side-row strong {
  color: #4a302b;
  font-weight: 600;
  text-align: right;
  word-break: break-word;
}

.side-keywords {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  padding-top: 14px;
  margin-top: 6px;
  border-top: 1px dashed #eadbc5;
}

.side-keyword {
  padding: 3px 10px;
  color: #9a5734;
  font-size: 12px;
  background: #fff1df;
  border: 1px solid #f2d8b8;
  border-radius: 999px;
}

.side-tip-card {
  padding: 18px 20px;
  background: linear-gradient(160deg, #fff7ea 0%, #fff0e0 100%);
  border: 1px solid #f0dfc1;
  border-radius: 16px;
}

.side-tip-title {
  margin-bottom: 8px;
  color: #8b4e28;
  font-size: 14px;
  font-weight: 700;
  letter-spacing: 1px;
}

.side-tip-card p {
  margin: 0;
  color: #8a7263;
  font-size: 13px;
  line-height: 1.8;
}

@media (max-width: 1000px) {
  .article-layout {
    grid-template-columns: 1fr;
  }

  .article-side {
    position: static;
  }
}

@media (max-width: 640px) {
  .article-main-card {
    padding: 20px 16px 24px;
  }

  .article-intro {
    padding: 15px 16px;
  }

  .html-output {
    font-size: 16px;
  }

  .download-bar {
    flex-wrap: wrap;
    gap: 8px;
  }
}
</style>
