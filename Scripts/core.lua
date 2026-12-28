--[[
    core.lua —— 基础工具
    日志、取值/格式化、设置存取、时间子系统（BP_TimeSubsystem_C）访问。
    由 main.lua 用 loadfile 加载，参数是共享上下文表 AC。
]]

local AC = ...

AC.LOG_FILE = AC.dir .. "corruption_log.txt"
AC.STATE_FILE = AC.dir .. "ui_state.txt"
AC.CMD_FILE = AC.dir .. "ui_cmd.txt"
AC.SETTINGS_FILE = AC.dir .. "settings.txt"

function AC.log(msg)
    local line = string.format("[%s] %s", os.date("%H:%M:%S"), msg)
    local f = io.open(AC.LOG_FILE, "a")
    if f then
        f:write(line .. "\n")
        f:close()
    end
    print("[AbyssalCorruption] " .. msg .. "\n")
end

function AC.fmt(v)
    if v == nil then return "nil" end
    local ok, s = pcall(tostring, v)
    if ok and s ~= nil then return s end
    return "?"
end

function AC.full(o)
    if o == nil then return "nil" end
    local ok, v = pcall(function() return o:GetFullName() end)
    if ok and v ~= nil then return tostring(v) end
    return "<notobject>"
end

function AC.get(o, k)
    if o == nil then return nil end
    local ok, v = pcall(function() return o[k] end)
    if ok then return v end
    return nil
end

function AC.pct(r)
    if r == nil then return "?" end
    return string.format("%.0f%%", r * 100)
end

function AC.clamp(v, lo, hi)
    if v < lo then return lo end
    if v > hi then return hi end
    return v
end

-- 设置文件：目前只存 step
function AC.load_settings()
    local f = io.open(AC.SETTINGS_FILE, "r")
    if not f then return end
    for line in f:lines() do
        local k, v = line:match("^%s*([%w_]+)%s*=%s*([%-%d%.]+)")
        local n = tonumber(v)
        if n and k == "step" then
            AC.step = AC.clamp(n, AC.step_min, AC.step_max)
        end
    end
    f:close()
end

function AC.save_settings()
    local f = io.open(AC.SETTINGS_FILE, "w")
    if f then
        f:write(string.format("step=%.4f\n", AC.step))
        f:close()
    end
end

-- 时间子系统（BP_TimeSubsystem_C）
local ts_cache = nil

function AC.get_ts()
    if ts_cache ~= nil then
        local ok, v = pcall(function() return ts_cache:IsValid() end)
        if ok and v then return ts_cache end
        ts_cache = nil
    end
    local ok, insts = pcall(function()
        return FindObjects(0, "BP_TimeSubsystem_C", nil, EObjectFlags.RF_NoFlags, EObjectFlags.RF_NoFlags, false)
    end)
    if ok and insts then
        for _, o in ipairs(insts) do
            local fn = AC.full(o)
            if not string.find(fn, "Default__", 1, true) then
                ts_cache = o
                return o
            end
        end
    end
    return nil
end

-- 当前游戏时间：分钟数、HH:MM 文本、第几天
function AC.clock_info()
    local ts = AC.get_ts()
    if not ts then return -1, "", -1 end
    local ok, mins = pcall(function() return ts:GetTimeOfDayInMinutes() end)
    local ok2, day = pcall(function() return ts:GetCurrentDayOfYear() end)
    local m = ok and tonumber(mins) or -1
    if m == nil then m = -1 end
    local hms = ""
    if m >= 0 then
        local mi = math.floor(m + 0.5)
        hms = string.format("%02d:%02d", math.floor(mi / 60) % 24, mi % 60)
    end
    local d = ok2 and tonumber(day) or -1
    if d == nil then d = -1 end
    return m, hms, d
end
