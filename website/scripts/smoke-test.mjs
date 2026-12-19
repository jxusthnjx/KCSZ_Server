import { spawn } from 'node:child_process'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { setTimeout as sleep } from 'node:timers/promises'

const BASE_URL = (process.env.SMOKE_BASE_URL || 'http://127.0.0.1').replace(/\/$/, '')
const VIDEO_ARTICLE_ID = process.env.SMOKE_VIDEO_ARTICLE_ID || '44fb7f40-6445-408a-9280-783a1a4c92f9'
const EDIT_ARTICLE_ID = process.env.SMOKE_EDIT_ARTICLE_ID || '8926be85-7754-409f-8f2a-0079c5a6bfe6'
const ADMIN_TOKEN = process.env.SMOKE_ADMIN_TOKEN || ''
const DEBUG_PORT = 9400 + Math.floor(Math.random() * 400)

function findBrowser() {
  const candidates = [
    process.env.SMOKE_BROWSER_PATH,
    'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
    'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
  ].filter(Boolean)
  const found = candidates.find((candidate) => fs.existsSync(candidate))
  if (!found) throw new Error('未找到 Edge/Chrome，可通过 SMOKE_BROWSER_PATH 指定浏览器路径')
  return found
}

function assert(condition, message) {
  if (!condition) throw new Error(message)
}

const userDataDir = fs.mkdtempSync(path.join(os.tmpdir(), 'kcsz-smoke-'))
const browser = spawn(
  findBrowser(),
  [
    '--headless=new',
    '--disable-gpu',
    '--no-first-run',
    '--disable-extensions',
    '--autoplay-policy=no-user-gesture-required',
    `--remote-debugging-port=${DEBUG_PORT}`,
    '--window-size=1440,1000',
    `--user-data-dir=${userDataDir}`,
    'about:blank',
  ],
  { stdio: 'ignore' },
)

let socket
let messageId = 0
const pending = new Map()
let current = { errors: [], warnings: [], exceptions: [], requests: [] }

function send(method, params = {}) {
  return new Promise((resolve, reject) => {
    const id = ++messageId
    pending.set(id, { resolve, reject })
    socket.send(JSON.stringify({ id, method, params }))
  })
}

async function evaluate(expression) {
  const response = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })
  if (response.result?.exceptionDetails) {
    throw new Error(`页面脚本执行失败：${JSON.stringify(response.result.exceptionDetails).slice(0, 500)}`)
  }
  return response.result?.result?.value
}

function beginCheck() {
  current = { errors: [], warnings: [], exceptions: [], requests: [] }
}

async function navigate(route, waitMs) {
  beginCheck()
  await send('Page.navigate', { url: `${BASE_URL}${route}` })
  await sleep(waitMs)
}

function assertClean(name) {
  assert(current.exceptions.length === 0, `${name} 存在运行时异常：${current.exceptions[0]}`)
  assert(current.errors.length === 0, `${name} 存在 console.error：${current.errors[0]}`)
  assert(current.warnings.length === 0, `${name} 存在 Vue/浏览器警告：${current.warnings[0]}`)
  console.log(`PASS ${name}`)
}

