# 登录、验证码与 Token

## 1. 登录流程

```text
用户打开登录页
  → GET /v1/user/getcaptcha 获取图片和 X-Captcha-Id
  → 用户输入账号、密码、验证码
  → POST /v1/user/login
  → 后端校验验证码、用户名、密码
  → 返回 JWT
  → 前端保存 token
  → 后续请求在 Authorization 头携带 token
```

## 2. JWT 中有什么

登录成功后后端使用 HS256 签发 JWT，Payload 包含：

- `uid`：用户 ID
- `username`：用户名
- `role`：角色
- `realname`：真实姓名
- `department`：部门
- `token_version`：当前令牌版本
- `exp`：过期时间（当前配置为 30 天）

JWT 的签名保证内容不能被篡改，但 Payload 只是 Base64 编码，不是加密。不要把密码、密钥等敏感信息放入 JWT。

## 3. 为什么修改密码后旧令牌失效

用户表有 `token_version` 字段：

1. 登录时签发 JWT，写入当前 `token_version`。
2. 修改密码时执行：

   ```sql
   UPDATE users
   SET password = %s, token_version = COALESCE(token_version, 0) + 1
   WHERE id = %s;
   ```

3. 后端每次收到令牌后都会重新查询用户并比较版本号。
4. 旧令牌中的版本号较小，立即返回“令牌已失效，请重新登录”。

后端同时从数据库重新读取角色和部门，因此修改角色后也无需等令牌过期。

## 4. 前端如何保存与发送

登录成功后前端将 token 保存到 `localStorage`。Axios 请求拦截器自动加上：

```javascript
request.headers.Authorization = 'Basic ' + btoa(token + ':')
```

为什么是 Basic？因为后端使用 Flask-HTTPAuth 的 `HTTPBasicAuth`，约定把 JWT 放在用户名位置，密码为空。注意这不是把账号密码进行 Basic 编码；账号密码只用于登录接口。

## 5. 用 Apifox 或 Postman 调试

1. 新建 GET 请求 `/v1/user/getcaptcha`，发送后查看响应图片和响应头 `X-Captcha-Id`。
2. 新建 POST 请求 `/v1/user/login`，Body 选择 JSON，填写 `username`、`password`、`captcha_id`、`captcha_text`。
3. 从响应 `data.token` 复制 JWT。
4. 新建需要权限的请求，例如 `/v1/user/getuserinfo`。
5. Authorization 选择 **Basic Auth**，Username 填 token，Password 留空。
6. 发送请求，观察响应状态。

也可以直接使用请求头：

```text
Authorization: Basic <Base64(token + ":")>
```

> 调试令牌等同于登录凭据，不要发布到 GitHub、群聊或文档截图中。测试完成后退出登录或让管理员调整令牌版本。

## 6. 令牌失效的常见原因

| 现象 | 原因 |
| --- | --- |
| 401 令牌无效 | 令牌被修改、复制不完整、签名密钥已更换 |
| 401 令牌已过期 | 超过 30 天有效期 |
| 401 令牌已失效，请重新登录 | 密码修改或管理员重置了 token_version |
| 401 用户不存在或已被删除 | 用户账号已被删除 |
| 403 无权限执行此操作 | 令牌有效，但角色或部门不允许该接口 |

## 7. 安全建议

- 生产环境使用 HTTPS，避免令牌在网络中被窃听。
- 浏览器端使用 DOMPurify 与 CSP 防 XSS，避免令牌被恶意脚本读取。
- 不在日志、异常信息中打印完整 token。
- 用户离开电脑时点击“退出登录”。
- JWT 密钥 `KCSZ_JWT_SECRET` 必须使用足够长的随机值，并只保存在环境变量或未入库的 `.secrets/jwt_secret`。
