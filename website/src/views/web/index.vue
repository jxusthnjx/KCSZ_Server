<template>
  <div class="home-page">
    <Header :title="'首页'"></Header>

    <section class="hero-banner">
      <div class="hero-ornament hero-ornament-one"></div>
      <div class="hero-ornament hero-ornament-two"></div>
      <span class="hero-watermark" aria-hidden="true">★</span>
      <div class="home-shell hero-inner">
        <div class="hero-intro">
          <div class="hero-kicker">
            <span class="hero-kicker-line"></span>
            <span>全员育人 · 全程育人 · 全方位育人</span>
            <span class="hero-kicker-line"></span>
          </div>
          <h1 class="hero-title">
            三全育人聚合力<span class="hero-dot">·</span><em>立德树人谱新篇</em>
          </h1>
          <p class="hero-subtitle">
            汇聚优质课程思政素材，贯通课堂教学、校园文化与社会实践，培育担当民族复兴大任的时代新人
          </p>
        </div>
        <Carousel></Carousel>
      </div>
    </section>

    <main class="home-main">
      <div class="movie-banner-wrap">
        <div class="home-shell">
          <a href="/movielist" target="_blank" class="movie-banner" rel="noopener noreferrer">
            <span class="movie-banner-glow"></span>
            <span class="movie-banner-icon">
              <svg viewBox="0 0 24 24" width="38" height="38" fill="none" xmlns="http://www.w3.org/2000/svg">
                <rect x="2" y="4" width="20" height="16" rx="3" fill="rgba(255,255,255,0.12)" stroke="currentColor" stroke-width="1.5"/>
                <polygon points="10,8 10,16 17,12" fill="currentColor"/>
                <line x1="2" y1="8" x2="4" y2="8" stroke="currentColor" stroke-width="1.5"/>
                <line x1="20" y1="8" x2="22" y2="8" stroke="currentColor" stroke-width="1.5"/>
                <line x1="2" y1="16" x2="4" y2="16" stroke="currentColor" stroke-width="1.5"/>
                <line x1="20" y1="16" x2="22" y2="16" stroke="currentColor" stroke-width="1.5"/>
              </svg>
            </span>
            <span class="movie-banner-text">
              <span class="movie-banner-eyebrow">红色光影 · 经典永存</span>
              <span class="movie-banner-title">红色电影</span>
              <span class="movie-banner-sub">弘扬革命精神 · 传承红色文化 · 坚定理想信念</span>
            </span>
            <span class="movie-banner-tags">
              <span>经典影片</span>
              <span>在线观看</span>
            </span>
            <span class="movie-banner-btn">立即观看 <span>→</span></span>
          </a>
        </div>
      </div>

      <Card></Card>

      <section class="featured-section">
        <div class="home-shell">
          <div class="featured-heading">
            <div>
              <div class="heading-kicker">精选专题</div>
              <h2 class="featured-title">理论热点 · 学习专题</h2>
            </div>
            <p class="featured-desc">聚焦时政热点与理论学习，让课程思政有高度、有温度、有深度</p>
          </div>
          <div class="toplist-grid">
            <Toplist v-if="articlekey1" :articlekey="articlekey1" :items="topLists[articlekey1] || []" :loading="topListsLoading" imageurl="1.png"></Toplist>
            <Toplist v-if="articlekey2" :articlekey="articlekey2" :items="topLists[articlekey2] || []" :loading="topListsLoading" imageurl="2.png"></Toplist>
            <Toplist v-if="articlekey3" :articlekey="articlekey3" :items="topLists[articlekey3] || []" :loading="topListsLoading" imageurl="3.png"></Toplist>
            <Toplist v-if="articlekey4" :articlekey="articlekey4" :items="topLists[articlekey4] || []" :loading="topListsLoading" imageurl="4.png"></Toplist>
          </div>
        </div>
      </section>
    </main>

    <Footer></Footer>
  </div>
</template>

<script setup>
defineOptions({
  name: 'IndexPage',
})

import Header from '@/components/web/HeaderMenu.vue'
import Carousel from '@/components/web/Carousel.vue'
import Card from '@/components/web/Card.vue'
import Toplist from '@/components/web/Toplist.vue'
import Footer from '@/components/web/Footer.vue'
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getindexsection } from '@/api/manage_api'
import { getnewslistsbyarticlekeys } from '@/api/news_api'

