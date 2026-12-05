# 云函数接口说明

所有云函数都通过 `cloud.getWXContext().OPENID` 获取调用者真实身份，并返回统一结构：

```js
// 成功
{ success: true, ...业务字段 }

// 失败
{ success: false, code: 'ERROR_CODE', message: '可直接展示给用户的中文提示' }
```

前端 `miniprogram/utils/cloud.js` 会识别 `success === false` 并抛出带有 `code` 的错误。前端传入的 `authorId`、`_openid`、`openid` 一律不作为可信身份使用。

## 1. getUserInfo

文件：`cloudfunctions/getUserInfo/index.js`

功能：获取当前用户资料；首次调用时自动初始化；支持修改自己的昵称和头像。头像云文件必须位于 `avatars/<当前OPENID>/` 下（也兼容外部 HTTPS 头像地址）。

请求：

```js
// 获取 / 初始化
{ action: 'get' }

// 修改资料
{
  action: 'update',
  nickname: '新昵称',
  avatarUrl: 'cloud://...' // 可为空字符串，表示清空头像
}
```

成功返回：

```js
{
  success: true,
  openid: '当前用户 OPENID',
  user: {
    _id: '32位MD5十六进制字符串',
    openid: '当前用户 OPENID',
    nickname: '微信用户',
    avatarUrl: '',
    createTime: Date,
    updateTime: Date
  },
  isNew: true
}
```

错误码：`AUTH_REQUIRED`、`INVALID_NICKNAME`、`INVALID_AVATAR`、`DB_NOT_READY`、`SERVER_ERROR`。

## 2. publishPost

文件：`cloudfunctions/publishPost/index.js`

请求：

```js
{
  title: '文章标题',
  content: '正文',
  category: '技术学习',
  summary: '可选摘要',
  cover: 'cloud://...' // 可空
}
```

服务端行为：

- 校验标题、正文、分类、摘要长度和封面地址；封面必须是当前 OPENID 目录 `covers/<openid>/` 下的云文件。
- `authorId` 取当前 OPENID，`authorName` 从 users 集合读取，忽略前端作者字段。
- `likes = 0`、`views = 0`，时间使用 `db.serverDate()`。
- 摘要为空时截取正文前 100 个字符。

成功：`{ success: true, postId: 'xxx' }`
错误码：`AUTH_REQUIRED`、`INVALID_TITLE`、`INVALID_CONTENT`、`INVALID_CATEGORY`、`INVALID_COVER`、`DB_NOT_READY`、`SERVER_ERROR`。

## 3. updatePost

文件：`cloudfunctions/updatePost/index.js`

请求：同发布，另加 `postId`。

服务端行为：

1. 读取文章。
2. 校验 `article.authorId === OPENID`，否则返回 `FORBIDDEN`。
3. 只更新白名单字段；`authorId`、`createTime` 不变。
4. 如果旧封面属于当前作者目录，更新成功后删除被替换的旧封面云文件。

成功：`{ success: true, postId: 'xxx' }`
错误码：`INVALID_POST`、`NOT_FOUND`、`FORBIDDEN`、`INVALID_TITLE`、`INVALID_CONTENT`、`INVALID_CATEGORY`、`INVALID_COVER`、`DB_NOT_READY`、`SERVER_ERROR`。

## 4. deletePost

文件：`cloudfunctions/deletePost/index.js`

请求：`{ postId: 'xxx' }`

服务端行为：

1. 读取文章并校验作者身份。
2. 删除文章。
3. 清理 `likes` 中该文章的点赞记录。
4. 尝试删除封面文件；仅当封面位于 `covers/<当前作者OPENID>/` 下时才执行。

成功：`{ success: true, postId: 'xxx' }`
错误码：`AUTH_REQUIRED`、`INVALID_POST`、`NOT_FOUND`、`FORBIDDEN`、`SERVER_ERROR`。

## 5. toggleLike

文件：`cloudfunctions/toggleLike/index.js`

请求：`{ postId: 'xxx' }`

服务端行为：

- 使用 `_id = MD5(postId + "|" + openid)`（32 位十六进制）作为点赞记录固定 ID。
- 已点赞则删除，未点赞则新增。
- 操作后重新统计该文章在 likes 集合中的数量，并写回 `posts.likes`。
- 不信任前端传入的用户身份或点赞数。

成功：`{ success: true, liked: true, likes: 3 }`
错误码：`AUTH_REQUIRED`、`INVALID_POST`、`NOT_FOUND`、`DB_NOT_READY`、`SERVER_ERROR`。

## 6. updateView

文件：`cloudfunctions/updateView/index.js`

请求：`{ postId: 'xxx' }`

服务端行为：使用 `db.command.inc(1)` 原子增加浏览量，再读取最新值。

成功：`{ success: true, views: 12 }`
错误码：`AUTH_REQUIRED`、`INVALID_POST`、`NOT_FOUND`、`DB_NOT_READY`、`SERVER_ERROR`。

## 7. getCoverUrls

文件：`cloudfunctions/getCoverUrls/index.js`

新增原因：cloud1 当前云存储 ACL 为 `PRIVATE`，且受套餐限制无法改为公开读。普通用户直接读取他人的 cloud:// 封面会返回 `STORAGE_EXCEED_AUTHORITY`。该函数以管理端权限为**公开文章封面**生成临时 HTTPS 地址。

请求：

```js
{
  fileIDs: [
    'cloud://env.../covers/openid/xxx.jpg'
  ] // 最多 20 个，去重
}
```

服务端行为：

- 校验调用者 OPENID；
- 只接受 `cloud://` 且路径包含 `/covers/` 的 fileID，拒绝 `..`；
- 查询 posts 集合，只给真实文章使用的封面签名；
- 调用 `cloud.getTempFileURL` 生成临时 HTTPS 地址；
- 不写回数据库，不对头像或其他私有文件签名。

成功：

```js
{
  success: true,
  urls: [
    {
      fileID: 'cloud://...',
      tempFileURL: 'https://...?sign=...&t=...'
    }
  ]
}
```

错误码：`AUTH_REQUIRED`、`DB_NOT_READY`、`SERVER_ERROR`。

云函数为私有文件请求 1 小时有效期；前端由 `miniprogram/utils/cover.js` 调用，保守缓存 8 分钟，并把临时地址放在派生字段 `coverUrl` 中；数据库原 `cover` 字段不变。

## 部署注意事项

1. 每个云函数目录都有独立的 `package.json`，依赖为 `wx-server-sdk`。
2. 在开发者工具中右键云函数目录 →「上传并部署：云端安装依赖」。
3. 7 个函数必须部署到同一个云环境；代码使用 `cloud.DYNAMIC_CURRENT_ENV`，无需写死环境 ID。
4. 本次跨用户封面修复只需新增部署 `getCoverUrls`；其余 6 个业务函数代码未因该问题改动。
5. 修改云函数后需要重新上传部署，云端才会生效。
6. 如果调用报“云函数未部署”，先检查函数列表和控制台日志，而不是修改前端模拟数据。