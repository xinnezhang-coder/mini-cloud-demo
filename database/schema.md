# 云数据库结构说明

> 当前 cloud1 环境已创建这 3 个集合、应用三份 CUSTOM 安全规则，并建立 7 个业务索引。

项目使用 3 个集合：`posts`、`users`、`likes`。

## 1. posts（博客文章）

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `_id` | string | 系统 | 文章 ID，由云数据库生成 |
| `title` | string | 是 | 标题，1–60 字符 |
| `content` | string | 是 | 正文，1–20000 字符，保留换行 |
| `cover` | string | 否 | 封面云存储 fileID，位于 `covers/<作者OPENID>/`；为空时显示分类占位封面 |
| `category` | string | 是 | 只能是技术学习、生活随笔、学习笔记、其他 |
| `summary` | string | 是 | 摘要；留空时由云函数截取正文生成，最多 120 字符 |
| `authorId` | string | 是 | 作者 OPENID，由云函数从调用上下文写入 |
| `authorName` | string | 是 | 发布时的作者昵称快照，来自 users 集合 |
| `createTime` | Date | 是 | 发布时间，服务端时间 `db.serverDate()` |
| `updateTime` | Date | 是 | 更新时间，服务端时间 |
| `likes` | number | 是 | 点赞数，由 toggleLike 云函数根据 likes 集合重算 |
| `views` | number | 是 | 浏览量，由 updateView 云函数原子递增 |

示例（仅说明结构，不是初始化种子数据）：

```json
{
  "_id": "自动生成",
  "title": "一篇示例标题",
  "content": "正文内容示例\n第二段",
  "cover": "cloud://你的环境ID.xxxx/covers/当前用户OPENID/1700000000000-abcd.jpg",
  "category": "技术学习",
  "summary": "正文开头摘要",
  "authorId": "调用者 OPENID",
  "authorName": "微信用户",
  "createTime": "2026-12-01T14:00:00.000Z",
  "updateTime": "2026-12-01T14:00:00.000Z",
  "likes": 0,
  "views": 0
}
```

## 2. users（用户资料）

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `_id` | string | 系统 | 固定值 MD5(openid)（32 个十六进制字符），保证一个用户只有一条资料 |
| `openid` | string | 是 | 云函数从 `cloud.getWXContext().OPENID` 获取的可信身份，业务查询字段 |
| `_openid` | string | 平台 | 平台字段；云函数创建记录时会尝试写入，但部分环境不保证存在 |
| `nickname` | string | 是 | 昵称，1–20 字符，默认「微信用户」 |
| `avatarUrl` | string | 否 | 头像云存储 fileID，位于 `avatars/<用户OPENID>/`；为空时显示昵称首字头像 |
| `createTime` | Date | 是 | 首次初始化时间 |
| `updateTime` | Date | 是 | 资料更新时间 |

## 3. likes（点赞关系）

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `_id` | string | 系统 | 固定值 MD5(postId + "|" + openid)（32 个十六进制字符） |
| `postId` | string | 是 | 被点赞文章 ID |
| `openid` | string | 是 | 点赞用户可信 OPENID，用于去重和「我的点赞」 |
| `_openid` | string | 平台 | 平台字段；云函数会尝试写入，不依赖它做权限 |
| `createTime` | Date | 是 | 点赞时间 |

## 关于 `_openid` 的重要说明

微信云开发的规则是：**小程序客户端直接创建的记录会自动注入 `_openid`，云函数（管理端）创建的记录不会自动注入**，并且 `_openid` 属于平台字段。与此同时，课程要求所有写操作经过云函数并获取真实 OPENID。

因此项目采用两层设计：

1. 云函数通过 `cloud.getWXContext().OPENID` 获取真实身份，拒绝前端传入的 `authorId`、openid。
2. 云函数在创建 users / likes 文档时写入业务字段 `openid`，并同时尽力写入 `_openid`。如果当前环境把 `_openid` 视为保留字段，会自动降级重试。
3. 所有业务查询与安全规则使用可信的 `openid` 字段，不依赖 `_openid` 是否落库。

这样既满足“服务端识别身份”，也能保证不同云环境下的可运行性。控制台如果看到 `_openid` 为空，不影响本项目功能。

## 数据一致性设计

- 发布：`authorId`、`authorName` 由云函数生成，前端不能指定。
- 修改/删除：先按 `_id` 读取文章，再比对 `article.authorId` 与当前 OPENID。
- 点赞：固定 `_id` + 查询双重去重；点赞或取消后重新统计 likes 集合数量并回写 `posts.likes`。
- 浏览量：`db.command.inc(1)` 原子递增。
- 删除文章：先删文章，再清理关联点赞和封面文件；清理失败会记录日志，不影响主流程。
- 修改封面：更新成功后删除旧封面；失败则不删除新上传文件，避免误删仍被引用的图片。