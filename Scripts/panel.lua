--[[
    panel.lua —— 跟训练面板通信
    定时把状态写到 ui_state.txt（目标、腐化度、时间暂停、时钟、拦截次数、觉识锁定 / 觉识百分比…），
    读 ui_cmd.txt 并把指令分发给 AC.commands[命令名]。
    觉识：aware_pct / aware_lock_pct 是面板显示用的百分比（0~100，GetAwarenessPercent 口径）；
          aware_value / aware_lock_val 是 Awareness 原始值（排查用）。
]]

local AC = ...

local function write_state()
    local mins, hms, day = AC.clock_info()
    local f = io.open(AC.STATE_FILE, "w")
    if not f then return end
    f:write("mod=1\n")
    f:write("cmd_id=" .. tostring(AC.last_cmd_id) .. "\n")
    f:write(string.format("step=%.4f\n", AC.step))
    f:write("paused=" .. (AC.paused and "1" or "0") .. "\n")
    f:write("target=" .. tostring(AC.snap.target or "") .. "\n")
    f:write("source=" .. tostring(AC.snap.source or "") .. "\n")
    f:write(string.format("ratio=%.4f\n", tonumber(AC.snap.ratio) or -1))
    f:write("busy=" .. (AC.busy and "1" or "0") .. "\n")
    f:write("note=" .. tostring(AC.note or "") .. "\n")
    f:write(string.format("clock=%.3f\n", mins))
    f:write("hms=" .. hms .. "\n")
    f:write("day=" .. tostring(day) .. "\n")
    f:write("blocked=" .. tostring(AC.blocked_count) .. "\n")
    f:write("hooks=" .. (AC.hooks_ready() and "1" or "0") .. "\n")
    f:write("aware_locked=" .. (AC.aware_locked and "1" or "0") .. "\n")
    f:write(string.format("aware_value=%.3f\n", tonumber(AC.aware_cur) or -1))
    f:write(string.format("aware_lock_val=%.3f\n", tonumber(AC.aware_lock_val) or -1))
    f:write(string.format("aware_pct=%.3f\n", tonumber(AC.aware_pct) or -1))
    f:write(string.format("aware_lock_pct=%.3f\n", tonumber(AC.aware_lock_pct) or -1))
    f:write("aware_blocks=" .. tostring(AC.aware_blocks or 0) .. "\n")
    f:write("aware_hooks=" .. (AC.aware_hooks and "1" or "0") .. "\n")
    f:write("end=1\n")
    f:close()
end

local function read_command()
    local f = io.open(AC.CMD_FILE, "r")
    if not f then return nil end
    local txt = f:read("*a") or ""
    f:close()
    local id = tonumber(txt:match("id=(%-?%d+)"))
    local cmd = txt:match("cmd=([^\r\n]+)")
    local arg = tonumber(txt:match("arg=([%-%d%.]+)"))
    if not id or not cmd or id == AC.last_cmd_id then return nil end
    return id, cmd, arg
end

local function apply_command(id, cmd, arg)
    AC.last_cmd_id = id
    AC.dirty = true
    local fn = AC.commands[cmd]
    if fn then
        local ok, err = pcall(fn, arg)
        if not ok then AC.log("命令 " .. cmd .. " 出错：" .. AC.fmt(err)) end
    end
end

local tick = 0
AC.poll_fns[#AC.poll_fns + 1] = function()
    tick = tick + 1
    local id, cmd, arg = read_command()
    if id then apply_command(id, cmd, arg) end
    if AC.dirty or tick % 3 == 0 then
        write_state()
        AC.dirty = false
    end
end
