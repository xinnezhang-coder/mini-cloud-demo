# 部署与运行教程

> **当前项目状态：已完成 cloud1 真实环境配置。**
>
> - AppID：`wx925c6566c681d247`
> - 云环境：`cloud1`
> - 环境 ID：`cloud1-d1gz7r2sjf72be78e`
> - 集合、安全规则、索引、7 个云函数均已配置/部署（6 个业务函数 + `getCoverUrls`）。
>
> 本文保留完整的重建/迁移步骤，只有更换 AppID、更换云环境或误删资源时才需要重新执行。

本文按照微信开发者工具的实际操作顺序编写。全部配置都在你自己的微信账号和云环境下完成，项目中没有编造 AppID 或云环境 ID。

## 0. 环境准备

- 安装最新版微信开发者工具。
- 准备一个已注册、可使用云开发的小程序 AppID。
- 基础库建议 **2.21.2 或以上**（`open-type="chooseAvatar"` 需要）。本项目 `project.private.config.json` 当前使用 `3.18.2`。
- 云开发需要在小程序后台开通，测试号 / 游客模式可能不支持完整云能力。
- 真机使用 `wx.chooseMedia`（相册/相机）和 `open-type="chooseAvatar"` 前，请在小程序管理后台完成《用户隐私保护指引》配置并声明用途；开发者工具中通常可直接调试，但正式发布需要该配置。

## 1. 导入项目

1. 打开微信开发者工具 →「导入项目」。
2. 项目目录选择：

   ```text
   D:\Wechat_BlogProject
   ```

3. AppID 选择你自己的小程序 AppID。

当前 `project.config.json` 的 AppID 为 `wx925c6566c681d247`，已与当前项目配置核对一致。只有迁移到其他小程序账号时才需要替换 AppID。

## 2. 开通云开发并填写环境 ID

1. 在开发者工具顶部点击「云开发」。
2. 首次使用按提示开通，创建一个环境（例如 `blog-dev`），等待初始化完成。
3. 在云开发控制台复制 **环境 ID**。环境 ID 不是 AppID，通常形如 `blog-dev-1g2h3j4k5l6m7n`。
4. 打开：

   `miniprogram/config/index.js`

5. 当前已经填写为：

   ```js
   cloudEnvId: 'cloud1-d1gz7r2sjf72be78e'
   ```

> 更换环境时才需要修改此处；`app.js` 会把该值显式传给 `wx.cloud.init`，客户端数据库、云函数和云存储都使用同一个环境。

## 3. 创建数据库集合

云开发控制台 →「数据库」→ 新建集合，依次创建：

- `posts`
- `users`
- `likes`

### 3.1 设置安全规则

进入每个集合的「权限设置」→「安全规则」，切换到自定义安全规则，粘贴对应文件：

| 集合 | 规则文件 | 规则内容 |
| --- | --- | --- |
| posts | `database/posts.rules.json` | 所有人可读，客户端不可写 |
| users | `database/users.rules.json` | 客户端不可读写，由云函数访问 |
| likes | `database/likes.rules.json` | 只能读取自己的点赞，客户端不可写 |

规则示例（likes）：

```json
{
  "read": "doc.openid == auth.openid",
  "write": false
}
```

保存后建议重新进入集合确认规则已生效。

### 3.2 创建索引

按 `database/indexes.md` 创建：

- posts：`createTime desc`、`category + createTime desc`、`authorId + createTime desc`
- users：`openid` 唯一索引
- likes：`postId`、`openid + createTime desc`、`postId + openid` 唯一索引

索引不是首次运行的必要条件，但会影响性能，建议在测试前完成。

## 4. 配置云存储权限

云开发控制台 →「存储」→「权限设置」。

公开博客应选择 **所有用户可读，仅创建者及管理员可写**（READONLY）：

- 所有用户可读：文章封面可以被其他读者加载。
- 仅创建者及管理员可写：普通用户只能上传、覆盖、删除自己创建的文件。
- 云函数使用管理端权限，但 `publishPost` / `updatePost` / `deletePost` 会校验 OPENID 和作者身份。

如果使用自定义安全规则，等价配置为：

```json
{
  "read": true,
  "write": "resource.openid == auth.openid"
}
```

可复制 `database/storage.rules.json`。

### 当前 cloud1 环境说明

