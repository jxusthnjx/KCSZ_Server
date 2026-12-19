# 课程思政素材库 · 前端

基于 Vue 3 的课程思政素材库前端单页应用，包含前台展示、在线投稿、后台管理与文档入口。

## 技术栈

- Vue 3 `<script setup>` + Vue Router + Pinia
- Vite 6
- Element Plus（按需引入）
- Axios
- ECharts / vue-echarts（后台数据大屏）
- TinyMCE（富文本编辑器）
- DOMPurify（文章 HTML 二次清洗）
- write-excel-file（审核记录、操作日志导出）

## 开发

```powershell
cd website
npm install
npm run dev
```

开发服务器默认 `http://127.0.0.1:8080`，需要在 `flaskapi/` 启动后端 API。开发环境接口地址由 `.env.development` 的 `VITE_API_BASE_URL` 控制。

## 构建与检查

```powershell
npm run lint:check    # ESLint 全项目检查，不自动修改文件
npm run build         # 构建到 dist/
npm run check:bundle  # 检查首屏资源 gzip 体积预算
npm run verify        # lint:check + build + check:bundle
npm run smoke         # 无头浏览器自动化冒烟测试（需本机有 Edge/Chrome）
```

`smoke` 可通过 `SMOKE_BASE_URL` 指定测试站点；设置 `SMOKE_ADMIN_TOKEN` 后会额外检查后台数据大屏、素材编辑页和分类下拉框。请使用专门的测试令牌，不要写入仓库。

## 目录结构

```text
website/
├── src/
│   ├── api/                  # 后端接口封装
│   ├── assets/               # 图片和全局样式
│   ├── components/           # admin / web 公共组件
│   ├── router/               # 路由、权限守卫、标题、滚动行为
│   ├── services/service.js   # Axios 实例与拦截器
│   ├── stores/               # Pinia 状态
│   ├── utils/                # 富文本清洗、浏览记录、缓存、loading 指令
│   └── views/                # 前台页面、后台页面、登录页
├── public/                   # 静态资源、TinyMCE
├── scripts/
│   ├── check-bundle.mjs      # 首屏构建体积预算
│   └── smoke-test.mjs        # 自动化冒烟检查
├── index.html
├── package.json
└── vite.config.js
```

## 页面与权限

- 前台：首页、分类/关键词素材列表、素材详情、站内搜索、红色电影、关于网站、在线投稿、投稿预览。
- 后台：数据大屏、素材审核、电影审核、电影上传、党办驳回、已审核素材、审核记录、操作日志、个人中心、系统日志、主题设置、用户管理、首页设置、投稿设置。
- 路由 `meta.is_login`、`meta.roles` 控制页面访问，后端接口仍会再次校验角色和数据范围。

## 相关文档

- [项目总览](../README.md)
- [后端说明](../flaskapi/readme.md)
- [管理员手册](../docs/brochure/README.md)
- [开发文档](../docs/tutorial/README.md)
