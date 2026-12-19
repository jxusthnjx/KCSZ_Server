<template>
  <header class="site-header">
    <div class="header-backdrop"></div>
    <div class="header-main home-shell">
      <a href="/" class="brand" aria-label="返回首页">
        <img class="brand-logo" src="@/assets/images/index/logo.png" alt="广东省岭南工商第一技师学院" />
      </a>
      <div class="header-slogan">
        <span class="slogan-star">★</span>
        <span>三全育人 · 立德树人</span>
      </div>
    </div>
    <nav class="header-nav">
      <div class="home-shell nav-inner">
        <ul class="nav-menu">
          <li :class="{ active: title === '首页' }"><a href="/">首页</a></li>
          <li :class="{ active: title === '国家意识' }">
            <a href="/newslist?title=国家意识&newstype=typeone" target="_blank" rel="noopener noreferrer">国家意识</a>
          </li>
          <li :class="{ active: title === '职业素养' }">
            <a href="/newslist?title=职业素养&newstype=typeone" target="_blank" rel="noopener noreferrer">职业素养</a>
          </li>
          <li :class="{ active: title === '人文素养' }">
            <a href="/newslist?title=人文素养&newstype=typeone" target="_blank" rel="noopener noreferrer">人文素养</a>
          </li>
          <li :class="{ active: title === '技术思想' }">
            <a href="/newslist?title=技术思想&newstype=typeone" target="_blank" rel="noopener noreferrer">技术思想</a>
          </li>
          <li :class="{ active: title === '工匠精神' }">
            <a href="/newslist?title=工匠精神&newstype=typeone" target="_blank" rel="noopener noreferrer">工匠精神</a>
          </li>
          <li :class="{ active: title === '创新创业' }">
            <a href="/newslist?title=创新创业&newstype=typeone" target="_blank" rel="noopener noreferrer">创新创业</a>
          </li>
          <li :class="{ active: title === '在线投稿' }">
            <a
              href="/add_news"
              target="_blank"
              @mouseenter="refreshSubmissionStatus"
              @click="handleSubmissionClick"
             rel="noopener noreferrer">
              在线投稿
            </a>
          </li>
          <li class="search-item">
            <div class="search-box" @mouseenter="showSearchInput" @mouseleave="handleMouseLeave">
              <a v-show="!isSearchVisible" class="search-trigger">
                <el-icon><Search /></el-icon>
                <span>站内搜索</span>
              </a>
              <div class="search-input" v-show="isSearchVisible">
                <el-input
                  v-model="searchInput"
                  placeholder="按回车搜索..."
                  @keyup.enter="doSearch"
                  @focus="handleFocus"
                  @blur="handleBlur"
                >
                  <template #prefix>
                    <el-icon><Search /></el-icon>
                  </template>
                </el-input>
              </div>
            </div>
          </li>
        </ul>
      </div>
    </nav>
  </header>
</template>

<script setup>
import { Search } from '@element-plus/icons-vue'
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { fetchSubmissionStatus } from '@/utils/submissionStatus'

const router = useRouter()

const searchInput = ref('')
const isSearchVisible = ref(false)
const isFocused = ref(false)
const submissionEnabled = ref(null)

async function refreshSubmissionStatus(force = false) {
  submissionEnabled.value = await fetchSubmissionStatus({ force })
  return submissionEnabled.value
}

async function handleSubmissionClick(event) {
  // 已确认开放时沿用链接自身的新窗口打开行为，避免异步打开被浏览器拦截
  if (submissionEnabled.value === true) return
  event.preventDefault()
  const enabled = await refreshSubmissionStatus(true)
  if (enabled) {
    const newWindow = window.open('/add_news', '_blank')
    if (!newWindow) window.location.href = '/add_news'
    return
  }
  ElMessageBox.alert('功能暂时关闭，需要联系思政部门！', '提示', {
    confirmButtonText: '知道了',
    type: 'warning',
    center: true,
  })
}

onMounted(() => {
  refreshSubmissionStatus()
})

function showSearchInput() {
  isSearchVisible.value = true
}

function handleMouseLeave() {
  if (!isFocused.value) {
    isSearchVisible.value = false
  }
}

function handleFocus() {
  isFocused.value = true
  isSearchVisible.value = true
}

function handleBlur() {
  isFocused.value = false
  isSearchVisible.value = false
}

function doSearch() {
  if (!searchInput.value || searchInput.value.trim() === '') {
    return
  }
  if (router.currentRoute.value.path === '/searchresult') {
    router.replace({
      path: '/searchresult',
      query: { searchInput: searchInput.value },
    })
  } else {
    router.push({
      path: '/searchresult',
      query: { searchInput: searchInput.value },
    })
  }
}

defineProps({
  title: {
    type: String,
    required: false,
    default: '首页',
  },
})
</script>

<style scoped>
.home-shell {
  width: min(1220px, calc(100% - 32px));
  margin: 0 auto;
}

