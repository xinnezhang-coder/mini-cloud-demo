# 数据库配置包

> **当前 cloud1 环境已完成配置**：`posts`、`users`、`likes` 集合已创建，三份安全规则已应用，7 个业务索引已建立并在云端验证。本目录保留为配置说明和迁移参考。

本目录不是运行时依赖，而是课程设计交付中的数据库配置说明与可复制规则。

| 文件 | 用途 |
| --- | --- |
| `schema.md` | 三个集合的字段、类型、权限与一致性说明 |
| `indexes.md` | 推荐索引与创建方法 |
| `posts.rules.json` | posts 集合安全规则 |
| `users.rules.json` | users 集合安全规则 |
| `likes.rules.json` | likes 集合安全规则 |
| `storage.rules.json` | 云存储“公开读、仅创建者写”安全规则（套餐允许时使用） |

## 快速配置

1. 云开发控制台 → 数据库 → 新建集合 `posts`、`users`、`likes`。
2. 分别进入集合的「权限设置 / 安全规则」，粘贴对应 `.rules.json` 的内容并保存。
3. 按 `indexes.md` 创建索引。
4. 提交一条文章前，请先部署全部 7 个云函数（6 个业务函数 + `getCoverUrls`），并确认 `miniprogram/config/index.js` 中的 `cloudEnvId` 已填写。
5. 云存储 ACL 为 `PRIVATE` 且套餐暂不允许修改时，`getCoverUrls` 负责文章封面的跨用户临时签名；详细说明见 `docs/cross-user-image-fix.md`。

安全规则的设计目标是：**客户端只读，所有写操作都经过云函数**。

- `posts`：所有人可读，客户端不可写。
- `users`：客户端不可读、不可写；资料通过 `getUserInfo` 云函数返回。
- `likes`：只能读取自己的点赞记录，客户端不可写。

云函数使用管理端权限，不受上述客户端安全规则限制，但每个云函数都会自行校验 OPENID 与文章作者。