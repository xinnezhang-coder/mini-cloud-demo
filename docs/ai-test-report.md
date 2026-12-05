# 云笺 AI 功能测试报告

测试日期：2026-12-04  
测试环境：Windows、Python 3.13.14、FastAPI 0.115.6、Pydantic 2.10.4、微信开发者工具（本机）、cloud1 云环境

> **结论先行：后端 mock 链路、真实 Tool Calling 代码路径、AI 写作组件和 AI 助手页面均已实际跑通；由于当前环境没有真实 `DEEPSEEK_API_KEY`，DeepSeek 真实 API 调用尚未测试；由于没有 HTTPS 域名，真机 AI 访问尚未完成。不得把本报告写成真实大模型已验收。**

## 1. 测试范围

| 范围 | 是否执行 | 说明 |
| --- | --- | --- |
| Python 依赖安装、服务启动 | 是 | 本地 `.venv`，uvicorn 8000 |
| `/health` | 是 | mock 模式返回 `status: ok`, `mock_mode: true` |
| 标题生成 | 是 | mock 结果 3 个标题 |
| 摘要生成 | 是 | mock 结果，长度不超过 120 |
| 正文润色 | 是 | mock 结果，可回填正文 |
| Agent 工具调用 | 是 | 响应含 `tool_calls`、`recommend_category`、分类结果 |
| 多轮上下文 | 是 | 连续两轮 `history_count` 从 2 → 4 |
| 会话清空/隔离 | 是 | 清空后历史重新从 2 开始 |
| 参数校验 | 是 | 空内容、超长内容、非法 session_id 均 422 |
| 无 Key 且非 mock | 是 | `/health` degraded，写作/Agent 接口 503 |
| 小程序 AI 页面 | 是 | 开发者工具中实际发送两轮问题 |
| AI 写作组件 | 是 | 发布页实际生成标题/摘要/润色并回填；编辑页组件可加载 |
| 原有博客功能 | 是 | 首页、详情、发布/编辑页面编译与页面数据检查 |
| 真实 DeepSeek 调用 | **否** | 当前无真实 Key |
| 真机 AI 访问 | **否** | 当前无 HTTPS 域名 |

## 2. 后端自动测试

命令：

```powershell
cd D:\Wechat_BlogProject\AI-Backend
.\.venv\Scripts\python.exe -m pytest -q
```

结果：

```text
...........                                                              [100%]
11 passed
```

覆盖：

1. 健康检查 mock 状态；
2. 生成 3 个标题；
3. 摘要与润色；
4. 空内容 / 超长内容被拒绝；
5. 无 Key 且非 mock 时健康检查降级、写作接口 503；
6. `recommend_category` 工具分类；
7. 工具参数校验（空参数、额外字段）；
8. Agent 首轮触发工具；
9. 第二轮保留上下文；
10. 两个 session 相互隔离；
11. 清空会话和非法 session_id。

## 3. 本地 HTTP 接口实测

后端以 `AI_MOCK=true` 启动，使用真实 HTTP 请求：

| 请求 | 状态 | 观察结果 |
| --- | --- | --- |
| `GET /health` | 200 | `mock_mode=true`，`llm_configured=false` |
| `POST /api/ai/generate-title` | 200 | 3 个标题，`mock=true` |
| `POST /api/ai/generate-summary` | 200 | 摘要非空，长度 ≤120 |
| `POST /api/ai/polish` | 200 | 润色正文非空 |
| `POST /api/agent/chat`（第一轮） | 200 | `tool_called=true`，工具名 `recommend_category`，分类“技术学习” |
| `POST /api/agent/chat`（第二轮） | 200 | 分类“生活随笔”，`history_count=4` |
| `DELETE /api/agent/session/{id}` | 200 | 清空成功 |
| 清空后再次提问 | 200 | `history_count=2` |
| 空正文 | 422 | `VALIDATION_ERROR` |
| 非法 session_id | 422 | `VALIDATION_ERROR` |
| 无 Key + `AI_MOCK=false` 的 `/health` | 200 | `status=degraded` |
| 无 Key + `AI_MOCK=false` 的写作接口 | 503 | `AI_NOT_CONFIGURED` |
| 无 Key + `AI_MOCK=false` 的 Agent 接口 | 503 | `AI_NOT_CONFIGURED` |

