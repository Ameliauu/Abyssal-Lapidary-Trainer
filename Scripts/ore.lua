--[[
    ore.lua —— 矿石（面板「腐化」区块对应功能）
    找目标矿石；「+N%」先走表面腐化（每 280ms 喂一次 ApplyAwarenessSurfaceCorruption），
    表面加到上限（比如 75%）还没到目标时，自动改走内核补腐化（SpawnCorruption）把差的补上，
    所以可以停在任意目标（比如 90%）；「拉满 100%」直接从内核补到 99.5%（面板显示 100%）。
    刷新面板要显示的目标、注册面板指令与 F7/F8/F9 快捷键。
]]

local AC = ...
local UEHelpers = require("UEHelpers")

local FULL = 0.995         -- 认为“拉满”的阈值
local TICK_MS = 280        -- 每隔多少毫秒喂一次腐化（要等游戏把上一次结算完）
local STAGNANT_LIMIT = 14  -- 连续这么多次（约 4 秒）没涨，就认为到头了
local SURFACE_STALL_SWITCH = 8  -- +N% 时表面连续这么多次没涨（约 2 秒），就改走内核补到目标
local MAX_TICKS = 400      -- 单次最多喂多少次
local MAX_DIST = 1200      -- 没找到工作台矿石时，找玩家附近多远以内的矿石（厘米）

---------------------------------------------------------------------------
-- 对象取值
---------------------------------------------------------------------------
local function is_ore(o)
    if o == nil then return false end
    local fn = AC.full(o)
    if fn == "nil" or fn == "<notobject>" then return false end
    if string.find(fn, "Default__", 1, true) then return false end
    return string.find(fn, "BP_VoxelWorldCtl_C", 1, true) ~= nil
end

local function ore_name(o)
    local pda = AC.get(o, "PDA_Ore")
    if pda ~= nil then
        local fn = AC.full(pda)
        local nm = fn:match("([^%./]+)$")
        if nm then return nm end
    end
    return "未知矿石"
end

local function ore_loc(o)
    local ok, l = pcall(function() return o:K2_GetActorLocation() end)
    if ok and l then
        return { X = l.X or 0, Y = l.Y or 0, Z = l.Z or 0 }
    end
    return nil
end

local function dist(a, b)
    if not a or not b then return nil end
    local dx, dy, dz = a.X - b.X, a.Y - b.Y, a.Z - b.Z
    return math.sqrt(dx * dx + dy * dy + dz * dz)
end

local function ratio_of(o)
    local od = AC.get(o, "Output Data")
    if od == nil then return nil end
    return tonumber(AC.get(od, "CorruptedRatio"))
end

AC.ratio_of = ratio_of

---------------------------------------------------------------------------
-- 找目标：优先工作台上的矿石 → 工作台指针 → 玩家附近最近的矿石
---------------------------------------------------------------------------
local function find_target()
    local ores = FindObjects(0, "BP_VoxelWorldCtl_C", nil, EObjectFlags.RF_NoFlags, EObjectFlags.RF_NoFlags, false)
    if not ores then return nil, "找不到矿石对象" end

    -- 1) 正在工作台上的矿石
    for _, o in ipairs(ores) do
        if is_ore(o) and AC.get(o, "AsWorkbenchTarget") == true then
            return o, "工作台上的矿石"
        end
    end

    -- 2) 工作台（BP_Workbench）上记录的当前矿石
    local ok, benches = pcall(function()
        return FindObjects(0, "BP_Workbench_C", nil, EObjectFlags.RF_NoFlags, EObjectFlags.RF_NoFlags, false)
    end)
    if ok and benches then
        for _, b in ipairs(benches) do
            local cur = AC.get(b, "CurrentVoxelWorldCtl")
            if is_ore(cur) then return cur, "工作台指针" end
        end
    end

    -- 3) 玩家附近最近的、不在仓库里的矿石
    local pawn = nil
    local okp, v = pcall(function()
        local p = UEHelpers and UEHelpers.GetPlayerController and UEHelpers.GetPlayerController() or nil
        return p and p:K2_GetPawn() or nil
    end)
    if okp then pawn = v end
    local ploc = pawn and ore_loc(pawn) or nil
    if ploc then
        local best, bestd = nil, MAX_DIST
        for _, o in ipairs(ores) do
            if is_ore(o) then
                local in_storage = AC.get(o, "InStorage")
                if in_storage ~= true then
                    local d = dist(ploc, ore_loc(o))
                    if d and d < bestd then best, bestd = o, d end
                end
            end
        end
        if best then return best, string.format("附近最近的矿石（%.1f 米）", bestd / 100) end
    end

    return nil, "没找到：请把矿石放到工作台上"
