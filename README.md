# 课程思政素材库

> 广东省岭南工商第一技师学院课程思政素材库 · 前端、后端与文档一体化开源项目

课程思政素材库是一套面向高校课程思政素材管理与教学实训的全栈项目。系统支持素材投稿、三级审核、分类检索、图片和视频上传、红色电影管理、首页专题展示、浏览统计及多角色后台管理。

项目同时可作为 Vue 3 + Flask 前后端分离开发、数据库应用、软件测试和课程设计的教学案例。

## 项目组成

| 目录 | 内容 | 技术栈 |
| --- | --- | --- |
| [`website/`](website/) | 前端单页应用 | Vue 3、Vite、Vue Router、Pinia、Element Plus、Axios、ECharts、TinyMCE、DOMPurify |
| [`flaskapi/`](flaskapi/) | 后端 REST API | Python 3.14、Flask、PostgreSQL、Redis、Waitress、Flasgger |
| [`docs/`](docs/) | Docsify 在线文档 | 管理员手册、开发文档 |

## 核心功能

- **素材展示**：首页推荐、精选专题、分类导航、素材列表、文章详情、视频播放、站内搜索。
- **在线投稿**：分类、关键词、标题、简介、正文、图片、视频提交；投稿入口可由后台开启或关闭。
- **三级审核**：系部初审、思政教学部复审、党办终审，支持修改、通过、驳回、重新提交和审核记录。
- **多媒体管理**：图片/视频上传校验、电影上传与审核、素材删除时同步清理关联媒体文件。
- **后台管理**：数据大屏、素材管理、电影管理、首页设置、投稿设置、用户管理、操作日志、系统日志。
- **安全机制**：图形验证码、JWT 登录令牌、角色权限、部门数据范围、令牌版本失效、密码哈希、富文本清洗、上传校验、频率限制。
- **工程保障**：Vue 按路由拆包、按需加载、首屏体积预算、ESLint、自动化冒烟测试。

## 快速开始

### 后端

```powershell
cd flaskapi
python -m venv flaskvenv
.\flaskvenv\Scripts\Activate.ps1
pip install -r requirements.lock.txt
python launch.py
```

运行前需要准备 PostgreSQL、Redis，并配置未入库的数据库密码和 JWT 密钥。详细步骤、环境变量和部署说明见 [后端说明](flaskapi/readme.md)。

### 前端

```powershell
cd website
npm install
npm run dev
```

生产构建：

```powershell
npm run build
```

构建结果输出到 `website/dist/`。前端环境变量、质量检查和自动测试说明见 [前端说明](website/README.md)。

### 文档

`docs/` 是 Docsify 静态文档站，由 Nginx 在 `/docs/` 路径提供访问：

- **管理员手册**：面向系部、思政教学部、党办管理人员，说明登录、审核、素材管理、电影管理、首页设置、投稿管理和常见问题。
- **开发文档**：面向学生和二次开发人员，介绍环境搭建、API 调用、认证权限、数据库、前后端源码、实战练习和调试方法。

文档入口：[docs/README.md](docs/README.md)。

## 目录结构

```text
KCSZ_Server/
├── flaskapi/                 # Flask 后端 API
│   ├── app/
│   ├── sql/migrations/       # 数据库增量升级脚本
│   ├── tests/                # 接口权限和数据范围测试
│   ├── Pipfile
│   ├── requirements.lock.txt
│   ├── launch.py
│   ├── wsgi.py
│   └── readme.md
├── website/                  # Vue 3 前端
│   ├── src/
│   ├── scripts/              # ESLint、体积预算、冒烟测试
│   ├── public/
│   ├── package.json
│   ├── vite.config.js
│   └── README.md
├── docs/                     # Docsify 使用手册与开发教程
├── LICENSE                   # MIT License
└── README.md
```

## 前端检查与测试

在 `website/` 目录执行：

```powershell
npm run lint:check    # 全项目 ESLint 检查，不修改文件
npm run build         # 生产构建
npm run check:bundle  # 检查首屏资源体积预算
npm run smoke         # 可选：无头浏览器冒烟测试
npm run verify        # lint:check + build + check:bundle
```

后端测试位于 `flaskapi/tests/`，会读取当前环境数据库配置，建议先在测试数据库验证：

```powershell
cd flaskapi
python -m unittest discover -s tests -p "test_*.py" -v
```

## 公开发布与安全说明

- `.gitignore` 已排除 `.secrets/`、`flaskapi/logs/`、`flaskapi/static/`、`flaskapi/flaskvenv/`、`website/node_modules/` 和 `website/dist/` 等运行数据与本地环境。
- 仓库不包含真实数据库密码、JWT 签名密钥、生产日志、上传素材、真实业务数据、用户密码、服务器配置文档和历史数据导出文件。
- 新环境部署时请使用自己的 PostgreSQL、Redis、数据库密码和 JWT 密钥，不要复用生产环境凭据。
- 生产环境请使用 HTTPS、关闭调试模式、限制 CORS 来源，并定期更新依赖和备份数据。

## 开源许可证

本项目源代码采用 [MIT License](LICENSE) 发布。

Copyright (c) 2026 广东省岭南工商第一技师学院

使用、修改、再分发本项目源代码时，请保留版权声明和许可声明，注明原作者为 **广东省岭南工商第一技师学院**。仓库中的课程内容、图片、视频、素材及其他非代码资源的权利归原作者和学校所有，不随 MIT 许可证授权。
