# 云笺 AI 后端（FastAPI）

这是「云笺——基于大语言模型的 AI 智能博客助手」新增的独立 Python 后端。它不替代原有微信云开发，只负责：

- AI 写作助手：生成标题、生成摘要、润色正文；
- AI Agent：通过真实的模型 Tool Calling 调用 `recommend_category` 工具；
- 多轮会话上下文管理和清空会话；
- 统一封装大模型调用、超时、鉴权和错误处理。

小程序端只保存服务地址，不保存任何模型 API Key。

## 1. 目录结构

```text
AI-Backend/
├── app/
│   ├── main.py                 FastAPI 入口、CORS、异常处理、/health
│   ├── config.py               环境变量配置
│   ├── api/
│   │   ├── writing.py          三个写作接口
│   │   └── agent.py            Agent 对话与会话清空
│   ├── services/
│   │   ├── llm_service.py      DeepSeek/OpenAI-compatible 统一客户端 + mock
│   │   ├── prompt_service.py   提示词
│   │   ├── writing_service.py  写作业务与 JSON 校验
│   │   └── agent_service.py    Tool Calling 循环 + 会话
│   ├── tools/
│   │   └── category_tool.py    recommend_category 及参数校验
│   └── schemas/
│       ├── request.py
│       └── response.py
├── tests/                      离线测试（不调用真实模型）
├── .env.example
├── .gitignore
├── requirements.txt
├── pytest.ini
└── README.md
```

## 2. 安装

要求 Python 3.10+，本项目实测使用 Python 3.13.14。

PowerShell：

```powershell
cd D:\Wechat_BlogProject\AI-Backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

如果 PowerShell 不允许激活脚本，也可以不激活，直接使用：

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## 3. 配置 DeepSeek

复制示例配置：

```powershell
Copy-Item .env.example .env
```

编辑 `.env`：

```dotenv
DEEPSEEK_API_KEY=sk-你的真实Key
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
AI_TIMEOUT_SECONDS=60
AI_MOCK=false
```

说明：

- `.env` 已在 `AI-Backend/.gitignore` 中忽略，禁止提交；
- 没有真实 Key 时不要把它写成假值，也不要声称已经真实调用；
- 也可以不创建 `.env`，直接设置环境变量：

```powershell
$env:DEEPSEEK_API_KEY = "sk-..."
$env:AI_MOCK = "false"
```

`DEEPSEEK_BASE_URL` 和 `DEEPSEEK_MODEL` 可替换为兼容 `/chat/completions` 的服务。

## 4. 启动

### 方式 A：没有 Key，本地模拟联调

```powershell
cd D:\Wechat_BlogProject\AI-Backend
$env:AI_MOCK = "true"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

此时：

- `/health` 返回 `mock_mode: true`；
- 三个写作接口和 Agent 接口可以走通；
- Agent 的 mock 会返回一个真实的 Tool Calling 测试链路；
- 响应中的 `mock` 为 `true`；
- **不能把这个结果说成真实大模型调用**。

### 方式 B：配置真实 Key

```powershell
cd D:\Wechat_BlogProject\AI-Backend
$env:AI_MOCK = "false"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

打开：

- 健康检查：<http://127.0.0.1:8000/health>
- Swagger 文档：<http://127.0.0.1:8000/docs>

## 5. 接口

所有错误都返回统一结构：

```json
{
  "success": false,
  "code": "AI_TIMEOUT",
  "message": "模型服务响应超时，请稍后重试。"
}
```

### GET /health

返回服务、模型、mock 模式和 Key 是否配置；不会返回 Key 本身。

### POST /api/ai/generate-title

```json
{ "content": "文章正文……" }
```

返回：

```json
{
  "success": true,
  "titles": ["标题一", "标题二", "标题三"],
  "model": "deepseek-chat",
  "mock": false
}
```

### POST /api/ai/generate-summary

```json
{ "content": "文章正文……" }
```

返回 50—100 字范围内的摘要，最多 120 字，保存到原有 `posts.summary` 限制内。

### POST /api/ai/polish

```json
{ "content": "文章正文……" }
```

返回：

```json
{ "success": true, "polished": "润色后的正文", "model": "deepseek-chat", "mock": false }
```

### POST /api/agent/chat

```json
{
  "session_id": "wx-session-001",
  "message": "我写了一篇 Python 学习经验的文章，应该放在哪个分类？"
}
```

返回：

```json
{
  "success": true,
  "session_id": "wx-session-001",
  "reply": "建议归入「技术学习」分类……",
  "tool_called": true,
  "tool_calls": [
    {
      "name": "recommend_category",
      "arguments": { "content": "……" },
      "result": { "category": "技术学习", "reason": "……" },
      "error": null,
      "duration_ms": 1
    }
  ],
  "history_count": 2,
  "model": "deepseek-chat",
  "mock": false
}
```

`session_id` 必须为 8—64 位字母、数字、下划线或短横线。会话保存在当前进程中，多个 worker 之间不共享。

### DELETE /api/agent/session/{session_id}

清空指定会话；下一次请求会从新上下文开始。

## 6. Agent 工具调用流程

1. 用户问题进入 `/api/agent/chat`；
2. `AgentService` 把系统提示、历史消息和新问题发送给模型，并传入 `recommend_category` 的 JSON Schema；
3. 模型返回 `tool_calls`；
4. 后端只执行白名单中的 `recommend_category`，不执行模型生成的任意代码；
5. 参数经 Pydantic 校验后，工具返回分类、理由、置信度和关键词；
6. 工具结果作为 `role: tool` 消息回传给模型；
7. 模型生成最终自然语言回复；
8. 前端显示最终回复，并展示“已调用 recommend_category”的调试标记。

## 7. 测试

离线测试不需要 API Key：

```powershell
cd D:\Wechat_BlogProject\AI-Backend
.\.venv\Scripts\python.exe -m pytest -q
```

测试覆盖：

- 健康检查；
- 标题、摘要、润色；
- 空输入和超长输入；
- 缺少 Key 时的 503；
- Agent 真实 Tool Calling 循环（mock provider）；
- 工具参数校验；
- 多轮上下文、会话隔离和清空。

测试详情见 [测试报告](../docs/ai-test-report.md)。

## 8. 安全与限制

- API Key 只在后端环境变量中，不进入小程序，不进入 Git；
- 不执行模型生成的代码；
- 工具参数有长度、类型和额外字段校验；
- 请求有超时、异常映射和统一错误结构；
- CORS 默认允许全部来源仅用于本地开发，生产应收窄 `ALLOWED_ORIGINS`；
- 会话使用进程内内存，重启即丢失；多 worker 部署需要 Redis 等共享存储；
- 未配置 HTTPS 域名时，小程序真机不能直接访问 `127.0.0.1`；微信开发者工具本地调试可临时关闭域名校验，真机需要 HTTPS 域名并在小程序后台配置 request 合法域名；
- 未提供真实 API Key 时，只能使用 mock 模式测试，报告不得写成真实模型通过。

架构图：[docs/ai-architecture/ai-architecture.png](../docs/ai-architecture/ai-architecture.png)。