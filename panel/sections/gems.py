# -*- coding: utf-8 -*-
"""「宝石属性」区块：展示当前目标矿石/宝石能读到的全部属性。

数据来自 gems.lua 每约 0.6 秒重写的 ui_gem.txt（只读取值，不改游戏）：
名字、基础价值、每体素基价、品质、纯度、体素数、腐化率、腐化活性、
杂质率、长宽比、凸度、能否刻面、已检视、异常变种、遗物、矿物组成。
"""
import theme
from .base import Section

QUALITY_TEXT = {
    0: "未定", 1: "粗劣", 2: "普通",
    3: "优良", 4: "卓越", 5: "完美", 6: "绝品",
}


def _quality_text(g):
    q = g.get("quality")
    t = g.get("qtext") or ""
    if not t and q is not None:
        t = QUALITY_TEXT.get(q, "")
    return t or "—"


def _quality_color(q):
    if q is None:
        return theme.DIM
    if q >= 4:
        return theme.GOLD
    if q >= 3:
        return theme.GREEN
    if q >= 1:
        return theme.TEXT
    return theme.DIM


def _pct(v, digits=1):
    if v is None or v < 0:
        return "—"
    return ("%." + str(digits) + "f%%") % (v * 100.0)


def _wrap_lines(items, font, maxw, max_lines=2):
    """把若干段文字用 " / " 拼起来，按像素宽度折成最多 max_lines 行，放不下就截断加 …。"""
    lines = [""]
    for t in items:
        cur = lines[-1]
        cand = t if not cur else cur + " / " + t
        if font.measure(cand) <= maxw:
            lines[-1] = cand
            continue
        if len(lines) < max_lines:
            if font.measure(t) > maxw:
                while len(t) > 1 and font.measure(t + "…") > maxw:
                    t = t[:-1]
                t += "…"
            lines.append(t)
            if t.endswith("…"):
                return lines
        else:
            s = cur
            while s and font.measure(s + "…") > maxw:
                s = s[:-1]
            lines[-1] = s.rstrip(" /") + "…"
            return lines
    return lines


