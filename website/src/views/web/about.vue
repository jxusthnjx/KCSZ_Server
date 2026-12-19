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
            让思政元素融入课程、融入课堂、融入成长，让每一次学习都成为润物无声的育人过程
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
            <div class="stat-content">
              <countup class="stat-number" :end="totalcount" />
              <div class="stat-label">素材总数</div>
            </div>
          </div>
          <div class="about-stat-card">
            <div class="stat-icon"><el-icon><VideoCameraFilled /></el-icon></div>
            <div class="stat-content">
              <countup class="stat-number" :end="video_count" />
              <div class="stat-label">视频总数</div>
            </div>
          </div>
          <div class="about-stat-card">
            <div class="stat-icon"><el-icon><View /></el-icon></div>
            <div class="stat-content">
              <countup class="stat-number" :end="view_count" />
              <div class="stat-label">访问量</div>
            </div>
          </div>
          <div class="about-stat-card">
            <div class="stat-icon"><el-icon><Timer /></el-icon></div>
            <div class="stat-content">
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
                <p>汇聚思政资源 · 服务教学成长</p>
              </div>
            </div>
            <div class="about-text">
              <p>
                广东省岭南工商第一技师学院课程思政素材库，是面向全院师生建设的思政教育资源平台。平台汇聚国家意识、职业素养、人文素养、技术思想、工匠精神、创新创业等主题的图文、视频与红色电影资源，支持分类浏览、专题学习和站内检索，让优质思政素材随手可得。
              </p>
              <p>
                平台坚持“立德树人”根本任务，围绕“三全育人”理念，鼓励师生通过在线投稿共建共享。所有投稿均经过系部初审、思政教学部复审、党办终审三级把关后发布，力求把思政元素自然融入专业课程、课堂教学与校园文化，为培养德才兼备的高素质技术技能人才提供持续、鲜活的内容支撑。
              </p>
            </div>
            <div class="about-values" aria-label="网站理念">
              <span>立德树人</span>
              <span>三全育人</span>
              <span>共建共享</span>
              <span>数字赋能</span>
            </div>
            <div class="about-info-grid">
              <div class="info-tile">
                <span class="info-label">指导部门</span>
                <strong>学院党委 · 思想政治课教学部<br />各二级学院</strong>
              </div>
              <div class="info-tile">
                <span class="info-label">内容支持</span>
                <strong>各院系师生投稿，经三级审核发布</strong>
              </div>
              <div class="info-tile">
                <span class="info-label">内容方向</span>
                <strong>思想引领 · 专业融合 · 文化浸润 · 实践育人</strong>
              </div>
              <div class="info-tile">
                <span class="info-label">上线时间</span>
                <strong>2025 年 6 月 18 日正式运行</strong>
              </div>
            </div>
          </section>

          <section class="pub-card about-card opensource-card">
            <div class="about-card-head">
              <span class="head-icon"><el-icon><Monitor /></el-icon></span>
              <div>
                <h2>开源声明</h2>
                <p>开放源码 · 教学相长</p>
              </div>
            </div>
            <p class="opensource-lead">
              本项目是一个前后端分离的全栈教学实践项目：前端基于 Vue 3、Vite 与 Element Plus，后端基于 Python、Flask 与 PostgreSQL 17。开放完整源码，希望为同学们学习网站开发、数据库应用和团队协作提供一份真实可用的案例。
            </p>
            <div class="tech-tags" aria-label="项目技术栈">
              <span>Vue 3</span>
              <span>Flask</span>
              <span>PostgreSQL</span>
              <span>Vite</span>
              <span>Element Plus</span>
            </div>
            <a
              class="repo-link"
              href="https://github.com/jxusthnjx/KCSZ_Server"
              target="_blank"
              rel="noopener noreferrer"
              aria-label="前往 GitHub 查看课程思政素材库完整源码"
            >
              <span class="repo-mark" aria-hidden="true">GH</span>
              <span class="repo-info">
                <span class="repo-eyebrow">OPEN SOURCE · GITHUB</span>
                <strong>KCSZ_Server</strong>
                <span class="repo-desc">课程思政素材库完整源码 · Vue 3 + Flask</span>
                <span class="repo-address">github.com/jxusthnjx/KCSZ_Server</span>
              </span>
              <span class="repo-action">查看源码 <span aria-hidden="true">↗</span></span>
            </a>
            <div class="license-note">
              <div class="license-head">
                <span class="license-badge">MIT</span>
                <strong>开源许可证</strong>
              </div>
              <p>
                源代码采用 MIT License 开放，欢迎学习、使用、修改与二次开发。再分发时请保留版权和许可声明，注明原作者为“广东省岭南工商第一技师学院”。课程素材、图片、视频等非代码资源不随许可证授权，其版权归原作者及学校所有。
              </p>
            </div>
            <div class="opensource-footer">
              <span class="footer-spark" aria-hidden="true">✦</span>
              <span>教育的本质，是一棵树摇动另一棵树，一朵云推动另一朵云。愿这份开放与分享，连接更多热爱教学的同行者。</span>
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

