# -*- coding: utf-8 -*-
"""「腐化」区块：调单次增加量，给目标矿石加腐化 / 直接拉满。"""
import time
import theme
from .base import Section


class CorruptionSection(Section):
    key = "corrupt"
    title = "腐化"
    commands = ("corrupt_step", "corrupt_full", "set_step")

    HEIGHT = 138

    def __init__(self, app):
        Section.__init__(self, app)
        self.step_pct = 10            # 1..100
        self._sx0 = 0                 # 滑块几何（draw 时更新，拖拽用）
        self._sx1 = 1

    def height(self):
        return self.HEIGHT

    def snapshot(self):
        return (self.step_pct,)

    def on_init(self, st):
        self.step_pct = int(round(min(1.0, max(0.01, st["step"])) * 100))

    # ---------------- 交互 ----------------
    def drag(self, x):
        f = max(0.0, min(1.0, (x - self._sx0) / float(self._sx1 - self._sx0)))
        v = int(round(1 + f * 99))
        if v != self.step_pct:
            self.step_pct = v
            self.app.redraw()

    def release(self):
        self.app.send("set_step", "%.2f" % (self.step_pct / 100.0))

    def act_step(self):
        self.app.send("corrupt_step")
        self.app.flash_now("c_b1")

    def act_full(self):
        self.app.send("corrupt_full")
        self.app.flash_now("c_b2")

    def _can_act(self):
        app = self.app
        st = app.state if app.connected() else None
        return bool(st and (not st["busy"]) and st["target"])

    # ---------------- 绘制 ----------------
    def draw(self, c, x0, y0, x1, y1, focused):
        app = self.app
        f = app.fonts
        theme.card(c, x0, y0, x1, y1, fill=theme.CARD,
                   outline=theme.LINE_FOCUS if focused else theme.LINE)
        theme.card_header(c, x0, y0, x1, self.title, f)

        # 滑块行：单次增加
        row_y = y0 + 58
        c.create_text(x0 + 14, row_y, anchor="w", text="单次增加",
                      fill=theme.TEXT, font=f.text)
        sx0, sx1 = x0 + 96, x0 + 306
        self._sx0, self._sx1 = sx0, sx1
        theme.slider(c, sx0, sx1, row_y, (self.step_pct - 1) / 99.0,
                     app.hover == "c_slider")
        c.create_text(x1 - 14, row_y, anchor="e", text="%d%%" % self.step_pct,
                      fill=theme.ACCENT_HI, font=f.bold)
        app.add_hit("c_slider", sx0 - 12, row_y - 16, sx1 + 12, row_y + 16,
                    on_down=lambda x, y: self.drag(x),
                    on_drag=lambda x, dx, dy: self.drag(x),
                    on_up=self.release)

        # 两个按钮
        can = self._can_act()
        by0, by1 = y0 + 82, y0 + 122
        b1x0, b1x1 = x0 + 14, x0 + 205
        b2x0, b2x1 = x0 + 215, x1 - 14
        now = time.time()
        for bid, bx0, bx1, label, act in (
            ("c_b1", b1x0, b1x1, "腐化 +%d%%" % self.step_pct, self.act_step),
            ("c_b2", b2x0, b2x1, "直接拉满 100%", self.act_full),
        ):
            hot = app.flash.get(bid, 0) > now
            if bid == "c_b1":
                fill = theme.ACCENT_HI if (hot or app.hover == bid) else (
                    theme.ACCENT if can else theme.ACCENT_DK)
            else:
                fill = theme.CARD_HI if (can and (hot or app.hover == bid)) else theme.CARD
            theme.rrect(c, bx0, by0, bx1, by1, 8, fill=fill, outline="")
            c.create_text((bx0 + bx1) / 2, (by0 + by1) / 2, text=label,
                          fill=theme.WHITE if can else theme.DIM, font=f.bold)
            if can:
                app.add_hit(bid, bx0, by0, bx1, by1, clickable=True,
                            on_down=lambda x, y, fn=act: fn())
