--[[
    gems.lua —— 宝石属性（面板「宝石属性」区块对应功能）
    定时把当前目标宝石的属性写到 ui_gem.txt 给面板读：名字、品质、价值、
    每体素基价、纯度、体素数、腐化率、腐化活性、杂质率、长宽比、凸度、
    能不能刻面、异常变种、矿物组成、检测/鉴定状态。
    全部是只读取值，不改游戏数据。

    注意：不要在这里调 GetOreValue / GetNetWeight / GetDamagedRatio /
    GetWholeVoxelNum —— 实测从 Lua 调它们会让游戏崩溃（2026-12-23）。
    价值只用直接能读到的 Cost（矿石当前价值）和 PDA_Ore.CostPerVoxel。
]]

local AC = ...

AC.GEM_FILE = AC.dir .. "ui_gem.txt"

-- 品质文字：和游戏里 FunctionLibraryGCMC:GetText_MineralQuality 逐项对过
-- (0 空, 1 粗劣, 2 普通, 3 优良, 4 卓越, 5 完美, 6 绝品)
local QUALITY_TEXT = {
    [0] = "未定", [1] = "粗劣", [2] = "普通",
    [3] = "优良", [4] = "卓越", [5] = "完美", [6] = "绝品",
}

local function clean(s)
    if s == nil then return "" end
    s = tostring(s)
    s = s:gsub("[\r\n]+", " "):gsub("|", "/"):gsub("=", "：")
    return s
end

-- 安全转数字：枚举/属性有时是 number，有时是带 tostring 的 userdata
local function num(v)
    if v == nil then return nil end
    if type(v) == "number" then return v end
    local n = tonumber(tostring(v))
    return n
end

local function quality_text(q)
    q = num(q)
    if q == nil then return "" end
    local i = math.floor(q)
    return QUALITY_TEXT[i] or ("品质" .. tostring(i))
end

local function ore_display_name(pda)
    if pda == nil then return "" end
    local ok, v = pcall(function() return pda.Name end)
    if ok and v ~= nil then
        local ok2, s = pcall(function() return v:ToString() end)
        if ok2 and s ~= nil then return clean(s) end
    end
    return ""
end

local function ore_id(pda)
    if pda == nil then return "" end
    local fn = AC.full(pda)
    local nm = fn:match("([^%./]+)$")
    return clean(nm or "")
end

