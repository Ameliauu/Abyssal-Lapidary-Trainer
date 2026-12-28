--[[
    pause.lua —— 时间暂停（面板「时间」区块对应功能）
    AC.paused 为真时，TimeSubsystem:ProceedTime / ProceedTimeSafe 的推进量一律清成 0，
    不管有没有操作工具，时钟都完全不动；只有关掉开关才恢复。没有自动放行。
]]

local AC = ...

local hook_time, hook_safe = false, false

local function ready()
    return hook_time and hook_safe
end

AC.hooks_ready = ready

local function on_time_proceed(Context, TimeProceed)
    if not AC.paused then return end
    pcall(function() TimeProceed:set(0.0) end)
    AC.blocked_count = AC.blocked_count + 1
end

local function ensure_hooks()
    if ready() then return end

    if not hook_time then
        local ok, id = pcall(function()
            return RegisterHook("/Script/GCMC.TimeSubsystem:ProceedTime", on_time_proceed)
        end)
        if ok and id ~= nil then hook_time = true end
    end
    if not hook_safe then
        local ok, id = pcall(function()
            return RegisterHook("/Script/GCMC.TimeSubsystem:ProceedTimeSafe", on_time_proceed)
        end)
        if ok and id ~= nil then hook_safe = true end
    end

    if ready() then
        AC.log("时间钩子已就绪（时间暂停可用）")
        AC.dirty = true
    end
end

function AC.set_paused(want)
    if want == AC.paused then return end
    AC.paused = want
    if want then
        AC.log("[时间暂停] 开：时间完全冻结（操作工具也不放行），关掉开关才恢复")
    else
        AC.log("[时间暂停] 关：恢复正常时间流动")
    end
    AC.dirty = true
end

---------------------------------------------------------------------------
-- 面板指令
---------------------------------------------------------------------------
AC.commands["pause"] = function(arg)
    AC.set_paused((arg or 0) ~= 0)
end

-- 测试用：直接调 TimeSubsystem:ProceedTime(arg)，暂停时应被拦下
AC.commands["test_time"] = function(arg)
    local ts = AC.get_ts()
    if not ts then return end
    local before = AC.clock_info()
    local ok = pcall(function() ts:ProceedTime(arg or 5.0) end)
    local after = AC.clock_info()
    AC.log(string.format("[测试] ProceedTime(%s) ok=%s 时钟 %.2f -> %.2f", AC.fmt(arg), tostring(ok), before, after))
end

---------------------------------------------------------------------------
-- 轮询：时间子系统一启动就有，前几次轮询就注册钩子；失败隔一会儿再试
---------------------------------------------------------------------------
local tick = 0
local retry_at = 0
AC.poll_fns[#AC.poll_fns + 1] = function()
    tick = tick + 1
    if not ready() and (tick <= 3 or tick >= retry_at) then
        ensure_hooks()
        retry_at = tick + 20
    end
end