async function connect() {
  let pages = []
  for (let attempt = 0; attempt < 80; attempt += 1) {
    try {
      pages = await (await fetch(`http://127.0.0.1:${DEBUG_PORT}/json`)).json()
      if (pages.some((page) => page.type === 'page' && !page.url.startsWith('chrome-extension'))) break
    } catch {
      // 等待浏览器调试端口就绪
    }
    await sleep(250)
  }
  const page = pages.find((item) => item.type === 'page' && !item.url.startsWith('chrome-extension'))
  assert(page && page.webSocketDebuggerUrl, '无法连接无头浏览器调试页面')
  socket = new WebSocket(page.webSocketDebuggerUrl)
  await new Promise((resolve, reject) => {
    socket.addEventListener('open', resolve, { once: true })
    socket.addEventListener('error', reject, { once: true })
  })
  socket.addEventListener('message', (event) => {
    const message = JSON.parse(event.data)
    if (message.id && pending.has(message.id)) {
      pending.get(message.id).resolve(message)
      pending.delete(message.id)
      return
    }
    if (message.method === 'Runtime.exceptionThrown') {
      current.exceptions.push(JSON.stringify(message.params.exceptionDetails).slice(0, 600))
    } else if (message.method === 'Runtime.consoleAPICalled') {
      const text = message.params.args.map((arg) => arg.value || arg.description).join(' ').slice(0, 600)
      if (message.params.type === 'error') current.errors.push(text)
      if (message.params.type === 'warning') current.warnings.push(text)
    } else if (message.method === 'Network.requestWillBeSent') {
      current.requests.push(message.params.request.url)
    }
  })
  await send('Runtime.enable')
  await send('Page.enable')
  await send('Network.enable')
}

