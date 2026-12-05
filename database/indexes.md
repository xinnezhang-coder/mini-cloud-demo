# 云数据库索引配置

> **当前状态：以下 7 个业务索引已在 cloud1 创建并通过 `describeCollection` 验证。**

在微信开发者工具中打开「云开发」→「数据库」→ 选中集合 →「索引管理」→「新建索引」。

## posts（文章集合）

| 索引名称 | 字段与排序 | 用途 |
| --- | --- | --- |
| idx_posts_create | `createTime` 降序 | 首页全部文章按发布时间倒序 |
| idx_posts_category_create | `category` 升序、`createTime` 降序 | 首页分类筛选、分类页 |
| idx_posts_author_create | `authorId` 升序、`createTime` 降序 | 我的文章 |

## users（用户集合）

| 索引名称 | 字段与排序 | 唯一 | 用途 |
| --- | --- | --- | --- |
| idx_users_openid | `openid` 升序 | 是 | 按可信 OPENID 定位用户，避免重复资料 |

> 注意：创建唯一索引前先确认 `users` 中没有重复 `openid` 的旧数据。本项目新建环境不会有该问题。

## likes（点赞集合）

| 索引名称 | 字段与排序 | 唯一 | 用途 |
| --- | --- | --- | --- |
| idx_likes_post | `postId` 升序 | 否 | 统计某篇文章点赞数、删除文章时清理 |
| idx_likes_openid_create | `openid` 升序、`createTime` 降序 | 否 | 我的点赞分页 |
| idx_likes_post_openid | `postId` 升序、`openid` 升序 | 是 | 双保险，防止同一用户重复点赞 |

> 代码还会为每个「用户 + 文章」生成固定的 MD5 `_id`（32 个十六进制字符），因此即使不创建唯一索引，也不会正常产生重复点赞记录。唯一索引是额外的数据库层保护。

## 说明

1. 联合索引顺序必须与查询条件一致：先放等值筛选字段（`category` / `authorId` / `openid`），再放排序字段 `createTime`。
2. 索引创建后可能需要几十秒到数分钟生效；等待状态变为「正常」再测试。
3. 未建索引时查询通常仍能运行，但数据量大时会变慢，课程验收时也可能被问及索引设计。
4. 微信云数据库会自动维护 `_id` 索引，不需要手动创建。
5. 本项目通过业务字段 `openid` 做权限和查询，而不是依赖云函数写入的 `_openid`，原因见 `schema.md` 的「关于 _openid 的重要说明」。