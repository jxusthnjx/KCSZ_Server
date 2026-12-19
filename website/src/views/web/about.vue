<template>
  <div class="pub-page about-page">
    <Header :title="'关于网站'"></Header>

    <section class="pub-hero about-hero">
      <span class="pub-hero__watermark" aria-hidden="true">★</span>
      <div class="pub-shell pub-hero__inner">
        <div class="pub-hero__main">
          <div class="pub-hero__eyebrow">立德树人 · 三全育人</div>
          <h1 class="pub-hero__title">关于网站</h1>
          <p class="pub-hero__desc">
            汇聚优质课程思政资源，服务师生教学与学习，让思政教育润物无声、育人有形
          </p>
        </div>
        <div class="pub-hero__badge">课程思政素材库</div>
      </div>
    </section>

    <main class="pub-content about-content">
      <div class="pub-shell">
        <div class="about-stats">
          <div class="about-stat-card">
            <div class="stat-icon"><el-icon><Collection /></el-icon></div>
            <div>
              <countup class="stat-number" :end="totalcount" />
              <div class="stat-label">素材总数</div>
            </div>
          </div>
          <div class="about-stat-card">
            <div class="stat-icon"><el-icon><VideoCameraFilled /></el-icon></div>
            <div>
              <countup class="stat-number" :end="video_count" />
              <div class="stat-label">视频总数</div>
            </div>
          </div>
          <div class="about-stat-card">
            <div class="stat-icon"><el-icon><View /></el-icon></div>
            <div>
              <countup class="stat-number" :end="view_count" />
              <div class="stat-label">访问量</div>
            </div>
          </div>
          <div class="about-stat-card">
            <div class="stat-icon"><el-icon><Timer /></el-icon></div>
            <div>
              <span class="stat-number stat-time" ref="countupRef">0 天 00:00:00</span>
              <div class="stat-label">网站运行</div>
            </div>
          </div>
        </div>

        <div class="about-grid">
          <section class="pub-card about-card intro-card">
            <div class="about-card-head">
              <span class="head-icon"><el-icon><Reading /></el-icon></span>
              <div>
                <h2>网站简介</h2>
                <p>综合性思政教育平台</p>
              </div>
            </div>
            <div class="about-text">
              <p>
                广东省岭南工商第一技师学院思政素材库是一个综合性思政教育平台，旨在系统整合与提供涵盖国家意识、职业素养、人文素养、技术思想、工匠精神、创新创业等关键领域的思政教育资源。
              </p>
              <p>
                它不仅作为丰富的素材库服务于师生教学与学习，更通过“在线投稿”功能鼓励师生共建共享，持续扩充内容。网站承载着学院“立德树人，三全育人”的核心教育理念，致力于通过全方位、全过程的育人方式，提升学生的思想政治素质和综合素养，培养德才兼备的高素质技术技能人才。
              </p>
            </div>
            <div class="about-info-grid">
              <div class="info-tile">
                <span class="info-label">指导部门</span>
                <strong>学院党委 / 思想政治课教学部 / 各二级学院</strong>
              </div>
              <div class="info-tile">
                <span class="info-label">内容支持</span>
                <strong>各院系师生投稿，经三级审核发布</strong>
              </div>
              <div class="info-tile">
                <span class="info-label">发布规范</span>
                <strong>注明来源，遵循知识共享规范</strong>
              </div>
              <div class="info-tile">
                <span class="info-label">上线时间</span>
                <strong>2025 年 6 月 19 日正式运行</strong>
              </div>
            </div>
          </section>

          <section class="pub-card about-card opensource-card">
            <div class="about-card-head">
              <span class="head-icon"><el-icon><Monitor /></el-icon></span>
              <div>
                <h2>开源声明</h2>
                <p>开放源码，共同学习</p>
              </div>
            </div>
            <p class="opensource-lead">
              本网站采用前后端分离技术，提供 RESTful 风格接口，后端使用 Python 语言、Flask 框架；前端使用 Vue3 框架、Element Plus 组件库；数据库使用 PostgreSQL 17。为方便学生学习网站开发，现开放所有源码。
            </p>
            <div class="opensource-links">
              <a :href="baseUrl + '/apidocs'" target="_blank" rel="noopener" class="source-link">
                <span class="source-icon is-red">API</span>
                <span class="source-text">
                  <strong>API 开放平台</strong>
                  <span>查看接口文档与在线调试</span>
                </span>
                <span class="source-arrow">↗</span>
              </a>
              <a
                href="https://gitee.com/jxusthnjx/lngs_flaskapi"
                target="_blank"
                rel="noopener"
                class="source-link"
              >
                <span class="source-icon is-gold">后端</span>
                <span class="source-text">
                  <strong>后端源代码</strong>
                  <span>lngs_flaskapi · Python / Flask</span>
                </span>
                <span class="source-arrow">↗</span>
              </a>
              <a
                href="https://gitee.com/jxusthnjx/lngs_website"
                target="_blank"
                rel="noopener"
                class="source-link"
              >
                <span class="source-icon is-red">前端</span>
                <span class="source-text">
                  <strong>前端源代码</strong>
                  <span>lngs_website · Vue3 / Element Plus</span>
                </span>
                <span class="source-arrow">↗</span>
              </a>
              <a
                href="https://gitee.com/jxusthnjx/lngs_flaskapi/blob/master/sql.sql"
                target="_blank"
                rel="noopener"
                class="source-link"
              >
                <span class="source-icon is-gold">数据</span>
                <span class="source-text">
                  <strong>数据库源代码</strong>
                  <span>sql.sql · PostgreSQL</span>
                </span>
                <span class="source-arrow">↗</span>
              </a>
            </div>
            <div class="opensource-footer">
              访问
              <a :href="docsUrl + '/#/tutorial/'" target="_blank" rel="noopener">文档手册</a>
              学习如何二次开发，前往
              <a href="https://gitee.com/jxusthnjx/discussions" target="_blank" rel="noopener">Gitee</a>
              提交 issue 获得帮助。
            </div>
          </section>
        </div>
      </div>
    </main>

    <Footer></Footer>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import {
  Collection,
  Monitor,
  Reading,
  Timer,
  VideoCameraFilled,
  View,
} from '@element-plus/icons-vue'
import Header from '@/components/web/HeaderMenu.vue'
import { getallcount, getvideo_count, get_view_count } from '@/api/count_api'
import countup from '@/components/admin/countup.vue'
import Footer from '@/components/web/Footer.vue'

