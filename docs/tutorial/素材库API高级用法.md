# 素材库 API 高级用法

上一节学习了公开 GET/POST 接口，本节介绍正式调用流程、登录认证、分页与批量接口、上传接口和错误排查。

## 1. 先获取图形验证码

登录接口需要图形验证码。调用：

```http
GET /v1/user/getcaptcha
```

响应特点：

- 响应体是图片二进制，不是 JSON。
- 响应头 `X-Captcha-Id` 保存本次验证码的标识。
- 验证码文本和有效期保存在 Redis 中。
- 跨域调用时后端已在 `Access-Control-Expose-Headers` 中暴露 `X-Captcha-Id`。

浏览器示例：

```javascript
const response = await fetch('/v1/user/getcaptcha')
const captchaId = response.headers.get('X-Captcha-Id')
const imageBlob = await response.blob()
const imageUrl = URL.createObjectURL(imageBlob)
```

前端登录页会显示验证码图片，刷新或离开页面时会释放旧的 blob URL。

## 2. 登录获取 JWT 令牌

接口：

```http
POST /v1/user/login
Content-Type: application/json
```

请求体必须包含四个字段：

```json
{
  "username": "你的账号",
  "password": "你的密码",
  "captcha_id": "上一步响应头中的 X-Captcha-Id",
  "captcha_text": "验证码图片中的字符"
}
```

成功响应：

```json
{
  "code": 200,
  "msg": "登录成功",
  "data": {
    "token": "<JWT令牌>",
    "username": "***",
    "role": "Ideological",
    "realname": "***",
    "department": "***"
  }
}
```

注意：

- 验证码不区分大小写，验证成功后立即从 Redis 删除。
- 验证码过期或错误时返回业务码 `403`。
- 用户名或密码错误时返回业务码 `401`。
- 不要在公开代码、截图、聊天记录中泄露真实令牌。

## 3. 携带令牌访问受限接口

本项目使用 Flask-HTTPAuth 的 Basic Auth 方案传递 JWT：把令牌放进 Basic 认证的用户名位置，密码留空。

JavaScript 示例：

```javascript
const token = localStorage.getItem('token')
const authHeader = 'Basic ' + btoa(token + ':')

const response = await fetch('/v1/user/getuserinfo', {
  headers: { Authorization: authHeader },
})
const result = await response.json()
```

curl 示例：

```bash
curl -H "Authorization: Basic $(printf '%s:' "$TOKEN" | base64 -w0)" \
  http://127.0.0.1:5000/v1/user/getuserinfo
```

Postman / Apifox 设置：

1. 请求方法选择 GET 或 POST。
2. Authorization 类型选择 **Basic Auth**。
3. Username 填入登录返回的 token。
4. Password 留空。
5. 发送请求。

令牌在请求头中只应通过 HTTPS 传输；本地 HTTP 调试仅用于开发。

## 4. 分页、排序与查询建议

- 列表接口常用 `limit` 和 `offset` 控制分页，避免一次查询太多数据。
- 首页专题批量接口 `limit` 最大按 50 截断，`articlekeys` 去重后最多 20 项。
- 查询公开素材时只返回三级审核通过的数据；后台审核列表需要管理员令牌。
- 不要把 SQL 拼接在前端发送；后端使用参数化查询。
- 如果数据量大，可优先使用关键词、时间范围或分类条件缩小结果。

## 5. 批量接口的使用

```javascript
const response = await fetch('/v1/news/getnewslistsbyarticlekeys', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    articlekeys: ['课程思政', '理论热点', '特别推荐'],
    limit: 5,
  }),
})
const { code, data } = await response.json()
if (code === 200) {
  console.log(data['课程思政'], data['理论热点'], data['特别推荐'])
}
```

使用批量接口可以减少首页多个专题分别请求造成的等待和服务器压力。

## 6. 需要登录的管理接口

需要登录的接口会在 Swagger 中显示锁形图标或 `security` 要求。常见模块：

| 模块 | 代表接口 | 典型权限 |
| --- | --- | --- |
| 用户 | `/v1/user/getuserinfo` | 已登录用户 |
| 用户管理 | `/v1/user/getuserlist` | 管理员角色 |
| 素材审核 | `/v1/manage/reviewarticle` | 审核角色，按部门和阶段控制 |
| 素材删除 | `/v1/manage/deletearticlebyid` | 限定角色，部门管理员仅可删除本部门素材 |
| 电影审核 | `/v1/movie/reviewmovie` | 思政教学部等授权角色 |
| 审核记录/操作日志 | `/v1/manage/getreviewrecords` | `Admin`/`Ideological` |
| 投稿设置 | `/v1/manage/setsubmissionstatus` | `Ideological` |

权限不仅在前端菜单控制，后端每个接口会再次校验，直接调用接口也不能越权。

## 7. 上传接口与 Content-Type

上传文件时不能使用 JSON，需要使用 `multipart/form-data`：

```javascript
const formData = new FormData()
formData.append('file', fileInput.files[0])
const response = await fetch('/v1/manage/uploadimage', {
  method: 'POST',
  headers: { Authorization: 'Basic ' + btoa(token + ':') },
  body: formData,
})
```

上传注意：

- 服务端会校验文件扩展名、MIME、文件头和大小，不能只依赖前端判断。
- 视频上传体积较大，可能需要较长时间。
- 在线投稿关闭时，普通用户不能上传；管理员登录后仍可在后台操作。
- 后端对管理员上传设有频率限制，触发时返回业务码 429。

## 8. 常见错误码

| 状态/业务码 | 可能原因 | 处理方法 |
| --- | --- | --- |
| 400 | 缺少字段、UUID 格式不对、分页参数无效 | 对照 Swagger 检查请求体 |
| 401 | 未登录、密码错误、令牌过期/令牌版本变化 | 重新获取验证码并登录 |
| 403 | 无权限、验证码错误、功能已关闭 | 检查账号角色、验证码和投稿开关 |
| 404 | 素材/电影不存在 | 确认 ID 是否存在 |
| 405 | GET/POST 方法用错 | 查看接口要求的方法 |
| 500 | 服务器内部错误 | 查看后端日志，不要泄露日志敏感信息 |
| 429 | 上传过于频繁 | 稍后重试，避免连续上传 |

## 9. 推荐调试步骤

1. 查看 Swagger 接口定义。
2. 在 Network 中确认请求 URL、方法、Headers、Payload。
3. 确认响应 HTTP 状态码与 JSON 的 `code`、`msg`。
4. 401/403 先检查令牌与角色，不要直接修改前端绕过。
5. 500 记录时间、接口和参数，再查看 `flaskapi/logs/`。