end

AC.find_target = find_target

---------------------------------------------------------------------------
-- 内核阶段（「拉满 100%」专用）：
--   反复调 SpawnCorruption 随机补腐化。先只补内部（bAllowNearAir=false），
--   连续几轮补不动了就允许靠近空气的位置（true），直到 99.5%（面板显示 100%）。
---------------------------------------------------------------------------
local CORE_SPAWN_NUM = 80
local CORE_MAX_ATTEMPTS = 4000
local CORE_WAIT_MS = 250
local CORE_MAX_ROUNDS = 400
local CORE_STALL_SWITCH = 4  -- 连续这么多轮没涨，就切换 bAllowNearAir=true
local CORE_STALL_LIMIT = 20  -- 切换后还连续这么多轮没涨，就认为到头了

---------------------------------------------------------------------------
-- 加腐化
--   表面：每 TICK_MS 喂一次 ApplyAwarenessSurfaceCorruption(1)，
--         游戏在下一帧结算，所以每次喂之前先看上一次涨到哪了。
--   拉满：改用内核阶段（SpawnCorruption），能把表面卡住后的内核也补到 100%。
---------------------------------------------------------------------------
local function corrupt_async(o, add, tag, why, full_mode)
    local od = AC.get(o, "Output Data")
    if od == nil then
        AC.log("[" .. tag .. "] 这块矿石没有 Output Data，无法操作")
        AC.busy = false
        return
    end

    pcall(function() o:EnsureCorruptionExists() end)

    local name = ore_name(o)
    local start = tonumber(AC.get(od, "CorruptedRatio")) or 0
    local goal = math.min(FULL, start + add)
    local last = start
    local calls = 0
    local stagnant = 0
    local detail = ""

    AC.active_target = o
    AC.active_name = name
    AC.active_source = AC.fmt(why)

    AC.log(string.format("[%s] 目标：%s（%s），当前腐化度 %s", tag, name, AC.fmt(why), AC.pct(start)))

    local function finish(reason)
        pcall(function() o:RecalculateOreInfoAndGroups() end)
        local now = tonumber(AC.get(od, "CorruptedRatio")) or last
        if now >= goal - 1e-9 then
            AC.note = ""
        elseif string.find(reason, "到头了", 1, true) then
            AC.note = string.format("已到腐化上限 %s", AC.pct(now))
            reason = reason .. "；能腐化的部分到头了"
        end
        AC.log(string.format("[%s] 完成 %s：腐化度 %s -> %s（%s，%s）",
            tag, name, AC.pct(start), AC.pct(now),
            detail ~= "" and detail or ("喂了 " .. calls .. " 次"), reason))
        AC.busy = false
        AC.active_target = nil
        AC.dirty = true
    end

    -- 内核阶段：用 SpawnCorruption 随机补腐化（拉满专用）
    local core_allow_near_air = false
    local function core_step()
        if AC.get(o, "Output Data") == nil then
            return finish("目标已失效")
        end
        if calls >= CORE_MAX_ROUNDS then
            return finish("达到尝试次数上限")
        end

        local vgc = StaticFindObject("/Script/Voxel.VoxelGCMC")
        local world = AC.get(o, "CurrentVoxelWorld")
        if not vgc or not world then
            return finish("找不到腐化接口（VoxelGCMC）")
        end

        if stagnant >= CORE_STALL_SWITCH then
            if not core_allow_near_air then
                core_allow_near_air = true
                AC.log(string.format("[%s] 内部补不动了，改为连靠近表面的位置一起补", tag))
            end
        end

        -- +N% 这种「停在某个目标」的情况：离目标越近补得越少。每 1 个 voxel 约让腐化率涨
        -- 1/总voxel 数，差几个就只补几个，免得一下冲过目标（比如 +10% 冲成 +13%）。
        -- 拉满到 100% 不用省：照旧每轮补 80 个（SpawnNum 太小的话，最后几个 voxel
        -- 反而容易连续几轮都补不出来）。
        local spawn_num = CORE_SPAWN_NUM
        if goal < FULL then
            local total = tonumber(AC.get(od, "TotalVoxelNum"))
            if total and total > 0 then
                local need = math.ceil((goal - last) * total - 1e-6)
                if need < 1 then need = 1 end
                if need < spawn_num then spawn_num = need end
            end
        end

        calls = calls + 1
        local cfg = {
            RandomStream = { Seed = math.random(1, 2000000000) },
            SpawnNum = spawn_num,
            MaxAttempts = CORE_MAX_ATTEMPTS,
            bAllowNearAir = core_allow_near_air,
            bEnableDebug = false,
        }
        local ok, err = pcall(function() vgc:SpawnCorruption(world, od, cfg) end)
        if not ok then
            return finish("内核腐化出错：" .. AC.fmt(err))
        end

        ExecuteWithDelay(CORE_WAIT_MS, function()
            local ok2, err2 = pcall(function()
                pcall(function() o:RecalculateOreInfoAndGroups() end)
                local r = tonumber(AC.get(od, "CorruptedRatio")) or last
                if r > last + 1e-5 then
                    last = r
                    stagnant = 0
                else
                    stagnant = stagnant + 1
                end
                if last >= goal or last >= FULL then
                    return finish("到达目标")
                end
                if stagnant >= CORE_STALL_LIMIT then
                    return finish("连续几次没涨，应该到头了")
                end
                ExecuteWithDelay(1, core_step)
            end)
            if not ok2 then finish("内部出错：" .. AC.fmt(err2)) end
        end)
    end

    if full_mode then
        detail = "内核补腐化"
        AC.log(string.format("[%s] 开始补内核（当前 %s）", tag, AC.pct(start)))
        ExecuteWithDelay(TICK_MS, function()
            local ok, err = pcall(core_step)
            if not ok then finish("内部出错：" .. AC.fmt(err)) end
        end)
        return
    end

    local function step_fn()
        if AC.get(o, "Output Data") == nil then
            return finish("目标已失效")
        end

        local r = tonumber(AC.get(od, "CorruptedRatio")) or last
        if r > last + 1e-9 then
            last = r
            stagnant = 0
        else
            stagnant = stagnant + 1
        end

        if last >= goal or last >= FULL then return finish("到达目标") end
        if stagnant >= SURFACE_STALL_SWITCH then
            -- 表面能碰到的外层已经全腐化了，剩下的在内核里：改走内核补到目标
            AC.log(string.format("[%s] 表面腐化到上限了（%s），改走内核补到目标 %s",
                tag, AC.pct(last), AC.pct(goal)))
            detail = "喂了 " .. calls .. " 次表面，表面到上限后补内核"
            stagnant = 0
            calls = 0
            ExecuteWithDelay(CORE_WAIT_MS, function()
                local ok, err = pcall(core_step)
                if not ok then finish("内部出错：" .. AC.fmt(err)) end
            end)
            return
        end
        if stagnant >= STAGNANT_LIMIT then return finish("连续几次没涨，应该到头了") end
        if calls >= MAX_TICKS then return finish("达到喂食次数上限") end

        calls = calls + 1
        local a = {}
        local ok, err = pcall(function()
            o:ApplyAwarenessSurfaceCorruption(1, a, {}, {})
        end)
        if not ok then return finish("调用出错：" .. AC.fmt(err)) end

        ExecuteWithDelay(TICK_MS, function()
            local ok2, err2 = pcall(step_fn)
            if not ok2 then finish("内部出错：" .. AC.fmt(err2)) end
        end)
    end

    ExecuteWithDelay(TICK_MS, function()
        local ok, err = pcall(step_fn)
        if not ok then finish("内部出错：" .. AC.fmt(err)) end
    end)
