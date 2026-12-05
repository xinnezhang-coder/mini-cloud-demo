# -*- coding: utf-8 -*-
"""
课程设计报告六张系统设计图绘制脚本。
运行：python draw_diagrams.py
输出：../images/*.png（220 dpi）
说明：图中不重复写“图 x-x”标题，图题统一由 Word 题注生成。
"""
import os
import math
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(BASE, "..", "images"))
os.makedirs(OUT, exist_ok=True)

FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"

BG = (251, 252, 250)
INK = (33, 48, 42)
MUTED = (100, 118, 109)
TEAL = (47, 111, 94)
TEAL_DARK = (31, 76, 64)
TEAL_SOFT = (231, 241, 236)
ACCENT = (198, 128, 84)
ACCENT_SOFT = (249, 238, 229)
SAND = (247, 243, 234)
BLUE = (82, 116, 133)
BLUE_SOFT = (235, 242, 245)
LINE = (211, 224, 217)
WHITE = (255, 255, 255)


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def canvas(w, h):
    img = Image.new("RGB", (w, h), BG)
    return img, ImageDraw.Draw(img)


def wrap(text, fnt, max_width):
    result, current = [], ""
    for ch in str(text):
        if ch == "\n":
            result.append(current)
            current = ""
            continue
        candidate = current + ch
        if not current or fnt.getlength(candidate) <= max_width:
            current = candidate
        else:
            result.append(current)
            current = ch
    if current:
        result.append(current)
    return "\n".join(result)


def txt(draw, xy, content, size=28, color=INK, bold=False, anchor="mm",
        max_width=None, spacing=8, align="center"):
    fnt = font(size, bold)
    if max_width:
        content = wrap(content, fnt, max_width)
    draw.multiline_text(xy, content, font=fnt, fill=color, anchor=anchor,
                        spacing=spacing, align=align)


def box(draw, xy, title, body="", fill=WHITE, outline=LINE,
        title_color=INK, body_color=MUTED, radius=22,
        title_size=30, body_size=24, width=3):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)
    inner = x2 - x1 - 28
    if body:
        ty = y1 + 40
        txt(draw, ((x1 + x2) / 2, ty), title, title_size, title_color, True, max_width=inner)
        txt(draw, ((x1 + x2) / 2, (ty + y2) / 2 + 10), body, body_size, body_color,
            max_width=inner, spacing=10)
    else:
        txt(draw, ((x1 + x2) / 2, (y1 + y2) / 2), title, title_size,
            title_color, True, max_width=inner)


def chip(draw, xy, content, fill=TEAL_SOFT, color=TEAL_DARK, size=25):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=(y2 - y1) // 2, fill=fill, outline=None)
    txt(draw, ((x1 + x2) / 2, (y1 + y2) / 2), content, size, color)


def arrow(draw, a, b, color=TEAL, width=4, head=14, dash=False):
    x1, y1 = a
    x2, y2 = b
    if dash:
        length = math.hypot(x2 - x1, y2 - y1)
        if length:
            dx, dy = (x2 - x1) / length, (y2 - y1) / length
            pos = 0
            while pos < length:
                end = min(pos + 12, length)
                draw.line((x1 + dx * pos, y1 + dy * pos, x1 + dx * end, y1 + dy * end),
                          fill=color, width=width)
                pos = end + 9
    else:
        draw.line((x1, y1, x2, y2), fill=color, width=width)
    angle = math.atan2(y2 - y1, x2 - x1)
    draw.polygon([
        (x2, y2),
        (x2 - head * math.cos(angle - math.pi / 7), y2 - head * math.sin(angle - math.pi / 7)),
        (x2 - head * math.cos(angle + math.pi / 7), y2 - head * math.sin(angle + math.pi / 7)),
    ], fill=color)


def diamond(draw, center, w, h, content, fill=SAND, outline=ACCENT, size=27):
    cx, cy = center
    pts = [(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)]
    draw.polygon(pts, fill=fill)
    draw.line(pts + [pts[0]], fill=outline, width=3)
    txt(draw, center, content, size, INK, True, max_width=w - 40)


