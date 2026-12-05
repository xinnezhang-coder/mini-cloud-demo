# 云笺 · 基于大语言模型的 AI 智能博客助手

一个面向计算机专业课程设计的原生微信小程序博客项目。原有博客使用 WXML / WXSS / JavaScript / JSON 开发，后端基于微信小程序云开发：云数据库、云函数和云存储；新增独立 Python/FastAPI AI 后端，接入 DeepSeek 兼容大模型，实现 AI 写作助手和带真实 Tool Calling 的分类推荐 Agent。

> 项目名「云笺」取意“把日子写在云端”。页面采用青绿、米白和留白为主的轻量风格，重点保证可运行、可演示和可维护。

---

## 零、AI 升级说明（新增）

本轮在完整保留原有博客功能的基础上新增两个模块，不改动 `posts`、`users`、`likes` 集合结构，不改变原有发布、编辑、删除、点赞和封面逻辑。

### 0.1 新增功能

- **AI 写作助手**：发布页和编辑页增加 AI 卡片，可生成 3 个标题、50—100 字摘要、润色正文；AI 结果只在用户点击“使用/替换”后写入表单，润色替换前还会二次确认。
- **AI 助手页**：可从首页和“我的”进入，支持连续提问、会话隔离、工具调用标记和一键清空。
- **真实 Agent 工具调用**：后端把 `recommend_category` 的 JSON Schema 作为 `tools` 传给模型；模型返回 `tool_calls` 后，后端执行 Python 工具，再把 `role: tool` 的结果回传模型生成最终回答。不是用 if/else 假装 Agent。
- **上下文管理**：服务端按 `session_id` 保存最近消息，默认最多 10 条，支持 `DELETE /api/agent/session/{session_id}` 清空。
- **统一 LLM 封装**：DeepSeek 默认 `deepseek-chat`，API 地址和模型名可配置，后续可换兼容 OpenAI `/chat/completions` 的服务。

### 0.2 当前真实状态（重要）

| 项目 | 状态 |
| --- | --- |
| AI 后端代码 | 已完成，位于 `AI-Backend/` |
| 无 Key 的 mock 测试 | 已通过 11 项 pytest 测试，并完成开发者工具 UI 联调 |
| DeepSeek 真实 API 调用 | **尚未测试**，因为当前环境没有真实 `DEEPSEEK_API_KEY` |
| 小程序访问 AI 服务 | 当前配置为 `http://127.0.0.1:8000`，只适用于开发者工具本地联调 |
| 真机 AI 访问 | **未完成**；手机不能访问 localhost，需要 HTTPS 域名并在微信后台配置 request 合法域名 |
| 原有博客功能 | 保留；新增页面和组件不改变原有数据库集合 |
| 项目保护 | 开发前已完整备份到 `D:\Wechat_BlogProject_backup_20261204_1840`；原项目不是 Git 仓库，因此没有新建分支 |

**没有 API Key 时只能使用 mock，报告和演示中不得写成“真实大模型调用已通过”。** mock 响应会带 `mock: true`，AI 助手页会显示“本地模拟模式 · 工具链路”。

### 0.3 启动 AI 后端