end

local function do_on_ore(add, tag, full_mode)
    if AC.busy then
        AC.log("[" .. tag .. "] 上一档还没跑完，稍等一下")
        return
    end
    AC.busy = true
    AC.note = ""
    AC.dirty = true
    local o, why = find_target()
    if not o then
        AC.log("[" .. tag .. "] " .. AC.fmt(why))
        AC.busy = false
        return
    end
    corrupt_async(o, add, tag, why, full_mode)
end

AC.do_on_ore = do_on_ore

---------------------------------------------------------------------------
-- 面板状态里的“当前目标”（面板定时读取）
---------------------------------------------------------------------------
function AC.refresh_target()
    if AC.busy and AC.active_target ~= nil then
        AC.snap.target = AC.active_name
        AC.snap.source = AC.active_source
        AC.snap.ratio = ratio_of(AC.active_target) or -1
        return
    end
    local old = AC.snap.target
    local o, why = find_target()
    if o then
        AC.snap.target = ore_name(o)
        AC.snap.source = AC.fmt(why)
        AC.snap.ratio = ratio_of(o) or -1
    else
        AC.snap.target = ""
        AC.snap.source = AC.fmt(why)
        AC.snap.ratio = -1
    end
    if AC.snap.target ~= old then AC.note = "" end
