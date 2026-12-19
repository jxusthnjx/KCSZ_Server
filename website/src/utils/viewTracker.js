import { addviewrecord } from '@/api/count_api'

const VISITOR_STORAGE_KEY = 'kcsz_view_visitor_id'
const SESSION_STORAGE_KEY = 'kcsz_view_session_id'

let memoryVisitorId = ''
let memorySessionId = ''

function createUuid() {
  if (typeof crypto !== 'undefined') {
    if (typeof crypto.randomUUID === 'function') {
      return crypto.randomUUID()
    }
    if (typeof crypto.getRandomValues === 'function') {
      const bytes = new Uint8Array(16)
      crypto.getRandomValues(bytes)
      bytes[6] = (bytes[6] & 0x0f) | 0x40
      bytes[8] = (bytes[8] & 0x3f) | 0x80
      const hex = Array.from(bytes, (byte) => byte.toString(16).padStart(2, '0')).join('')
      return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`
    }
  }
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, (char) => {
    const random = (Math.random() * 16) | 0
    const value = char === 'x' ? random : (random & 0x3) | 0x8
    return value.toString(16)
  })
}

function getOrCreateId(storageName, key, getMemoryId, setMemoryId) {
  try {
    const storage = window[storageName]
    let id = storage.getItem(key)
    if (!id) {
      id = createUuid()
      storage.setItem(key, id)
    }
    return id
  } catch {
    let id = getMemoryId()
    if (!id) {
      id = createUuid()
      setMemoryId(id)
    }
    return id
  }
}

function getVisitorId() {
  return getOrCreateId(
    'localStorage',
    VISITOR_STORAGE_KEY,
    () => memoryVisitorId,
    (id) => {
      memoryVisitorId = id
    },
  )
}

function getSessionId() {
  return getOrCreateId(
    'sessionStorage',
    SESSION_STORAGE_KEY,
    () => memorySessionId,
    (id) => {
      memorySessionId = id
    },
  )
}

function recordViewEvent(payload) {
  const body = {
    ...payload,
    visitor_id: getVisitorId(),
    session_id: getSessionId(),
  }
  return addviewrecord(body).catch((error) => {
    console.debug('[viewTracker] 浏览事件上报失败', error)
    return null
  })
}

function getPageTitle(to) {
  if (to.name === 'newslist') {
    const title = to.query && to.query.title
    if (typeof title === 'string' && title.trim()) {
      return title.trim().slice(0, 255)
    }
  }
  if (to.meta && to.meta.title) {
    return String(to.meta.title).slice(0, 255)
  }
  if (to.name) {
    return String(to.name).slice(0, 255)
  }
  return '未知页面'
}

// 全局路由页面浏览（首页及菜单/其他页面），每次导航都上报，不去重
export function recordPageView(to) {
  if (!to || !to.fullPath) {
    return Promise.resolve(null)
  }
  const eventType = to.name === 'home' ? 'home_view' : 'menu_page_view'
  return recordViewEvent({
    event_type: eventType,
    page_path: String(to.fullPath).slice(0, 500),
    page_title: getPageTitle(to),
  })
}

// 文章详情加载成功后记录文章浏览
export function recordArticleView(route, article) {
  const targetId = (article && article.id) || (route && route.params && route.params.id)
  if (!targetId) {
    return Promise.resolve(null)
  }
  return recordViewEvent({
    event_type: 'article_view',
    target_id: String(targetId),
    page_path: String((route && route.fullPath) || `/article/${targetId}`).slice(0, 500),
    page_title: (article && article.title) || '文章详情',
  })
}

// 电影播放器每次触发原生 play 事件都记录一次，不去重
export function recordMoviePlay(route, movie) {
  const targetId = (movie && movie.id) || (route && route.params && route.params.id)
  if (!targetId) {
    return Promise.resolve(null)
  }
  return recordViewEvent({
    event_type: 'movie_play',
    target_id: String(targetId),
    page_path: String((route && route.fullPath) || `/movie/${targetId}`).slice(0, 500),
    page_title: (movie && movie.title) || '电影播放',
  })
}
