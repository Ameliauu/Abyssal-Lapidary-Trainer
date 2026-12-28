# -*- coding: utf-8 -*-
"""功能区块基类。

每个类别一个文件，继承 Section：
  - title / height()：卡片标题和高度
  - on_init(st)：第一次收到 Mod 状态时，同步面板上该区块的初始值
  - snapshot()：会影响画面的区块内部状态（变了 Trainer 就重绘）
  - draw(c, x0, y0, x1, y1, focused)：画自己这张卡片；命中区用 app.add_hit(...) 登记
  - commands：本区块用到的 ui_cmd 指令名列表（只作文档/排查用）
"""


class Section(object):
    key = "base"
    title = ""
    commands = ()

    def __init__(self, app):
        self.app = app

    def height(self):
        return 0

    def on_init(self, st):
        pass

    def snapshot(self):
        return ()

    def draw(self, c, x0, y0, x1, y1, focused):
        raise NotImplementedError