const totalcount = ref(0)
const video_count = ref(0)
const view_count = ref(0)
const baseUrl = import.meta.env.VITE_API_BASE_URL
const docsUrl = import.meta.env.VITE_DOCS_URL

onMounted(() => {
  getallcount().then((res) => {
    totalcount.value = res.data.count
  })
  getvideo_count().then((res) => {
    video_count.value = res.data.count
  })
  get_view_count().then((res) => {
    view_count.value = res.data.count
  })

  updateTimer()
  timer = setInterval(updateTimer, 1000)
})

onUnmounted(() => {
  clearInterval(timer)
})

const targetDate = new Date('2025-06-19T00:00:00')
const countupRef = ref(null)
let timer

const getFormattedTime = () => {
  const now = new Date()
  const diff = now - targetDate
  if (diff < 0) return '0 天 00:00:00'
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60))
  const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60))
  const seconds = Math.floor((diff % (1000 * 60)) / 1000)
  return `${days} 天 ${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
}

const updateTimer = () => {
  if (!countupRef.value) return
  countupRef.value.textContent = getFormattedTime()
}
</script>

<style scoped>
.about-content {
  padding-top: 28px;
}

.about-stats {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 20px;
}

.about-stat-card {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 21px 22px;
  background: linear-gradient(180deg, #fffefb 0%, #fffaf5 100%);
  border: 1px solid #f0e2cf;
  border-radius: 16px;
  box-shadow: 0 4px 16px rgba(100, 30, 20, 0.045);
  transition: transform 0.25s ease, box-shadow 0.25s ease;
}

.about-stat-card:hover {
  box-shadow: 0 10px 24px rgba(130, 25, 25, 0.09);
  transform: translateY(-3px);
}

.stat-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 48px;
  height: 48px;
  color: #fff6e7;
  font-size: 24px;
  background: linear-gradient(135deg, #c9232d, #8f0d16);
  border-radius: 13px;
  box-shadow: 0 6px 14px rgba(150, 20, 28, 0.2);
  flex-shrink: 0;
}

.about-stat-card:nth-child(even) .stat-icon {
  background: linear-gradient(135deg, #ddb05f, #bd842f);
  box-shadow: 0 6px 14px rgba(189, 132, 47, 0.22);
}

.stat-number {
  display: block;
  margin-bottom: 3px;
  color: #7c1d20;
  font-family: Georgia, 'Times New Roman', serif;
  font-size: 30px;
  font-weight: 700;
  line-height: 1.15;
}

.stat-time {
  font-size: 20px;
  line-height: 1.72;
}

.stat-label {
  color: #9a8477;
  font-size: 13px;
  letter-spacing: 1px;
}

.about-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.85fr);
  gap: 20px;
  align-items: start;
}

.about-card {
  position: relative;
  padding: 28px 30px;
  overflow: hidden;
}

.about-card::after {
  position: absolute;
  right: 10px;
  bottom: -36px;
  content: '★';
  color: rgba(185, 35, 35, 0.03);
  font-family: Georgia, serif;
  font-size: 150px;
  line-height: 1;
  pointer-events: none;
}

.about-card-head {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 13px;
  padding-bottom: 16px;
  margin-bottom: 18px;
  border-bottom: 1px dashed #eadbc5;
}

.head-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 44px;
  color: #b41620;
  font-size: 22px;
  background: #fff1df;
  border: 1px solid #f2d8b8;
  border-radius: 12px;
  flex-shrink: 0;
}

.about-card-head h2 {
  margin: 0 0 3px;
  color: #7c1d20;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 23px;
  font-weight: 800;
  letter-spacing: 1px;
}

.about-card-head p {
  margin: 0;
  color: #a38a7c;
  font-size: 12.5px;
  letter-spacing: 0.5px;
}

.about-text {
  position: relative;
  z-index: 1;
}

.about-text p {
  margin: 0 0 14px;
  color: #5e4a42;
  font-size: 15.5px;
  line-height: 1.95;
  text-align: justify;
}

.about-info-grid {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-top: 22px;
}

.info-tile {
  display: flex;
  flex-direction: column;
  gap: 5px;
  padding: 14px 16px;
  background: #fff8ee;
  border: 1px solid #f2e4cf;
  border-radius: 12px;
}

.info-label {
  color: #b08748;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 1px;
}

.info-tile strong {
  color: #5a3730;
  font-size: 14px;
  font-weight: 600;
  line-height: 1.65;
}

.opensource-lead {
  position: relative;
  z-index: 1;
  margin: 0 0 18px;
  color: #5e4a42;
  font-size: 15px;
  line-height: 1.9;
  text-align: justify;
}

.opensource-links {
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.source-link {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 14px;
  color: inherit;
  text-decoration: none;
  background: #fffaf4;
  border: 1px solid #f0e2cf;
  border-radius: 12px;
  transition: border-color 0.2s, box-shadow 0.2s, transform 0.2s;
}

.source-link:hover {
  border-color: #e4bd7a;
  box-shadow: 0 6px 16px rgba(130, 25, 25, 0.07);
  transform: translateX(3px);
}

.source-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 42px;
  height: 42px;
  color: #fff6e7;
  font-size: 12px;
  font-weight: 700;
  border-radius: 10px;
  flex-shrink: 0;
}

.source-icon.is-red {
  background: linear-gradient(135deg, #c9232d, #8f0d16);
}

.source-icon.is-gold {
  background: linear-gradient(135deg, #ddb05f, #bd842f);
}

.source-text {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.source-text strong {
  color: #4b2d28;
  font-size: 14.5px;
  font-weight: 700;
}

.source-text span {
  overflow: hidden;
  color: #a08878;
  font-size: 12px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.source-arrow {
  color: #c6a16a;
  font-size: 17px;
  transition: color 0.2s, transform 0.2s;
}

.source-link:hover .source-arrow {
  color: #b41620;
  transform: translate(2px, -2px);
}

.opensource-footer {
  position: relative;
  z-index: 1;
  padding-top: 16px;
  margin-top: 18px;
  color: #7c6558;
  font-size: 13.5px;
  line-height: 1.9;
  border-top: 1px dashed #eadbc5;
}

.opensource-footer a {
  color: #b41620;
  font-weight: 600;
  text-decoration: underline;
}

@media (max-width: 1000px) {
  .about-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 900px) {
  .about-stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 640px) {
  .about-stat-card {
    padding: 16px 14px;
    gap: 10px;
  }

  .stat-icon {
    width: 40px;
    height: 40px;
    font-size: 20px;
  }

  .stat-number {
    font-size: 24px;
  }

  .stat-time {
    font-size: 15px;
  }

  .about-card {
    padding: 20px 18px;
  }

  .about-info-grid {
    grid-template-columns: 1fr;
  }
}
</style>
