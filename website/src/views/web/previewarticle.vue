<template>
  <div class="pub-page preview-page">
    <Header :title="data.article.typeone || '投稿预览'"></Header>
    <el-watermark :font="font" :content="['仅作者可见', data.article.author]">
      <section class="pub-hero preview-hero">
        <span class="pub-hero__watermark" aria-hidden="true">★</span>
        <div class="pub-shell">
          <div class="pub-hero__eyebrow">投稿预览 · 仅作者可见</div>
          <h1 class="pub-hero__title preview-title">{{ data.article.title || '投稿预览' }}</h1>
          <div class="preview-meta">
            <span>素材来源：{{ data.article.source || '未填写' }}</span>
            <span>适用专业：{{ data.article.applicablemajors || '不限' }}</span>
            <span>所属院系：{{ data.article.department || '未填写' }}</span>
            <span>预览日期：{{ getCurrentDate() }}</span>
          </div>
        </div>
      </section>
      <main class="pub-content preview-content">
        <div class="pub-shell preview-shell">
          <article class="pub-card preview-card">
            <section v-if="data.article.contentkey" class="preview-intro">
              <div class="preview-section-title">内容介绍</div>
              <p>{{ data.article.contentkey }}</p>
            </section>
            <section v-if="data.hasVideo" class="preview-video-section">
              <div class="preview-section-title">相关视频</div>
              <div class="preview-video-frame">
                <Vue3VideoPlay v-bind="options" />
              </div>
            </section>
            <section class="preview-body-section">
              <div class="preview-section-title">正文内容</div>
              <div class="html-output" v-html="safeContents"></div>
              <div class="preview-author">
                素材上传者：<strong>{{ data.article.author || '未知' }}</strong>
              </div>
            </section>
          </article>
        </div>
      </main>
    </el-watermark>
    <Footer></Footer>
  </div>
</template>

<script setup>
import '@/assets/css/preview-modern.css'
import { computed, reactive, onMounted } from 'vue'
import Footer from '@/components/web/Footer.vue'
import Header from '@/components/web/HeaderMenu.vue'
import { ElWatermark } from 'element-plus'
import Vue3VideoPlay from 'vue3-video-play'
import { sanitizeArticleHtml } from '@/utils/sanitize'
import { predataStore } from '@/stores/predata'

const predata = predataStore()
const baseUrl = import.meta.env.VITE_API_BASE_URL

const font = reactive({
  color: 'rgba(0, 0, 0, .15)',
})

const data = reactive({
  article: {},
  hasVideo: false,
  user: '',
})
const safeContents = computed(() => sanitizeArticleHtml(data.article.contents))

const options = reactive({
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
  ligthOff: false,
  volume: 1,
  control: true,
  controlBtns: ['audioTrack', 'quality', 'speedRate', 'volume', 'setting', 'pip', 'pageFullScreen', 'fullScreen'],
})

onMounted(() => {
  data.article = predata.data || {}
  if (data.article.video_url) {
    options.src = baseUrl + data.article.video_url
    data.hasVideo = true
  }
})

function getCurrentDate() {
  const now = new Date()
  const year = now.getFullYear()
  const month = String(now.getMonth() + 1).padStart(2, '0')
  const day = String(now.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}
</script>
