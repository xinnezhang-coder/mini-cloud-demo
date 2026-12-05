# -*- coding: utf-8 -*-
"""Draw the AI-upgraded 云笺 architecture for the README."""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
W, H = 1800, 1020
BG = (251, 252, 250)
INK = (33, 48, 42)
MUTED = (102, 119, 111)
TEAL = (47, 111, 94)
TEAL_DARK = (31, 76, 64)
TEAL_SOFT = (232, 242, 236)
ACCENT = (198, 128, 84)
ACCENT_SOFT = (249, 238, 229)
BLUE = (82, 116, 133)
BLUE_SOFT = (235, 242, 245)
LINE = (211, 224, 217)
WHITE = (255, 255, 255)


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def text(draw, xy, value, size=24, color=INK, bold=False, anchor="mm", maxw=None):
    fnt = font(size, bold)
    if maxw:
        lines, cur = [], ""
        for ch in str(value):
            if ch == "\n":
                lines.append(cur)
                cur = ""
            elif not cur or fnt.getlength(cur + ch) <= maxw:
                cur += ch
            else:
                lines.append(cur)
                cur = ch
        if cur:
            lines.append(cur)
        value = "\n".join(lines)
    draw.multiline_text(xy, str(value), font=fnt, fill=color, anchor=anchor,
                        spacing=8, align="center")


def box(draw, xy, title, body="", fill=WHITE, outline=LINE, color=INK, title_size=27, body_size=21):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=22, fill=fill, outline=outline, width=3)
    if body:
        text(draw, ((x1 + x2) / 2, y1 + 42), title, title_size, color, True, maxw=x2 - x1 - 34)
        text(draw, ((x1 + x2) / 2, (y1 + 80 + y2) / 2), body, body_size, MUTED, maxw=x2 - x1 - 34)
    else:
        text(draw, ((x1 + x2) / 2, (y1 + y2) / 2), title, title_size, color, True, maxw=x2 - x1 - 34)


def arrow(draw, a, b, color=TEAL, label="", width=4):
    x1, y1 = a
    x2, y2 = b
    draw.line((x1, y1, x2, y2), fill=color, width=width)
    import math
    angle = math.atan2(y2 - y1, x2 - x1)
    head = 15
    draw.polygon([
        (x2, y2),
        (x2 - head * math.cos(angle - 0.42), y2 - head * math.sin(angle - 0.42)),
        (x2 - head * math.cos(angle + 0.42), y2 - head * math.sin(angle + 0.42)),
    ], fill=color)
    if label:
        text(draw, ((x1 + x2) / 2, (y1 + y2) / 2 - 20), label, 18, color, True, maxw=abs(x2 - x1) - 40)


img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
text(d, (900, 42), "云笺 · 基于大语言模型的 AI 智能博客助手", 38, TEAL_DARK, True)
text(d, (900, 82), "原生小程序 + 云开发原有业务 + 独立 Python/FastAPI AI 服务", 21, MUTED)

# user / mini program
box(d, (60, 125, 610, 700), "微信小程序（原生）", "", TEAL_SOFT, TEAL, TEAL_DARK, 31)
box(d, (90, 190, 580, 310), "发布页 + AI 写作组件", "标题 / 摘要 / 润色\n结果必须用户确认后写入", WHITE, LINE, INK, 25, 19)
box(d, (90, 340, 580, 460), "AI 助手聊天页", "多轮对话 / 工具调用状态\n清空会话", WHITE, LINE, INK, 25, 19)
box(d, (90, 490, 580, 610), "首页 / 个人中心入口", "进入 AI 助手\n不改变原有页面主流程", WHITE, LINE, INK, 25, 19)
text(d, (335, 655), "WXML · WXSS · JavaScript", 19, MUTED)
text(d, (335, 685), "只保存 AI 服务地址，不保存 API Key", 18, ACCENT)

# FastAPI
box(d, (700, 125, 1280, 700), "FastAPI AI-Backend", "", WHITE, TEAL, TEAL_DARK, 31)
box(d, (730, 190, 1250, 290), "AI 写作接口", "POST /api/ai/generate-title\n/generate-summary /polish", TEAL_SOFT, TEAL, INK, 24, 18)
box(d, (730, 315, 1250, 425), "Agent 接口", "POST /api/agent/chat\nDELETE /api/agent/session/{id}", BLUE_SOFT, BLUE, INK, 24, 18)
box(d, (730, 450, 1250, 550), "LLMService", "统一封装 DeepSeek / OpenAI-compatible\n请求超时、鉴权、异常映射", WHITE, LINE, INK, 24, 18)
box(d, (730, 575, 1250, 675), "AgentService + 内存会话", "工具调用循环 / 历史裁剪 / 会话隔离", ACCENT_SOFT, ACCENT, INK, 24, 18)

# tool box inside backend, to the right of agent
box(d, (1330, 470, 1735, 610), "Python 工具", "recommend_category\n参数 Pydantic 校验\n只执行固定函数，不执行模型代码", WHITE, ACCENT, INK, 24, 17)
arrow(d, (1250, 620), (1330, 560), ACCENT, "tool call", 3)
arrow(d, (1330, 500), (1250, 480), ACCENT, "tool result", 3)

# LLM
box(d, (1330, 160, 1735, 420), "DeepSeek API", "deepseek-chat\nOpenAI-compatible\n/chat/completions\ntools / tool_choice", TEAL_SOFT, TEAL, TEAL_DARK, 28, 19)
arrow(d, (1280, 300), (1330, 300), TEAL, "HTTPS", 4)
text(d, (1532, 650), "API Key 只在后端环境变量", 18, ACCENT, True)
text(d, (1532, 680), "AI_MOCK=true 时不请求真实模型", 17, MUTED)

# cloud
box(d, (60, 760, 1740, 950), "原有微信云开发 cloud1（保持不变）", "", (247, 243, 234), ACCENT, INK, 28)
box(d, (90, 825, 470, 915), "云数据库", "posts / users / likes", WHITE, LINE, INK, 23, 18)
box(d, (510, 825, 910, 915), "云函数（7 个）", "用户 / 文章 / 点赞 / 封面", WHITE, LINE, INK, 23, 18)
box(d, (950, 825, 1330, 915), "云存储", "covers / avatars", WHITE, LINE, INK, 23, 18)
box(d, (1370, 825, 1710, 915), "身份与规则", "OPENID / CUSTOM", WHITE, LINE, INK, 23, 18)
arrow(d, (335, 700), (335, 760), ACCENT, "原有云开发调用", 3)

text(d, (900, 985), "AI 生成内容只进入表单，用户点击“使用/替换”后才写回文章；AI 后端不直接修改云数据库。", 20, MUTED)
img.save(os.path.join(OUT, "ai-architecture.png"), dpi=(220, 220))
print("saved", os.path.join(OUT, "ai-architecture.png"))