class GemSection(Section):
    key = "gem"
    title = "宝石属性"

    HEIGHT = 276

    def __init__(self, app):
        Section.__init__(self, app)
        self._g = None

    def height(self):
        return self.HEIGHT

    def snapshot(self):
        # 每次 tick 读一次 ui_gem.txt；内容变了就让 Trainer 重绘
        self._g = self.app.link.read_gem()
        g = self._g
        if g is None:
            return None
        return tuple(sorted(g.items()))

    def _gem(self):
        if self._g is None:
            self._g = self.app.link.read_gem()
        return self._g

    # ---------------- 绘制 ----------------
    def draw(self, c, x0, y0, x1, y1, focused):
        app = self.app
        f = app.fonts
        theme.card(c, x0, y0, x1, y1, outline=theme.LINE_FOCUS if focused else theme.LINE)
        theme.card_header(c, x0, y0, x1, self.title, f)

        xl, xr = x0 + 14, x1 - 14
        g = self._gem()
        st = app.state if app.connected() else None

        if not (st and g and g.get("found")):
            if not st:
                t1, t2 = "等待游戏里的 Mod 回应…", ""
            elif not g:
                t1, t2 = "等待宝石属性…", "游戏里的 Mod 正在读取当前目标"
            else:
                t1, t2 = "未找到目标矿石", "把矿石放到工作台上，或站在矿石旁边"
            c.create_text(xl, y0 + 118, anchor="w", text=t1, fill=theme.SUB, font=f.bold)
            if t2:
                c.create_text(xl, y0 + 140, anchor="w", text=t2, fill=theme.DIM, font=f.small)
            return

        # ---- 名称行：显示名（粗） + 矿石 id（小的，靠右） ----
        name = g["name"] or g["ore"] or "—"
        c.create_text(xl, y0 + 50, anchor="w", text="名称", fill=theme.SUB, font=f.small)
        ore = g["ore"] or ""
        ore_w = f.tiny.measure(ore) + 8 if ore else 0
        avail = xr - ore_w - (xl + 46)
        nm = name
        while nm and f.bold.measure(nm) > avail:
            nm = nm[:-1]
        if nm != name:
            nm = theme.ellipsis(name, max(1, len(nm)))
        c.create_text(xl + 46, y0 + 50, anchor="w", text=nm, fill=theme.TEXT, font=f.bold)
        if ore:
            c.create_text(xr, y0 + 51, anchor="e", text=ore, fill=theme.DIM, font=f.tiny)

        # ---- 价值行：基础价值（大、金色） + 每体素基价（靠右） ----
        vy = y0 + 82
        c.create_text(xl, vy, anchor="w", text="基础价值", fill=theme.SUB, font=f.small)
        if g["cost"] is not None:
            c.create_text(xl + 58, vy, anchor="w", text="%d" % g["cost"],
                          fill=theme.GOLD, font=f.big)
        else:
            c.create_text(xl + 58, vy, anchor="w", text="—", fill=theme.DIM, font=f.big)
        pv = g.get("pervoxel")
        pvs = ("%.4f" % pv) if pv is not None else "—"
        tid = c.create_text(xr, vy, anchor="e", text=pvs, fill=theme.TEXT, font=f.bold)
        bb = c.bbox(tid)
        c.create_text(bb[0] - 8, vy, anchor="e", text="每体素基价", fill=theme.SUB, font=f.small)

        c.create_line(xl, y0 + 101, xr, y0 + 101, fill=theme.LINE)

        # ---- 属性表：两列，每列「标签 左 / 值 右」 ----
        q = g.get("quality")
        qt = _quality_text(g)
        if not g.get("qdet"):
            if qt in ("未定", "—"):
                qt, qcolor = "未检测", theme.DIM
            else:
                qt, qcolor = qt + "（未检测）", _quality_color(q)
        else:
            qcolor = _quality_color(q)

        purity = g.get("purity", -1.0)
        if purity < 0:
            pur_s, pur_c = "—", theme.DIM
        else:
            pur_s, pur_c = _pct(purity), theme.TEXT

        total = g.get("total")
        total_s = ("%d" % total) if total is not None else "—"

        cr = g.get("corrupt", -1.0)
        corrupt_s = _pct(cr) if cr >= 0 else "—"

        if g.get("facet"):
            facet_s, facet_c = "可刻面", theme.GOLD
        elif g.get("toobig"):
            facet_s, facet_c = "过大", theme.SUB
        else:
            facet_s, facet_c = "不可刻面", theme.DIM

        if g.get("inspected"):
            insp_s, insp_c = "已检视", theme.GREEN
        else:
            insp_s, insp_c = "未检视", theme.DIM

        anom_s, anom_c = ("是", theme.GOLD) if g.get("anom") else ("否", theme.DIM)
        relic_s, relic_c = ("是", theme.GOLD) if g.get("relic") else ("否", theme.DIM)

        rows = (
            (("品质", qt, qcolor), ("纯度", pur_s, pur_c)),
            (("体素数", total_s, theme.TEXT if total is not None else theme.DIM),
             ("腐化率", corrupt_s, theme.GOLD if cr >= 0 else theme.DIM)),
            (("腐化活性", "%.4f" % g.get("activity", 0.0), theme.TEXT),
             ("杂质率", _pct(g.get("impurity", 0.0)), theme.TEXT)),
            (("长宽比", "%.2f" % g.get("aspect", 0.0), theme.TEXT),
             ("凸度", "%.3f" % g.get("convexity", 0.0), theme.TEXT)),
            (("能否刻面", facet_s, facet_c), ("检视", insp_s, insp_c)),
            (("异常变种", anom_s, anom_c), ("遗物", relic_s, relic_c)),
        )

        c1_val = x0 + 200
        c2_lab = x0 + 216
        ry = y0 + 118
        for (l1, v1, col1), (l2, v2, col2) in rows:
            c.create_text(xl, ry, anchor="w", text=l1, fill=theme.SUB, font=f.small)
            c.create_text(c1_val, ry, anchor="e", text=v1, fill=col1, font=f.bold)
            c.create_text(c2_lab, ry, anchor="w", text=l2, fill=theme.SUB, font=f.small)
            c.create_text(xr, ry, anchor="e", text=v2, fill=col2, font=f.bold)
            ry += 20

        # ---- 矿物组成 ----
        c.create_line(xl, y0 + 231, xr, y0 + 231, fill=theme.LINE)
        c.create_text(xl, y0 + 246, anchor="w", text="矿物组成", fill=theme.SUB, font=f.small)
        mx = xl + 54
        items = []
        for nm, mq, man in g.get("minerals", ()):
            t = nm
            if mq > 0:
                t += "·" + QUALITY_TEXT.get(mq, "品质%d" % mq)
            if man:
                t += "·异变"
            items.append(t)
        if not items:
            c.create_text(mx, y0 + 246, anchor="w", text="—", fill=theme.DIM, font=f.small)
        else:
            lines = _wrap_lines(items, f.small, xr - mx, 2)
            for i, line in enumerate(lines[:2]):
                c.create_text(mx, y0 + 246 + i * 17, anchor="w", text=line,
                              fill=theme.TEXT, font=f.small)
