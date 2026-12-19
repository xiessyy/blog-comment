# Blog Comment Worker

Cloudflare Worker + D1 评论服务。生产 API 当前由 Cloudflare 自定义域名接入；请在确认 Worker 域名绑定后再调整部署目标。

## 目录

- `worker.js`：API 与浏览器评论组件
- `wrangler.toml`：Worker 名称、D1 binding 与迁移目录
- `migrations/`：D1 schema 变更

## 必需绑定与密钥

在 Cloudflare Worker 设置中配置：

- D1 binding：变量名 `DB`，指向现有 `blog-comment` 数据库
- Secret：`ADMIN_PASSWORD`，管理员登录密码
- Secret：`SECRET`，用于签名管理员 token 的随机高熵密钥（建议至少 32 字节随机值）

不要把 Secret 写入仓库、Wrangler 明文 vars 或前端代码。

## 数据库迁移

**先备份 D1，再迁移。** 当前生产数据库已经存在 `comments` 表，因此本仓库的首个迁移只新增登录限流表与索引，不重建或删除评论数据。

预览环境：
```sh
npx wrangler d1 migrations apply blog-comment --remote --env preview
```

生产环境（确认账号、数据库和目标环境后执行）：
```sh
npx wrangler d1 migrations apply blog-comment --remote
```

如果没有配置 Wrangler environments，请不要使用上面的 `--env preview`。执行前先运行：
```sh
npx wrangler d1 migrations list blog-comment --remote
```

## 本地检查与部署

```sh
node --check worker.js
npx wrangler deploy
```

部署前确认 `wrangler.toml` 的 Worker 名称、D1 数据库与线上自定义域名绑定一致。Wrangler 的 Worker 名称配置为 `xiessyy-blog`，与当前绑定 `api.xiessyy.eu.cc` 的生产 Worker 对齐。仓库名仍为 `blog-comment`，两者不必相同。不要删除旧的 `blog-comment` Worker；应先确认其无流量与其他消费者，再单独下线。

## API

- `GET /api/comments?slug=/posts/example/`：读取已公开评论
- `POST /api/comments`：发表评论（JSON：`slug`、`nick`、`content`，可选 `email`、`website` 蜜罐字段）
- `POST /api/admin/login`：管理员登录
- `DELETE /api/admin/delete?id=123`：管理员删除，需 `Authorization: Bearer <token>`
- `GET /api/admin/stats`：管理员统计，需 Bearer token
- `GET /widget.js`：博客评论组件

公开的 `/api/init` 初始化接口已移除。CORS 不是身份认证；管理 API 始终验证 Bearer token。评论组件将昵称、时间等用户文本作为纯文本插入 DOM，评论正文仅使用服务端转义后的轻量 Markdown HTML。