end

---------------------------------------------------------------------------
-- 面板指令（面板「腐化」区块）
---------------------------------------------------------------------------
AC.commands["corrupt_step"] = function(arg)
    do_on_ore(AC.step, "面板")
end

AC.commands["corrupt_full"] = function(arg)
    do_on_ore(1.0, "面板", true)
end

AC.commands["set_step"] = function(arg)
    if arg then
        AC.step = AC.clamp(arg, AC.step_min, AC.step_max)
        AC.save_settings()
    end
end

-- 测试用：模拟一次工具推进（ProceedTimeByTool），暂停时应被拦下
AC.commands["test_tool"] = function(arg)
    local o = AC.active_target
    if o == nil then o = find_target() end
    if o then
        local before = AC.clock_info()
        local ok, err = pcall(function() o:ProceedTimeByTool(arg or 2.0) end)
        local after = AC.clock_info()
        AC.log(string.format("[测试] ProceedTimeByTool(%s) ok=%s 时钟 %.2f -> %.2f", AC.fmt(arg), tostring(ok), before, after))
    else
        AC.log("[测试] 没有目标矿石")
    end
end

AC.commands["refresh"] = function(arg)
    AC.refresh_target()
end

---------------------------------------------------------------------------
-- 轮询：定期刷新目标
---------------------------------------------------------------------------
local tick = 0
AC.poll_fns[#AC.poll_fns + 1] = function()
    tick = tick + 1
    if AC.busy and AC.active_target ~= nil then
        AC.snap.target = AC.active_name
        AC.snap.source = AC.active_source
        AC.snap.ratio = ratio_of(AC.active_target) or -1
    elseif tick % 5 == 0 then
        AC.refresh_target()
    end
end

---------------------------------------------------------------------------
-- 快捷键：F7 = 腐化 +step，F8 = 拉满，F9 = 查看目标
---------------------------------------------------------------------------
local function on_key(add, tag, full_mode)
    pcall(function()
        ExecuteWithDelay(30, function()
            local ok, err = pcall(function()
                AC.dirty = true
                do_on_ore(add, tag, full_mode)
            end)
            if not ok then
                AC.busy = false
                AC.log("[" .. tag .. "] 出错：" .. AC.fmt(err))
            end
        end)
    end)
end

local function on_show()
    pcall(function()
        ExecuteWithDelay(30, function()
            local ok, err = pcall(function()
                local o, why = find_target()
                if not o then AC.log("[F9] " .. AC.fmt(why)); return end
                AC.log(string.format("[F9] 目标：%s（%s），腐化度 %s", ore_name(o), AC.fmt(why), AC.pct(ratio_of(o))))
            end)
            if not ok then AC.log("[F9] 出错：" .. AC.fmt(err)) end
        end)
    end)
end

local ok_bind, err_bind = pcall(function()
    RegisterKeyBind(Key.F7, function() on_key(AC.step, "F7") end)
    RegisterKeyBind(Key.F8, function() on_key(1.0, "F8", true) end)
    RegisterKeyBind(Key.F9, function() on_show() end)
end)
if not ok_bind then AC.log("按键注册失败：" .. AC.fmt(err_bind)) end