try {
  await connect()

  await navigate('/', 4500)
  const home = JSON.parse(await evaluate(`(() => {
    const cards = [...document.querySelectorAll('.toplist-card')].map((el) => {
      const rect = el.getBoundingClientRect();
      return { left: rect.left, right: rect.right, top: rect.top, bottom: rect.bottom };
    });
    let overlap = false;
    for (let i = 0; i < cards.length; i += 1) {
      for (let j = i + 1; j < cards.length; j += 1) {
        const a = cards[i], b = cards[j];
        if (a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1) overlap = true;
      }
    }
    const header = document.querySelector('.site-header')?.getBoundingClientRect();
    const bodyStyle = getComputedStyle(document.body);
    return JSON.stringify({
      title: document.title,
      bodyMargin: bodyStyle.margin,
      headerLeft: header?.left,
      headerTop: header?.top,
      cards: cards.length,
      overlap,
      homeVideo: !!document.querySelector('.video-frame video')
    });
  })()`))
  assert(home.cards >= 4, `首页专题卡片数量不足：${home.cards}`)
  assert(!home.overlap, '首页专题卡片出现重叠')
  assert(home.bodyMargin === '0px' && home.headerLeft === 0 && home.headerTop === 0, '页头存在默认边距或偏移')
  assert(home.homeVideo, '首页视频播放器未渲染')
  assert(home.title.includes('课程思政素材库'), '首页标题未正确设置')
  const batchRequests = current.requests.filter((url) => url.includes('/getnewslistsbyarticlekeys'))
  const singleKeyRequests = current.requests.filter((url) => url.endsWith('/getnewslistsbyarticlekey'))
  assert(batchRequests.length >= 1 && batchRequests.length <= 2, `首页专题批量请求次数异常：${batchRequests.length}`)
  assert(singleKeyRequests.length === 0, `首页仍存在单关键词专题请求：${singleKeyRequests.length}`)
  await assertClean('首页布局与专题批量加载')

  const statusBefore = current.requests.filter((url) => url.endsWith('/getsubmissionstatus')).length
  await evaluate(`document.querySelector('#app').__vue_app__.config.globalProperties.$router.push('/about'); 'ok'`)
  await sleep(1800)
  const statusAfter = current.requests.filter((url) => url.endsWith('/getsubmissionstatus')).length
  assert(statusAfter === statusBefore, '同一会话切换页面时投稿状态仍被重复请求')
  await assertClean('投稿状态缓存')

  await evaluate(`localStorage.setItem('login-param', 'legacy-smoke-secret'); 'ok'`)
  await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true })
  await navigate('/login', 2800)
  const login = JSON.parse(await evaluate(`JSON.stringify({
    overflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    password: document.querySelector('input[type="password"]')?.value,
    legacy: localStorage.getItem('login-param'),
    title: document.title
  })`))
  assert(login.overflowX <= 0, `移动端登录页横向溢出：${login.overflowX}`)
  assert(login.password === '' && login.legacy === null, '登录页仍残留密码或旧登录参数')
  assert(login.title.startsWith('登录'), '登录页标题未正确设置')
  await assertClean('移动端登录页')
  await send('Emulation.clearDeviceMetricsOverride')

  await navigate(`/article/${VIDEO_ARTICLE_ID}`, 5000)
  const video = JSON.parse(await evaluate(`(() => {
    const v = document.querySelector('.article-video-frame video');
    if (!v) return JSON.stringify({ exists: false });
    return JSON.stringify({ exists: true, error: v.error ? v.error.message : null, readyState: v.readyState });
  })()`))
  assert(video.exists, '文章视频未渲染')
  assert(video.error === null && video.readyState >= 2, `文章视频加载失败：${JSON.stringify(video)}`)
  const playback = JSON.parse(await evaluate(`(async () => {
    try {
      const v = document.querySelector('.article-video-frame video');
      await v.play();
      await new Promise((resolve) => setTimeout(resolve, 1500));
      return JSON.stringify({ paused: v.paused, currentTime: v.currentTime, error: v.error ? v.error.message : null });
    } catch (error) {
      return JSON.stringify({ playError: error.name + ': ' + error.message });
    }
  })()`))
  assert(!playback.playError && !playback.error && playback.currentTime > 0, `文章视频无法播放：${JSON.stringify(playback)}`)
  await assertClean('文章视频播放')

  if (ADMIN_TOKEN) {
    await evaluate(`localStorage.setItem('token', ${JSON.stringify(ADMIN_TOKEN)}); localStorage.setItem('user_name', 'smoke'); 'ok'`)
    await navigate('/admin/dashboard', 4500)
    const dashboard = JSON.parse(await evaluate(`JSON.stringify({
      path: location.pathname,
      canvases: document.querySelectorAll('canvas').length
    })`))
    assert(dashboard.path === '/admin/dashboard' && dashboard.canvases >= 1, '后台数据大屏未正常渲染')
    await assertClean('后台数据大屏')

    await navigate(`/editarticle/${EDIT_ARTICLE_ID}`, 7800)
    const editor = JSON.parse(await evaluate(`JSON.stringify({
      tox: !!document.querySelector('.tox-tinymce'),
      cascader: !!document.querySelector('.el-cascader'),
      text: document.querySelector('.tox-edit-area iframe')?.contentDocument?.body?.innerText?.trim().length || 0
    })`))
    assert(editor.tox && editor.cascader && editor.text > 0, '素材编辑页或编辑器未正常渲染')
    await evaluate(`document.querySelector('.el-cascader').click(); 'ok'`)
    await sleep(700)
    const cascader = JSON.parse(await evaluate(`(() => {
      const dropdown = document.querySelector('.el-cascader__dropdown');
      if (!dropdown) return JSON.stringify({ visible: false });
      const style = getComputedStyle(dropdown);
      return JSON.stringify({ visible: style.display !== 'none', position: style.position, nodes: document.querySelectorAll('.el-cascader-node').length });
    })()`))
    assert(cascader.visible && cascader.position === 'absolute' && cascader.nodes > 0, '素材分类下拉框样式或菜单未正常显示')
    await assertClean('素材编辑页与分类下拉框')
  } else {
    console.log('SKIP 后台冒烟（未提供 SMOKE_ADMIN_TOKEN）')
  }

  console.log('SMOKE_PASS')
} catch (error) {
  console.error(`SMOKE_FAIL ${error.message}`)
  if (current.exceptions.length) console.error('EXCEPTIONS', current.exceptions.slice(0, 3))
  if (current.errors.length) console.error('CONSOLE_ERRORS', current.errors.slice(0, 3))
  if (current.warnings.length) console.error('WARNINGS', current.warnings.slice(0, 3))
  process.exitCode = 1
} finally {
  try {
    socket?.close()
  } catch {
    // ignore
  }
  browser.kill()
  await sleep(500)
  try {
    fs.rmSync(userDataDir, { recursive: true, force: true })
  } catch {
    // ignore cleanup failure
  }
}