const articlekey1 = ref(null)
const articlekey2 = ref(null)
const articlekey3 = ref(null)
const articlekey4 = ref(null)
const topLists = reactive({})
const topListsLoading = ref(false)

async function loadHomeData() {
  try {
    const res = await getindexsection()
    if (res.code !== 200) {
      ElMessage.error('获取专题关键词失败:' + res.msg)
      return
    }
    const keys = []
    ;(res.data || []).forEach((item) => {
      let keyRef = null
      if (item.section_name === '1') keyRef = articlekey1
      else if (item.section_name === '2') keyRef = articlekey2
      else if (item.section_name === '3') keyRef = articlekey3
      else if (item.section_name === '4') keyRef = articlekey4
      if (keyRef) {
        keyRef.value = item.section_title
        if (typeof item.section_title === 'string' && item.section_title.trim()) {
          keys.push(item.section_title)
        }
      }
    })
    const uniqueKeys = [...new Set(keys)]
    if (!uniqueKeys.length) return
    topListsLoading.value = true
    const listRes = await getnewslistsbyarticlekeys({ articlekeys: uniqueKeys, limit: 5 })
    if (listRes.code === 200 && listRes.data) {
      uniqueKeys.forEach((key) => {
        const rows = listRes.data[key]
        topLists[key] = Array.isArray(rows) ? rows : rows ? [rows] : []
      })
    } else {
      ElMessage.error('获取专题列表失败:' + (listRes.msg || '请稍后重试'))
    }
  } catch (error) {
    console.error('[home] 加载首页数据失败', error)
  } finally {
    topListsLoading.value = false
  }
}

onMounted(() => {
  loadHomeData()
  document.body.addEventListener('click', handleClick)
})

const a_idx = ref(0)
const words = ref(['富强', '民主', '文明', '和谐', '自由', '平等', '公正', '法治', '爱国', '敬业', '诚信', '友善'])

const handleClick = (e) => {
  const existingSpans = document.querySelectorAll('span[data-click-animation]')
  existingSpans.forEach((span) => span.remove())

  const span = document.createElement('span')
  span.setAttribute('data-click-animation', 'true')
  span.textContent = words.value[a_idx.value]
  a_idx.value = (a_idx.value + 1) % words.value.length

  const x = e.pageX
  const y = e.pageY

  Object.assign(span.style, {
    zIndex: 999999,
    top: `${y - 20}px`,
    left: `${x}px`,
    position: 'absolute',
    fontWeight: 'medium',
    color: '#d49a3a',
    textShadow: '1px 1px 2px rgba(0,0,0,0.22)',
    whiteSpace: 'nowrap',
    fontFamily: '楷体, STKaiti, KaiTi, serif',
  })

  document.body.appendChild(span)

  const animation = span.animate(
    [
      { top: `${y - 20}px`, opacity: 1 },
      { top: `${y - 180}px`, opacity: 0 },
    ],
    {
      duration: 1500,
      easing: 'linear',
    },
  )

  animation.onfinish = () => {
    span.remove()
  }
}

onUnmounted(() => {
  document.body.removeEventListener('click', handleClick)
  document.querySelectorAll('span[data-click-animation]').forEach((span) => span.remove())
})
</script>

<style scoped>
.home-page {
  min-height: 100vh;
  overflow-x: hidden;
  color: #33201e;
  background: #fbf5ef;
}

.home-shell {
  width: min(1220px, calc(100% - 32px));
  margin: 0 auto;
}

