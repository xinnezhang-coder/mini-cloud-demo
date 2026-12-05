# AI 后端接口说明

Base URL（本地开发）：`http://127.0.0.1:8000`

完整启动与配置见 [AI-Backend/README.md](../AI-Backend/README.md)。所有接口均返回 JSON；错误统一为：

```json
{
  "success": false,
  "code": "AI_TIMEOUT",
  "message": "模型服务响应超时，请稍后重试。"
}
```

| HTTP | 路径 | 用途 | 鉴权 |
| --- | --- | --- | --- |
| GET | `/health` | 健康检查、mock/模型状态 | 无 |
| POST | `/api/ai/generate-title` | 生成 3 个标题 | 无（本地服务） |
| POST | `/api/ai/generate-summary` | 生成摘要 | 无（本地服务） |
| POST | `/api/ai/polish` | 润色正文 | 无（本地服务） |
| POST | `/api/agent/chat` | Agent 对话与工具调用 | session_id 隔离 |
| DELETE | `/api/agent/session/{session_id}` | 清空会话 | 无 |

## 1. 健康检查

```http
GET /health
```

```json
{
  "status": "ok",
  "app": "云笺 AI 服务",
  "environment": "development",
  "model": "mock",
  "mock_mode": true,
  "llm_configured": false,
  "message": "服务运行中，当前为本地模拟模式，不会调用真实大模型。"
}
```

无 Key 且 `AI_MOCK=false` 时返回 `status: degraded`，写作/Agent 接口返回 503。

## 2. 生成标题

```http
POST /api/ai/generate-title
Content-Type: application/json

{"content":"最近在学习 Python 的数据处理……"}
```

```json
{
  "success": true,
  "titles": ["标题一", "标题二", "标题三"],
  "model": "deepseek-chat",
  "mock": false
}
```

要求返回 3 个不重复标题；不足 3 个时服务返回 502 `AI_RESPONSE_FORMAT`。

## 3. 生成摘要

```http
POST /api/ai/generate-summary
```

请求同上。返回：

```json
{"success": true, "summary": "……", "model": "deepseek-chat", "mock": false}
```

摘要最多 120 字，以适配原有 `posts.summary` 字段限制；提示词要求 50—100 字。

## 4. 润色正文

```http
POST /api/ai/polish
```

返回：

```json
{"success": true, "polished": "润色后的完整正文", "model": "deepseek-chat", "mock": false}
```

后端不会直接写数据库，前端必须用户点击确认后才替换正文。

## 5. Agent 对话

```http
POST /api/agent/chat
Content-Type: application/json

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
      "arguments": {"content": "……"},
      "result": {
        "category": "技术学习",
        "reason": "文章中出现「python」等与技术学习相关的表达……",
        "confidence": "medium",
        "matched_keywords": ["python"],
        "scores": {"技术学习": 1, "生活随笔": 0, "学习笔记": 1, "其他": 0}
      },
      "error": null,
      "duration_ms": 1
    }
  ],
  "history_count": 2,
  "model": "deepseek-chat",
  "mock": false
}
```

`session_id` 规则：8—64 位，只允许 `A-Z a-z 0-9 _ -`。

## 6. 清空会话

```http
DELETE /api/agent/session/wx-session-001
```

```json
{"success": true, "session_id": "wx-session-001", "message": "会话上下文已清空。"}
```

## 7. 错误码

| HTTP | code | 说明 |
| --- | --- | --- |
| 422 | `VALIDATION_ERROR` | 输入为空、超长或 session_id 不合法 |
| 502 | `AI_UPSTREAM_ERROR` | 上游模型鉴权失败、限流或 HTTP 异常 |
| 502 | `AI_RESPONSE_FORMAT` | 模型没有返回合法 JSON / 3 个标题 / 润色文本 |
| 503 | `AI_NOT_CONFIGURED` | 未配置 Key 且未开启 mock |
| 504 | `AI_TIMEOUT` | 模型请求超时 |
| 500 | `INTERNAL_ERROR` | 未预期异常，不向前端暴露堆栈 |

## 8. 调用示例

```powershell
$body = @{ content = "最近在学习 Python 的数据处理……" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/ai/generate-title `
  -ContentType 'application/json; charset=utf-8' -Body $body
```

浏览器打开 <http://127.0.0.1:8000/docs> 可以直接调试。

## 9. 安全说明

- 接口本身没有面向公网的账号体系，默认只用于本地开发；上线前应增加网关鉴权、限流和 HTTPS。
- API Key 只在 FastAPI 后端环境变量中，`/health` 不返回 Key。
- Agent 只执行 `recommend_category` 白名单函数，不执行模型生成的代码。
- 会话保存在单进程内存中，重启丢失；多 worker 需要共享存储。