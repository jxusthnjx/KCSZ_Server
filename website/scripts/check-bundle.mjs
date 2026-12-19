import fs from 'node:fs'
import path from 'node:path'
import zlib from 'node:zlib'
import { fileURLToPath } from 'node:url'

const projectRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const distDir = path.join(projectRoot, 'dist')
const indexPath = path.join(distDir, 'index.html')
const MAX_INITIAL_GZIP_BYTES = 180 * 1024

if (!fs.existsSync(indexPath)) {
  throw new Error('未找到 dist/index.html，请先执行 npm run build')
}

const html = fs.readFileSync(indexPath, 'utf8')
const initialAssets = [...html.matchAll(/(?:src|href)="(\/assets\/[^"]+)"/g)].map((match) => match[1])
let totalGzip = 0
const rows = []

for (const assetUrl of initialAssets) {
  const filePath = path.join(distDir, assetUrl.replace(/^\//, ''))
  if (!fs.existsSync(filePath)) throw new Error(`首屏资源不存在：${assetUrl}`)
  const raw = fs.readFileSync(filePath)
  const gzipBytes = zlib.gzipSync(raw, { level: 9 }).length
  totalGzip += gzipBytes
  rows.push({ name: path.basename(filePath), raw: raw.length, gzip: gzipBytes })
}

for (const row of rows) {
  console.log(`${(row.raw / 1024).toFixed(1).padStart(8)} KB raw  ${(row.gzip / 1024).toFixed(1).padStart(7)} KB gzip  ${row.name}`)
}
console.log(`首屏初始资源合计：${(totalGzip / 1024).toFixed(1)} KB gzip（预算 ${MAX_INITIAL_GZIP_BYTES / 1024} KB）`)

const forbidden = rows.find((row) => /tinymce|echarts|element-plus/i.test(row.name))
if (forbidden) throw new Error(`首屏不应预加载重型依赖：${forbidden.name}`)
if (totalGzip > MAX_INITIAL_GZIP_BYTES) {
  throw new Error(`首屏初始资源超出体积预算：${(totalGzip / 1024).toFixed(1)} KB gzip`)
}

console.log('BUNDLE_BUDGET_OK')
