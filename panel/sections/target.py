# -*- coding: utf-8 -*-
"""信息卡：当前目标矿石 —— 名字、腐化度、进度条、来源。"""
import theme
from .base import Section


class TargetSection(Section):
    key = "target"
    HEIGHT = 84

    def height(self):
        return self.HEIGHT

    def draw(self, c, x0, y0, x1, y1, focused):
        app = self.app
        st = app.state if app.connected() else None
        f = app.fonts
        theme.card(c, x0, y0, x1, y1,
                   outline=theme.LINE_FOCUS if focused else theme.LINE)

        if st and st["target"]:
            name = theme.ellipsis(st["target"], 16)
            c.create_text(x0 + 14, y0 + 24, anchor="w", text=name,
                          fill=theme.TEXT, font=f.bold)
            ratio = st["ratio"]
            rpct = int(round(theme.clamp01(ratio) * 100)) if ratio >= 0 else 0
            tid = c.create_text(x1 - 14, y0 + 24, anchor="e", text="%d%%" % rpct,
                                fill=theme.GOLD, font=f.big)
            bb = c.bbox(tid)
            c.create_text(bb[0] - 7, y0 + 25, anchor="e", text="腐化率",
                          fill=theme.SUB, font=f.small)
            src = theme.ellipsis(st["source"] or "", 20)
            c.create_text(x0 + 14, y0 + 46, anchor="w", text=src,
                          fill=theme.SUB, font=f.small)
            if st["busy"]:
                c.create_text(x1 - 14, y0 + 46, anchor="e", text="处理中…",
                              fill=theme.ACCENT_HI, font=f.small)
            elif st.get("note"):
                c.create_text(x1 - 14, y0 + 46, anchor="e", text=st["note"],
                              fill=theme.GOLD, font=f.small)
            bx0, bx1, by = x0 + 14, x1 - 14, y0 + 62
            theme.rrect(c, bx0, by, bx1, by + 6, 3, fill=theme.TRACK, outline="")
            fw = (bx1 - bx0) * theme.clamp01(ratio if ratio >= 0 else 0.0)
            if fw >= 4:
                theme.rrect(c, bx0, by, bx0 + fw, by + 6, 3, fill=theme.GOLD, outline="")
        else:
            c.create_text(x0 + 14, y0 + 26, anchor="w", text="未找到目标矿石",
                          fill=theme.SUB, font=f.bold)
            tid = c.create_text(x1 - 14, y0 + 26, anchor="e", text="--%",
                                fill=theme.DIM, font=f.big)
            bb = c.bbox(tid)
            c.create_text(bb[0] - 7, y0 + 27, anchor="e", text="腐化率",
                          fill=theme.DIM, font=f.small)
            hint = ("把矿石放到工作台上，或站在矿石旁边"
                    if app.connected() else "启动游戏并加载存档后自动连接")
            c.create_text(x0 + 14, y0 + 48, anchor="w", text=hint,
                          fill=theme.DIM, font=f.small)
            bx0, bx1, by = x0 + 14, x1 - 14, y0 + 64
            theme.rrect(c, bx0, by, bx1, by + 6, 3, fill=theme.TRACK, outline="")
