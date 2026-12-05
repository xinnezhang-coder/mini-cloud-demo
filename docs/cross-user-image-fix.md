# 跨用户封面图片问题：排查、根因与修复

## 1. 问题现象

- 用户 A 发布带封面文章，A 自己能看到封面。
- 用户 B 能读取文章标题和正文，但 A 的封面空白。
- 部分文章正常、部分空白。

本项目在 cloud1 环境中的实际数据（2026-12-02）确认了这一现象：

| 文章 | 作者 | cover 格式 | 当前用户 A 读取封面 |
| --- | --- | --- | --- |
| 不想上班呀！ | 用户 B | `cloud://cloud1.../covers/B的openid/...jpg` | `STORAGE_EXCEED_AUTHORITY` |
| helloworld | 用户 A | `cloud://cloud1.../covers/A的openid/...jpg` | 成功 |
| 测试 | 用户 C | `cloud://cloud1.../covers/C的openid/...jpg` | `STORAGE_EXCEED_AUTHORITY` |

## 2. 排查结论

### 上传和数据库保存是正确的

发布页使用：

```text
wx.chooseMedia
  → 本地临时路径 tempFilePath
  → wx.cloud.uploadFile 上传到 covers/<openid>/...
  → 获得真实 fileID
  → publishPost 将 fileID 保存到 posts.cover
```

实际检查 posts 数据后，三篇文章的 `cover` 都是同一环境下的 `cloud://` fileID，没有发现 `wxfile://`、本地临时路径或错误环境 URL。

### 前端直接使用 fileID 的写法本身没有格式错误

`<image src="{{post.cover}}">` 在云存储允许读取时可以直接加载云文件 ID。当前上传者本人能看到自己的封面，也说明 fileID 和展示路径是有效的。

### 真正根因：云存储 ACL 是 PRIVATE

通过 CloudBase 管理端接口读取到：

```json
{
  "AclTag": "PRIVATE",
  "Rule": ""
}
```

`PRIVATE` 表示“仅创建者及管理员可读写”。因此：

- 文章数据对所有人可读；
- 封面文件只对上传者本人可读；
- 其他用户拿到 cloud:// fileID 后，仍会在存储鉴权阶段返回 `STORAGE_EXCEED_AUTHORITY`。

这正好解释“自己的封面正常、别人的封面空白”。

### 为什么没有直接把 ACL 改成公开读

尝试过两种正确的权限修改方式：

1. `setStorageAcl('READONLY')`（所有用户可读，仅创建者及管理员可写）
2. `ModifyStorageSafeRule` + 自定义规则：

   ```json
   {
     "read": true,
     "write": "resource.openid == auth.openid"
   }
   ```

两次都返回：

```text
OperationDenied.FreePackageDenied
当前套餐无法执行此操作
```

当前 cloud1 环境的套餐/计费状态不允许修改云存储 ACL。这个问题不是代码能绕过去的普通权限参数错误。

## 3. 已采用的修复

在不能修改存储 ACL 的前提下，使用“服务端签名临时 URL”做最小范围兼容修复：

### 新增云函数 getCoverUrls

`cloudfunctions/getCoverUrls/index.js`

- 只接受 `cloud://` 且路径中包含 `/covers/` 的 fileID；
- 去重、最多 20 个；
- 查询 posts 集合，确认该 fileID 确实是某篇已发布文章的封面；
- 以云函数管理端权限调用 `cloud.getTempFileURL`；
- 返回带签名的 HTTPS 临时地址；
- 不签名头像或其他私有文件；
- 不把临时 URL 写回数据库。

### 前端解析封面地址

`miniprogram/utils/cover.js`

- 对列表和详情中的 cloud:// 封面调用 `getCoverUrls`；
- 将临时地址放到派生的 `coverUrl` 字段；
- 云函数请求 1 小时有效期；前端保守缓存 8 分钟，避免平台忽略 maxAge 时拿到过期地址；
- 签名失败时保留原 `cover`，页面仍可回退到直接 fileID（上传者本人可用）；
- 不修改数据库中的 `cover` 字段。

`miniprogram/utils/post-query.js` 在首页、分类、我的文章、我的点赞的列表查询完成后统一解析封面。

`pages/detail/detail.*` 在详情加载完成后解析封面。

`components/post-card/*` 优先显示 `coverUrl`，图片加载失败时显示分类占位封面和“封面暂时无法加载”，不会出现一块空白。

## 4. 正确的云存储权限配置（套餐恢复后建议执行）

在微信开发者工具中：