-- 矿物组成：优先矿石上已识别的列表，没有再退回 Output Data 里的
-- 返回 "名字:品质:异变标记" 用 | 连接，例如 "RedJadeite:3:0"
local function mineral_list(o, od)
    local src = nil
    local ok, arr = pcall(function() return o.MineralIdentifications end)
    if ok and arr ~= nil then src = arr end
    if src == nil and od ~= nil then
        local ok2, arr2 = pcall(function() return od.MineralIdentificationInfos end)
        if ok2 then src = arr2 end
    end
    if src == nil then return "" end
    local n = 0
    pcall(function() n = #src end)
    local parts = {}
    for i = 1, n do
        local ok3, it = pcall(function() return src[i] end)
        if ok3 and it ~= nil then
            local nm = ""
            pcall(function() nm = tostring(it.MineralName:ToString()) end)
            if nm ~= "" then
                local q = 0
                pcall(function() q = num(it.MineralQuality) or 0 end)
                local anom = 0
                pcall(function() if it.bAnomalyVariant == true then anom = 1 end end)
                parts[#parts + 1] = string.format("%s:%d:%d", clean(nm), math.floor(q), anom)
            end
        end
    end
    return table.concat(parts, "|")
end

local function purity_of(o)
    local ok, v = pcall(function() return o:GetPurity() end)
    if ok and type(v) == "number" then return v end
    return -1
end

local function flag(v)
    if v == true then return "1" end
    return "0"
end

local function write_gem(o)
    local f = io.open(AC.GEM_FILE, "w")
    if not f then return end
    if o == nil then
        f:write("mod=1\nfound=0\nend=1\n")
        f:close()
        return
    end

    local od = AC.get(o, "Output Data")
    local pda = AC.get(o, "PDA_Ore")

    local cost = num(AC.get(o, "Cost"))
    local per_voxel = num(AC.get(pda, "CostPerVoxel"))
    local quality = num(AC.get(o, "MineralQuality"))
    local total = num(AC.get(od, "TotalVoxelNum"))

    local cr = num(AC.get(od, "CorruptedRatio"))
    if cr == nil then cr = num(AC.get(o, "FacetTarget_CorruptedRatio")) end

    local impurity = num(AC.get(od, "ImpurityRate"))
    local aspect = num(AC.get(od, "AspectRatio"))
    local convexity = num(AC.get(od, "Convexity"))
    local activity = num(AC.get(o, "CorruptionActivity"))

    local facet_valid = (AC.get(od, "ValidAsFacetTarget") == true)
        or (AC.get(o, "FacetTarget_Valid") == true)
    local facet_toobig = (AC.get(od, "NotValidAsFacetTarget_TooBig") == true)
        or (AC.get(o, "FacetTarget_NotValidBecauseTooBig") == true)

    local qdet = (AC.get(o, "QualityDetected") == true)
    local inspected = (AC.get(o, "BeenInspected") == true)
    local anom = (AC.get(o, "AnomalyVariantDetected") == true)
    local relic = (AC.get(o, "SpawnedRelic") == true)

    local purity = purity_of(o)

    f:write("mod=1\n")
    f:write("found=1\n")
    f:write("ore=" .. ore_id(pda) .. "\n")
    f:write("name=" .. (ore_display_name(pda) ~= "" and ore_display_name(pda) or ore_id(pda)) .. "\n")
    f:write("cost=" .. (cost ~= nil and string.format("%d", math.floor(cost + 0.5)) or "") .. "\n")
    f:write(string.format("pervoxel=%s\n", per_voxel ~= nil and string.format("%.6f", per_voxel) or ""))
    f:write(string.format("quality=%s\n", quality ~= nil and string.format("%d", math.floor(quality)) or ""))
    f:write("qtext=" .. quality_text(quality) .. "\n")
    f:write("qdet=" .. flag(qdet) .. "\n")
    f:write("inspected=" .. flag(inspected) .. "\n")
    f:write("anom=" .. flag(anom) .. "\n")
    f:write("relic=" .. flag(relic) .. "\n")
    f:write(string.format("purity=%.6f\n", purity))
    f:write(string.format("total=%s\n", total ~= nil and string.format("%d", math.floor(total)) or ""))
    f:write(string.format("corrupt=%.6f\n", cr or -1))
    f:write(string.format("impurity=%.6f\n", impurity or 0))
    f:write(string.format("aspect=%.6f\n", aspect or 0))
    f:write(string.format("convexity=%.6f\n", convexity or 0))
    f:write(string.format("activity=%.6f\n", activity or 0))
    f:write("facet=" .. flag(facet_valid) .. "\n")
    f:write("toobig=" .. flag(facet_toobig) .. "\n")
    f:write("minerals=" .. mineral_list(o, od) .. "\n")
    f:write("end=1\n")
    f:close()
end

---------------------------------------------------------------------------
-- 轮询：每 5 个主轮询（约 0.6 秒）刷新一次当前目标的属性
---------------------------------------------------------------------------
local tick = 0
AC.poll_fns[#AC.poll_fns + 1] = function()
    tick = tick + 1
    if tick % 5 ~= 1 then return end
    local o = nil
    if AC.busy and AC.active_target ~= nil then
        o = AC.active_target
    elseif AC.find_target then
        local ok, t = pcall(AC.find_target)
        if ok then o = t end
    end
    pcall(write_gem, o)
end

-- 测试/排查用：立刻重写一次
AC.commands["refresh_gem"] = function(arg)
    local o = nil
    if AC.busy and AC.active_target ~= nil then
        o = AC.active_target
    elseif AC.find_target then
        local ok, t = pcall(AC.find_target)
        if ok then o = t end
    end
    write_gem(o)
end
