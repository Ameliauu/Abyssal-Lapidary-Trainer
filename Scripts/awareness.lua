--[[
    awareness.lua —— 「觉识」区块：锁定觉识 + 调整觉识
    锁定开时，把角色的觉识值钉在锁定那一刻（或最后一次调到的值），不涨也不掉；关掉开关才恢复。
    调整：面板「目标觉识」滑块 + 「觉识设为 N%」/「直接拉满 100%」→ 命令 aware_set(目标百分比 0~100)，
          走游戏自己的 SetAwarenessRatio(目标/100)：它会改 Awareness 原始值，并顺带更新
          InHighAwareness / InMaxAwarenessState 阈值状态和 AppliedAwarenessPowerFactor 属性修正。
          锁定中调整时，钉住值跟着改成调到的值（先临时不拦写回，调完再按新值锁上）。

    实测到的口径 / 坑（2026-12-24 AwareProbe6~9）：
      - 原始字段 Awareness 与界面百分比不是 1:1：读档后 raw 192.919 实际是 82.5%
        （GetAwarenessPercent() = 0.825322，100% 对应 raw 233.75）；主菜单空状态时 100% 对应 raw 100。
        所以显示/设定一律用 GetAwarenessPercent() / SetAwarenessRatio() 的百分比口径（0~100）。
      - InMaxAwarenessState = true（100% 满觉识）时游戏会挡住 SetAwarenessRatio / ModifyAwareness 的修改
        （调用返回 ok 但值原样不动）；要改先把这个标志清掉，随后 SetAwarenessRatio 会重新算出合适的状态。
      - 直接写 o.Awareness 能改值，但不会更新阈值状态 / Factor（游戏也不会自己修），只当兜底。
      - 蓝图函数的 hook 回调里不要碰 Context 参数（实测 Context:get() 会让游戏崩），实例自己在轮询里用 FindObjects 找好。

    面板指令：aware_lock（1 锁 / 0 关）、aware_set（目标百分比 0~100）；排查用：test_aware / test_aware_set。
]]

local AC = ...

-- 从 Lua 读数字：属性有时是 number，有时是带 tostring 的 userdata
local function num(v)
    if v == nil then return nil end
    if type(v) == "number" then return v end
    local n = tonumber(tostring(v))
    return n
end

AC.aware_locked = AC.aware_locked or false
AC.aware_lock_val = AC.aware_lock_val or 0       -- 锁定值（Awareness 原始值，写回用）
AC.aware_lock_pct = AC.aware_lock_pct or -1      -- 锁定值（百分比 0~100，显示用）
AC.aware_cur = AC.aware_cur or -1                -- 当前 Awareness 原始值
AC.aware_pct = AC.aware_pct or -1                -- 当前觉识百分比 0~100（GetAwarenessPercent × 100）
AC.aware_blocks = AC.aware_blocks or 0
AC.aware_hooks = AC.aware_hooks or false
AC.aware_snap_high = AC.aware_snap_high or false
AC.aware_snap_max = AC.aware_snap_max or false

local sub = nil

local function is_sub(o)
    if o == nil then return false end
    local ok, fn = pcall(function() return o:GetFullName() end)
    if not ok or type(fn) ~= "string" then return false end
    return not string.find(fn, "Default__", 1, true)
end

local function find_sub()
    local ok, objs = pcall(function()
        return FindObjects(0, "BP_CharacterSubsystem_C", nil, EObjectFlags.RF_NoFlags, EObjectFlags.RF_NoFlags, false)
    end)
    if ok and objs then
        for i = 1, #objs do
            if is_sub(objs[i]) then return objs[i] end
        end
    end
    return nil
end

local function refresh_sub()
    if not is_sub(sub) then sub = find_sub() end
    return sub
end

local function flag_of(o, k)
    return AC.get(o, k) == true
end