```powershell
cd D:\Wechat_BlogProject\AI-Backend

# 首次安装
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 没有 Key：本地 mock 联调
$env:AI_MOCK = "true"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

有 Key 时复制 `.env.example` 为 `.env`，填写：

```dotenv
DEEPSEEK_API_KEY=sk-你的真实Key
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
AI_MOCK=false
```

然后以 `AI_MOCK=false` 启动。`.env` 已在 `AI-Backend/.gitignore` 中忽略，不要提交真实 Key。

健康检查：<http://127.0.0.1:8000/health>  
Swagger：<http://127.0.0.1:8000/docs>

### 0.4 配置小程序访问地址

打开 [miniprogram/config/index.js](miniprogram/config/index.js)，当前为：

```js
aiBaseUrl: 'http://127.0.0.1:8000',
aiTimeoutMs: 60000
```

- 开发者工具本地联调：保持 `127.0.0.1`，并在开发者工具中关闭“校验合法域名”（本项目本地配置已关闭 `urlCheck`）。
- 真机/线上：必须改成手机能访问的 **HTTPS** 地址，并在微信公众平台配置 request 合法域名；不能把 localhost 当作真机地址。
- 小程序端只配置地址，不配置任何 API Key。

### 0.5 测试 AI 写作

1. 启动 AI 后端（mock 或真实 Key）。
2. 微信开发者工具重新编译项目，打开“发布”页。
3. 在正文输入一段文章内容，点击 AI 卡片里的“生成标题”“生成摘要”“润色正文”。
4. 标题/摘要结果点击“使用”后才写入表单；润色点击“替换正文”会二次确认。
5. 打开“编辑”页，同样可以使用 AI 卡片；原有保存、删除逻辑不变。

### 0.6 测试 Agent 工具调用

1. 从首页“AI 助手”或“我的 → AI 智能助手”进入。
2. 输入“我写了一篇 Python 学习经验的文章，应该放在哪个分类？”。
3. 回复下方应出现“已调用 recommend_category → 技术学习”的工具标记。
4. 继续问“那如果是一篇周末散步的生活随笔呢？”，应保留上下文并推荐“生活随笔”。
5. 点右上角“清空”，下一次提问会使用新的 `session_id`。
6. 在 FastAPI 日志中可以看到工具调用记录；响应里的 `tool_calls` 包含参数、结果和耗时。

### 0.7 AI 相关文件

- `AI-Backend/`：FastAPI 后端、服务、工具、schema、测试。
- `AI-Backend/README.md`：安装、配置、接口、运行和限制。
- [docs/ai-api.md](docs/ai-api.md)：API 接口说明。
- [docs/ai-test-report.md](docs/ai-test-report.md)：本轮测试记录与未验证项。
- [docs/ai-architecture/ai-architecture.png](docs/ai-architecture/ai-architecture.png)：AI 升级架构图。
- `miniprogram/utils/ai.js`：小程序 AI 请求封装。
- `miniprogram/components/ai-writing/`：发布/编辑页写作助手。
- `miniprogram/pages/ai-assistant/`：AI 聊天页。

完整启动、接口、测试和限制请以 [AI-Backend/README.md](AI-Backend/README.md) 和 [docs/ai-test-report.md](docs/ai-test-report.md) 为准。

---

## 一、当前配置状态（原有云环境）

| 项目 | 当前状态 |
| --- | --- |
| 小程序 AppID | `wx925c6566c681d247`，已与 `project.config.json` 核对一致 |
| 云环境 | 名称 `cloud1`，环境 ID `cloud1-d1gz7r2sjf72be78e`，已写入 `miniprogram/config/index.js` |
| 云开发初始化 | `app.js` 通过 `wx.cloud.init({ env: 'cloud1-d1gz7r2sjf72be78e', traceUser: true })` 显式连接 cloud1 |
| 云数据库 | `posts`、`users`、`likes` 三个集合已创建 |
| 安全规则 | 三个集合均已设置为 CUSTOM 规则，并已在云端回读确认 |
| 数据库索引 | 7 个业务索引已创建并确认；users.openid、likes(postId+openid) 为唯一索引 |
| 云函数 | 7 个函数已部署到 cloud1：6 个业务函数 + 1 个封面签名函数，状态均为 `Active`，运行时 `Nodejs16.13` |
| 云存储 | 实际上传/读取/删除正常；当前 ACL 为 `PRIVATE`，已通过 `getCoverUrls` 云函数生成跨用户可访问的临时封面地址 |
| 图片跨用户 | 当前账号 A 能读取用户 B、C 的文章封面；已用无登录态 HTTP 请求验证封面 URL 返回 200 |
| 云函数联调 | 6 个业务云函数和封面签名函数均已真实调用通过，测试文章、点赞和封面已清理 |
| AI 后端 | `AI-Backend/` 已完成；当前只有 mock 测试，未配置真实 DeepSeek Key |
| 项目编译 | 已通过开发者工具 CLI `preview` 完整编译，AI 版本包体约 **185.7 KB** |

当前环境里的文章数据以云端实际为准；本轮回归检查读到 4 篇。**没有删除或改写这些文章数据**。跨用户封面的完整排查记录见 [docs/cross-user-image-fix.md](docs/cross-user-image-fix.md)。

项目没有编造任何环境 ID、AppSecret 或云函数配置。所有身份都来自 `cloud.getWXContext().OPENID`。

---

## 二、功能清单

### 首页
- 展示所有已发布文章，按发布时间倒序。
- 卡片展示封面、标题、摘要、作者、发布时间、阅读数、点赞数。
- 按「技术学习 / 生活随笔 / 学习笔记 / 其他」筛选。
- 下拉刷新、触底分页、空状态、加载状态、错误重试。
- 封面统一裁切；无封面时显示按分类配色的占位封面。

### 文章详情
- 标题、封面、正文、分类、作者昵称、发布时间、阅读时长。
- 云函数更新浏览量，刷新后数据持久化。
- 点赞 / 取消点赞，状态和数量写入云数据库。
- 分享给微信好友；点击分类进入分类页。

### 发布文章
- 标题、正文、分类、摘要（选填）。
- 从相册/相机选择封面，发布时上传到云存储。
- 必填校验、长度校验、图片大小校验。
- 发布成功后清空表单、返回首页并刷新列表。
- 发布失败保留用户已填写内容。

### 编辑 / 删除
- 「我的文章」只显示当前 OPENID 发布的文章。
- 编辑回填完整内容，支持替换或移除封面。
- 删除有二次确认，删除后清理关联点赞和封面文件。
- 前端和云函数双重校验作者身份，不能操作他人文章。

### 分类
- 四个预设分类：技术学习、生活随笔、学习笔记、其他。
- 首页分类筛选 + 独立分类浏览页。
- 分类页支持下拉刷新、分页、空状态。

### 个人中心
- 通过微信云开发自动识别 OPENID，无需账号密码。
- 首次进入自动初始化用户资料。
- 展示头像、昵称、文章数、点赞数。
- 使用 `open-type="chooseAvatar"` 修改头像，支持修改昵称。
- 我的文章、我的点赞、分类浏览、AI 智能助手入口。

---

## 三、页面结构

| 页面 | 路径 | 说明 |
| --- | --- | --- |
| 首页 | `pages/index/index` | TabBar，文章流与分类筛选 |
| 文章详情 | `pages/detail/detail` | 阅读、浏览量、点赞、分享 |
| 发布 | `pages/publish/publish` | TabBar，发布文章 |
| 编辑 | `pages/edit/edit` | 编辑/删除自己的文章 |
| 分类 | `pages/category/category` | 分类文章列表 |
| 我的 | `pages/user/user` | TabBar，资料与功能入口 |
| 我的文章 | `pages/my-posts/my-posts` | 自己文章的管理列表 |
| 我的点赞 | `pages/my-likes/my-likes` | 点赞过的文章 |
| AI 助手 | `pages/ai-assistant/ai-assistant` | AI 分类推荐、多轮对话、工具调用状态 |

底部 TabBar：**首页 / 发布 / 我的**。AI 助手不作为第四个 Tab，避免改变原有导航结构。

```text
D:\Wechat_BlogProject
├─ miniprogram/
│  ├─ app.js / app.json / app.wxss / sitemap.json
│  ├─ config/index.js              # 云环境 ID + AI 服务地址配置
│  ├─ utils/
│  │  ├─ cloud.js                  # 云函数、上传、错误提示封装
│  │  ├─ ai.js                     # AI 后端请求封装，不保存 API Key
│  │  ├─ constants.js              # 分类常量
│  │  ├─ format.js                 # 时间、摘要、展示字段格式化
│  │  ├─ cover.js                  # 跨用户封面临时地址解析与缓存
│  │  └─ post-query.js             # 文章分页、我的点赞联查
│  ├─ components/
│  │  ├─ post-card/                # 通用文章卡片
│  │  ├─ empty-state/              # 通用空状态
│  │  └─ ai-writing/               # 发布/编辑页 AI 写作助手
│  ├─ images/                      # TabBar 图标、分享封面
│  └─ pages/                       # 9 个页面（新增 AI 助手）
├─ AI-Backend/                      # 独立 FastAPI AI 后端
│  ├─ app/                          # 路由、服务、工具、schema
│  ├─ tests/                        # 离线测试
│  ├─ .env.example                  # Key 只写进本地 .env
│  └─ README.md
├─ cloudfunctions/
│  ├─ getUserInfo/
│  ├─ publishPost/
│  ├─ updatePost/
│  ├─ deletePost/
│  ├─ toggleLike/
│  ├─ updateView/
│  └─ getCoverUrls/                # 为公开文章封面签发临时 URL
├─ database/
│  ├─ schema.md                    # 集合结构与字段说明
│  ├─ indexes.md                   # 索引设计
│  ├─ *.rules.json                 # 三个集合与云存储的安全规则
│  └─ README.md
├─ docs/
│  ├─ deploy.md                    # 部署与运行教程
│  ├─ cloud-functions.md           # 云函数接口契约
│  ├─ cross-user-image-fix.md      # 跨用户封面问题排查与修复记录
│  ├─ test-checklist.md            # 核心功能测试清单
│  ├─ ai-api.md                    # AI 接口说明
│  ├─ ai-test-report.md            # AI 测试记录
│  └─ ai-architecture/             # AI 总体架构图与源文件
├─ project.config.json
├─ project.private.config.json
├─ _legacy_quickstart/             # 原 quickstart 模板备份，可删除
└─ README.md
```

---

## 四、打开与运行

当前项目已经连接到 cloud1，直接打开即可运行：

1. 用微信开发者工具打开 `D:\Wechat_BlogProject`。
2. 确认顶部云环境选择为 `cloud1`。
3. 点击「编译」。
4. 首次进入会自动初始化当前用户资料，然后可以发布文章、点赞和编辑文章。

当前配置已经完成，不需要重复创建环境或集合。以下场景才需要重新执行配置：

- 换到另一个小程序 AppID 或云环境；
- 误删了集合、安全规则、索引或云函数；
- 把项目迁移到另一台电脑的云环境。

迁移/重建步骤见 **[docs/deploy.md](docs/deploy.md)**。核心配置值：

```js
// miniprogram/config/index.js
cloudEnvId: 'cloud1-d1gz7r2sjf72be78e'
```

> `open-type="chooseAvatar"` 需要基础库 2.21.2 及以上；项目私有配置当前为 3.18.2。

---

## 五、数据库设计

三个集合的完整字段、示例和一致性设计见 **[database/schema.md](database/schema.md)**。

### posts
`title`、`content`、`cover`、`category`、`summary`、`authorId`、`authorName`、`createTime`、`updateTime`、`likes`、`views`。

### users
`openid`、`_openid`（平台字段，尽力写入）、`nickname`、`avatarUrl`、`createTime`、`updateTime`；`_id` 为 MD5(openid) 的 32 个十六进制字符。

### likes
`postId`、`openid`、`_openid`（平台字段，尽力写入）、`createTime`；`_id` 为 MD5(postId + "|" + openid) 的 32 个十六进制字符，从数据库层避免重复点赞。

### 关于 `_openid`

微信云开发中，**客户端直接 add 的记录才会自动写入 `_openid`；云函数属于管理端，不能依赖自动注入**。本项目所有写操作都在云函数内完成，所以：

- 云函数从 `cloud.getWXContext().OPENID` 获取真实身份；
- users / likes 同时保存业务字段 `openid`，并尽力写入 `_openid`；
- 查询和安全规则使用可信的 `openid` 字段，不依赖 `_openid` 是否落库。

这是本项目在“所有写操作必须经过云函数”和“使用 OPENID 识别用户”之间的兼容设计。控制台里 `_openid` 为空不影响运行。

### 索引

见 **[database/indexes.md](database/indexes.md)**：

- `posts.createTime` 降序
- `posts.category + createTime` 降序
- `posts.authorId + createTime` 降序
- `users.openid` 唯一
- `likes.postId`
- `likes.openid + createTime` 降序
- 建议 `likes.postId + openid` 唯一

### 安全规则

客户端只读，写操作一律经过云函数：

| 集合 | 读取 | 写入 |
| --- | --- | --- |
| posts | 所有人 | 禁止客户端写 |
| users | 禁止客户端读 | 禁止客户端写 |
| likes | 仅自己的记录（`doc.openid == auth.openid`） | 禁止客户端写 |

---

## 六、云函数设计

详细接口见 **[docs/cloud-functions.md](docs/cloud-functions.md)**。

| 云函数 | 作用 | 关键权限逻辑 |
| --- | --- | --- |
| `getUserInfo` | 获取/初始化用户，修改昵称头像 | OPENID 来自上下文，只更新自己的 users 文档 |
| `publishPost` | 发布文章 | `authorId` 服务端写入，`authorName` 从 users 读取 |
| `updatePost` | 修改文章 | 读取文章后校验 `authorId === OPENID` |
| `deletePost` | 删除文章及关联点赞/封面 | 校验作者身份，清理 likes |
| `toggleLike` | 点赞/取消 | 固定 `_id` 去重，重算 likes 计数并回写 |
| `updateView` | 增加浏览量 | `db.command.inc(1)` 原子更新 |

所有云函数统一返回：

```js
{ success: true, ...data }
{ success: false, code: 'ERROR_CODE', message: '中文提示' }
```

前端不会用本地模拟数据替代数据库。未配置云环境或云函数未部署时，页面会明确显示错误和重试入口。

---

## 七、核心实现与课程设计要点

1. **身份识别**：没有账号密码系统，`getWXContext().OPENID` 是唯一可信身份来源。
2. **越权防护**：发布时忽略前端 `authorId`；编辑/删除先读文章再比较作者 OPENID。
3. **点赞去重**：`MD5(postId + "|" + openid)` 固定 32 字符 `_id`，配合查询与建议的唯一索引，避免重复点赞。
4. **计数一致性**：点赞/取消后重新 `count()` likes 集合，再回写 `posts.likes`，避免简单的 `inc(±1)` 在并发下出现负数或漂移。
5. **浏览量**：只能通过 `updateView` 云函数原子递增，客户端安全规则禁止写 posts。
6. **文件管理**：封面先上传云存储，成功后将 fileID 写入数据库；上传路径包含本人 OPENID，云函数只允许引用和删除 `covers/<openid>/` 下的文件，避免误删他人封面。
7. **分页**：统一 `pageSize = 10`，首页、分类、我的文章、我的点赞都支持触底加载。
8. **页面体验**：卡片式布局、统一封面高度、骨架屏、空状态、错误重试和安全区适配。

---

## 八、验证与测试

### 已执行的静态验证

- 27 个 JavaScript 文件通过 `node --check`。
- 全部 JSON 配置可解析，无重复键/语法错误。
- 12 个 WXML 文件使用微信开发者工具自带的 `wcc` 编译器逐个编译通过。
- 13 个 WXSS 文件使用微信开发者工具自带的 `wcsc` 编译器逐个编译通过。
- 9 个页面、3 个组件、TabBar 三项、6 张 TabBar 图标、分享封面和所有页面跳转路径均存在。
- 所有 WXML 事件绑定都能在对应 JS 中找到处理函数。
- 所有 Markdown 文档相对链接可解析。

### 已执行的真实云环境验证（cloud1）

- `cloud1-d1gz7r2sjf72be78e` 已确认在环境列表中。
- `posts`、`users`、`likes` 集合已创建；当前云端 posts 以实际数据为准（本轮回归检查读到 4 篇）。
- 三份 CUSTOM 安全规则已在云端回读确认。
- 7 个业务索引已在云端回读确认，其中 users.openid 和 likes(postId+openid) 为唯一索引。
- 7 个云函数均状态为 `Active`，运行时 `Nodejs16.13`。
- `getUserInfo`：成功创建/读取当前微信用户；修改昵称/头像后恢复为默认资料，测试头像文件已删除。
- 云存储：测试封面实际上传、读取成功；删除文章后 fileID 返回 `STORAGE_FILE_NONEXIST`。
- `publishPost`：成功写入测试文章，`authorId` 与当前 OPENID 一致，封面 fileID 正确。
- `updateView`：浏览量从 0 增加到 1。
- `updatePost`：标题修改成功。
- `toggleLike`：点赞 → 取消 → 再点赞，`likes` 字段与 likes 集合文档数分别为 1 → 0 → 1。
- `deletePost`：删除后文章数为 0，关联点赞数为 0，封面文件被清理。
- 安全规则：客户端直接写 posts 被拒绝；客户端读取 users 被拒绝；未带 openid 条件的 likes 查询被拒绝。
- 首页、个人中心、发布页通过自动化启动检查，页面数据正常，无错误态。
- 跨用户封面：当前账号 A 读取 B、C 的 cloud:// 封面时，原 `getTempFileURL` 返回 `STORAGE_EXCEED_AUTHORITY`，确认根因是存储 ACL=PRIVATE。
- 修复后首页 3 篇文章均生成 `coverUrl`，A 打开 B 的文章详情 `coverBroken=false`；直接 HTTP GET B 的封面签名地址返回 `HTTP 200 image/jpeg`。
- 使用开发者工具 CLI `preview` 完整编译成功，AI 版本包体约 185.7 KB。

> 联调产生的测试文章、测试点赞和测试封面均已清理，临时 setup/diag/storage-manager 云函数也已删除。

### 仍建议补充的测试

- 使用两个微信账号验证“不能编辑/删除他人文章”的完整 UI 流程。
- 按 **[docs/test-checklist.md](docs/test-checklist.md)** 逐项验证下拉刷新、分页、空状态、图片选择、编辑删除二次确认等 UI 交互。
- 真机测试前完成《用户隐私保护指引》配置。
- 配置真实 `DEEPSEEK_API_KEY` 后，重新执行标题、摘要、润色和真实 Tool Calling 测试。
- 配置 HTTPS 域名后，把 `aiBaseUrl` 改成该域名并在微信后台配置 request 合法域名，再测试真机 AI。

---

## 九、常见问题

| 问题 | 快速定位 |
| --- | --- |
| 首页文章加载失败 | 检查 `cloudEnvId`、posts 集合、安全规则 |
| 提示云函数未部署 | 右键逐个上传部署 7 个云函数 |
| 发布失败 | 检查 posts/users 集合是否存在、云函数日志 |
| 点赞后数字不变 | 检查 likes 集合、toggleLike 日志、likes 索引 |
| 我的点赞为空 | 检查 likes 安全规则，确认记录中有 `openid` |
| 他人文章的封面空白 | 检查 getCoverUrls 是否部署；根因和权限方案见 [docs/cross-user-image-fix.md](docs/cross-user-image-fix.md) |
| 云存储权限无法修改 | 当前套餐 `FreePackageDenied`，先激活可用套餐再设置 READONLY |
| 头像按钮没反应 | 基础库是否 ≥ 2.21.2 |
| 数据库写入 `_openid` 为空 | 云函数创建记录的正常现象，本项目使用 `openid` 业务字段 |
| AI 写作提示“服务没有接通” | 检查 FastAPI 是否启动、`aiBaseUrl` 是否为 `127.0.0.1:8000`、开发者工具是否关闭合法域名校验 |
| AI 回复显示“本地模拟” | 后端以 `AI_MOCK=true` 启动；配置真实 Key 并设 `AI_MOCK=false` 后才会调用 DeepSeek |
| 真机 AI 请求失败 | 真机不能访问 localhost；需要 HTTPS 域名并配置 request 合法域名 |
| Agent 没有工具标记 | 检查模型是否支持 tools/tool_choice；查看 FastAPI 日志中的 tool_call 记录 |

更完整的排查表在 **[docs/deploy.md](docs/deploy.md)**。

---

## 十、交付清单

- [x] 原生小程序完整源代码
- [x] 9 个页面 + 3 个公共组件（新增 AI 助手页和 AI 写作组件）
- [x] 独立 Python FastAPI AI 后端
- [x] DeepSeek/OpenAI-compatible LLM 统一封装
- [x] AI 标题、摘要、润色接口
- [x] 真实 Tool Calling 分类推荐 Agent
- [x] 多轮会话、上下文隔离与清空
- [x] AI 后端离线测试与 mock UI 联调
- [x] 7 个云函数（6 个业务 + 封面签名）
- [x] 云数据库结构说明
- [x] 数据库安全规则与索引说明
- [x] 云开发环境配置说明
- [x] 项目运行教程
- [x] README 项目说明
- [x] AI 总体架构图与源文件
- [x] AI API 接口说明
- [x] AI 后端测试报告
- [x] 核心功能测试清单
- [x] AppID 与 cloud1 云环境 ID 配置
- [x] 云数据库集合、安全规则与索引
- [x] 7 个云函数部署到 cloud1
- [x] 云存储上传、读取、删除验证
- [x] 跨用户封面读取验证
- [x] 6 个业务云函数 + 封面签名函数真实云端联调
- [x] 完整项目预览编译（AI 版本约 185.7 KB）
- [x] 临时联调数据与临时云函数清理
- [ ] 真实 DeepSeek API 调用（当前没有 Key，未执行）
- [ ] 真机 AI 访问（当前没有 HTTPS 域名，未执行）

原 quickstart 模板已完整备份到 `_legacy_quickstart/`，没有被直接删除。确认新项目运行正常后，可以自行删除该备份目录。

---

## 十一、已知边界

- 正文按纯文本存储与展示，没有引入富文本编辑器/Markdown 渲染，降低依赖和兼容风险。
- 没有开发评论、关注、草稿箱、内容审核等扩展功能，保持课程设计范围清晰。
- 未接入微信内容安全接口；如果用于公开上线，建议在 `publishPost` / `updatePost` 中增加 `cloud.openapi.security.msgSecCheck`。
- 未实现多端同步的草稿保存。
- 浏览量按打开详情页的次数递增，未做防刷或按用户去重；如需生产级统计，可增加缓存或访问令牌。
- 当前 cloud1 云存储 ACL 仍为 `PRIVATE`，受套餐限制暂时不能改为 READONLY；跨用户封面通过 `getCoverUrls` 临时签名实现。激活可用套餐后可按 `docs/cross-user-image-fix.md` 配置真正的公开读。
- 真机发布前需要在小程序管理后台配置《用户隐私保护指引》（相册、头像等接口用途），详见 `docs/deploy.md`。