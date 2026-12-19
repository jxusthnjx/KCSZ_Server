# 课程思政素材库后端服务（Flask API）

广东省岭南工商第一技师学院课程思政素材库的 RESTful API 后端，提供素材管理、三级审核、富文本安全处理、多媒体上传、红色电影管理、浏览统计和多角色权限控制等能力。

> 本目录为后端 API 服务，前端页面位于同级 `website/` 目录，构建后通过 `/v1` 接口接入。完整项目介绍见 [根目录 README](../README.md)。

## 功能特性

- **用户与权限**
  - 账号密码登录、图形验证码登录、JWT 令牌认证
  - 多角色权限：`Admin`、`Party`、`Ideological`、`Headman`、`Student`
  - 用户管理、密码修改、密码变更后旧令牌立即失效
- **素材管理**
  - 素材发布、编辑、删除、分类筛选、关键词检索与分页查询
  - 图片、视频上传及服务端文件类型校验
  - 删除素材时同步清理视频与正文图片（被其他素材引用时自动保留）
  - 富文本内容服务端清洗（Bleach），前端渲染前还会经过 DOMPurify 二次处理
- **审核流程**
  - 院系初审 → 思政审核 → 党办审核的流程化审核
  - 审核记录、驳回、操作日志、审核权限范围控制
- **首页与内容运营**
  - 首页专题栏目管理、投稿功能开关
  - 公开素材列表、专题批量查询、站内搜索
- **红色电影**
  - 电影上传、审核、搜索与播放统计
- **数据统计**
  - 素材数量、部门统计、待审核统计、浏览行为记录
- **工程与安全**
  - 数据库连接池、Redis 缓存、上传限流、可信代理配置、CORS 白名单
  - Swagger/Flasgger 接口文档
  - 单元测试与权限回归测试

## 技术栈

| 类别 | 技术 |
| --- | --- |
| 语言 | Python 3.14 |
| Web 框架 | Flask 3.1、Flask-HTTPAuth、Flask-CORS |
| 认证 | Authlib JWT、Werkzeug 密码哈希 |
| 数据库 | PostgreSQL、psycopg2、DBUtils |
| 缓存 | Redis |
| 富文本安全 | Bleach、tinycss2 |
| 图片处理 | Pillow |
| 生产服务器 | Waitress |
| 接口文档 | Flasgger（Swagger UI） |

## 项目结构

```text
.
├── app/
│   ├── api/v1/           # 用户、素材、电影、统计等 API 模块
│   ├── config/           # 应用配置与密钥加载
│   ├── libs/             # 鉴权、权限、限流、文件校验、HTML 清洗、数据库工具
│   └── __init__.py       # Flask 应用工厂
├── sql/
│   └── migrations/       # 数据库增量迁移脚本
├── tests/                # 权限与数据范围回归测试
├── launch.py             # 开发环境启动入口
├── wsgi.py               # 生产环境 Waitress 启动入口
├── Pipfile               # Pipenv 依赖定义
├── requirements.lock.txt # 锁定版本依赖清单
└── readme.md
```

运行时生成的 `logs/`、`static/`、`.secrets/` 以及本地虚拟环境 `flaskvenv/` 已加入 `.gitignore`，不应提交到版本库。

## 环境要求

- Python 3.14
- PostgreSQL（默认端口 `5432`，数据库名 `course_ideology_resources`）
- Redis（默认 `127.0.0.1:6379`，用于验证码和部分数据缓存）
- 生产环境建议使用 Nginx 作为反向代理并启用 HTTPS

## 快速开始

### 1. 获取代码

```bash
git clone <repository-url>
cd flaskapi
```

### 2. 创建虚拟环境并安装依赖

Windows PowerShell：

```powershell
python -m venv flaskvenv
.\flaskvenv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.lock.txt
```

Linux / macOS：

```bash
python -m venv flaskvenv
source flaskvenv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.lock.txt
```

也可以使用 Pipenv：

```bash
pip install pipenv
pipenv install
```

### 3. 准备数据库

1. 创建数据库 `course_ideology_resources`。
2. 准备完整的表结构。`sql/migrations/` 保存的是已有数据库的**增量升级脚本**，不会自动执行；首次建库需先导入完整表结构，已有旧版本数据库则按文件名顺序执行尚未应用的迁移脚本。
3. 根据实际环境调整 `launch.py`（开发）或 `wsgi.py`（生产）中的 `DATABASE_CONFIG`（数据库地址、端口、用户名、库名）。

### 4. 配置密钥

生产环境必须配置数据库密码和 JWT 签名密钥，以下两种方式任选其一。

**方式一：环境变量（推荐）**

PowerShell：

```powershell
$env:KCSZ_DB_PASSWORD = "<数据库密码>"
$env:KCSZ_JWT_SECRET = "<足够长的随机字符串>"
$env:KCSZ_CORS_ORIGINS = "http://localhost:8080,https://your-frontend.example.com"
```

Linux / macOS：

```bash
export KCSZ_DB_PASSWORD='<数据库密码>'
export KCSZ_JWT_SECRET="$(python -c 'import secrets; print(secrets.token_urlsafe(64))')"
export KCSZ_CORS_ORIGINS='http://localhost:8080,https://your-frontend.example.com'
```

**方式二：未入库的密钥文件**

在项目根目录创建 `.secrets/`，写入：