const targetDate = new Date('2025-06-18T00:00:00')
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
</script>

<style scoped>
.about-content {
  padding-top: 28px;
  padding-bottom: 48px;
}

.about-hero .pub-hero__desc {
  max-width: 760px;
}

.about-stats {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.about-stat-card {
  position: relative;
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 21px 22px;
  overflow: hidden;
  background: linear-gradient(145deg, #fffefb 0%, #fff9f2 100%);
  border: 1px solid #f0e2cf;
  border-radius: 16px;
  box-shadow: 0 4px 16px rgba(100, 30, 20, 0.045);
  transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
}

.about-stat-card::after {
  position: absolute;
  right: -28px;
  bottom: -42px;
  width: 116px;
  height: 116px;
  content: '';
  background: radial-gradient(circle, rgba(221, 176, 95, 0.16) 0%, rgba(221, 176, 95, 0) 70%);
  pointer-events: none;
}

.about-stat-card:hover {
  border-color: #e8cfab;
  box-shadow: 0 12px 26px rgba(130, 25, 25, 0.09);
  transform: translateY(-4px);
}

.stat-icon {
  position: relative;
  z-index: 1;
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

.stat-content {
  position: relative;
  z-index: 1;
  min-width: 0;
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
  white-space: nowrap;
}

.stat-label {
  color: #9a8477;
  font-size: 13px;
  letter-spacing: 1px;
}

.about-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.08fr) minmax(0, 0.92fr);
  gap: 24px;
  align-items: stretch;
}

.about-card {
  position: relative;
  display: flex;
  flex-direction: column;
  padding: 30px 32px;
  overflow: hidden;
  background: linear-gradient(160deg, #fffefb 0%, #fffaf4 100%);
  border: 1px solid #f0e2cf;
  border-radius: 18px;
  box-shadow: 0 8px 24px rgba(100, 30, 20, 0.05);
}

.about-card::before {
  position: absolute;
  top: 0;
  right: 0;
  left: 0;
  height: 3px;
  content: '';
  background: linear-gradient(90deg, #c6202b 0%, #e4b45e 55%, #f2d79c 100%);
  opacity: 0.78;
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

.about-text p:last-child {
  margin-bottom: 0;
}

.about-values {
  position: relative;
  z-index: 1;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 19px;
}

.about-values span {
  padding: 6px 12px;
  color: #92462f;
  font-size: 12.5px;
  font-weight: 600;
  letter-spacing: 0.5px;
  background: #fff4e4;
  border: 1px solid #f0d6b0;
  border-radius: 999px;
}

.about-info-grid {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-top: 20px;
}

.info-tile {
  display: flex;
  flex-direction: column;
  gap: 5px;
  padding: 14px 16px;
  background: #fff8ee;
  border: 1px solid #f2e4cf;
  border-radius: 12px;
  transition: border-color 0.2s ease, background-color 0.2s ease;
}

.info-tile:hover {
  background: #fff5e7;
  border-color: #e9d2ad;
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
  text-wrap: balance;
}

.opensource-lead {
  position: relative;
  z-index: 1;
  margin: 0 0 16px;
  color: #5e4a42;
  font-size: 15px;
  line-height: 1.9;
  text-align: justify;
}

.tech-tags {
  position: relative;
  z-index: 1;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 18px;
}

.tech-tags span {
  padding: 5px 10px;
  color: #786052;
  font-size: 12px;
  font-weight: 600;
  background: #f8f3ec;
  border: 1px solid #eadfd0;
  border-radius: 8px;
}

.repo-link {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 18px;
  overflow: hidden;
  color: #fff;
  text-decoration: none;
  background: linear-gradient(135deg, #8e1119 0%, #b11a22 52%, #7d0d14 100%);
  border: 1px solid rgba(112, 10, 16, 0.45);
  border-radius: 16px;
  box-shadow: 0 12px 26px rgba(116, 16, 20, 0.2);
  transition: transform 0.25s ease, box-shadow 0.25s ease;
}

.repo-link::before {
  position: absolute;
  top: -80px;
  right: -60px;
  width: 210px;
  height: 210px;
  content: '';
  background: radial-gradient(circle, rgba(247, 205, 126, 0.22) 0%, rgba(247, 205, 126, 0) 68%);
  pointer-events: none;
}

.repo-link:hover {
  box-shadow: 0 16px 32px rgba(116, 16, 20, 0.28);
  transform: translateY(-3px);
}

.repo-mark {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 52px;
  height: 52px;
  color: #6c1a12;
  font-family: Georgia, 'Times New Roman', serif;
  font-size: 20px;
  font-weight: 800;
  letter-spacing: 1px;
  background: linear-gradient(135deg, #f5d993, #dca64a);
  border: 1px solid rgba(255, 245, 212, 0.55);
  border-radius: 14px;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.45);
  flex-shrink: 0;
}

.repo-info {
  position: relative;
  z-index: 1;
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.repo-eyebrow {
  margin-bottom: 3px;
  color: #f3d58f;
  font-size: 10.5px;
  font-weight: 700;
  letter-spacing: 1.6px;
}

.repo-info strong {
  color: #fffaf0;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 22px;
  line-height: 1.25;
  letter-spacing: 0.3px;
}

.repo-desc {
  color: rgba(255, 247, 228, 0.8);
  font-size: 12.5px;
}

.repo-address {
  margin-top: 6px;
  color: rgba(255, 247, 228, 0.58);
  font-size: 11.5px;
  letter-spacing: 0.2px;
  word-break: break-all;
}

.repo-action {
  position: relative;
  z-index: 1;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 8px 12px;
  color: #fff3d3;
  font-size: 12.5px;
  font-weight: 600;
  white-space: nowrap;
  background: rgba(255, 255, 255, 0.12);
  border: 1px solid rgba(255, 238, 190, 0.32);
  border-radius: 999px;
  flex-shrink: 0;
  transition: color 0.2s ease, background-color 0.2s ease;
}

.repo-link:hover .repo-action {
  color: #74151a;
  background: #f1cc80;
}

.license-note {
  position: relative;
  z-index: 1;
  padding: 15px 16px;
  margin-top: 16px;
  background: #fff8ec;
  border: 1px solid #f0e1c8;
  border-radius: 14px;
}

.license-head {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 7px;
}

.license-badge {
  display: inline-flex;
  padding: 3px 9px;
  color: #ffe6ad;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.6px;
  background: #7c1d20;
  border-radius: 6px;
}

.license-head strong {
  color: #6d3d31;
  font-size: 13.5px;
}

.license-note p {
  margin: 0;
  color: #7a6254;
  font-size: 12.7px;
  line-height: 1.8;
  text-align: justify;
}

.opensource-footer {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding-top: 14px;
  margin-top: 16px;
  color: #8d6b56;
  font-size: 12.5px;
  line-height: 1.75;
  border-top: 1px dashed #eadbc5;
}

.footer-spark {
  color: #d3a04a;
  font-size: 13px;
  line-height: 1.8;
}

@media (max-width: 1100px) {
  .about-stat-card {
    padding: 19px 18px;
    gap: 12px;
  }

  .stat-number {
    font-size: 27px;
  }

  .stat-time {
    font-size: 17px;
  }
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

  .stat-number {
    font-size: 30px;
  }

  .stat-time {
    font-size: 20px;
  }
}

@media (max-width: 640px) {
  .about-content {
    padding-top: 20px;
    padding-bottom: 36px;
  }

  .about-stats {
    grid-template-columns: 1fr;
    gap: 12px;
    margin-bottom: 18px;
  }

  .about-stat-card {
    padding: 16px 18px;
  }

  .stat-icon {
    width: 42px;
    height: 42px;
    font-size: 21px;
  }

  .stat-number {
    font-size: 26px;
  }

  .stat-time {
    font-size: 18px;
  }

  .about-grid {
    gap: 16px;
  }

  .about-card {
    padding: 22px 18px 24px;
  }

  .about-card-head h2 {
    font-size: 21px;
  }

  .about-info-grid {
    grid-template-columns: 1fr;
  }

  .repo-link {
    gap: 12px;
    padding: 16px 15px;
  }

  .repo-mark {
    width: 46px;
    height: 46px;
    font-size: 18px;
  }

  .repo-info strong {
    font-size: 20px;
  }

}

@media (max-width: 480px) {
  .repo-link {
    flex-wrap: wrap;
  }

  .repo-info {
    flex-basis: calc(100% - 60px);
  }

  .repo-action {
    justify-content: center;
    width: 100%;
    margin-top: 2px;
  }
}
</style>