def save(img, name):
    path = os.path.join(OUT, name + ".png")
    img.save(path, "PNG", dpi=(220, 220))
    print("saved", path, img.size)


# ------------------------------------------------------------------ 2-1
def architecture():
    w, h = 1600, 930
    img, d = canvas(w, h)

    bands = [
        (30, 185, "用户层", (242, 237, 224)),
        (210, 390, "表现层", (235, 243, 238)),
        (415, 640, "云服务层", (246, 241, 231)),
        (665, 865, "数据层", (235, 243, 238)),
    ]
    for y1, y2, label, fill in bands:
        d.rounded_rectangle((40, y1, 132, y2), 21, fill=fill, outline=LINE, width=2)
        txt(d, (86, (y1 + y2) / 2), label, 29, TEAL_DARK, True, max_width=72)

    # 用户层
    box(d, (180, 55, 540, 160), "微信用户 A / B", "不同微信账号登录同一小程序", TEAL_SOFT, TEAL, TEAL_DARK, 27, 22)
    box(d, (590, 55, 980, 160), "微信小程序客户端", "WXML / WXSS / JS", WHITE, LINE, INK, 27, 22)
    box(d, (1030, 55, 1510, 160), "开发者工具 / 真机", "编译、预览、自动化与真机调试", WHITE, LINE, INK, 27, 22)
    arrow(d, (820, 160), (820, 210), TEAL)
    txt(d, (840, 185), "wx.cloud.init({ env: cloud1 })", 21, MUTED, anchor="lm")

    # 表现层
    pages = ["首页", "文章详情", "发布", "编辑", "分类", "个人中心", "我的文章", "我的点赞"]
    for i, p in enumerate(pages):
        x = 180 + (i % 4) * 235
        y = 238 + (i // 4) * 65
        chip(d, (x, y, x + 205, y + 48), p, TEAL_SOFT, TEAL_DARK, 24)
    box(d, (1130, 238, 1510, 352), "公共组件", "post-card\nempty-state", ACCENT_SOFT, ACCENT, INK, 26, 22)
    arrow(d, (820, 390), (820, 435), TEAL)

    # 云服务层
    box(d, (180, 455, 500, 605), "7 个云函数", "用户 / 文章 / 点赞 / 浏览\n封面签名", TEAL_SOFT, TEAL, TEAL_DARK, 28, 21)
    box(d, (540, 455, 850, 605), "云数据库", "posts / users / likes", WHITE, LINE, INK, 28, 21)
    box(d, (890, 455, 1200, 605), "云存储", "covers / avatars", ACCENT_SOFT, ACCENT, INK, 28, 21)
    box(d, (1240, 455, 1510, 605), "身份与规则", "OPENID\nCUSTOM 规则", WHITE, LINE, INK, 26, 20)
    txt(d, (846, 628), "客户端调用云函数、数据库和存储均使用同一个 cloud1 环境", 20, MUTED)
    arrow(d, (850, 640), (850, 680), TEAL)

    # 数据层
    box(d, (180, 700, 490, 830), "posts", "文章正文 / 摘要 / 分类\ncover / authorId / likes / views", WHITE, LINE, INK, 27, 20)
    box(d, (525, 700, 815, 830), "users", "openid / nickname\navatarUrl / createTime", WHITE, LINE, INK, 27, 20)
    box(d, (850, 700, 1140, 830), "likes", "postId / openid\ncreateTime", WHITE, LINE, INK, 27, 20)
    box(d, (1175, 700, 1510, 830), "云文件", "公开文章封面\n用户头像", ACCENT_SOFT, ACCENT, INK, 27, 20)
    save(img, "系统架构图")


# ------------------------------------------------------------------ 2-2
def module_tree():
    w, h = 1600, 900
    img, d = canvas(w, h)
    d.rounded_rectangle((540, 35, 1060, 120), 25, fill=TEAL, outline=TEAL_DARK, width=2)
    txt(d, (800, 78), "云笺个人博客系统", 33, WHITE, True)
    d.line((800, 120, 800, 170), fill=TEAL, width=4)

    modules = [
        ("首页模块", "文章列表\n分类筛选\n下拉刷新 / 分页", TEAL_SOFT, TEAL),
        ("文章阅读", "详情展示\n点赞 / 取消\n浏览量", WHITE, BLUE),
        ("发布管理", "发布文章\n编辑文章\n删除确认", ACCENT_SOFT, ACCENT),
        ("分类模块", "技术学习\n生活随笔\n学习笔记 / 其他", WHITE, BLUE),
        ("个人中心", "资料编辑\n我的文章\n我的点赞", TEAL_SOFT, TEAL),
    ]
    xs = [40, 350, 660, 970, 1280]
    d.line((80, 170, 1520, 170), fill=TEAL, width=3)
    for (title, body, fill, color), x in zip(modules, xs):
        cx = x + 135
        d.line((cx, 170, cx, 220), fill=color, width=3)
        box(d, (x, 220, x + 270, 450), title, body, fill, color, INK, 29, 23)

    d.rounded_rectangle((40, 500, 1560, 710), 22, fill=SAND, outline=LINE, width=2)
    txt(d, (800, 535), "公共支撑能力", 28, TEAL_DARK, True)
    supports = [
        ("原生页面", "WXML + WXSS + JS"),
        ("云函数", "7 个业务/签名函数"),
        ("云数据库", "3 个集合"),
        ("云存储", "封面 / 头像"),
        ("OPENID", "身份与权限"),
    ]
    for i, (title, body) in enumerate(supports):
        x = 75 + i * 300
        box(d, (x, 580, x + 265, 680), title, body, WHITE, LINE, INK, 22, 17)
    txt(d, (800, 780), "8 个页面 + 2 个公共组件，由 app.json 统一注册页面与 TabBar", 23, MUTED)
    txt(d, (800, 835), "云函数负责写操作与权限校验，客户端负责页面渲染和只读查询", 22, MUTED)
    save(img, "功能模块图")


# ------------------------------------------------------------------ 2-3
def er_diagram():
    w, h = 1600, 1100
    img, d = canvas(w, h)

    def entity(x, y, ww, hh, title, fields, color):
        d.rounded_rectangle((x, y, x + ww, y + hh), 20, fill=WHITE, outline=color, width=3)
        d.rounded_rectangle((x, y, x + ww, y + 58), 20, fill=color, outline=color, width=3)
        d.rectangle((x, y + 38, x + ww, y + 58), fill=color, outline=color)
        txt(d, (x + ww / 2, y + 29), title, 31, WHITE, True)
        yy = y + 100
        for field in fields:
            txt(d, (x + 26, yy), field, 27, INK, True, anchor="la")
            d.line((x + 22, yy + 18, x + ww - 22, yy + 18), fill=(245, 247, 244), width=1)
            yy += 36
        return (x, y, x + ww, y + hh)

    u = entity(40, 260, 380, 510, "users", [
        "_id", "openid（可信）", "_openid（平台）", "nickname", "avatarUrl", "createTime", "updateTime"
    ], TEAL)
    p = entity(590, 160, 430, 680, "posts", [
        "_id", "title", "content", "cover", "category", "summary", "authorId", "authorName",
        "createTime", "updateTime", "likes", "views"
    ], BLUE)
    l = entity(1180, 260, 380, 500, "likes", [
        "_id", "postId", "openid", "_openid（平台）", "createTime"
    ], ACCENT)

    # users—posts
    arrow(d, (420, 500), (590, 500), TEAL, 3)
    d.polygon([(475, 472), (535, 500), (475, 528)], fill=SAND, outline=ACCENT)
    d.polygon([(475, 472), (535, 500), (475, 528)], fill=SAND)
    d.line([(475, 472), (535, 500), (475, 528)], fill=ACCENT, width=2)
    txt(d, (505, 500), "发布", 23, INK, True)
    txt(d, (440, 462), "1", 26, TEAL, True)
    txt(d, (560, 462), "N", 26, TEAL, True)

    # posts—likes
    arrow(d, (1020, 500), (1180, 500), ACCENT, 3)
    d.polygon([(1060, 472), (1120, 500), (1060, 528)], fill=ACCENT_SOFT, outline=ACCENT)
    d.polygon([(1060, 472), (1120, 500), (1060, 528)], fill=ACCENT_SOFT)
    d.line([(1060, 472), (1120, 500), (1060, 528)], fill=ACCENT, width=2)
    txt(d, (1090, 500), "被点赞", 21, INK, True)
    txt(d, (1035, 462), "1", 26, ACCENT, True)
    txt(d, (1150, 462), "N", 26, ACCENT, True)

    # users—likes (route above posts)
    d.line((230, 260, 230, 105), fill=TEAL, width=3)
    d.line((230, 105, 1370, 105), fill=TEAL, width=3)
    d.line((1370, 105, 1370, 260), fill=TEAL, width=3)
    d.polygon([(600, 77), (690, 105), (600, 133)], fill=TEAL_SOFT, outline=TEAL)
    d.polygon([(600, 77), (690, 105), (600, 133)], fill=TEAL_SOFT)
    d.line([(600, 77), (690, 105), (600, 133)], fill=TEAL, width=2)
    txt(d, (645, 105), "用户点赞", 22, INK, True)
    txt(d, (260, 75), "1", 25, TEAL, True)
    txt(d, (1340, 75), "N", 25, TEAL, True)

    txt(d, (800, 920), "users.openid → posts.authorId；users.openid → likes.openid；posts._id → likes.postId", 22, MUTED)
    txt(d, (800, 962), "likes 以 MD5(postId + openid) 固定 _id，并建立 (postId, openid) 唯一索引。", 21, MUTED)
    txt(d, (800, 1010), "公众号、文章与点赞均使用文档集合，不使用传统关系数据库表。", 21, MUTED)
    save(img, "数据库ER图")


# ------------------------------------------------------------------ 2-4
def publish_flow():
    w, h = 1500, 1850
    img, d = canvas(w, h)
    cx = 620

    d.rounded_rectangle((530, 30, 710, 100), 32, fill=TEAL, outline=TEAL_DARK, width=2)
    txt(d, (620, 65), "开始", 28, WHITE, True)
    arrow(d, (620, 100), (620, 135), TEAL)

    box(d, (300, 135, 940, 245), "填写文章表单", "标题 / 正文 / 分类 / 摘要", WHITE, LINE, INK, 29, 23)
    arrow(d, (620, 245), (620, 285), TEAL)
    box(d, (300, 285, 940, 395), "选择封面（可选）", "相册或相机；本地临时路径预览", WHITE, LINE, INK, 29, 23)
    arrow(d, (620, 395), (620, 435), TEAL)
    diamond(d, (620, 500), 440, 130, "前端校验通过？")
    txt(d, (645, 525), "是", 23, TEAL, anchor="lm")
    arrow(d, (620, 565), (620, 605), TEAL)
    arrow(d, (840, 500), (1120, 500), ACCENT)
    txt(d, (960, 472), "否", 23, ACCENT)
    box(d, (1120, 435, 1450, 565), "提示错误", "保留已填写内容\n不写数据库", ACCENT_SOFT, ACCENT, INK, 25, 20)
    arrow(d, (1120, 530), (950, 530), ACCENT, dash=True)
    d.line((950, 530, 950, 760), fill=ACCENT, width=3)
    arrow(d, (950, 760), (620, 760), ACCENT)

    box(d, (300, 605, 940, 735), "上传封面到云存储", "covers/<openid>/<时间戳随机>.<ext>", ACCENT_SOFT, ACCENT, INK, 28, 21)
    arrow(d, (620, 735), (620, 775), ACCENT)
    box(d, (300, 775, 940, 885), "获得 fileID", "未选择封面时 cover 为空字符串", WHITE, LINE, INK, 28, 21)
    arrow(d, (620, 885), (620, 925), TEAL)
    box(d, (300, 925, 940, 1055), "调用 publishPost 云函数", "title / content / category / summary / cover", TEAL_SOFT, TEAL, INK, 28, 21)
    arrow(d, (620, 1055), (620, 1095), TEAL)
    diamond(d, (620, 1160), 470, 130, "云端校验通过？")
    txt(d, (645, 1185), "是", 23, TEAL, anchor="lm")
    arrow(d, (620, 1225), (620, 1265), TEAL)
    arrow(d, (855, 1160), (1120, 1160), ACCENT)
    txt(d, (970, 1132), "否", 23, ACCENT)
    box(d, (1120, 1095, 1450, 1225), "返回业务错误", "INVALID_* 等\n前端提示并保留表单", ACCENT_SOFT, ACCENT, INK, 23, 18)

    box(d, (300, 1265, 940, 1395), "查询 users 取得作者昵称", "authorId 取 OPENID，忽略前端身份字段", WHITE, LINE, INK, 27, 20)
    arrow(d, (620, 1395), (620, 1435), TEAL)
    box(d, (300, 1435, 940, 1565), "写入 posts 集合", "likes=0、views=0、createTime 为服务端时间", TEAL_SOFT, TEAL, INK, 27, 20)
    arrow(d, (620, 1565), (620, 1605), TEAL)
    d.rounded_rectangle((410, 1605, 830, 1675), 35, fill=TEAL, outline=TEAL_DARK, width=2)
    txt(d, (620, 1640), "成功返回首页并刷新列表", 24, WHITE, True)

    d.rounded_rectangle((1120, 1300, 1450, 1540), 18, fill=WHITE, outline=LINE, width=2)
    txt(d, (1285, 1338), "失败处理", 23, ACCENT, True)
    txt(d, (1285, 1440), "上传失败 → 提示重试\n云函数失败 → 保留表单\n成功后 → 清空表单并切回首页", 19, MUTED, max_width=280)
    save(img, "业务流程图")


# ------------------------------------------------------------------ 3-1
def sequence():
    w, h = 1700, 1120
    img, d = canvas(w, h)
    actors = [
        ("小程序页面", 190, TEAL),
        ("云存储", 540, ACCENT),
        ("publishPost", 880, BLUE),
        ("users 集合", 1210, TEAL),
        ("posts 集合", 1530, BLUE),
    ]
    for label, x, color in actors:
        d.rounded_rectangle((x - 125, 40, x + 125, 125), 18, fill=color, outline=color, width=2)
        txt(d, (x, 82), label, 25, WHITE, True, max_width=220)
        d.line((x, 125, x, 1010), fill=LINE, width=2)
        d.line((x, 125, x, 1010), fill=LINE, width=2)

    def msg(y, x1, x2, label, color=TEAL, dash=False):
        arrow(d, (x1, y), (x2, y), color, 3, dash=dash, head=12)
        txt(d, ((x1 + x2) / 2, y - 20), label, 20, color, True, max_width=abs(x2 - x1) - 20)

    msg(195, 190, 540, "uploadFile(covers/<openid>/...)", ACCENT)
    msg(245, 540, 190, "fileID", ACCENT, True)
    msg(315, 190, 880, "callFunction(publishPost)", TEAL)
    msg(355, 880, 1210, "where({ openid }).get()", TEAL)
    msg(405, 1210, 880, "nickname → authorName", TEAL, True)
    msg(490, 880, 1530, "add({ authorId: OPENID, ... })", BLUE)
    msg(540, 1530, 880, "postId", BLUE, True)
    msg(620, 880, 190, "success: true, postId", TEAL, True)

    d.arc((140, 690, 240, 790), 0, 300, fill=TEAL, width=3)
    arrow(d, (205, 735), (195, 770), TEAL)
    txt(d, (265, 735), "switchTab 首页，刷新文章列表", 20, TEAL, True, anchor="lm", max_width=360)

    d.rounded_rectangle((90, 820, 1610, 1000), 18, fill=WHITE, outline=LINE, width=2)
    txt(d, (112, 850), "说明", 23, TEAL_DARK, True, anchor="la")
    txt(d, (112, 905), "投稿：先上传封面取得 fileID，再由云函数写入 posts。authorId 来自 cloud.getWXContext().OPENID，不接受前端传入。",
        20, MUTED, anchor="la", max_width=1460)
    txt(d, (112, 955), "阅读：封面由 getCoverUrls 生成临时 HTTPS 地址；数据库原字段仍为 fileID，不写回临时 URL。",
        20, MUTED, anchor="la", max_width=1460)
    save(img, "云开发时序图")


# ------------------------------------------------------------------ 4-1
def test_flow():
    w, h = 1500, 1650
    img, d = canvas(w, h)
    cx = 600

    d.rounded_rectangle((500, 30, 700, 100), 32, fill=TEAL, outline=TEAL_DARK, width=2)
    txt(d, (600, 65), "开始测试", 27, WHITE, True)
    arrow(d, (600, 100), (600, 140), TEAL)
    box(d, (280, 140, 920, 250), "准备环境", "cloud1 / 7 个云函数 / 3 个集合 / 测试账号", TEAL_SOFT, TEAL, INK, 27, 20)
    arrow(d, (600, 250), (600, 290), TEAL)
    box(d, (280, 290, 920, 400), "设计测试用例", "功能、权限、异常、跨用户图片", WHITE, LINE, INK, 27, 20)
    arrow(d, (600, 400), (600, 440), TEAL)
    diamond(d, (600, 505), 440, 130, "功能测试全部通过？")
    txt(d, (625, 530), "是", 22, TEAL, anchor="lm")
    arrow(d, (600, 570), (600, 610), TEAL)
    arrow(d, (820, 505), (1090, 505), ACCENT)
    txt(d, (940, 477), "否", 22, ACCENT)
    box(d, (1090, 440, 1440, 570), "定位与修复", "云函数日志\n最小改动后回归", ACCENT_SOFT, ACCENT, INK, 23, 18)
    arrow(d, (1090, 535), (930, 535), ACCENT, dash=True)
    d.line((930, 535, 930, 635), fill=ACCENT, width=3)
    arrow(d, (930, 635), (600, 635), ACCENT)
    box(d, (280, 610, 920, 720), "执行权限与异常测试", "客户端写入拒绝 / 越权删除 / 图片缺失", WHITE, LINE, INK, 26, 20)
    arrow(d, (600, 720), (600, 760), TEAL)
    diamond(d, (600, 825), 440, 130, "权限测试通过？")
    txt(d, (625, 850), "是", 22, TEAL, anchor="lm")
    arrow(d, (600, 890), (600, 930), TEAL)
    arrow(d, (820, 825), (1090, 825), ACCENT)
    txt(d, (940, 797), "否", 22, ACCENT)
    box(d, (1090, 760, 1440, 890), "修复安全规则", "重新部署云函数\n复核数据库规则", ACCENT_SOFT, ACCENT, INK, 22, 17)
    box(d, (280, 930, 920, 1040), "执行跨用户封面测试", "A 看 B/C，B 看 A；签名 URL 返回 200", WHITE, LINE, INK, 26, 20)
    arrow(d, (600, 1040), (600, 1080), TEAL)
    diamond(d, (600, 1145), 440, 130, "跨用户测试通过？")
    txt(d, (625, 1170), "是", 22, TEAL, anchor="lm")
    arrow(d, (600, 1210), (600, 1250), TEAL)
    arrow(d, (820, 1145), (1090, 1145), ACCENT)
    txt(d, (940, 1117), "否", 22, ACCENT)
    box(d, (1090, 1080, 1440, 1210), "修复封面链路", "检查 getCoverUrls\n检查签名与缓存", ACCENT_SOFT, ACCENT, INK, 22, 17)
    d.rounded_rectangle((360, 1280, 840, 1370), 28, fill=TEAL, outline=TEAL_DARK, width=2)
    txt(d, (600, 1325), "记录测试结果与截图", 24, WHITE, True)
    arrow(d, (600, 1370), (600, 1410), TEAL)
    d.rounded_rectangle((440, 1410, 760, 1480), 28, fill=TEAL_DARK, outline=TEAL_DARK, width=2)
    txt(d, (600, 1445), "结束", 28, WHITE, True)
    txt(d, (600, 1540), "未通过项必须记录原因并回归，不能以删除功能或绕过错误代替修复。", 20, MUTED)
    save(img, "系统测试流程图")


if __name__ == "__main__":
    architecture()
    module_tree()
    er_diagram()
    publish_flow()
    sequence()
    test_flow()