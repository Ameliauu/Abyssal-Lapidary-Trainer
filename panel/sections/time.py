# -*- coding: utf-8 -*-
"""「时间」区块：时间暂停开关（全程冻结，关掉才恢复）、当前游戏时间、拦截计数。"""
import theme
from .base import Section


class TimeSection(Section):
    key = "time"
    title = "时间"
    commands = ("pause",)

    HEIGHT = 142

    def __init__(self, app):
        Section.__init__(self, app)
        self.paused = False

    def height(self):
        return self.HEIGHT

    def snapshot(self):
        return (self.paused,)

    def on_init(self, st):
        self.paused = st["paused"]

    # ---------------- 交互 ----------------
    def toggle(self):
        if not self.app.connected():
            return
        self.paused = not self.paused
        self.app.send("pause", "1" if self.paused else "0")
        self.app.redraw()

    # ---------------- 绘制 ----------------
    def draw(self, c, x0, y0, x1, y1, focused):
        app = self.app
        f = app.fonts
        st = app.state if app.connected() else None
        on = self.paused
        theme.card(c, x0, y0, x1, y1,
                   outline=theme.LINE_FOCUS if focused else theme.LINE)
        theme.card_header(c, x0, y0, x1, self.title, f)

        # 开关行（整行可点）
        ty0, ty1 = y0 + 44, y0 + 102
        box_fill = "#20252f"
        if app.hover == "t_toggle":
            box_fill = theme.CARD_HI
        theme.rrect(c, x0 + 14, ty0, x1 - 14, ty1, 10, fill=box_fill,
                    outline=theme.ACCENT if on else theme.LINE)
        c.create_text(x0 + 28, ty0 + 19, anchor="w", text="时间暂停",
                      fill=theme.TEXT, font=f.bold)
        c.create_text(x0 + 28, ty0 + 40, anchor="w",
                      text="全程冻结：操作工具也不走，关掉才恢复",
                      fill=theme.SUB, font=f.small)
        theme.toggle(c, x1 - 72, ty0 + 29, on)
        app.add_hit("t_toggle", x0 + 14, ty0, x1 - 14, ty1, clickable=True,
                    on_down=lambda x, y: self.toggle())

        # 信息行
        iy = y0 + 121
        if st:
            day = st["day"] if st["day"] >= 0 else "?"
            hms = st["hms"] or "--:--"
            c.create_text(x0 + 14, iy, anchor="w", text="游戏时间 第%s天 %s" % (day, hms),
                          fill=theme.GOLD if on else theme.SUB, font=f.small)
            if not st["hooks"]:
                c.create_text(x1 - 14, iy, anchor="e", text="时间钩子加载中…",
                              fill=theme.RED, font=f.small)
            else:
                c.create_text(x1 - 14, iy, anchor="e",
                              text="已拦截 %d 次时间推进" % st["blocked"],
                              fill=theme.DIM, font=f.small)
        else:
            c.create_text(x0 + 14, iy, anchor="w", text="等待游戏里的 Mod 回应…",
                          fill=theme.DIM, font=f.small)
