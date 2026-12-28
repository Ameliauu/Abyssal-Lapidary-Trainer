--[[
    地渊珠宝匠训练家 —— 地渊珠宝匠 mod（AbyssalCorruption）

    两种用法：
      1) 训练面板（悬浮窗，推荐）：运行 AbyssalCorruption\启动面板.bat，
         按 Insert 或 F1 呼出/隐藏，鼠标点按钮、拖滑块。
         时间暂停开关打开后时钟全程冻住，关掉才恢复。
      2) 快捷键：F7 = 腐化 +（面板里的“单次增加”），F8 = 拉满 100%，F9 = 把当前腐化度写进日志。

    文件结构（本目录下）：
      main.lua   入口：加载模块、启动轮询
      core.lua   基础工具：日志、设置、时间子系统
      ore.lua    矿石：找目标、腐化（面板「腐化」区 + F7/F8/F9）
      pause.lua  时间暂停（面板「时间」区）
      gems.lua   宝石属性：把当前目标的属性写到 ui_gem.txt（面板「宝石属性」区）
      awareness.lua 觉识：锁定 / 调整觉识（锁住不涨不掉；调到目标百分比）（面板「觉识」区）
      panel.lua  跟训练面板交换文件：ui_state.txt / ui_cmd.txt
    新功能：加一个 xxx.lua（用 AC.commands["命令名"] = fn 注册面板指令，用 AC.poll_fns 加轮询），
            在下面 MODULES 里加一行；面板那边在 panel/sections/ 加对应的区块。
]]

local function script_dir()
    local src = debug.getinfo(1, "S").source or ""
    local path = src:gsub("^@", "")
    local dir = path:match("^(.*)[/\\][^/\\]+$")
    if dir and #dir > 0 then return dir .. "/" end
    return nil
end

local MOD_DIR = script_dir()
if MOD_DIR then
    local t = io.open(MOD_DIR .. "corruption_log.txt", "a")
    if t then t:close() else MOD_DIR = nil end
end
if not MOD_DIR then
    local la = os.getenv("LOCALAPPDATA") or "."
    MOD_DIR = la .. "/GCMC/Saved/"
end

-- 共享上下文：各模块都读写这张表（AC = AbyssalCorruption）
local AC = {
    dir = MOD_DIR,
    step = 0.10, step_min = 0.01, step_max = 1.00,
    paused = false, blocked_count = 0,
    busy = false, active_target = nil, active_name = "", active_source = "",
    note = "",
    snap = { target = "", source = "", ratio = -1 },
    last_cmd_id = 0, dirty = true,
    poll_fns = {}, commands = {},
}
function AC.hooks_ready() return false end

local function boot_log(msg)
    local f = io.open(MOD_DIR .. "corruption_log.txt", "a")
    if f then
        f:write(string.format("[%s] %s\n", os.date("%H:%M:%S"), msg))
        f:close()
    end
    print("[AbyssalCorruption] " .. msg .. "\n")
end

local function load_module(name)
    local path = MOD_DIR .. name .. ".lua"
    local chunk, err = loadfile(path)
    if not chunk then
        boot_log("模块加载失败 " .. name .. "：" .. tostring(err))
        return false
    end
    local ok, err2 = pcall(chunk, AC)
    if not ok then
        boot_log("模块运行出错 " .. name .. "：" .. tostring(err2))
        return false
    end
    return true
end

-- 加载顺序：core 先（其它模块要用它的 log/fmt/get），然后读设置，再加载功能模块
load_module("core")
if AC.load_settings then
    pcall(AC.load_settings)
    pcall(os.remove, AC.CMD_FILE)   -- 清掉上次留下的指令，免得一进游戏就执行
end

local MODULES = { "ore", "pause", "gems", "awareness", "panel" }
for _, name in ipairs(MODULES) do
    load_module(name)
end

if AC.log then
    AC.log(string.format("已加载「地渊珠宝匠训练家」：F7 = 腐化 +%.0f%%（面板可调），F8 = 拉满，F9 = 查看；启动面板后按 Insert / F1 呼出", AC.step * 100))
end

---------------------------------------------------------------------------
-- 主轮询：依次调用各模块注册的回调
---------------------------------------------------------------------------
local POLL_MS = 120
local poll_tick = 0
local poll_err = 0

local function poll()
    poll_tick = poll_tick + 1
    for _, fn in ipairs(AC.poll_fns) do
        local ok, err = pcall(fn, poll_tick)
        if not ok then
            poll_err = poll_err + 1
            if poll_err % 50 == 1 and AC.log then
                AC.log("轮询出错：" .. AC.fmt(err))
            end
        end
    end
    ExecuteWithDelay(POLL_MS, poll)
end

ExecuteWithDelay(500, poll)
