# -*- coding: utf-8 -*-
"""
地渊珠宝匠训练家 · 悬浮训练面板

窗口、标题栏、焦点/热键轮询、分区排版、事件分发都在这里；
具体功能按类别放在 sections/ 下，每个文件一张卡片（面板从上到下的顺序）：
    sections/gems.py        「宝石属性」区（读 gems.lua 写的 ui_gem.txt）
    sections/target.py      信息卡：当前目标矿石
    sections/corruption.py  「腐化」区
    sections/time.py        「时间」区（时间暂停）
    sections/aware.py       「觉识」区（锁定觉识开关 + 目标觉识滑块/设为/拉满）
顺序按逻辑排（先看的信息 → 操作 → 锁定/冻结类），具体在哪张卡、排第几写在 sections/__init__.py。
新增功能：在 sections/ 新建一个 Section 子类，按逻辑插到 sections/__init__.py 的对应位置。

热键：Insert 或 F1 呼出 / 隐藏面板
运行：双击 启动面板.bat
      游戏在前台时自动贴到游戏窗口上；游戏没开 / 不在前台时双击会直接浮出面板（再按 Insert/F1 收起）。
      同一时间只留一个面板：已经开着时再双击，只是把已有那个叫出来，不会叠新的。
（读 ui_state.txt 状态，写 ui_cmd.txt 指令）
"""
import ctypes
import os
import re
import sys
import tempfile
import time
import tkinter as tk
from ctypes import wintypes

import theme
import winapi as w32
from modlink import ModLink
from sections import build_sections

DEFAULT_MOD_DIR = (r"D:\Steam\steamapps\common\Abyssal Lapidary\GCMC\Binaries\Win64"
                   r"\ue4ss\Mods\AbyssalCorruption\Scripts")
_MOD_TAIL = os.path.join("GCMC", "Binaries", "Win64", "ue4ss", "Mods", "AbyssalCorruption", "Scripts")


def _find_mod_dir():
    """找游戏里的 Mod 目录：优先环境变量 ABYSSAL_MOD_DIR，其次按 Steam 安装位置
    （注册表 SteamPath + libraryfolders.vdf 里的库）找 Abyssal Lapidary，最后退回默认路径。"""
    env = os.environ.get("ABYSSAL_MOD_DIR")
    if env:
        return env
    roots = []
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as k:
            steam = str(winreg.QueryValueEx(k, "SteamPath")[0]).replace("/", "\\")
        roots.append(steam)
        try:
            with open(os.path.join(steam, "steamapps", "libraryfolders.vdf"), "r",
                      encoding="utf-8", errors="ignore") as f:
                for m in re.finditer(r'"path"\s+"([^"]+)"', f.read()):
                    roots.append(m.group(1).replace("\\\\", "\\"))
        except OSError:
            pass
    except OSError:
        pass
    for root in roots:
        if os.path.isdir(os.path.join(root, "steamapps", "common", "Abyssal Lapidary")):
            return os.path.join(root, "steamapps", "common", "Abyssal Lapidary", _MOD_TAIL)
    return DEFAULT_MOD_DIR


MOD_DIR = _find_mod_dir()

W = theme.W

# 单实例 + 「再双击把已有面板叫出来」：放在临时目录里的小旗子，两个实例都看得到
SHOW_FLAG = os.path.join(tempfile.gettempdir(), "abyssal_trainer_panel.show")
_MUTEX_NAME = "Local\\AbyssalLapidaryTrainerPanel"
_single_handle = None


def claim_single_instance():
    """同一时间只跑一个面板：已经有面板在跑时，留一面小旗子让它把窗口叫出来，
    新进程自己退出（不然双击几次就叠几个看不见的隐藏进程）。
    返回 True = 当前是唯一实例；False = 已有实例在跑。"""
    global _single_handle
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateMutexW.argtypes = [wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR]
    k32.CreateMutexW.restype = wintypes.HANDLE
    h = k32.CreateMutexW(None, False, _MUTEX_NAME)
    if ctypes.get_last_error() == 183:          # ERROR_ALREADY_EXISTS
        try:
            with open(SHOW_FLAG, "w", encoding="utf-8") as f:
                f.write(str(os.getpid()))
        except OSError:
            pass
        return False
    _single_handle = h                           # 保住句柄，进程活着它就在
    try:
        os.remove(SHOW_FLAG)
    except OSError:
        pass
    return True


