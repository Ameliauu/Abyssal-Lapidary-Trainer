# -*- coding: utf-8 -*-
"""功能区块的注册表：新增功能时在这里加一行。

build_sections() 返回列表的顺序 = 面板里从上到下的顺序。
排序按「逻辑」排，不按做的先后排：
    先看（信息）  宝石属性 → 目标    这块矿石是什么、值多少；当前目标 + 腐化进度
    再改（操作）  腐化              给当前目标加腐化
    后锁（冻结）  时间 → 觉识        时间暂停、锁定觉识（都是锁定/冻结，紧挨着放）
新卡片按它属于哪一类插到那一类旁边（或同类末尾），别图省事直接 append 到最后。
"""
from .target import TargetSection
from .corruption import CorruptionSection
from .gems import GemSection
from .time import TimeSection
from .aware import AwareSection


def build_sections(app):
    return [
        # 先看：信息（宝石属性在最上面，先看这块矿石）
        GemSection(app),         # 宝石属性
        TargetSection(app),      # 目标：当前要操作的矿石 + 腐化进度
        # 再改：操作
        CorruptionSection(app),  # 腐化
        # 后锁：冻结类（时间暂停、锁定觉识挨着）
        TimeSection(app),        # 时间：时间暂停
        AwareSection(app),       # 觉识：锁定觉识 + 调整觉识（锁住/调到目标值）
    ]