-- 当前觉识百分比 0~100（GetAwarenessPercent 返回 0~1 的比例，×100）
local function percent_of(o)
    if o == nil then return nil end
    local ok, v = pcall(function() return o:GetAwarenessPercent() end)
    local n = ok and num(v) or nil
    if n == nil then return nil end
    return n * 100.0
end

-- 把觉识拉回锁定值；返回是否真的动过
local function enforce(o, tag)
    if o == nil or AC.aware_lock_val == nil then return false end
    local v = AC.aware_lock_val
    local cur = num(AC.get(o, "Awareness"))
    local cur_pct = cur ~= nil and percent_of(o) or nil
    local changed = false
    local was_text = cur_pct ~= nil and string.format("%.2f%%", cur_pct)
        or (cur ~= nil and string.format("%.2f", cur) or "?")
    if cur ~= nil and math.abs(cur - v) > 0.0005 then
        pcall(function() o.Awareness = v end)
        changed = true
    end
    local high_now, max_now = flag_of(o, "InHighAwareness"), flag_of(o, "InMaxAwarenessState")
    local high_drift = (high_now ~= AC.aware_snap_high)
    local max_drift = (max_now ~= AC.aware_snap_max)
    if high_drift or max_drift then
        pcall(function() o.InHighAwareness = AC.aware_snap_high end)
        pcall(function() o.InMaxAwarenessState = AC.aware_snap_max end)
        pcall(function() o:RefreshAwarenessPowerPenalty() end)
        changed = true
    end
    if changed then
        AC.aware_cur = v
        AC.aware_pct = AC.aware_lock_pct
        AC.aware_blocks = AC.aware_blocks + 1
        if AC.aware_blocks <= 3 or AC.aware_blocks % 50 == 0 then
            AC.log(string.format("[觉识] 锁住：把觉识 %s 写回 %.2f%%（%s，第 %d 次）",
                was_text, AC.aware_lock_pct, tag, AC.aware_blocks))
        end
        AC.dirty = true
    end
    return changed
end

---------------------------------------------------------------------------
-- 钩子：蓝图函数执行完的回调（不碰 Context / 参数）
---------------------------------------------------------------------------
local hooked = {}
local HOOK_FUNCS = { "ModifyAwareness", "ModifyAwareness_Percent", "SetAwarenessRatio" }
local HOOK_BASE = "/Game/AGCMC/CharacterAndItem/BP_CharacterSubsystem.BP_CharacterSubsystem_C:"

local function on_hook(name)
    return function(...)
        if not AC.aware_locked then return end
        local o = sub
        if o == nil then return end
        enforce(o, name)
    end
end

local function hooks_ready()
    for _, fn in ipairs(HOOK_FUNCS) do
        if not hooked[fn] then return false end
    end
    return true
end

local function ensure_hooks()
    if hooks_ready() then return end
    for _, fn in ipairs(HOOK_FUNCS) do
        if not hooked[fn] then
            local ok, id = pcall(function()
                return RegisterHook(HOOK_BASE .. fn, on_hook(fn))
            end)
            if ok and id ~= nil then hooked[fn] = true end
        end
    end
    if hooks_ready() and not AC.aware_hooks then
        AC.aware_hooks = true
        AC.log("[觉识] 觉识钩子已就绪（锁定觉识可用）")
        AC.dirty = true
    end
end

---------------------------------------------------------------------------
-- 锁定开关 / 快照 / 调整
---------------------------------------------------------------------------
local function lock_on(o)
    local raw = num(AC.get(o, "Awareness")) or 0
    local pct = percent_of(o)
    if pct == nil then pct = raw end
    AC.aware_lock_val = raw
    AC.aware_lock_pct = pct
    AC.aware_cur = raw
    AC.aware_pct = pct
    AC.aware_blocks = 0
    AC.aware_snap_high = flag_of(o, "InHighAwareness")
    AC.aware_snap_max = flag_of(o, "InMaxAwarenessState")
    AC.aware_locked = true
    AC.log(string.format("[觉识] 锁定：钉在当前 %.1f%%（觉识从此不涨也不掉）", pct))
    AC.dirty = true