实际检查结果：当前存储 ACL 为 `PRIVATE`，修改 ACL/安全规则返回 `OperationDenied.FreePackageDenied`（当前套餐无法执行此操作）。因此当前版本通过 `getCoverUrls` 云函数为**文章封面**生成临时 HTTPS 地址，保证跨用户可读；`getCoverUrls` 只签名 posts 中实际使用的 `/covers/` 文件，不签名头像。

如果控制台报同样的套餐错误，需要先在云开发控制台「套餐/计费」中激活可用套餐，再设置 READONLY。即使之后改成 READONLY，现有签名逻辑仍可继续使用。详见 `docs/cross-user-image-fix.md`。

上传代码会把文件放到：

```text
covers/<当前用户OPENID>/时间戳-随机串.jpg
avatars/<当前用户OPENID>/时间戳-随机串.jpg
```

服务端只允许 `publishPost` / `updatePost` 引用当前 OPENID 目录下的封面，并且 `updatePost` / `deletePost` 只删除当前作者目录下的封面文件，避免通过伪造 fileID 误删他人文件。

## 5. 部署云函数

在开发者工具左侧资源管理器中展开 `cloudfunctions`，依次部署：

1. `getUserInfo`
2. `publishPost`
3. `updatePost`
4. `deletePost`
5. `toggleLike`
6. `updateView`
7. `getCoverUrls`（跨用户封面临时地址，私有存储 ACL 的兼容函数）

对每个目录：

1. 右键。
2. 选择「上传并部署：云端安装依赖」。
3. 等待控制台显示部署成功。
4. 在云开发控制台「云函数」中确认 7 个函数都在当前环境里。

首次部署可能需要 30 秒左右。不要选择只上传部分文件或本地安装依赖的选项，除非你已经在本地执行过 `npm install`。

## 6. 编译与首次使用

1. 点击开发者工具「编译」。
2. 底部 TabBar 应出现「首页 / 发布 / 我的」三个入口。
3. 首次进入时，`getUserInfo` 会自动在 `users` 中创建当前用户，默认昵称为「微信用户」。
4. 进入「我的」→「编辑资料」，可以修改昵称和头像。
5. 进入「发布」，填写标题、正文、分类，选择封面后发布。
6. 返回首页，应能看到刚发布的文章；进入详情后可点赞、分享。

## 7. 常见问题

| 现象 | 可能原因 | 解决 |
| --- | --- | --- |
| 首页提示“文章加载失败” | 环境 ID 未填、集合不存在、网络/权限错误 | 检查 `config/index.js`、集合名和数据库安全规则 |
| 提示“云函数尚未部署” | 只创建了目录，没有上传 | 逐个右键上传并部署 7 个云函数 |
| 发布失败且提示集合未初始化 | 未创建 posts/users | 在云开发控制台创建集合 |
| 点赞后数字不变化 | toggleLike 未部署或 likes 集合不存在 | 查看云函数日志；确认 likes 规则和集合 |
| 我的点赞为空但确实点过赞 | likes 安全规则不允许当前查询，或旧数据缺少 openid | 使用本项目规则；新点赞会写入 openid |
| 他人文章封面空白 | 存储 ACL 为 PRIVATE，且 getCoverUrls 未部署 | 部署 getCoverUrls；长期方案见 `docs/cross-user-image-fix.md` |
| 修改存储权限提示“当前套餐无法执行此操作” | 套餐限制 `FreePackageDenied` | 在云开发控制台激活可用套餐后设置 READONLY |
| 头像按钮无反应 | 基础库低于 2.21.2，或隐私指引未配置 | 切换较高基础库；在管理后台配置隐私保护指引 |
| 真机选择图片被拦截 | 相册/隐私权限未声明 | 在小程序管理后台配置《用户隐私保护指引》 |
| 页面能打开但数据是空的 | 还没有文章，不是模拟数据问题 | 发布一篇；检查 posts 集合是否有记录 |

## 8. 配置完成检查

- [ ] AppID 是自己的
- [ ] `miniprogram/config/index.js` 中 `cloudEnvId` 已填写
- [ ] 3 个集合已创建
- [ ] 3 份安全规则已保存
- [ ] 索引已创建
- [ ] 云存储权限允许所有用户读，或已部署 `getCoverUrls` 兼容函数
- [ ] 7 个云函数已部署到同一个环境
- [ ] 开发者工具编译无报错
- [ ] 能发布、阅读、点赞、编辑和删除自己的文章