class Trainer(object):
    def __init__(self):
        # 先记下创建窗口之前前台是谁：Tk 初始化时可能把前台吸到自己身上，
        # 启动完要把它还回去，不然第一次 tick 会误判「游戏不在前台」。
        self._fg_before_tk = w32.user32.GetForegroundWindow()
        self.root = tk.Tk()
        self.root.withdraw()
        self.root.title("地渊珠宝匠训练家")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.97)
        self.root.configure(bg=theme.BG)

        self.fonts = theme.Fonts(self.root)
        self.link = ModLink(MOD_DIR)
        self.sections = build_sections(self)
        self.H = self._calc_height()

        self.root.geometry("%dx%d+%d+%d" % (W, self.H, 240, 160))
        self.canvas = tk.Canvas(self.root, width=W, height=self.H, bg=theme.BG,
                                highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)

        # 面板自己的状态
        self.visible = True
        self.shown = False
        self.hwnd = None
        self.last_find = 0.0
        self.rel_x, self.rel_y = 20, 20       # 相对游戏客户区左上角的偏移
        self.cur_pos = (240, 160)
        self.bg_show = True                   # 启动先当「游戏不在前台」：游戏没开也能直接看到面板；
                                              # 游戏在前台时 tick 第一帧就会切成正常贴靠
        self.prev_fg = None                   # 面板拿到焦点之前，前台是哪个窗口（鼠标移出时还给它）

        self.state = None
        self.state_ts = 0.0
        self.initialized = False
        self.cmd_seq = 0
        self.last_cmd_id = 0

        self.hits = []                        # 当前帧的点击热区
        self.hover = None
        self.drag = None
        self.flash = {}                       # 热区 id -> 到期时间
        self.last_snap = None

        self.key_state = {w32.VK_INSERT: False, w32.VK_F1: False}
        self.running = True

        c = self.canvas
        c.bind("<Button-1>", self.on_down)
        c.bind("<B1-Motion>", self.on_move)
        c.bind("<ButtonRelease-1>", self.on_up)
        c.bind("<Motion>", self.on_hover)

        self._ph = None

        # 先藏起来，由 tick 决定要不要显示（游戏在前台 / 临时呼出），
        # 免得面板在启动瞬间闪一下，或在游戏没开时留在桌面上。
        self.root.withdraw()
        self.root.update_idletasks()
        # Tk 初始化要是把前台吸到自己身上了，赶紧还给原来那个窗口（比如游戏）
        try:
            cur = w32.user32.GetForegroundWindow()
            fb = self._fg_before_tk
            if (cur == self.panel_hwnd() and fb and fb != cur
                    and w32.user32.IsWindow(fb)):
                w32.activate_window(fb)
        except Exception:
            pass
        self.tick()
        self.hotkey_poll()
        self.focus_poll()

    # ---------------- 布局 ----------------
    def _calc_height(self):
        y = theme.TITLE_H + theme.GAP
        for sec in self.sections:
            y += sec.height() + theme.GAP
        return y + theme.FOOTER_H

    def section(self, key):
        for s in self.sections:
            if s.key == key:
                return s
        return None

    def step_pct(self):
        sec = self.section("corrupt")
        return sec.step_pct if sec is not None else 10

    # ---------------- 焦点 ----------------
    def panel_hwnd(self):
        if not self._ph or not w32.user32.IsWindow(self._ph):
            h = self.root.winfo_id()
            self._ph = w32.user32.GetAncestor(h, 2) or h
        return self._ph

    def is_game_foreground(self):
        """地渊珠宝匠的窗口是不是当前真正在用的窗口。
        面板自己拿着焦点时（鼠标在面板上），看它之前是谁在前台——
        从游戏里点的面板算游戏，从别的程序点的面板不算。"""
        hwnd = self.hwnd
        if not hwnd or not w32.user32.IsWindow(hwnd) or w32.user32.IsIconic(hwnd):
            return False
        fg = w32.user32.GetForegroundWindow()
        if self.shown and fg == self.panel_hwnd():
            fg = self.prev_fg
        return fg == hwnd

    def _give_focus_back(self):
        """面板把焦点还回去：优先还给抢焦点之前的那个窗口（可能是别的游戏），
        没有的话（比如那个窗口已经关了）才还回地渊珠宝匠。"""
        ph = self.panel_hwnd() if self.shown else None
        back = self.prev_fg
        if (back and back != ph and w32.user32.IsWindow(back)
                and w32.user32.IsWindowVisible(back) and not w32.user32.IsIconic(back)):
            w32.activate_window(back)
        elif (self.hwnd and w32.user32.IsWindow(self.hwnd)
              and not w32.user32.IsIconic(self.hwnd)):
            w32.activate_window(self.hwnd)

    def in_bg_mode(self):
        """面板现在是不是「游戏不在前台时临时呼出」的状态。
        这种状态下面板不激活自己（WS_EX_NOACTIVATE），像小工具条一样，
        点它不会把前台从你正在玩的别的游戏手里抢走。"""
        return self.shown and self.bg_show and not self.is_game_foreground()

    def focus_poll(self):
        """（游戏在前台、正常贴着游戏时）鼠标移到面板上就把前台焦点抢过来，
        否则游戏抓着鼠标，点不到面板；移出面板再把焦点还回去。
        游戏在后台临时呼出的状态下完全不碰焦点，前台一直是别的程序。"""
        if not self.running:
            return
        try:
            if self.shown and not self.in_bg_mode():
                ph = self.panel_hwnd()
                cx, cy = w32.cursor_pos()
                fx, fy = self.cur_pos
                inside = (fx <= cx < fx + W) and (fy <= cy < fy + self.H)
                fg = w32.user32.GetForegroundWindow()
                if inside and fg != ph:
                    if fg:
                        self.prev_fg = fg
                    w32.activate_window(ph)
                elif (not inside) and fg == ph:
                    self._give_focus_back()
        except Exception:
            pass
        self.root.after(30, self.focus_poll)

    # ---------------- 状态 ----------------
    def connected(self):
        return self.state is not None and (time.time() - self.state_ts) < 2.5

    def send(self, cmd, arg=None):
        if not self.connected():
            return
        self.cmd_seq = max(self.cmd_seq, self.last_cmd_id) + 1
        self.link.write_cmd(self.cmd_seq, cmd, arg)

    def redraw(self):
        self.last_snap = None

    def flash_now(self, key, dur=0.25):
        self.flash[key] = time.time() + dur
        self.redraw()

    # ---------------- 热键 ----------------
    def on_hotkey(self):
        """Insert / F1：游戏在前台时切换面板的显示/隐藏；
        游戏在后台时，临时把面板叫到前台（再按一次收起），不动游戏里的开关状态。"""
        if self.is_game_foreground():
            self.visible = not self.visible
            self.bg_show = False
        else:
            self.bg_show = not self.bg_show

    def poll_show_request(self):
        """又双击了一次启动（桌面快捷方式 / 启动面板.bat）：别个实例留了旗子，
        那就把面板叫出来——游戏在前台就是正常显示，不在前台就当临时浮出。"""
        if not os.path.exists(SHOW_FLAG):
            return
        try:
            os.remove(SHOW_FLAG)
        except OSError:
            pass
        if self.is_game_foreground():
            self.visible = True
            self.bg_show = False
        else:
            self.bg_show = True
        self.redraw()

    def hotkey_poll(self):
        if not self.running:
            return
        self.poll_show_request()
        for vk in (w32.VK_INSERT, w32.VK_F1):
            down = bool(w32.user32.GetAsyncKeyState(vk) & 0x8000)
            if down and not self.key_state[vk]:
                self.on_hotkey()
            self.key_state[vk] = down
        self.root.after(35, self.hotkey_poll)

    # ---------------- 主循环 ----------------
    def tick(self):
        if not self.running:
            return
        now = time.time()

        # 1) 找游戏窗口
        hwnd = self.hwnd
        if hwnd and (not w32.user32.IsWindow(hwnd) or not w32.user32.IsWindowVisible(hwnd)):
            hwnd = None
        if hwnd is None and now - self.last_find > 1.0:
            self.last_find = now
            hwnd = w32.find_game_window()
        self.hwnd = hwnd

        # 2) 读 Mod 状态
        st = self.link.read_state()
        if st is not None:
            self.state = st
            self.state_ts = now
            self.last_cmd_id = max(self.last_cmd_id, st["cmd_id"])
            if not self.initialized:
                self.initialized = True
                for sec in self.sections:
                    sec.on_init(st)

        # 3) 显示 / 隐藏 + 贴到游戏窗口上
        #    游戏在前台：面板按 visible 贴在游戏窗口上；
        #    切到别的窗口 / 别的游戏 / 最小化了：自动收起，不挡屏也不抢焦点；
        #    游戏在后台时按 Insert / F1：bg_show 让面板临时浮在当前窗口上。
        game_fg = self.is_game_foreground()
        if game_fg:
            self.bg_show = False
        if self.visible and game_fg:
            # 贴着游戏时恢复成普通窗口（鼠标移上去要能拿到焦点才好点）
            w32.set_noactivate(self.panel_hwnd(), False)
            ox, oy, cw, ch = w32.client_rect_on_screen(hwnd)
            x = max(ox, min(ox + self.rel_x, ox + cw - W))
            y = max(oy, min(oy + self.rel_y, oy + ch - self.H))
            self._show_at(x, y)
        elif self.bg_show:
            self._show_bg()
        else:
            if self.shown:
                was_fg = w32.user32.GetForegroundWindow() == self.panel_hwnd()
                self.root.withdraw()
                self.shown = False
                if was_fg:
                    self._give_focus_back()

        # 4) 重绘
        snap = self.view_snapshot()
        if snap != self.last_snap:
            self.last_snap = snap
            self.draw()

        self.root.after(110, self.tick)

    def _show(self):
        if not self.shown:
            # 先记下「显示之前前台是谁」：deiconify 有可能把焦点带过来，
            # 后面判断“是不是还贴在游戏上 / 焦点该还给谁”都靠它。
            fg0 = w32.user32.GetForegroundWindow()
            if fg0 and fg0 != self.panel_hwnd():
                self.prev_fg = fg0
            self.root.deiconify()
            self.root.attributes("-topmost", True)
            self.root.lift()
            self.shown = True

    def _show_at(self, x, y):
        self._show()
        if self.cur_pos != (x, y):
            self.root.geometry("%dx%d+%d+%d" % (W, self.H, x, y))
            self.cur_pos = (x, y)

    def _show_bg(self):
        """游戏不在前台时临时呼出：停在原位置（不跟着游戏窗口跑），并保证在屏幕里。
        显示前先关掉激活（WS_EX_NOACTIVATE），这样它只是个能点的小工具条，
        不会把前台从别的游戏手里抢走。"""
        sw = w32.user32.GetSystemMetrics(0)
        sh = w32.user32.GetSystemMetrics(1)
        x = max(0, min(self.cur_pos[0], sw - W))
        y = max(0, min(self.cur_pos[1], sh - self.H))
        w32.set_noactivate(self.panel_hwnd(), True)
        self._show_at(x, y)
        self._ph = None                       # deiconify 后重新取一次窗口句柄，再确认样式
        w32.set_noactivate(self.panel_hwnd(), True)

    def view_snapshot(self):
        st = self.state if self.connected() else None
        if st:
            info = (st["target"], st["source"], st["ratio"], st["busy"], st.get("note", ""),
                    st["hms"], st["day"], st["blocked"], st["hooks"])
        else:
            info = None
        now = time.time()
        flash = tuple(sorted(k for k, t in self.flash.items() if t > now))
        sec_state = tuple(sec.snapshot() for sec in self.sections)
        return (self.connected(), info, sec_state, self.hover, flash, self.visible)

    # ---------------- 交互 ----------------
    def add_hit(self, hid, x0, y0, x1, y1, **kw):
        d = {"id": hid, "x0": x0, "y0": y0, "x1": x1, "y1": y1}
        d.update(kw)
        self.hits.append(d)

    def hit_at(self, x, y):
        for h in reversed(self.hits):
            if h["x0"] <= x <= h["x1"] and h["y0"] <= y <= h["y1"]:
                return h
        return None

    def on_hover(self, e):
        h = self.hit_at(e.x, e.y)
        hid = h["id"] if h and (h.get("clickable") or h.get("on_drag")) else None
        if hid != self.hover:
            self.hover = hid
            self.canvas.configure(cursor="hand2" if hid else "arrow")
            self.draw()

    def on_down(self, e):
        h = self.hit_at(e.x, e.y)
        if not h:
            return
        if h.get("on_down"):
            h["on_down"](e.x, e.y)
        if h.get("on_drag"):
            self.drag = {"on_drag": h["on_drag"], "on_up": h.get("on_up"),
                         "lx": e.x_root, "ly": e.y_root}

    def on_move(self, e):
        if not self.drag:
            return
        dx = e.x_root - self.drag["lx"]
        dy = e.y_root - self.drag["ly"]
        self.drag["lx"], self.drag["ly"] = e.x_root, e.y_root
        self.drag["on_drag"](e.x, dx, dy)

    def on_up(self, e):
        if not self.drag:
            return
        d = self.drag
        self.drag = None
        if d.get("on_up"):
            d["on_up"]()

    # 标题栏拖动
    def _drag_title(self, x, dx, dy):
        if self.is_game_foreground() and self.hwnd:
            self.rel_x += dx
            self.rel_y += dy
            ox, oy, cw, ch = w32.client_rect_on_screen(self.hwnd)
            self.rel_x = max(-W + 80, min(self.rel_x, cw - 80))
            self.rel_y = max(0, min(self.rel_y, ch - 44))
            self._show_at(ox + self.rel_x, oy + self.rel_y)
        else:
            # 游戏不在前台（临时呼出）：按屏幕范围移动，不碰相对游戏的位置
            sw = w32.user32.GetSystemMetrics(0)
            sh = w32.user32.GetSystemMetrics(1)
            nx = max(0, min(self.cur_pos[0] + dx, sw - W))
            ny = max(0, min(self.cur_pos[1] + dy, sh - self.H))
            self._show_at(nx, ny)

    def act_hide(self):
        self.visible = False
        self.bg_show = False
        self.redraw()

    def act_quit(self):
        self.running = False
        try:
            self.root.destroy()
        except Exception:
            pass
        sys.exit(0)

    # ---------------- 绘制 ----------------
    def pointer_panel(self):
        cx, cy = w32.cursor_pos()
        fx, fy = self.cur_pos
        if fx <= cx < fx + W and fy <= cy < fy + self.H:
            return cx - fx, cy - fy
        return None, None

    def draw(self):
        c = self.canvas
        f = self.fonts
        c.delete("all")
        self.hits = []
        H = self.H

        c.create_rectangle(0, 0, W, H, fill=theme.BG, outline="", width=0)
        c.create_rectangle(0, 0, W - 1, H - 1, outline=theme.LINE, width=1)

        # ---------------- 标题栏 ----------------
        c.create_rectangle(1, 1, W - 1, theme.TITLE_H, fill=theme.TITLE_BG, outline="")
        c.create_line(1, theme.TITLE_H, W - 1, theme.TITLE_H, fill=theme.LINE)
        c.create_polygon(27, 23, 34, 16, 41, 23, 34, 30, fill=theme.GOLD, outline="")
        c.create_text(52, 23, anchor="w", text="地渊珠宝匠训练家",
                      fill=theme.TEXT, font=f.title)
        connected = self.connected()
        dot = theme.GREEN if connected else theme.DIM
        c.create_oval(W - 110, 18, W - 100, 28, fill=dot, outline="")
        c.create_text(W - 93, 23, anchor="w", text="已连接" if connected else "未连接",
                      fill=dot, font=f.small)
        c.create_text(W - 28, 23, text="×",
                      fill=theme.WHITE if self.hover == "hide" else theme.SUB, font=f.bold)
        self.add_hit("hide", W - 46, 0, W, theme.TITLE_H, clickable=True,
                     on_down=lambda x, y: self.act_hide())
        self.add_hit("title", 0, 0, W - 46, theme.TITLE_H, on_drag=self._drag_title)

        # ---------------- 功能区块（每块一张卡片） ----------------
        px, py = self.pointer_panel()
        y = theme.TITLE_H + theme.GAP
        for sec in self.sections:
            y1 = y + sec.height()
            focused = (px is not None and theme.PADX <= px <= W - theme.PADX
                       and y <= py <= y1)
            sec.draw(c, theme.PADX, y, W - theme.PADX, y1, focused)
            y = y1 + theme.GAP

        # ---------------- 底部 ----------------
        fy = H - theme.FOOTER_H
        c.create_line(1, fy, W - 1, fy, fill=theme.LINE)
        c.create_text(theme.PADX, fy + 18, anchor="w",
                      text="Insert / F1 呼出或隐藏 · F7 +%d%% · F8 拉满" % self.step_pct(),
                      fill=theme.DIM, font=f.tiny)
        c.create_text(W - theme.PADX, fy + 18, anchor="e", text="退出",
                      fill=theme.ACCENT_HI if self.hover == "quit" else theme.DIM, font=f.small)
        self.add_hit("quit", W - 60, fy, W - 4, H, clickable=True,
                     on_down=lambda x, y: self.act_quit())


def main():
    if not claim_single_instance():
        return                                    # 已有面板在跑：旗子已留，它会自己浮出来
    app = Trainer()
    app.root.mainloop()


if __name__ == "__main__":
    main()