- `.secrets/db_password`：数据库密码
- `.secrets/jwt_secret`：JWT 签名密钥

两个文件均可只写一行纯文本。`.secrets/` 已被 `.gitignore` 忽略，请勿提交到 Git。

### 5. 启动服务

开发环境（Flask 调试模式）：

```bash
python launch.py
```

生产环境（Waitress）：

```bash
python wsgi.py
```

开发模式默认监听 `0.0.0.0:5000`，生产模式默认监听 `127.0.0.1:5000`。接口前缀为 `/v1`，Swagger 文档地址为：

```text
http://127.0.0.1:5000/apidocs/
```

## 配置项

| 环境变量 | 必需 | 说明 |
| --- | --- | --- |
| `KCSZ_DB_PASSWORD` | 是 | PostgreSQL 密码；未配置时读取 `.secrets/db_password` |
| `KCSZ_JWT_SECRET` | 建议显式配置 | JWT 签名密钥；未配置时优先读取 `.secrets/jwt_secret`，本地开发缺失该文件时会自动生成 |
| `KCSZ_SECRETS_DIR` | 否 | 自定义密钥目录，默认为项目根目录下的 `.secrets/` |
| `KCSZ_CORS_ORIGINS` | 否 | 允许跨域访问的前端来源，多个地址用英文逗号分隔；生产环境请配置为实际前端域名 |
| `KCSZ_TRUSTED_PROXIES` | 否 | 可信反向代理地址（支持 CIDR），多个用英文逗号分隔 |
| `KCSZ_TRUSTED_PROXY` | 否 | `wsgi.py` 使用的单值可信代理地址，默认 `127.0.0.1` |

数据库默认配置为本地 PostgreSQL：`127.0.0.1:5432`，用户 `postgres`，数据库 `course_ideology_resources`。部署到其他环境时请同步调整 `launch.py` / `wsgi.py` 中的 `DATABASE_CONFIG` 和 `REDIS_CONFIG`。

## 认证与 API 概览

### 认证方式

1. 调用 `GET /v1/user/getcaptcha` 获取图形验证码图片，响应头 `X-Captcha-Id` 为验证码标识。
2. 调用 `POST /v1/user/login` 提交 `username`、`password`、`captcha_id`、`captcha_text`。
3. 登录成功后从响应 `data.token` 获取 JWT 令牌。
4. 后续需要登录的接口通过 `Authorization` 请求头传递令牌。`flask-httpauth` 的 Basic 认证格式为：用户名位置放 JWT，密码留空，即 `Basic base64(<token>:)`。

令牌有效期为 30 天。修改密码、管理员调整用户令牌版本或删除用户后，旧令牌会失效；权限以数据库中的最新用户角色为准。

### 主要接口模块

| 模块 | 接口前缀 | 说明 |
| --- | --- | --- |
| 用户 | `/v1/user` | 验证码、登录、用户信息、修改密码、用户管理 |
| 素材 | `/v1/news` | 公开素材详情/列表/搜索、专题批量查询、首页推荐 |
| 素材管理 | `/v1/manage` | 投稿发布、素材审核、编辑、删除、图片/视频上传、首页设置 |
| 电影 | `/v1/movie` | 电影详情/列表/搜索、上传、审核 |
| 统计 | `/v1/counts` | 数据大屏统计、浏览量统计、浏览事件记录 |

接口完整参数、响应字段与在线调试请以 `/apidocs/` 中的 Swagger 文档为准。

## 运行测试

测试会连接当前配置的数据库，建议在测试数据库或已完成备份的环境执行：

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

## 部署建议

- 生产环境使用 `python wsgi.py`（Waitress），不要使用 `launch.py` 的调试模式。
- 使用 Nginx 将前端静态站点与 `/v1/`、`/static/`、`/apidocs/` 反向代理到后端。
- 通过 HTTPS 对外提供服务，并只放行实际前端域名到 `KCSZ_CORS_ORIGINS`。
- `KCSZ_JWT_SECRET` 应使用高强度随机值并妥善保管；更换该密钥会使全部已签发令牌失效。
- 数据库、`.secrets/`、`logs/` 和 `static/uploads/` 应做好权限控制、定期备份和访问审计。
- 本项目的富文本、上传文件和软件包依赖应保持更新，上线前建议执行依赖安全检查。

## 数据与安全说明

- 请勿将真实数据库密码、JWT 密钥、访问令牌、生产数据库、真实业务素材、上传文件或服务器配置文档提交到公开仓库。
- `sql/migrations/` 仅包含数据库结构变更脚本；业务数据请使用脱敏后的独立测试数据。
- 公开仓库前请检查 Git 历史中是否曾经提交过密钥、真实素材或内部资料；如已泄露，应立即更换密码和密钥。
- 欢迎通过 GitHub Issues 反馈问题或提交 Pull Request；提交前请先执行测试并确保不包含敏感信息。

## 许可证

本项目源代码采用 [MIT License](../LICENSE) 开源。

Copyright (c) 2026 广东省岭南工商第一技师学院

任何人都可以使用、复制、修改、合并、发布、分发、再许可或销售本项目的源代码，但必须在源码副本、衍生项目或重要部分中保留上述版权声明和 MIT 许可声明，注明原作者为 **广东省岭南工商第一技师学院**，不得删除或替换该署名。

仓库中的课程内容、图片、视频、素材及其他非代码资源不随 MIT 许可证授权，其版权仍归原作者及学校所有。
