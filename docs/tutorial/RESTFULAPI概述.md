# RESTful API 概述

## 1. 什么是 API

API（Application Programming Interface，应用程序编程接口）是程序之间约定好的通信方式。在前后端分离项目中，前端不直接操作数据库，而是向指定 URL 发送请求，由后端完成数据库查询和业务处理，再把数据以 JSON 等格式返回。

例如：

```text
前端请求：POST /v1/news/getnewsbyid  {"id": "素材UUID"}
后端返回：{"code": 200, "msg": "成功", "data": {...}}
```

## 2. RESTful 的基本原则

RESTful 是一种常见的接口设计风格，强调用资源、URI 和 HTTP 方法来表达操作。

| HTTP 方法 | 常见含义 | 示例 |
| --- | --- | --- |
| GET | 查询资源，不应修改数据 | `GET /v1/counts/getallcount` |
| POST | 创建资源或提交复杂查询参数 | `POST /v1/news/getnewsbyid` |
| PUT / PATCH | 更新资源 | 实际项目部分更新使用 POST，以接口文档为准 |
| DELETE | 删除资源 | `DELETE /v1/user/deluser` |

常见 HTTP 状态码：

- `200`：请求成功。
- `400`：请求参数错误。
- `401`：未登录、密码错误或令牌失效。
- `403`：没有权限、投稿功能关闭、验证码错误等。
- `404`：资源不存在。
- `405`：请求方法不允许，例如用 GET 调用只支持 POST 的接口。
- `500`：服务器内部错误。

> 本项目是面向教学实践的轻量 REST 风格 API。部分查询操作使用了 `POST`（如按 ID 查询详情、关键词分页查询），部分路径以动作命名（如 `deletearticlebyid`）。学习时应以 Swagger 文档中的方法、路径和参数为准，不要只凭名称猜测。

## 3. 统一 JSON 格式

本项目接口通常返回如下结构：

```json
{
  "code": 200,
  "msg": "成功",
  "data": {}
}
```

- `code`：业务返回码。`200` 通常表示成功，`400` 参数错误，`401/403` 与认证权限有关，`404` 资源不存在，`500` 服务器错误。
- `msg`：给调用方阅读的提示信息，可能使用 Unicode 转义，例如 `\u83b7\u53d6\u6210\u529f` 对应“获取成功”。
- `data`：实际数据，可能是对象、数组，部分接口可能没有 `data`。
- 列表接口可能还包含 `total` 等分页字段。

有些认证/权限错误由全局异常处理返回：

```json
{
  "msg": "请求的资源不存在",
  "error_code": 404,
  "request": "GET /v1/example"
}
```

## 4. 请求参数如何传递

本项目常见参数位置：

1. **路径参数**：如资源 ID 出现在 URL 中。
2. **Query 参数**：如 `GET /v1/news/getnewslistsbyviewcount` 的统计参数。
3. **JSON 请求体**：大多数 POST 接口接收 `Content-Type: application/json`，例如：

   ```json
   {
     "id": "文章 UUID"
   }
   ```

4. **表单/文件上传**：上传图片、视频时使用 `multipart/form-data`。
5. **请求头**：登录令牌通常放在 `Authorization` 请求头。

## 5. 为什么需要 API 文档

API 文档说明了每个接口的：

- 请求方法（GET / POST / DELETE）
- URL 路径
- 请求参数名称、位置、类型和是否必填
- 是否需要登录
- 返回值结构和错误码

本项目后端使用 Flasgger 自动生成 Swagger 文档，启动后访问 `/apidocs/` 即可查看和调试。下方各节将结合具体案例讲解如何调用。
