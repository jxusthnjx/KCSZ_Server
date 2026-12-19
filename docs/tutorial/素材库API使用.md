# 使用素材库 API

## 1. API 地址

后端接口统一前缀为 `/v1`。

本地开发环境（直接运行 Flask）：

```text
http://127.0.0.1:5000
```

部署环境推荐通过 Nginx 同源访问：

```text
http://<服务器域名或地址>
```

例如本地查询素材总数：

```text
GET http://127.0.0.1:5000/v1/counts/getallcount
```

生产环境通过 Nginx 访问时：

```text
GET http://<服务器域名或地址>/v1/counts/getallcount
```

> 接口地址取决于你的部署方式。源码、课堂资料中的 `127.0.0.1` 只用于本机调试，请不要在公开文档中填写学校内网 IP 或真实密码。

## 2. 在浏览器中调用 GET 接口

不是所有接口都需要登录。公开统计、公开素材列表、素材详情等接口可以直接在浏览器地址栏访问。

示例：

```text
http://127.0.0.1:5000/v1/counts/getallcount
```

浏览器会显示 JSON，例如：

```json
{
  "code": 200,
  "msg": "获取成功",
  "data": {
    "count": 271
  }
}
```

其中 `count` 表示素材总量。实际数字会随数据库内容变化。

## 3. 带参数的 POST 接口

根据 ID 查询已审核公开素材详情的接口：

```text
POST /v1/news/getnewsbyid
Content-Type: application/json

{"id": "素材UUID"}
```

`id` 必须是有效的 UUID 字符串，例如：

```json
{"id": "5ba0b1a3-30aa-4180-8ac7-7e2c3988923b"}
```

为什么不能直接在浏览器地址栏访问？因为地址栏默认发送 GET，而这个接口只接受 POST；同时没有携带 JSON 请求体，因此会被拒绝或返回参数错误。

### 使用 fetch 调用

```javascript
async function loadArticle(id) {
  const response = await fetch('/v1/news/getnewsbyid', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id }),
  })
  const result = await response.json()
  if (response.ok && result.code === 200) {
    console.log(result.data)
  } else {
    console.error('查询失败', response.status, result.msg)
  }
}
```

### 使用 PowerShell 调用

```powershell
$body = @{ id = '5ba0b1a3-30aa-4180-8ac7-7e2c3988923b' } | ConvertTo-Json
Invoke-RestMethod -Method Post `
  -Uri 'http://127.0.0.1:5000/v1/news/getnewsbyid' `
  -ContentType 'application/json' `
  -Body $body
```

## 4. 按关键词分页查询公开素材

```text
POST /v1/news/getnewslistsbyarticlekey
Content-Type: application/json

{
  "articlekey": "课程思政",
  "limit": 5,
  "offset": 0
}
```

说明：

- `articlekey`：关键词，必须非空。
- `limit`：每页数量；不传或 `<=0` 时返回该关键词下全部已审核素材（最多 500 条）。
- `offset`：偏移量，默认 0。
- 返回的每条素材包含 `id`、`title`、`typeone`、`source`、`department`、`articlekey` 等摘要字段。

## 5. 首页专题批量查询

首页需要同时取得多个专题列表，可使用批量接口减少请求次数：

```text
POST /v1/news/getnewslistsbyarticlekeys
Content-Type: application/json

{
  "articlekeys": ["课程思政", "特别推荐", "首页视频"],
  "limit": 5
}
```

返回示例：

```json
{
  "code": 200,
  "msg": "成功",
  "data": {
    "课程思政": [],
    "特别推荐": [],
    "首页视频": []
  }
}
```

约束：`articlekeys` 为非空数组且去重后最多 20 项；`limit` 为大于 0 的整数，最大按 50 截断。数据只包含三级审核通过的素材。

## 6. 更多公开接口

| 方法 | 路径 | 作用 |
| --- | --- | --- |
| GET | `/v1/counts/getallcount` | 素材总数 |
| GET | `/v1/counts/getvideo_count` | 视频素材数量 |
| GET | `/v1/news/getnewslistsbycreatedate` | 按创建时间查询已审核素材列表 |
| GET | `/v1/news/getnewslistsbyviewcount` | 按浏览量查询已审核素材列表 |
| POST | `/v1/news/getnewslistsbytype` | 按分类条件分页查询 |
| POST | `/v1/news/searchfortitle` | 按标题搜索 |
| POST | `/v1/movie/getmovielistsbycreatedate` | 电影列表 |
| POST | `/v1/movie/getmoviebyid` | 电影详情 |

> 具体参数以 `/apidocs/` 为准。接口路径、参数名、字段结构可能随版本调整，开发时优先查看 Swagger。

## 7. 查看在线接口文档

启动后端后访问：

```text
http://127.0.0.1:5000/apidocs/
```

在 Swagger UI 中可以看到接口分组、参数说明、请求方法、是否需要认证，并可直接点击 “Try it out” 测试。

## 8. 小练习

1. 用浏览器访问 `/v1/counts/getallcount`，记录返回的 `count`。
2. 用 fetch 或 PowerShell 调用 `getnewslistsbyarticlekey`，查询关键词“课程思政”的前 5 条素材。
3. 从返回结果中取一个 `id`，调用 `getnewsbyid` 查看详情。
4. 把返回结果渲染成一个简单 HTML 列表（只显示标题、来源、发布时间）。