end

-- 把觉识调到目标百分比（0~100）：走游戏自己的 SetAwarenessRatio；满觉识挡住时先清 InMax 标志。
-- 返回：ok, err, 之前 raw, 之前 pct, 之后 raw, 之后 pct
local function apply_target(o, target)
    local before_raw = num(AC.get(o, "Awareness")) or -1
    local before_pct = percent_of(o)
    if AC.get(o, "InMaxAwarenessState") == true then
        pcall(function() o.InMaxAwarenessState = false end)
    end
    local ok, err = pcall(function() o:SetAwarenessRatio(target / 100.0) end)
    local after_raw = num(AC.get(o, "Awareness")) or -1
    local after_pct = percent_of(o)
    if after_pct == nil or math.abs(after_pct - target) > 0.5 then
        -- 兜底：SetAwarenessRatio 没到位时，用「raw / pct」比例推算目标 raw 直接写，
        -- 再手动设阈值状态并调 RefreshAwarenessPowerPenalty 刷新属性修正
        if after_pct ~= nil and after_pct > 0.01 and after_raw >= 0 then
            local raw_t = after_raw * (target / after_pct)
            pcall(function() o.Awareness = raw_t end)
            pcall(function()
                o.InHighAwareness = (target > 50.0)
                o.InMaxAwarenessState = (target >= 99.5)
                o:RefreshAwarenessPowerPenalty()
            end)
            after_raw = num(AC.get(o, "Awareness")) or after_raw
            after_pct = percent_of(o) or target
        end
    end
    return ok, err, before_raw, before_pct, after_raw, after_pct
end

AC.commands["aware_lock"] = function(arg)
    local want = (num(arg) or 0) ~= 0
    if want == AC.aware_locked then return end
    if want then
        local o = refresh_sub()
        if o == nil then
            AC.log("[觉识] 找不到角色子系统，锁不了")
            return
        end
        lock_on(o)
    else
        AC.aware_locked = false
        AC.log("[觉识] 解锁：觉识恢复正常变化")
        AC.dirty = true
    end
end

-- 把觉识调到指定百分比（面板「觉识设为 N%」/「直接拉满 100%」）；锁定中则钉住值跟着改成调到的值
AC.commands["aware_set"] = function(arg)
    local target = num(arg) or 50
    if target < 0 then target = 0 elseif target > 100 then target = 100 end
    local o = refresh_sub()
    if o == nil then
        AC.log("[觉识] 找不到角色子系统，调不了")
        return
    end
    local was_locked = AC.aware_locked
    if was_locked then AC.aware_locked = false end      -- 应用期间先不拦写回

    local ok, err, _, before_pct, after_raw, after_pct = apply_target(o, target)
    if after_raw == nil or after_raw < 0 then after_raw = num(AC.get(o, "Awareness")) or 0 end
    if after_pct == nil then after_pct = target end
    AC.aware_cur = after_raw
    AC.aware_pct = after_pct

    if was_locked then
        AC.aware_lock_val = after_raw
        AC.aware_lock_pct = after_pct
        AC.aware_snap_high = flag_of(o, "InHighAwareness")
        AC.aware_snap_max = flag_of(o, "InMaxAwarenessState")
        AC.aware_locked = true
    end
    AC.dirty = true

    local msg = string.format("[觉识] 调到 %.1f%%：觉识 %s -> %.1f%%",
        target, before_pct ~= nil and string.format("%.1f%%", before_pct) or "?", after_pct)
    if was_locked then
        msg = msg .. string.format("，锁定值跟着改成 %.1f%%", after_pct)
    end
    if not ok then
        msg = msg .. "（SetAwarenessRatio 报错：" .. AC.fmt(err) .. "）"
    elseif math.abs(after_pct - target) > 0.5 then
        msg = msg .. "（没到位，看是否走了兜底）"
    end
    AC.log(msg)