.hero-banner {
  position: relative;
  padding: 30px 0 44px;
  overflow: hidden;
  background:
    radial-gradient(760px 380px at 84% -4%, rgba(247, 201, 120, 0.22), transparent 65%),
    radial-gradient(700px 360px at 6% 106%, rgba(255, 120, 100, 0.12), transparent 60%),
    linear-gradient(135deg, #420609 0%, #6e0b12 40%, #981019 75%, #7a0a11 100%);
}

.hero-banner::before {
  position: absolute;
  inset: 0;
  content: '';
  pointer-events: none;
  background-image: radial-gradient(rgba(255, 226, 164, 0.22) 1px, transparent 1.5px);
  background-size: 30px 30px;
  opacity: 0.34;
  mask-image: linear-gradient(to bottom, rgba(0, 0, 0, 0.8), transparent 82%);
}

.hero-ornament {
  position: absolute;
  pointer-events: none;
  border: 1px solid rgba(244, 204, 122, 0.15);
  border-radius: 50%;
}

.hero-ornament-one {
  top: -210px;
  right: -100px;
  width: 480px;
  height: 480px;
}

.hero-ornament-two {
  bottom: -290px;
  left: -160px;
  width: 520px;
  height: 520px;
  border-color: rgba(244, 204, 122, 0.1);
}

.hero-watermark {
  position: absolute;
  top: -30px;
  right: 4%;
  color: rgba(255, 218, 142, 0.065);
  font-family: Georgia, 'Times New Roman', serif;
  font-size: 240px;
  line-height: 1;
  pointer-events: none;
  user-select: none;
}

.hero-inner {
  position: relative;
  z-index: 1;
}

.hero-intro {
  margin-bottom: 26px;
  text-align: center;
}

.hero-kicker {
  display: inline-flex;
  align-items: center;
  gap: 11px;
  padding: 7px 18px;
  color: #f2d69b;
  font-size: 13px;
  font-weight: 500;
  letter-spacing: 2px;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(242, 214, 155, 0.28);
  border-radius: 999px;
  backdrop-filter: blur(4px);
}

.hero-kicker-line {
  width: 26px;
  height: 1px;
  background: linear-gradient(90deg, transparent, #eabf6f);
}

.hero-kicker-line:last-child {
  background: linear-gradient(90deg, #eabf6f, transparent);
}

.hero-title {
  margin: 16px 0 12px;
  color: #fff8ec;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: clamp(30px, 3.4vw, 44px);
  font-weight: 800;
  line-height: 1.35;
  letter-spacing: 3px;
  text-shadow: 0 5px 20px rgba(0, 0, 0, 0.24);
}

.hero-title em {
  color: transparent;
  font-style: normal;
  background: linear-gradient(90deg, #f9e7b5 0%, #edc06b 55%, #e6af4e 100%);
  background-clip: text;
  -webkit-background-clip: text;
}

.hero-dot {
  margin: 0 12px;
  color: #ecc57a;
}

.hero-subtitle {
  max-width: 780px;
  margin: 0 auto;
  color: rgba(255, 236, 214, 0.72);
  font-size: 15px;
  line-height: 1.8;
  letter-spacing: 1.2px;
}

.home-main {
  position: relative;
  padding-bottom: 4px;
  background:
    radial-gradient(circle at 8% 30%, rgba(214, 159, 69, 0.07), transparent 24%),
    radial-gradient(circle at 92% 68%, rgba(177, 20, 28, 0.05), transparent 28%),
    #fbf5ef;
}

.movie-banner-wrap {
  position: relative;
  z-index: 5;
  margin-top: 26px;
}

.movie-banner {
  position: relative;
  display: flex;
  align-items: center;
  gap: 20px;
  min-height: 116px;
  padding: 22px 30px;
  overflow: hidden;
  color: #fff;
  text-decoration: none;
  background: linear-gradient(115deg, #b3131c 0%, #8a0b13 48%, #5d070c 100%);
  border: 1px solid rgba(245, 203, 120, 0.45);
  border-radius: 20px;
  box-shadow: 0 18px 40px rgba(95, 6, 12, 0.3);
  transition: transform 0.25s ease, box-shadow 0.25s ease;
}

.movie-banner:hover {
  box-shadow: 0 24px 50px rgba(95, 6, 12, 0.38);
  transform: translateY(-3px);
}

.movie-banner::before {
  position: absolute;
  right: 28%;
  bottom: -80px;
  width: 230px;
  height: 230px;
  content: '';
  border: 1px solid rgba(245, 203, 120, 0.15);
  border-radius: 50%;
}

.movie-banner::after {
  position: absolute;
  right: 20%;
  bottom: -110px;
  width: 290px;
  height: 290px;
  content: '';
  border: 1px solid rgba(245, 203, 120, 0.08);
  border-radius: 50%;
}

.movie-banner-glow {
  position: absolute;
  top: -130px;
  right: 5%;
  width: 380px;
  height: 380px;
  pointer-events: none;
  background: radial-gradient(circle, rgba(247, 201, 120, 0.22), transparent 66%);
  border-radius: 50%;
}

.movie-banner-icon {
  position: relative;
  z-index: 1;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 64px;
  height: 64px;
  color: #ffe1a0;
  background: linear-gradient(135deg, rgba(255, 226, 160, 0.2), rgba(255, 255, 255, 0.05));
  border: 1px solid rgba(255, 225, 160, 0.55);
  border-radius: 18px;
  box-shadow: inset 0 0 18px rgba(255, 214, 128, 0.12);
  flex-shrink: 0;
}

.movie-banner-text {
  position: relative;
  z-index: 1;
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: 3px;
  min-width: 0;
}

.movie-banner-eyebrow {
  color: #f2cb7e;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 3px;
}

.movie-banner-title {
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 28px;
  font-weight: 800;
  letter-spacing: 5px;
}

.movie-banner-sub {
  color: rgba(255, 236, 213, 0.72);
  font-size: 13px;
  letter-spacing: 1.2px;
}

.movie-banner-tags {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 8px;
  padding-left: 20px;
  border-left: 1px solid rgba(245, 211, 143, 0.25);
}

.movie-banner-tags span {
  padding: 5px 12px;
  color: #f5d99f;
  font-size: 12px;
  white-space: nowrap;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(245, 211, 143, 0.22);
  border-radius: 999px;
}

.movie-banner-btn {
  position: relative;
  z-index: 1;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 11px 24px;
  color: #5d090f;
  font-size: 14px;
  font-weight: 700;
  letter-spacing: 1px;
  white-space: nowrap;
  background: linear-gradient(135deg, #f8dc9e 0%, #e3b25a 100%);
  border-radius: 999px;
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.18);
  flex-shrink: 0;
}

.movie-banner-btn span {
  transition: transform 0.2s ease;
}

.movie-banner:hover .movie-banner-btn span {
  transform: translateX(3px);
}

.featured-section {
  padding: 46px 0 18px;
}

.featured-heading {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 24px;
}

.heading-kicker {
  margin-bottom: 7px;
  color: #b08748;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 3px;
}

.featured-title {
  margin: 0;
  color: #5b1516;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 27px;
  font-weight: 800;
  letter-spacing: 3px;
}

.featured-desc {
  margin: 0 0 4px;
  color: #9a7e70;
  font-size: 14px;
  letter-spacing: 0.5px;
}

.toplist-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px 20px;
  align-items: stretch;
}

@media (max-width: 1100px) {
  .movie-banner-tags {
    display: none;
  }
}

@media (max-width: 900px) {
  .hero-banner {
    padding-bottom: 38px;
  }

  .featured-heading {
    align-items: flex-start;
    flex-direction: column;
    gap: 8px;
  }

  .toplist-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 680px) {
  .hero-banner {
    padding: 24px 0 32px;
  }

  .hero-watermark {
    display: none;
  }

  .hero-kicker {
    padding: 6px 12px;
    font-size: 11px;
    letter-spacing: 1px;
  }

  .hero-kicker-line {
    display: none;
  }

  .hero-title {
    margin-top: 13px;
    font-size: 28px;
    letter-spacing: 1.5px;
  }

  .hero-dot {
    margin: 0 6px;
  }

  .hero-subtitle {
    padding: 0 6px;
    font-size: 13px;
    letter-spacing: 0.5px;
  }

  .movie-banner-wrap {
    margin-top: 20px;
  }

  .movie-banner {
    flex-wrap: wrap;
    gap: 14px;
    padding: 20px;
  }

  .movie-banner-icon {
    width: 54px;
    height: 54px;
    border-radius: 15px;
  }

  .movie-banner-title {
    font-size: 23px;
    letter-spacing: 3px;
  }

  .movie-banner-sub {
    font-size: 12px;
  }

  .movie-banner-btn {
    width: 100%;
    justify-content: center;
    padding: 10px 18px;
  }

  .featured-section {
    padding-top: 34px;
  }

  .featured-title {
    font-size: 23px;
  }
}
</style>