说明：以上状态码和字段来自本地 mock provider；真实 DeepSeek 版本尚未执行。

## 4. 小程序端实测

### 4.1 AI 助手页面

在微信开发者工具中打开 `pages/ai-assistant/ai-assistant`：

1. 页面显示“本地模拟模式 · 工具链路”；
2. 输入“我写了一篇 Python 学习经验的文章，应该放在哪个分类？”；
3. 页面获得 assistant 回复，`toolCalled=true`，`toolName=recommend_category`，`toolCategory=技术学习`；
4. 再问“那如果是一篇周末散步的生活随笔呢？”，回复推荐“生活随笔”，会话未丢失；
5. 后端日志记录工具调用，响应含 `duration_ms`；
6. 页面上的工具标记显示为“已调用 recommend_category → 技术学习”。

### 4.2 AI 写作组件

在发布页 `pages/publish/publish` 中：

1. 页面数据注入 108 字正文；
2. `ai-writing` 组件收到 `content`；
3. 点击“生成标题”，返回 3 个标题，`mock=true`；
4. 点击第一条“使用”，页面 `form.title` 更新，`titleCount=26`；
5. 点击“生成摘要”，返回摘要，`mock=true`；
6. 点击“润色正文”，返回润色结果，`mock=true`；
7. 模拟确认后调用页面 `onAiContent`，`form.content` 与润色结果完全一致，`contentCount=108`；
8. 编辑页 `pages/edit/edit` 加载本人文章，`selectComponent('#aiWriting')` 能找到组件，正文长度与文章一致。

组件没有自动覆盖原内容；标题/摘要需要点击“使用”，润色需要确认“替换正文”。

### 4.3 原有页面

- 微信开发者工具 CLI `preview` 编译成功，AI 版本包体约 **185.7 KB**；
- 首页、详情、发布、编辑、个人中心原页面代码保留；
- 回归检查首页加载 4 篇文章，详情页正常打开，`coverBroken=false`；
- 新增 AI 助手页不加入 TabBar，原有三个 Tab 不变；
- 原有云开发数据库集合、云函数、封面逻辑未改动。

## 5. 尚未执行的测试

### 5.1 真实 DeepSeek

没有真实 Key，因此未执行真实的 `/chat/completions` 和真实模型 Tool Calling。真实模型可能存在的差异：

- 模型是否稳定按 JSON 返回；
- 是否在分类问题中稳定调用工具；
- 工具参数格式是否符合 Pydantic；
- 超时、限流和 401 的实际表现。

配置真实 Key 后，至少应重新执行：

```powershell
$env:AI_MOCK = "false"
$env:DEEPSEEK_API_KEY = "sk-..."
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

然后在 `/docs` 或小程序中重新测试四条链路。

### 5.2 真机 AI

当前小程序 `aiBaseUrl` 是 `http://127.0.0.1:8000`，只适用于开发者工具。真机需要：

1. 后端部署到可访问的 HTTPS 域名；
2. 在微信公众平台配置 request 合法域名；
3. 将 `miniprogram/config/index.js` 的 `aiBaseUrl` 改为 HTTPS 地址；
4. 在真机上重新测试 AI 写作和 Agent。

### 5.3 生产化

- 会话目前是单进程内存，未测试多 worker；
- 未做公网鉴权、限流、内容审核；
- 未做压力测试，不提供吞吐量或时延指标；
- CORS 本地为 `*`，生产需要收窄。

## 6. 结论

本轮完成了“真实可运行代码路径”的后端和小程序接入：

- AI 写作三接口可用；
- Agent 通过真实的 `tools/tool_calls` 机制调用 Python 工具；
- 工具参数有 Pydantic 校验；
- 多轮上下文隔离、条数上限、清空功能可用；
- 原有博客功能保留，数据库集合结构未改变；
- 未配置真实 Key 和 HTTPS 的部分已明确标注，没有虚构通过结果。