end

---------------------------------------------------------------------------
-- 测试 / 排查用
---------------------------------------------------------------------------
AC.commands["test_aware"] = function(arg)
    local o = refresh_sub()
    if o == nil then AC.log("[测试] 找不到角色子系统"); return end
    local pct = num(arg) or 0.05
    local before = num(AC.get(o, "Awareness")) or -1
    local before_pct = percent_of(o)
    local okf, fname = pcall(function() return o:GetFName() end)
    if not okf or fname == nil then AC.log("[测试] 取子系统 FName 失败"); return end
    local ok, err = pcall(function() return o:ModifyAwareness_Percent(pct, fname, false, false) end)
    local after = num(AC.get(o, "Awareness")) or -1
    local after_pct = percent_of(o)
    if not AC.aware_locked then
        AC.aware_cur = after
        if after_pct ~= nil then AC.aware_pct = after_pct end
    end
    AC.log(string.format("[测试] ModifyAwareness_Percent(%s) ok=%s 觉识 raw %.2f -> %.2f（%s -> %s） %s",
        AC.fmt(pct), tostring(ok), before, after,
        before_pct ~= nil and string.format("%.2f%%", before_pct) or "?",
        after_pct ~= nil and string.format("%.2f%%", after_pct) or "?",
        ok and "" or AC.fmt(err)))
    AC.dirty = true
end

AC.commands["test_aware_set"] = function(arg)
    local o = refresh_sub()
    if o == nil then AC.log("[测试] 找不到角色子系统"); return end
    local v = num(arg) or 0
    local before = num(AC.get(o, "Awareness")) or -1
    local ok, err = pcall(function() o.Awareness = v end)
    local after = num(AC.get(o, "Awareness")) or -1
    local after_pct = percent_of(o)
    if not AC.aware_locked then
        AC.aware_cur = after
        if after_pct ~= nil then AC.aware_pct = after_pct end
    end
    AC.log(string.format("[测试] 直接写觉识 raw %s -> ok=%s 觉识 %.2f -> %.2f（%s） %s",
        AC.fmt(v), tostring(ok), before, after,
        after_pct ~= nil and string.format("%.2f%%", after_pct) or "?",
        ok and "" or AC.fmt(err)))
    AC.dirty = true
end

---------------------------------------------------------------------------
-- 主轮询
---------------------------------------------------------------------------
local tick = 0
AC.poll_fns[#AC.poll_fns + 1] = function()
    tick = tick + 1
    if tick % 12 == 1 then refresh_sub() end
    if not AC.aware_hooks and tick % 15 == 1 then ensure_hooks() end

    local o = sub
    if o == nil then
        if AC.aware_cur ~= -1 then AC.aware_cur = -1; AC.dirty = true end
        if AC.aware_pct ~= -1 then AC.aware_pct = -1; AC.dirty = true end
        return
    end

    if AC.aware_locked then
        enforce(o, "轮询")
        if AC.aware_cur ~= AC.aware_lock_val or AC.aware_pct ~= AC.aware_lock_pct then
            AC.aware_cur = AC.aware_lock_val
            AC.aware_pct = AC.aware_lock_pct
            AC.dirty = true
        end
    else
        local cur = num(AC.get(o, "Awareness"))
        local cur_pct = percent_of(o)
        local changed = false
        if cur ~= nil and (AC.aware_cur == nil or AC.aware_cur < 0 or math.abs(cur - AC.aware_cur) > 0.005) then
            AC.aware_cur = cur
            changed = true
        end
        if cur_pct ~= nil and (AC.aware_pct == nil or AC.aware_pct < 0 or math.abs(cur_pct - AC.aware_pct) > 0.005) then
            AC.aware_pct = cur_pct
            changed = true
        end
        if changed then AC.dirty = true end
    end
end