1. 打开「云开发」控制台。
2. 进入「存储」→「权限设置」。
3. 选择 **所有用户可读，仅创建者及管理员可写**（READONLY）。
4. 等待权限生效（通常 1–3 分钟）。

如果使用自定义安全规则，等价配置为：

```json
{
  "read": true,
  "write": "resource.openid == auth.openid"
}
```

可复制 `database/storage.rules.json`。

如果控制台仍然提示“当前套餐无法执行此操作”，需要先在云开发控制台的套餐/计费页面激活可用套餐（包括免费套餐试用），再重新设置权限。

> 即使之后把 ACL 改成 READONLY，现有 `getCoverUrls` 逻辑仍然可用；可以保留作为兼容层，也可以在未来简化。

## 5. 修改文件清单

| 文件 | 修改 |
| --- | --- |
| `cloudfunctions/getCoverUrls/index.js` | 新增：校验并签发文章封面临时 URL |
| `cloudfunctions/getCoverUrls/package.json` | 新增云函数依赖 |
| `miniprogram/utils/cover.js` | 新增：调用签名函数、缓存、派生 coverUrl |
| `miniprogram/utils/post-query.js` | 列表查询完成后解析封面 |
| `miniprogram/pages/detail/detail.js` | 详情封面解析、错误状态 |
| `miniprogram/pages/detail/detail.wxml` | 使用 coverUrl，加载失败占位 |
| `miniprogram/pages/detail/detail.wxss` | 封面失败占位样式 |
| `miniprogram/components/post-card/index.js` | 封面加载失败状态 |
| `miniprogram/components/post-card/index.wxml` | 使用 coverUrl，失败占位 |

没有修改 posts、users、likes 的字段结构，没有删除或覆盖历史文章数据，没有改动页面设计。

## 6. 部署与数据迁移

- 需要重新部署 **getCoverUrls** 云函数（已部署到 cloud1）。
- 其余 6 个云函数不需要因为本次修复修改代码；如果之前没有部署，仍按正常流程部署。
- **不需要重新上传历史封面**。
- **不需要批量修改 posts.cover**。
- 已有 cloud:// 封面会在读取时自动生成临时地址。
- 如果旧数据里存在 https:// 封面，仍然直接展示；如果是 wxfile:// 等本地路径，则无法跨用户访问，需要在发布端重新上传（当前实际 posts 数据未发现这种记录）。

## 7. 本次已执行的跨用户验证

当前登录账号 A（`oHaU-...VuMc`）不是以下两篇文章的作者：

- 用户 B 的《不想上班呀！》
- 用户 C 的《测试》

验证结果：

- A 的首页 posts 数据中，两篇他人文章都获得 `coverUrl`；
- A 打开 B 的文章详情，`coverUrl` 存在且 `coverBroken = false`；
- 用无登录态的 HTTP GET 请求 B 封面的签名 URL，返回 `HTTP 200`、`image/jpeg`、约 360 KB；
- 证明封面已经不依赖“当前用户是文件创建者”。

反向 B 查看 A 的封面使用同一个签名机制，存储 ACL 对所有客户端一致；最终的 A/B 双账号 UI 验证仍建议按下一节用两个微信账号完成。

## 8. 两个微信账号的 UI 测试步骤

### 方式一：微信开发者工具多账号调试

1. 用账号 A 打开微信开发者工具中的项目。
2. 打开工具栏「多账号调试」。
3. 按提示用账号 B 的微信扫码加入调试。
4. 在 B 的调试窗口打开小程序首页。
5. 查看 A 发布的文章封面，再点击进入详情确认封面。
6. 反过来由 B 发布一篇带封面的文章，在 A 的窗口查看。

### 方式二：开发者工具 + 真机

1. 账号 A 在开发者工具发布文章并上传封面。
2. 点击「预览」，生成预览二维码。
3. 账号 B 用手机微信扫码打开预览版。
4. B 在首页查看 A 的文章封面，再进入详情。
5. B 手机发布一篇文章并上传封面。
6. A 在开发者工具刷新首页，查看 B 的封面和详情。

验收标准：

- A 能看到 A 的图片；
- A 能看到 B 的图片；
- B 能看到 A 的图片；
- B 能看到 B 的图片。

## 9. 安全说明

- 云存储 ACL 保持 PRIVATE 时，客户端仍不能读写他人文件；签名由云函数完成。
- `getCoverUrls` 只签名 posts 中真实使用的 `/covers/` 文件，不签名头像或任意私有文件。
- 签名 URL 有过期时间；前端只缓存 8 分钟，不写回数据库。
- 删除文章/编辑文章仍由原云函数校验 OPENID 与作者身份。