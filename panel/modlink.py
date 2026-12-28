# -*- coding: utf-8 -*-
"""和游戏里的 Mod 交换文件：读 ui_state.txt（状态）、ui_gem.txt（宝石属性），写 ui_cmd.txt（指令）。"""
import os


class ModLink(object):
    def __init__(self, mod_dir):
        self.mod_dir = mod_dir
        self.state_file = os.path.join(mod_dir, "ui_state.txt")
        self.gem_file = os.path.join(mod_dir, "ui_gem.txt")
        self.cmd_file = os.path.join(mod_dir, "ui_cmd.txt")

    def read_state(self):
        try:
            with open(self.state_file, "r", encoding="utf-8", errors="replace") as f:
                txt = f.read()
        except OSError:
            return None
        d = {}
        for line in txt.splitlines():
            if "=" in line:
                k, _, v = line.partition("=")
                d[k.strip()] = v.strip()
        if d.get("end") != "1":
            return None
        try:
            return {
                "cmd_id": int(d.get("cmd_id", "-1")),
                "step": float(d.get("step", "0.1")),
                "paused": d.get("paused") == "1",
                "target": d.get("target", ""),
                "source": d.get("source", ""),
                "ratio": float(d.get("ratio", "-1")),
                "busy": d.get("busy") == "1",
                "note": d.get("note", ""),
                "clock": float(d.get("clock", "-1")),
                "hms": d.get("hms", ""),
                "day": int(d.get("day", "-1")),
                "blocked": int(d.get("blocked", "0")),
                "hooks": d.get("hooks") == "1",
                "aware_locked": d.get("aware_locked") == "1",
                "aware_value": float(d.get("aware_value", "-1")),
                "aware_lock_val": float(d.get("aware_lock_val", "-1")),
                "aware_pct": float(d.get("aware_pct", "-1")),
                "aware_lock_pct": float(d.get("aware_lock_pct", "-1")),
                "aware_blocks": int(float(d.get("aware_blocks", "0") or 0)),
                "aware_hooks": d.get("aware_hooks") == "1",
            }
        except ValueError:
            return None

    def read_gem(self):
        """读 ui_gem.txt（当前目标宝石的属性，由 gems.lua 每约 0.6 秒重写一次）。
        文件还没有 / 没写完 / 解析失败返回 None。"""
        try:
            with open(self.gem_file, "r", encoding="utf-8", errors="replace") as f:
                txt = f.read()
        except OSError:
            return None
        d = {}
        for line in txt.splitlines():
            if "=" in line:
                k, _, v = line.partition("=")
                d[k.strip()] = v.strip()
        if d.get("end") != "1":
            return None

        def num(k, default=None):
            try:
                return float(d.get(k, ""))
            except ValueError:
                return default

        def flag(k):
            return d.get(k) == "1"

        minerals = []
        for part in d.get("minerals", "").split("|"):
            if not part:
                continue
            bits = part.split(":")
            nm = bits[0].strip()
            if not nm:
                continue
            try:
                q = int(bits[1]) if len(bits) > 1 and bits[1] else 0
            except ValueError:
                q = 0
            an = len(bits) > 2 and bits[2] == "1"
            minerals.append((nm, q, an))

        cost = num("cost")
        per_voxel = num("pervoxel")
        quality = num("quality")
        total = num("total")
        return {
            "found": d.get("found") == "1",
            "name": d.get("name", ""),
            "ore": d.get("ore", ""),
            "cost": int(cost) if cost is not None else None,
            "pervoxel": per_voxel,
            "quality": int(quality) if quality is not None else None,
            "qtext": d.get("qtext", ""),
            "qdet": flag("qdet"),
            "inspected": flag("inspected"),
            "anom": flag("anom"),
            "relic": flag("relic"),
            "purity": num("purity", -1.0),
            "total": int(total) if total is not None else None,
            "corrupt": num("corrupt", -1.0),
            "impurity": num("impurity", 0.0),
            "aspect": num("aspect", 0.0),
            "convexity": num("convexity", 0.0),
            "activity": num("activity", 0.0),
            "facet": flag("facet"),
            "toobig": flag("toobig"),
            "minerals": tuple(minerals),
        }

    def write_cmd(self, cmd_id, cmd, arg=None):
        txt = "id=%d\ncmd=%s\n" % (cmd_id, cmd)
        if arg is not None:
            txt += "arg=%s\n" % arg
        tmp = self.cmd_file + ".tmp"
        try:
            os.makedirs(self.mod_dir, exist_ok=True)
            with open(tmp, "w", encoding="utf-8") as f:
                f.write(txt)
            os.replace(tmp, self.cmd_file)
            return True
        except OSError:
            return False
