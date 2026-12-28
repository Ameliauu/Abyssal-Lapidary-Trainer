# -*- coding: utf-8 -*-
"""「觉识」区块：锁定觉识开关（钉住当前值或调到的值，不涨也不掉，关掉才恢复）
+ 调整觉识（目标值滑块 + 觉识设为 N% / 直接拉满 100%）+ 当前觉识/锁定值显示。

交互跟「腐化」卡片一套：滑块选目标值，左边主按钮按当前目标值设，右边次按钮拉满 100%。
锁定中也能调：调到哪，钉住值就跟着改成哪（Mod 那边把锁定值换成调到的值）。
"""
import time
import theme
from .base import Section


class AwareSection(Section):
    key = "aware"
    title = "觉识"
    commands = ("aware_lock", "aware_set")

    HEIGHT = 182

    def __init__(self, app):
        Section.__init__(self, app)
        self.locked = False
        self.target_pct = 50          # 目标觉识 0..100（滑块，默认 50%）
        self._sx0 = 0                 # 滑块几何（draw 时更新，拖拽用）
        self._sx1 = 1

    def height(self):
        return self.HEIGHT

    def snapshot(self):
        st = self.app.state if self.app.connected() else None
        if st:
            return (self.locked, st["aware_locked"], round(st["aware_pct"], 2),
                    round(st["aware_lock_pct"], 2), st["aware_blocks"], st["aware_hooks"],
                    self.target_pct)
        return (self.locked, None, self.target_pct)

    def on_init(self, st):
        self.locked = st["aware_locked"]

    # ---------------- 交互 ----------------
    def toggle(self):
        if not self.app.connected():
            return
        self.locked = not self.locked
        self.app.send("aware_lock", "1" if self.locked else "0")
        self.app.redraw()

    def drag(self, x):
        f = max(0.0, min(1.0, (x - self._sx0) / float(self._sx1 - self._sx0)))
        v = int(round(f * 100))
        if v != self.target_pct:
            self.target_pct = v
            self.app.redraw()

    def release(self):
        pass

    def act_set(self):
        if not self.app.connected():
            return
        self.app.send("aware_set", "%d" % self.target_pct)
        self.app.flash_now("a_b1")

    def act_full(self):
        if not self.app.connected():
            return
        self.app.send("aware_set", "100")
        self.app.flash_now("a_b2")

    def _can_act(self):
        return bool(self.app.connected())

    # ---------------- 绘制 ----------------
    def draw(self, c, x0, y0, x1, y1, focused):
        app = self.app
        f = app.fonts
        st = app.state if app.connected() else None
        on = self.locked

        theme.card(c, x0, y0, x1, y1,
                   outline=theme.LINE_FOCUS if focused else theme.LINE)
        theme.card_header(c, x0, y0, x1, self.title, f)

        # 标题行右侧：当前觉识（百分比，GetAwarenessPercent 口径）
        if st and st["aware_pct"] >= 0:
            cur_s = "当前觉识 %.1f%%" % st["aware_pct"]
            cur_c = theme.GOLD if on else theme.SUB
        else:
            cur_s, cur_c = "当前觉识 --", theme.DIM
        c.create_text(x1 - 14, y0 + 16, anchor="e", text=cur_s, fill=cur_c, font=f.small)

        # 开关行（整行可点）：锁定觉识
        ty0, ty1 = y0 + 40, y0 + 80
        if app.hover == "a_toggle":
            box_fill = theme.CARD_HI
        else:
            box_fill = "#20252f"
        theme.rrect(c, x0 + 14, ty0, x1 - 14, ty1, 10, fill=box_fill,
                    outline=theme.ACCENT if on else theme.LINE)
        c.create_text(x0 + 28, ty0 + 13, anchor="w", text="锁定觉识",
                      fill=theme.TEXT, font=f.bold)
        if not st:
            sub, sub_c = "等待游戏里的 Mod 回应…", theme.DIM
        elif not st["aware_hooks"]:
            sub, sub_c = "觉识钩子加载中…", theme.RED
        elif on:
            val = st["aware_lock_pct"] if st["aware_lock_pct"] >= 0 else 0.0
            sub = "已钉在 %.1f%%，拦下 %d 次" % (val, st["aware_blocks"])
            sub_c = theme.GOLD
        else:
            sub, sub_c = "钉住当前值：不涨也不掉，关掉才恢复", theme.SUB
        c.create_text(x0 + 28, ty0 + 28, anchor="w", text=sub, fill=sub_c, font=f.small)
        theme.toggle(c, x1 - 72, ty0 + 20, on)
        app.add_hit("a_toggle", x0 + 14, ty0, x1 - 14, ty1, clickable=True,
                    on_down=lambda x, y: self.toggle())

        # 滑块行：目标觉识（跟腐化卡片的「单次增加」同一套）
        row_y = y0 + 104
        c.create_text(x0 + 14, row_y, anchor="w", text="目标觉识",
                      fill=theme.TEXT, font=f.text)
        sx0, sx1 = x0 + 96, x0 + 306
        self._sx0, self._sx1 = sx0, sx1
        theme.slider(c, sx0, sx1, row_y, self.target_pct / 100.0,
                     app.hover == "a_slider")
        c.create_text(x1 - 14, row_y, anchor="e", text="%d%%" % self.target_pct,
                      fill=theme.ACCENT_HI, font=f.bold)
        app.add_hit("a_slider", sx0 - 12, row_y - 16, sx1 + 12, row_y + 16,
                    on_down=lambda x, y: self.drag(x),
                    on_drag=lambda x, dx, dy: self.drag(x),
                    on_up=self.release)

        # 两个按钮：觉识设为 N% / 直接拉满 100%
        can = self._can_act()
        by0, by1 = y0 + 126, y0 + 166
        b1x0, b1x1 = x0 + 14, x0 + 205
        b2x0, b2x1 = x0 + 215, x1 - 14
        now = time.time()
        for bid, bx0, bx1, label, act in (
            ("a_b1", b1x0, b1x1, "觉识设为 %d%%" % self.target_pct, self.act_set),
            ("a_b2", b2x0, b2x1, "直接拉满 100%", self.act_full),
        ):
            hot = app.flash.get(bid, 0) > now
            if bid == "a_b1":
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
