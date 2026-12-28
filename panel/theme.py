# -*- coding: utf-8 -*-
"""界面主题：颜色、尺寸、字体，以及卡片 / 滑块 / 开关这些绘制原语。"""
import tkinter.font as tkfont

# ---------------------------------------------------------------------------
# 尺寸
# ---------------------------------------------------------------------------
W = 448                  # 面板宽度
PADX = 14                # 内容左右留白
GAP = 12                 # 区块（卡片）之间的间距
TITLE_H = 46             # 标题栏高度
FOOTER_H = 36            # 底部快捷键栏高度
HEADER_H = 32            # 卡片内小标题行高度（含下方分隔线）

# ---------------------------------------------------------------------------
# 颜色（深色 ImGui / 训练器风）
# ---------------------------------------------------------------------------
BG = "#14161b"
TITLE_BG = "#1c2028"
CARD = "#1c212a"
CARD_HI = "#242a36"
LINE = "#2b3240"
LINE_FOCUS = "#3d4760"
TEXT = "#e9edf5"
SUB = "#98a2b5"
DIM = "#677085"
ACCENT = "#4f8cff"
ACCENT_HI = "#74a4ff"
ACCENT_DK = "#2c3f6e"
GOLD = "#e3aa41"
GREEN = "#45c07a"
RED = "#e06060"
TRACK = "#343c4c"
WHITE = "#ffffff"

FONT_FAMILY = "Microsoft YaHei UI"


class Fonts(object):
    def __init__(self, root):
        fam = FONT_FAMILY
        self.title = tkfont.Font(root=root, family=fam, size=11, weight="bold")
        self.sec = tkfont.Font(root=root, family=fam, size=10, weight="bold")
        self.bold = tkfont.Font(root=root, family=fam, size=10, weight="bold")
        self.text = tkfont.Font(root=root, family=fam, size=10)
        self.small = tkfont.Font(root=root, family=fam, size=9)
        self.tiny = tkfont.Font(root=root, family=fam, size=8)
        self.big = tkfont.Font(root=root, family=fam, size=15, weight="bold")


def rrect(c, x0, y0, x1, y1, r, **kw):
    r = max(0, min(r, (x1 - x0) / 2.0, (y1 - y0) / 2.0))
    pts = [
        x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r,
        x1, y1 - r, x1, y1, x1 - r, y1, x0 + r, y1,
        x0, y1, x0, y1 - r, x0, y0 + r, x0, y0,
    ]
    return c.create_polygon(pts, smooth=True, splinesteps=12, **kw)


def ellipsis(s, n):
    return s if len(s) <= n else s[: max(0, n - 1)] + "…"


def clamp01(v):
    return max(0.0, min(1.0, v))


# ---------------------------------------------------------------------------
# 组件
# ---------------------------------------------------------------------------
def card(c, x0, y0, x1, y1, fill=CARD, outline=LINE):
    """一张圆角卡片，作为功能区块的底。"""
    return rrect(c, x0, y0, x1, y1, 10, fill=fill, outline=outline)


def card_header(c, x0, y0, x1, title, fonts):
    """卡片顶部的小标题行：金色小条 + 标题 + 下方分隔线。"""
    rrect(c, x0 + 14, y0 + 11, x0 + 17, y0 + 21, 1.5, fill=GOLD, outline="")
    c.create_text(x0 + 25, y0 + 16, anchor="w", text=title, fill="#c9d2e3", font=fonts.sec)
    c.create_line(x0 + 14, y0 + HEADER_H, x1 - 14, y0 + HEADER_H, fill=LINE)


def slider(c, x0, x1, cy, frac, hot):
    """横向滑块，frac 为 0..1 的位置。"""
    c.create_line(x0, cy, x1, cy, fill=TRACK, width=4, capstyle="round")
    kx = x0 + clamp01(frac) * (x1 - x0)
    if kx > x0 + 1:
        c.create_line(x0, cy, kx, cy, fill=ACCENT if hot else "#5a86e0", width=4, capstyle="round")
    c.create_oval(kx - 7, cy - 7, kx + 7, cy + 7, fill=WHITE,
                  outline=ACCENT_HI if hot else "")


def toggle(c, x, cy, on):
    """胶囊开关，x 为开关左缘，cy 为垂直中心。"""
    rrect(c, x, cy - 12, x + 44, cy + 12, 12, fill=ACCENT if on else TRACK, outline="")
    kx = x + 32 if on else x + 12
    c.create_oval(kx - 9, cy - 9, kx + 9, cy + 9, fill=WHITE, outline="")


def switch_text(c, x, cy, on):
    """开关右侧的状态词。"""
    return ("已开启" if on else "关闭"), (ACCENT_HI if on else DIM)