.site-header {
  position: sticky;
  top: 0;
  z-index: 1000;
  overflow: visible;
  background:
    radial-gradient(720px 240px at 88% -30%, rgba(255, 213, 128, 0.2), transparent 65%),
    linear-gradient(120deg, #4a060a 0%, #740b12 36%, #a10f18 72%, #8b0b13 100%);
  box-shadow: 0 12px 30px rgba(72, 5, 10, 0.28);
}

.site-header::before {
  position: absolute;
  inset: 0;
  content: '';
  pointer-events: none;
  background-image: radial-gradient(rgba(255, 226, 164, 0.2) 1px, transparent 1.5px);
  background-size: 26px 26px;
  opacity: 0.35;
  mask-image: linear-gradient(to bottom, rgba(0, 0, 0, 0.9), transparent 82%);
}

.site-header::after {
  position: absolute;
  right: 0;
  bottom: 0;
  left: 0;
  height: 2px;
  content: '';
  background: linear-gradient(90deg, transparent, #e7bf70 18%, #ffe7ad 50%, #e7bf70 82%, transparent);
  opacity: 0.85;
}

.header-backdrop {
  position: absolute;
  inset: 0;
  overflow: hidden;
  pointer-events: none;
}

.header-backdrop::before,
.header-backdrop::after {
  position: absolute;
  width: 430px;
  height: 430px;
  content: '';
  border: 1px solid rgba(247, 207, 131, 0.15);
  border-radius: 50%;
}

.header-backdrop::before {
  top: -330px;
  left: -130px;
}

.header-backdrop::after {
  top: -280px;
  right: -100px;
}

.header-main {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  padding-top: 18px;
  padding-bottom: 14px;
}

.brand {
  display: inline-flex;
  align-items: center;
  text-decoration: none;
}

.brand-logo {
  display: block;
  width: auto;
  height: 49px;
  max-width: 390px;
  object-fit: contain;
  filter: drop-shadow(0 3px 8px rgba(30, 0, 0, 0.22));
}

.header-slogan {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  padding: 8px 18px;
  color: #f6dca5;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 15px;
  font-weight: 600;
  letter-spacing: 1.5px;
  white-space: nowrap;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(246, 220, 165, 0.32);
  border-radius: 999px;
  backdrop-filter: blur(4px);
}

.slogan-star {
  color: #f4cc7a;
  font-size: 13px;
}

.header-nav {
  position: relative;
  z-index: 2;
  background: rgba(46, 2, 6, 0.3);
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(8px);
}

.nav-menu {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 0;
  margin: 0;
  list-style: none;
}

.nav-menu > li {
  position: relative;
  flex-shrink: 0;
}

.nav-menu > li > a,
.search-trigger {
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: 5px;
  height: 54px;
  padding: 0 6px;
  color: rgba(255, 250, 242, 0.9);
  font-size: 16px;
  font-weight: 500;
  letter-spacing: 1px;
  text-decoration: none;
  white-space: nowrap;
  cursor: pointer;
  transition: color 0.2s;
}

.nav-menu > li > a::after,
.search-trigger::after {
  position: absolute;
  right: 4px;
  bottom: 9px;
  left: 4px;
  height: 2px;
  content: '';
  background: linear-gradient(90deg, transparent, #f2c66f 25%, #ffeab8 50%, #f2c66f 75%, transparent);
  border-radius: 2px;
  transform: scaleX(0);
  transform-origin: center;
  transition: transform 0.25s ease;
}

.nav-menu > li > a:hover,
.nav-menu > li.active > a,
.search-item:hover .search-trigger {
  color: #ffdf9b;
}

.nav-menu > li > a:hover::after,
.nav-menu > li.active > a::after,
.search-item:hover .search-trigger::after {
  transform: scaleX(1);
}

.nav-menu > li.active > a {
  color: #ffe2a0;
  font-weight: 700;
}

.search-box {
  position: relative;
  display: flex;
  align-items: center;
  height: 54px;
  min-width: 106px;
}

.search-input {
  position: absolute;
  top: 0;
  right: -8px;
  z-index: 20;
  display: flex;
  align-items: center;
  width: 260px;
  height: 54px;
  padding: 8px 10px;
  margin-top: 0;
  box-sizing: border-box;
  background: #741018;
  border: 1px solid rgba(244, 204, 122, 0.4);
  border-radius: 10px;
  box-shadow: 0 12px 26px rgba(35, 0, 0, 0.35);
}

.search-input :deep(.el-input__wrapper) {
  border-radius: 8px;
  box-shadow: none;
}

@media (max-width: 980px) {
  .header-slogan {
    display: none;
  }

  .nav-inner {
    overflow-x: auto;
    scrollbar-width: none;
  }

  .nav-inner::-webkit-scrollbar {
    display: none;
  }

  .nav-menu {
    justify-content: flex-start;
    gap: 24px;
    width: max-content;
    min-width: 100%;
  }
}

@media (max-width: 640px) {
  .header-main {
    justify-content: center;
    padding-top: 14px;
    padding-bottom: 12px;
  }

  .brand-logo {
    max-width: 100%;
    height: 39px;
  }

  .nav-menu > li > a,
  .search-trigger {
    height: 48px;
    font-size: 14px;
  }

  .search-box {
    height: 48px;
  }

  .search-input {
    right: 0;
    width: 230px;
    height: 48px;
  }
}
</style>
