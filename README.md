# 地渊珠宝匠训练家 · Abyssal Lapidary Trainer

《地渊珠宝匠》（Steam 英文名 *Abyssal Lapidary*）的第三方单机训练面板（风灵月影那种悬浮窗）+ 游戏内 Mod：面板贴着游戏窗口走，看当前矿石/宝石的全套属性，把腐化按任意百分比加上去或一路拉满，暂停游戏时间，调觉识并把它钉住。只改本机内存，不碰存档，单机离线用。目前的功能：

- **宝石属性**：面板上多一张「宝石属性」卡片，把当前目标矿石/宝石能读到的属性全列出来——名字、**基础价值**、每体素基价、品质、纯度、体素数、腐化率、腐化活性、杂质率、长宽比、凸度、能否刻面、已检视、异常变种、遗物、矿物组成（字段口径见下面「宝石属性看什么」）。纯展示，只读取值，不改任何东西。
- **腐化**：把矿石的腐化度加 N%（1%～100% 可拖滑块调）/ 直接拉满 100%。目标卡片右上角那个百分数就是**腐化率**。「+N%」先用表面腐化，加到表面上限（比如 75%）还没到目标时，自动改走内核补腐化把差的补上——**可以停在任意目标**：想要 90% 就比较当前腐化率，把「单次增加」拖到差值（当前 75% 就拖 15%，当前 0% 就拖 90%）再点「腐化 +N%」；想一路到 100% 就点「直接拉满 100%」（原理和实测见下面「为什么有时加不上去」）。
- **时间暂停**：开了以后时间**全程冻住**——站着不动不走，操作工具也不走；只有把开关关掉才恢复。
- **觉识（锁定 + 调整）**：像「腐化」那样能给觉识定目标——拖「目标觉识」滑块（0%～100%）+ 点「觉识设为 N%」（或「直接拉满 100%」），把觉识调到 50% 这类任意百分比；「锁定觉识」开关打开后把当前值（或锁定中调到的值）钉住，**不涨也不掉**，只有关掉开关才恢复。面板最下面「时间」卡片的正下方（锁定类功能挨着放）就是「觉识」卡片，右上角实时显示当前觉识百分比，锁定中显示「已钉在 X%，拦下 N 次」。只改内存，不动存档。
- **后台使用**：面板只在《地渊珠宝匠》在前台时显示，切去玩别的游戏 / 最小化就自动收起、不抢焦点；游戏在后台或最小化时 Mod 照常生效，在别的游戏里按 Insert / F1 也能临时把面板叫出来（详见「怎么用」）。

> 名字统一叫「地渊珠宝匠训练家」。Mod 目录名仍是 `AbyssalCorruption`（UE4SS 的 mod id，`mods.txt` 里那行别改）。

> **用之前先看这两条**
> - **重启游戏后，时间和腐化的锁定要重新开一次才会生效**（它们只存在内存里，不写进存档，游戏一关就恢复原状）。
> - **别让锁着的时间跨过夜晚**：时间锁着过夜，游戏会卡住，也不会产生新的客人。过完夜先把时间恢复。

## 装到你的游戏里

1. 先给游戏装好 **UE4SS**（[UE4SS-RE/RE-UE4SS](https://github.com/UE4SS-RE/RE-UE4SS)）：把 `dwmapi.dll` 和 `ue4ss` 文件夹放到 `...\Abyssal Lapidary\GCMC\Binaries\Win64\`。
2. 把仓库里的 `AbyssalCorruption` 整个文件夹放到 `...\GCMC\Binaries\Win64\ue4ss\Mods\` 下（即 `ue4ss\Mods\AbyssalCorruption\Scripts\*.lua`）。
3. 打开 `ue4ss\Mods\mods.txt`，加一行 `AbyssalCorruption : 1`。
4. 面板用的是系统的 Python 3（带 tkinter 就行，不用装第三方包）。面板默认会从 Steam 安装位置找游戏目录（Steam 注册表 + `libraryfolders.vdf` 里的库）；游戏不在 Steam 或装在别处时，设环境变量 `ABYSSAL_MOD_DIR` 指向 `...\ue4ss\Mods\AbyssalCorruption\Scripts`，或者改 `panel\trainer.py` 顶部的 `DEFAULT_MOD_DIR`。
5. 开游戏、读档，再双击 `启动面板.bat`。

只在单人离线、Steam 版上测过（2026-12-23 前后的游戏版本）；改的是本机内存里的值，不是联机工具，别拿去联机。

## 怎么用

1. 先照常开游戏、读档（Steam 直接启动就行，不用带参数）。
2. 双击 `AbyssalCorruption\启动面板.bat`，面板会出现在游戏窗口左上角；游戏没开 / 不在前台时双击，面板会直接浮在屏幕上（显示「未连接」），不用先开游戏。
3. 在游戏里按 **Insert** 或 **F1** 呼出 / 隐藏面板（隐藏时完全不挡鼠标和键盘）。
4. 鼠标移到面板上即可点击按钮、拖滑块；鼠标移出面板，键盘鼠标自动还给游戏。
5. 不用了可以点面板右下角「退出」，或者按 Insert 把面板藏起来。

**想玩别的游戏、让地渊珠宝匠在后台待着：**

- 面板只跟着地渊珠宝匠走：**只有地渊珠宝匠在前台时它才显示**。切到别的窗口 / 别的游戏，或者把地渊珠宝匠最小化，面板会自动收起——不挡屏、不抢鼠标，也不会把你从别的游戏里切出来；切回地渊珠宝匠自动恢复。
- 地渊珠宝匠在后台 / 最小化时，**Mod 照常干活**：已经在跑的「腐化 +N%」「直接拉满 100%」会继续跑完，时间暂停也照样生效；面板关着也不影响。
- 在别的游戏里想用面板：按 **Insert / F1** 临时把它叫出来，再按一次收起。这时面板是**不抢焦点的小工具条**（窗口带 `WS_EX_NOACTIVATE`）：它浮在当前窗口上面，可以直接点按钮、拖标题栏，但前台一直是你正在玩的游戏，不会被打断。游戏在前台时 Insert / F1 还是原来的「显示 / 隐藏面板」。
- 还没开游戏（或游戏不在前台）时双击启动面板：面板会直接浮出来（不抢焦点的小工具条，显示「未连接」），按 Insert / F1 收起；之后游戏切到前台会自动贴到游戏窗口上。
- 只留一个面板：已经开着一个时再双击（启动面板.bat），新开的那个会自己退掉，并让已有的面板浮出来（不会叠出几个藏在后台的进程）。

面板是一张张卡片从上往下排，顺序按逻辑来：**先看（信息）→ 再改（操作）→ 后锁（冻结类）**；同类挨着，不是按做的先后排。

| 卡片 | 内容 |
|---|---|
| 标题栏 | 「地渊珠宝匠训练家」、连接状态（已连接 / 未连接）、`×` 隐藏；按住可拖动 |
| **宝石属性** 卡片（最上面） | 金色小标题 + 分隔线；名称（右边小字是矿石 id）、**基础价值**（金色大字）+ 每体素基价、两列属性表（品质 / 纯度 / 体素数 / 腐化率 / 腐化活性 / 杂质率 / 长宽比 / 凸度 / 能否刻面 / 检视 / 异常变种 / 遗物）、矿物组成（名字 + 品质 + 是否异变，超过两行截断加 `…`）；没目标时显示提示 |
| 目标卡片 | 当前要改的矿石名、**腐化率**（数字左边标了「腐化率」三个字）、进度条、它是怎么被找到的；腐化加不动时第二行右侧会显示「已到腐化上限 XX%」 |
| **腐化** 卡片 | 金色小标题 + 分隔线；滑块「单次增加」（1%～100%，默认 10%）；按钮「腐化 +N%」「直接拉满 100%」 |
| **时间** 卡片 | 金色小标题 + 分隔线；开关「时间暂停」（全程冻结，关掉才恢复）；游戏内当前时间；已拦截时间推进次数 |
| **觉识** 卡片（紧挨时间） | 金色小标题 + 分隔线；右上角「当前觉识 XX.X%」（锁定中金色，真实百分比口径）；通栏开关「锁定觉识」+ 副标题（未锁：「钉住当前值：不涨也不掉，关掉才恢复」；锁定中：「已钉在 X%，拦下 N 次」；钩子没就绪：「觉识钩子加载中…」）；滑块「目标觉识」（0%～100%，默认 50%）；按钮「觉识设为 N%」（蓝色主按钮）「直接拉满 100%」（次按钮）。锁定中也能调：调到哪，钉住值跟着改成哪 |

每张功能卡片有自己的小标题条和分隔线，卡片之间留有明显间距；鼠标移到哪张卡片上，那张卡片的边框会亮一点。

### 宝石属性看什么

「宝石属性」卡片每约 0.6 秒刷新一次（`gems.lua` 把值写到 `ui_gem.txt`，面板读它）。每个字段的来源和口径：

| 面板上的 | 来源（游戏里读的字段） | 说明 |
|---|---|---|
| 名称 / 右边小字 | `PDA_Ore.Name` / 矿石资源名（如 `Ore_R4_类玉`） | 如「类玉矿石 R4」 |
| **基础价值** | 矿石的 `Cost` | 当前价值（整数）。显示得比实际大一点/小一点都按 `Cost` 原值来，不换算 |
| 每体素基价 | `PDA_Ore.CostPerVoxel` | 这类矿石每个体素的基价（如 0.257682） |
| 品质 | 矿石的 `MineralQuality` 枚举 → 文字：1 粗劣 / 2 普通 / 3 优良 / 4 卓越 / 5 完美 / 6 绝品 | 文字表是对着游戏 `GetText_MineralQuality` 逐项核过的；`QualityDetected` 还是 false 时后面会标「（未检测）」，值照常显示 |
| 纯度 | `GetPurity()` | 无参直接调，返回 1 显示 100.0% |
| 体素数 | `OutputData.TotalVoxelNum` | 这块矿石一共多少个体素 |
| 腐化率 | `OutputData.CorruptedRatio`（没有再取 `FacetTarget_CorruptedRatio`） | 和目标卡片右上角那个数是同一个 |
| 腐化活性 | `CorruptionActivity` | 小数原样（如 0.2427） |
| 杂质率 / 长宽比 / 凸度 | `OutputData.ImpurityRate / AspectRatio / Convexity` | 判能不能当刻面目标用的几何指标 |
| 能否刻面 | `ValidAsFacetTarget`；不通过时看 `NotValidAsFacetTarget_TooBig` | 可刻面 / 过大 / 不可刻面 |
| 检视 | `BeenInspected` | 已检视 / 未检视 |
| 异常变种 / 遗物 | `AnomalyVariantDetected` / `SpawnedRelic` | 是 / 否 |
| 矿物组成 | `MineralIdentifications`（没有再取 `OutputData.MineralIdentificationInfos`） | 每项：`MineralName`（如 RedJadeite）+ `MineralQuality` 文字 + 异变标记 |

**为什么基础价值读的是 `Cost` 而不是游戏工具「估算基础价值」那个数**：那个数走 `GetOreValue(Buyer, …, 11 个输出参数)`，实测从 Lua 调带输出参数的函数（`GetOreValue / GetNetWeight / GetDamagedRatio / GetWholeVoxelNum / GetMajorMaterialDominantMineralQuality`）会让游戏直接崩（2026-12-23 19:19 和 19:25 两次，见 v9 实测记录），所以正式代码一个都不调；只读上面这些普通字段 + 无参的 `GetPurity()`。

快捷键（面板没开也能用，记在日志里）：

| 键 | 作用 |
|---|---|
| **F7** | 腐化 +（面板上「单次增加」的百分比） |
| **F8** | 直接拉满到 100% |
| **F9** | 不修改，只把当前目标和腐化度写进日志 |

「单次增加」会记住（存在 `settings.txt`），时间暂停默认是关的。

## 它改哪块矿石

按键或点面板时自动找目标，顺序是：

1. 正在工作台（加工台）上的那块矿石；
2. 工作台指针指向的矿石；
3. 如果以上都没有：你身边 12 米内、不在仓库里的最近一块矿石。

面板的目标卡片会显示用的是哪一种。没有做“降低腐化度”：游戏清腐化的接口只清 voxel，比例不降（试过）。

## 为什么有时加不上去 & 拉满怎么到 100%

「+N%」和 F7 用的是游戏自己的「表面腐化」接口（`BP_VoxelWorldCtl_C:ApplyAwarenessSurfaceCorruption`，内部是 `VoxelGCMC:CorruptRandomSurfaceVoxel`）。它只认矿石**朝外那一层**能碰到的 voxel；等外层全腐化了、剩下的都是核里的 voxel，就返回 `Applied=false`，再喂多少次都不涨。实测 `Ore_R4_类玉` 从存档里的 64.4% 一路喂到 **74.75%**（约 911/1219 个 voxel）后，连续 288 次调用全是 `Applied=false`；同局换一块全新 0% 的 `Ore_R5_类玉`（5161 voxel）喂 15 次就到 99.9%，所以不是全局上限，是这块矿石剩下的内核表面腐化够不到。

所以「+N%」加了但没涨到目标时，会先看是不是表面到上限了：连续 8 次（约 2 秒）没涨、还没到目标，就自动改走**内核补腐化**，日志写「表面腐化到上限了（XX%），改走内核补到目标 YY%」，然后只补到你的目标（比如 90%）就停。

只有内核也补不动了（连续 20 轮不涨）才会停，日志写「连续几次没涨，应该到头了；能腐化的部分到头了」，面板目标卡片右侧显示 **「已到腐化上限 XX%」**；换目标矿石或再点一次按钮提示会清掉。正常矿石不会走到这一步（实测 64%→90%、90%→95%、95%→100% 都顺利到达）。

内核阶段在「目标不到 100%」时按还差几个 voxel 限量（`TotalVoxelNum` 能算出来）：差多少只补多少，所以不会冲过目标太远（实测最多超 0.03%～0.1%）；目标就是 100%（「直接拉满 100%」或 +N% 加超 100%）时不受这个限制，照旧每轮补 80 个。

「直接拉满 100%」/ F8 现在走**内核补腐化**，用的函数是 `VoxelGCMC:SpawnCorruption(VoxelWorld, OutputData, SpawnConfig)`：

- 每次调用换一个 `RandomStream.Seed`，`SpawnNum=80`、`MaxAttempts=4000`；
- 先 `bAllowNearAir=false`（只随机补内部），连续几轮补不动了就切 `bAllowNearAir=true`（连靠近表面的位置一起补）；
- 每轮等 250ms，重算 `OutputData.CorruptedRatio`，到 `0.995`（面板四舍五入显示 100%）或连续 20 轮不涨就停。
- 从 0% 直接拉满也走这条路；面板上能看到腐化率一格格涨上去。

查过但没采用的路子（2026-12-23 下午，在 `Ore_R4_类玉` 卡 74.75% 的状态下试的）：

- `BP_CorruptionCtl_C:SpreadExistingSourcesForCycles(n)`、`SpreadCorruption_BP(n)`、`SpreadCorruptionForMother_BP(n)`：返回 `ok=true` 但耗时 0.000s、比例不动。原因是这个矿石的 `OutputData.NextActiveCorruptionPoints / NewCorruptedLocations / CorruptionSpawnLocations` 长度都是 0，没有可扩散的 active source。
- 直接调 `VoxelGCMC:SpreadCorruption`（自己拼 `CorruptionSpreadConfig` 和 `LatentInfo`）：**会把游戏主线程卡死**（15:52 测试时冻结，只能杀进程）。原因是这个函数带 LatentInfo / 多线程参数，从 Lua 直接调参数不对，不再尝试。
- `VoxelGCMC:CorruptSurfaceVoxelFacingLocation` 从内部点指定：能补一点内核（74.75% → 79.4%），但很慢（4000 次调用才 +4.7%），而且同一帧连着调 200 次会把游戏卡死（15:49 测试时冻结），不用于正式功能。
- `CorruptAllMineralVoxels` 之前就会让游戏崩溃，继续不碰。

内核补腐化实测（`Ore_R4_类玉`，64.4% 起）：24 秒到 99.5%（显示 100%），日志依次有「开始补内核（当前 64%）」→「内部补不动了，改为连靠近表面的位置一起补」→「完成 Ore_R4_类玉：腐化度 64% -> 100%（内核补腐化，到达目标）」。游戏全程没有崩溃或卡顿。

## 时间暂停是怎么做的

查了游戏的时间系统：时钟不是靠帧间隔（TimeDilation）自己走的，而是存在 `BP_TimeSubsystem_C` 里（`CurrentTime`，单位分钟），全部由 `TimeSubsystem:ProceedTime / ProceedTimeSafe` 推进。站着不动的时候时钟本来就是不动的（实测 4 秒内 1326.92 分钟没变）。

所以没有用「把 TimeDilation 设成 0」：那样会把整个游戏世界冻住（工具动画、物理、加工本身全停），而且拦不住直接调用的时间推进。

现在的做法：

- 用 UE4SS 的 `RegisterHook` 挂在 `TimeSubsystem:ProceedTime` 和 `ProceedTimeSafe` 上；**时间暂停**开着时，把推进量一律改成 0（面板「已拦截」次数 +1），不管这次推进是不是由操作工具触发的，时钟都完全不动。
- 没有自动放行：不挂工具相关的钩子，也没有「大额推进直接放行」的例外。要时间继续走，就手动把面板上的开关关掉。
- **注意**：时间锁着跨过夜晚，游戏会卡住、不再产生新的客人——晚上记得先恢复时间。重启游戏后时间 / 腐化的锁定不保留，要重新开一次。

日志在 `Scripts\corruption_log.txt`，开/关各记一行：

```
[12:51:52] [时间暂停] 开：时间完全冻结（操作工具也不放行），关掉开关才恢复
[12:51:55] [时间暂停] 关：恢复正常时间流动
```

## 锁定 / 调整觉识是怎么做的

觉识存在角色子系统 `BP_CharacterSubsystem_C`（运行时实例，不是 `Default__`）里：

- `Awareness`：原始数值；**它不是百分比**——读档后 raw 192.919 实际是 **82.5%**（`GetAwarenessPercent()` 返回 0.825322，100% 对应 raw 233.75；主菜单空状态时 100% 对应 raw 100）。面板显示 / 设定一律用 `GetAwarenessPercent()` / `SetAwarenessRatio()` 的百分比口径（0～100）。`ModifyAwareness(delta, …)` 的 delta 是 raw 点数（-10 就是 raw 减 10）。
- `InHighAwareness / InMaxAwarenessState`：阈值状态（布尔）——百分比 > 50% 时 `InHigh=true`，到 100% 时 `InMax=true`（实测 50%→false、75%→true、100%→true）；`AppliedAwarenessPowerFactor` 是跟着属性修正的系数。
- 改觉识的入口：`ModifyAwareness` / `ModifyAwareness_Percent` / `SetAwarenessRatio(比例)`（比例 0～1，例如 0.5 → 50%，内部按 raw/百分比换算）。`SetAwarenessRatio` 走游戏自己的逻辑，会顺带更新上面两个阈值状态和 Factor。

做法：

- **调**：面板「目标觉识」滑块（0%～100%，默认 50%）+ 主按钮「觉识设为 N%」（命令 `aware_set`）+ 次按钮「直接拉满 100%」（`aware_set 100`）。`aware_set` 走 `SetAwarenessRatio(目标/100)`。
  - 坑 1：`InMaxAwarenessState = true`（100% 满觉识）时游戏会挡住 `SetAwarenessRatio / ModifyAwareness` 的修改（返回 ok 但值原样不动，实测 100% 降到 0 / 30 都原地不动）。所以调之前若它是 true，先把它清成 false，再调 `SetAwarenessRatio`，状态会被重新算对（实测 100% → 30% 成功）。
  - 坑 2：直接写 `o.Awareness` 能改值，但不会更新阈值状态 / Factor（游戏也不会自己修，2 秒后仍不一致），只当 `SetAwarenessRatio` 没到位时的兜底（按 raw/百分比比例推算目标 raw 写入，再手动设 InHigh/InMax 并 `RefreshAwarenessPowerPenalty()`）。
- **锁**：用 `RegisterHook` 挂在 `ModifyAwareness`、`ModifyAwareness_Percent`、`SetAwarenessRatio` 上（函数**执行完**回调），锁着时把 `Awareness` 写回锁定 raw；两个阈值状态被动了也拉回锁定时的快照，并调一次 `RefreshAwarenessPowerPenalty()` 让属性修正跟着回去。主轮询每轮再看一眼，别的路径（读档、脚本直接赋值…）改了也写回。锁着就是钉死。
- **锁定中调整**：`aware_set` 先把「锁着」临时关掉（应用期间不拦写回），调完把锁定 raw / 百分比 / 阈值快照换成新值再锁上——调到哪，钉住值就跟着改成哪（实测锁在 30% → `aware_set 60` → 钉在 60%，再被改就写回 60%）。
- 解锁只把开关状态清掉，之后觉识照常增减。
- 注意：蓝图函数的钩子回调里**不能碰 `Context` 参数**——实测 `Context:get()` 会让游戏直接崩（`UE4SS.dll + 0x2DB871`，见 v10 实测），所以实例是在轮询里用 `FindObjects` 找好后在闭包里用，回调里只看预先找好的实例。

日志（`Scripts\corruption_log.txt`）：

```
[01:24:19] [觉识] 觉识钩子已就绪（锁定觉识可用）
[01:40:22] [觉识] 调到 50.0%：觉识 82.5% -> 50.0%
[01:40:25] [觉识] 调到 30.0%：觉识 100.0% -> 30.0%
[01:40:26] [觉识] 锁定：钉在当前 30.0%（觉识从此不涨也不掉）
[01:40:27] [觉识] 锁住：把觉识 35.00% 写回 30.00%（ModifyAwareness，第 1 次）
[01:40:28] [觉识] 调到 60.0%：觉识 30.0% -> 60.0%，锁定值跟着改成 60.0%
[01:40:29] [觉识] 锁住：把觉识 65.00% 写回 60.00%（ModifyAwareness，第 3 次）
[01:40:46] [觉识] 解锁：觉识恢复正常变化
```

（v10 旧日志里的 192.92% 是当时把 raw 当百分比显示的口径，v12 已改成真实百分比 82.5%。）

## 代码结构（以后加功能看这里）

### 面板 `panel/`（Python，纯标准库）

```
panel/
  trainer.py        窗口本体：标题栏、焦点/热键轮询、按卡片顺序排版、事件分发、底部栏；
                    后台逻辑：is_game_foreground() 判断游戏是不是当前在用的窗口，
                    tick() 里切到别的窗口就 withdraw、切回来再贴回游戏窗口；
                    bg_show 是「别的窗口在前台 / 还没开游戏时临时浮出」，
                    _give_focus_back() 鼠标移出面板时把焦点还给原来那个程序；
                    in_bg_mode() / _show_bg()：后台呼出时设 NOACTIVATE，不抢焦点，focus_poll 也不抢；
                    启动时 bg_show=True：游戏没开 / 不在前台时双击也能直接看到面板；
                    单实例：claim_single_instance() 命名互斥量（Local\AbyssalLapidaryTrainerPanel），
                    已有实例时新进程在 %TEMP%\abyssal_trainer_panel.show 留旗子后退出，
                    已有面板在 hotkey_poll() 的 poll_show_request() 看到旗子就浮出来
  theme.py          颜色 / 尺寸 / 字体，以及 card、card_header、slider、toggle 这些绘制原语
  modlink.py        和 Mod 交换文件：读 ui_state.txt（状态）、读 ui_gem.txt（宝石属性）、写 ui_cmd.txt
  winapi.py         找游戏窗口、算客户区位置、切前台、光标热键、set_noactivate（WS_EX_NOACTIVATE 开关）
  sections/
    base.py         Section 基类（height / on_init / snapshot / draw）
    gems.py         「宝石属性」卡片：读 ui_gem.txt，列当前目标的全部属性（只读展示）
    target.py       目标卡片：当前矿石 + 腐化度 + 进度条
    corruption.py   「腐化」卡片
    time.py         「时间」卡片（时间暂停）
    aware.py        「觉识」卡片：读 ui_state.txt 的 aware_* 字段；锁定觉识开关 + 目标觉识滑块 + 设为/拉满（紧挨时间）
    __init__.py     注册表：build_sections() 里按逻辑排（先看的信息 → 操作 → 锁定/冻结类），顺序 = 从上到下
```

面板高度是按卡片高度自动算的（`trainer.py` 的 `_calc_height`），加卡片不用手动改高度。

### Mod `Scripts/`（Lua，由 `main.lua` 用 loadfile 逐个加载）

```
Scripts/
  main.lua    入口：建共享表 AC，按顺序加载下面模块，跑 120ms 一轮的主轮询
  core.lua    日志、取值/格式化、settings 存取、时间子系统访问（get_ts / clock_info）
  ore.lua     矿石：找目标、加腐化；注册面板命令 corrupt_step / corrupt_full / set_step / test_tool / refresh，以及 F7/F8/F9
  pause.lua   时间暂停：挂 ProceedTime / ProceedTimeSafe 钩子；注册面板命令 pause / test_time
  gems.lua    宝石属性：只读地把当前目标属性写到 ui_gem.txt（每 5 个主轮询 ≈ 0.6 秒一次）；注册面板命令 refresh_gem
  awareness.lua 锁定 / 调整觉识：挂钩子 + 轮询写回；aware_set 走 SetAwarenessRatio 调到目标百分比（满觉识挡住时先清 InMax 标志）；注册面板命令 aware_lock / aware_set / test_aware / test_aware_set
  panel.lua   写 ui_state.txt、读 ui_cmd.txt 并按名字分发给 AC.commands[命令名]
```

模块之间只通过共享表 `AC` 打交道：`AC.log / AC.fmt / AC.get / AC.clock_info`、状态字段 `AC.step / AC.paused / AC.busy / AC.snap / AC.blocked_count …`。新模块用 `AC.commands["命令名"] = function(arg) … end` 接面板指令，用 `AC.poll_fns[#AC.poll_fns+1] = function(tick) … end` 加定时逻辑。

### 加一个新功能要动哪里

举例：加一个「采集」分类，做一个「一键采集附近矿石」开关。

1. **Lua**：新建 `Scripts/gather.lua`，开头 `local AC = ...`，写功能逻辑；接开关就用 `AC.commands["gather_toggle"] = function(arg) … end`。
2. **入口**：在 `Scripts/main.lua` 的 `MODULES = { "ore", "pause", "gems", "awareness", "panel" }` 里加 `"gather"`。
3. **面板**：新建 `panel/sections/gather.py`，继承 `Section`，设 `key="gather"`、`title="采集"`、`height()`，在 `draw()` 里画控件并用 `self.app.add_hit(..., on_down=...)` 登记点击，点击里调 `self.app.send("gather_toggle", "1")`。
4. **注册**：在 `panel/sections/__init__.py` 的 `build_sections` 列表里，按逻辑插到该去的位置（先看的信息 → 再改的操作 → 后锁的冻结类；同类挨着），别直接追加到末尾。
5. 如果开关状态需要从 Mod 回传：Lua 的 `panel.lua` 的 `write_state` 写出对应的行，`modlink.py` 的 `read_state` 增加对应字段。

改完把 `Scripts` 下有改动的文件同步复制到游戏目录的 `GCMC\Binaries\Win64\ue4ss\Mods\AbyssalCorruption\Scripts\`。

## 实测记录（2026-12-23）

> 这一节是开发时的测试流水，里面提到的 `_tools\...`（测试脚本、截图、存档备份）是当时的本地文件，没有放进仓库。

**v13（双击启动就能看到面板 + 单实例，12-24 17:10 实测）**

- 起因：连点了 3 次启动快捷方式没看到面板——旧逻辑里游戏不在前台时启动面板保持隐藏、要按 Insert 才出来，于是只攒了 3 个隐藏进程（22912 / 25468 / 5348，已清掉）。
- 改：`panel/trainer.py`：① 启动时 `bg_show=True`——游戏没开 / 不在前台时双击就把面板浮出来（NOACTIVATE 小工具条，不抢焦点）；游戏在前台时 tick 第一帧照旧切回正常贴靠。② 单实例：`claim_single_instance()`（`kernel32.CreateMutexW("Local\AbyssalLapidaryTrainerPanel")`，`ERROR_ALREADY_EXISTS=183`）——已有实例就在 `%TEMP%\abyssal_trainer_panel.show` 留旗子、新进程退出；已有面板在 `hotkey_poll()` 的 `poll_show_request()` 看到旗子就把自己叫出来（游戏前台 → `visible=True`；否则 `bg_show=True`）。③ `main()` 先 claim 再建 Trainer；顶部说明更新。桌面快捷方式同步重建（target 仍是 `启动面板.bat`）。Lua 一行没动（工作区与游戏目录 7 个 lua md5 仍全一致：awareness 86c75dcf / core 8ed804f4 / gems cdc3b243 / main db0b41e3 / ore 1181d855 / panel bda2ed75 / pause 38a34d9c）。
- 实测（真快捷方式 `ShellExecuteW` 打开，游戏没开）：① 第一次双击 → `trainer.py` 进程 1 个，顶层窗口「地渊珠宝匠训练家」可见，截图看到面板浮在 (240,160)、448x976 完整（宝石属性未连接提示 / 目标 / 腐化 / 时间 / 觉识滑块都在），前台一直停在别的窗口（不抢焦点）。② 再双击 2 次 → 仍只有那 1 个进程（新进程写旗子即退，旗子被原实例消费）。③ 后台浮出态直接点「退出」命中区 (656,1118) → 进程退出、窗口消失。④ 用 `make_lnk` 重建快捷方式后再双击 → 仍 1 个可见窗口，再点「退出」正常退出；`%TEMP%\abyssal_trainer_panel.show` 无残留。⑤ 离线回归：`_tools\test_layout.py`（H=976、顺序、命中、指令写出）、`_tools\test_aware.py`（解析 + 5 张渲染图）全过。
- 收尾：测试面板已关、无隐藏实例残留；没开游戏，游戏目录运行时文件 `ui_state.txt / ui_cmd.txt / ui_gem.txt` 仍为空；存档未动（`珠宝匠1` 仍 01:09:48、AUTOSAVE 00:53:10、DAILYSAVE 23:03:58）；`mods.txt` 仍只 `AbyssalCorruption : 1`。桌面快捷方式 17:10:09 重建。

**v12（觉识可调 + 锁定跟着调到的值走，12-24 01:40 实测）**

- 补一条需求：觉识不只要能锁，还要能像腐化那样调——设想要的值（拖滑块，把觉识调到 50% 再设定），锁着时钉住的也是她调的那个值，不是只能钉当前值。
- 先探测（临时 Mod `AwareProbe`，日志 `_tools\probe_out\awareprobe6~9.txt`，测完已删、`mods.txt` 恢复只剩 `AbyssalCorruption : 1`）：
  - `awareprobe6`（主菜单，raw 上限 100 的空状态）：`SetAwarenessRatio(0.5)`→50、`0.75`→75、`1.0`→100（InHigh=true、InMax=true、Factor 0.6），但到 100%（InMax=true）后再 `SetAwarenessRatio(0.0 / 0.30)` 都原地不动；直接写 `Awareness=80` 后 InHigh/InMax/Factor 仍是旧值，2 秒后游戏也没自己修。
  - `awareprobe7`：非 Max 时 `SetAwarenessRatio` 可升可降（80→50→0 都行）；`ModifyAwareness(-10)` 是 raw 直接减 10（75→65）；`ModifyAwareness_Percent(-0.2)` 是百分比点数（65→45）；`RefreshAwarenessPowerPenalty()` 会按当前字段重算 Factor（80/旧 flag=false→0.68；30→0；75+InHigh→0.7）。
  - `awareprobe8`（读档后真实状态）：**基线 raw 192.919 实际 pct=0.825322（82.5%），100% 对应 raw 233.75**（不是 100）——`SetAwarenessRatio(0.5)` 直接把它调到 raw 116.875（50%）；`ModifyAwareness(50-cur)` 精确到 raw 50；`SetAwarenessRatio(1.0)` 到 raw 233.75 进 Max 后 `ModifyAwareness(-25 / -1000 / +1000)` 全被挡住原地不动；`IsInSevereAwareness()` 在 82.5% 时 true、63% 时 false。
  - `awareprobe9`：InMax=true 时**先把 `InMaxAwarenessState` 清成 false**，再 `SetAwarenessRatio(0.5)` 就从 100→50 成功（状态也被游戏算对：InHigh=false、Factor 0），或 `ModifyAwareness(-25)` 75 成功。
- 改动：`Scripts/awareness.lua`（重写：新增百分比口径 `percent_of()`（GetAwarenessPercent×100）与 `AC.aware_pct / AC.aware_lock_pct`；`apply_target()` 走 `SetAwarenessRatio(目标/100)`，InMax 挡路先清标志，没到位时按 raw/pct 比例推算 raw 直接写 + 手动设阈值 + Refresh 兜底；新命令 `aware_set`（0～100）：解锁时调到目标百分比；锁定中先临时放开写回、调完把锁定 raw/百分比/阈值快照换成新值再锁上；`enforce` 日志改百分比；锁定/轮询都维护 pct）；`Scripts/panel.lua`（ui_state 增写 `aware_pct / aware_lock_pct`，保留 raw 的 `aware_value / aware_lock_val`）；`panel/modlink.py`（`read_state` 读这两个新字段，旧状态文件默认 -1 不炸）；`panel/sections/aware.py`（「觉识」卡片从 94 加高到 182：开关行下加「目标觉识」滑块（0%～100%，默认 50%）+ 「觉识设为 N%」蓝色主按钮 + 「直接拉满 100%」次按钮，交互/配色/闪动跟「腐化」卡片一套；显示改用 aware_pct / aware_lock_pct）；`Scripts/main.lua`、`panel/trainer.py`、`panel/sections/__init__.py` 注释；`README.md`。备份：改前游戏目录 lua 在 `_tools\backup_scripts_0138`（旧 `awareness.lua` 2569d51d、`panel.lua` 0ebc31a9）。
- 离线（`_tools\test_aware.py` 扩展 + `_tools\test_layout.py` 更新）：解析（新字段 / 旧文件无 aware_* / v10 旧格式无 pct 两行）全过；交互断言：滑块 96→0%、201→50%、306→100%、中点 26% 都映射对；`act_set` 发 `aware_set 26`、`act_full` 发 `aware_set 100`、`toggle` 发 `aware_lock 1/0`、未连接不发；快照含目标值；渲染 5 张图 `aware_render_{unlocked,locked,locked_adjusted,loading,offline}.png`。布局：`H = 976`，顺序不变 `['gem','target','corrupt','time','aware']`，区间 觉识 746..928（h=182），点 `a_toggle`/`a_b1`/`a_b2` 命中都在觉识卡内，分别写出 `cmd=aware_lock arg=0`、`cmd=aware_set arg=50`、`cmd=aware_set arg=100`；整张 `_tools\panel_order.png`（448x976）核对通过。
- 真游戏实时（01:39 读档，第 48 天 12:15，`ui_state.txt` 基线 `aware_value=192.919 aware_pct=82.532 aware_lock_pct=-1.000 aware_hooks=1`）：
  - 解锁调：`aware_set 50` → raw 116.875 / pct 50.000；`aware_set 75` → 175.312 / 75.000；`aware_set 100` → 233.750 / 100.000；再从 100% `aware_set 30`（清 InMax 后调）→ 70.125 / 30.000；日志「调到 50.0%：觉识 82.5% -> 50.0%」「100.0% -> 30.0%」等；
  - 锁 30%：`aware_lock 1` → `locked=1 lock_raw=70.125 lock_pct=30.000 blocks=0`；`test_aware 0.05`（游戏内部先到 35.00%）被钩子写回 30.00%，blocks=1，日志「锁住：把觉识 35.00% 写回 30.00%（ModifyAwareness，第 1 次）」；`test_aware_set 20`（raw 20 = 8.56%）被轮询写回 30.00%，blocks=2；
  - 锁定中调：`aware_set 60` → `raw=140.250 pct=60.000 locked=1 lock_pct=60.000 blocks=2`，日志「调到 60.0%：觉识 30.0% -> 60.0%，锁定值跟着改成 60.0%」；再 `test_aware 0.05`（到 65.00%）被写回 60.00%，blocks=3（钉住的是调到的 60%，不是旧值 30%）；
  - 实时截图 `_tools\panel_aware_live.png`（真 `Trainer`，448x976，锁在 60% 时）：觉识卡「当前觉识 60.0% 金色 / 锁定觉识 已钉在 60.0%，拦下 3 次 / 开关开 / 目标觉识 50% 滑块 / 觉识设为 50% / 直接拉满 100%」，上面四张卡片不变；
  - 收尾：`aware_lock 0` 解锁、`aware_set 82.5322` 恢复原值 → raw 192.919 / pct 82.532（与基线一致）；日志「解锁：觉识恢复正常变化」「调到 82.5%：觉识 60.0% -> 82.5%」；
  - 存档未动：`珠宝匠1` 仍 01:09:47/48、AUTOSAVE1/2/3 00:53:10、DAILYSAVE 23:03:58；测试游戏已关，运行时 `ui_state.txt / ui_cmd.txt / ui_gem.txt` 已清；`Mods\AwareProbe` 已删、`mods.txt` 只有 `AbyssalCorruption : 1`。工作区与游戏目录 7 个 lua 一致：`awareness.lua` = 86c75dcf4244d11e7d1a4f6bc0029483、`panel.lua` = bda2ed75a76096ba42bb46faa53e82ea、`main.lua` = db0b41e39f275fe19df8c4f660471a72（只改注释），其余未动（core 8ed804f4 / ore 1181d855 / pause 38a34d9c / gems cdc3b243）。
- 口径修正：v10 把原始 `Awareness` 当百分比显示（读档后显示成 192.9%，实际是 82.5%）；v12 起面板「当前觉识 / 已钉在 X%」和「目标觉识」滑块的 0%～100% 都是 `GetAwarenessPercent()` 口径。
- 局限：「自然跑图/挖矿让觉识上涨时被钉住」仍没在真实涨的过程中看（挂机时觉识本来不变）；涨觉识的入口和直接写值都验过会被写回。等你开着面板去干活时看。

**v11（卡片按逻辑重排，12-24 01:31 实测）**

- 两条面板意见：① 锁定觉识紧挨着锁时间（锁定/冻结类放一块儿）；② 宝石属性卡片放面板最上面，其他功能都放下面，总原则「从上到下按逻辑排（哪个先看、同类的挨着），不是哪个先做哪个就放最上面」。
- 改动（**只改面板，Lua 一行没动**）：`panel/sections/__init__.py` 的 `build_sections()` 顺序从 `target → corrupt → gem → time → aware` 改成 **`gem → target → corrupt → time → aware`**，并在文件头把排序原则写成规矩（先看的信息：宝石属性 → 目标；再改的操作：腐化；后锁的冻结类：时间 → 觉识；新卡片按类别插到该去的位置，别直接 append）；`panel/trainer.py` 顶部注释的顺序同步更新；`README.md`（卡片表顺序、代码结构列表、「加新功能」第 4 步注册按逻辑插位、功能说明、本记录）。觉识原本就在时间正下方，重排后仍是紧挨（`time` 下一个就是 `aware`）。
- 验证（`_tools\test_layout.py`，真 `Trainer` + 临时状态文件，不启动游戏；数据沿用之前读档采到的真实字段：类玉矿石 R4 / 797 / 1219 / 64.4% / 觉识锁在 12.3%）：`H = 888`（不变），顺序 `['gem','target','corrupt','time','aware']`；区间：宝石属性 y 58..334（紧贴标题栏下面，最上面）、目标 346..430、腐化 442..580、时间 592..734、觉识 746..840，逐张相接不重叠、高度和 888 对得上；点「时间暂停」开关的命中区在时间卡内 (y 636..694) → 写出 `id=11 cmd=pause arg=1`，点「锁定觉识」开关的命中区在觉识卡内 (y 786..826) → 写出 `id=12 cmd=aware_lock arg=0`；整张截图 `_tools\panel_order.png`（448x888）核对：最上面是「宝石属性」（类玉矿石 R4 / 797 / 卓越（未检测）/ 1219 / 64.4% / 0.2427 / 过大 / RedJadeite·优良），下面依次是目标（类玉 64%+进度条）、腐化、时间（时间暂停关 / 第48天 12:15）、觉识（当前觉识 12.3% 金色 / 锁定觉识 开 / 已钉在 12.3%，拦下 1 次）。回归：`_tools\test_aware.py`（解析 + 4 张渲染图）、`_tools\test_gems.py`（解析 + 4 张渲染图）照旧全过。
- 没启动游戏做实时测试（这次只动面板排版、状态文件格式没变、Lua 未改，离线已用真面板把顺序、点击命中、指令写出都验过）；存档未动：`珠宝匠1` 仍 01:09:47/48（她 01:09 自己存的）、AUTOSAVE1/2/3 00:53:10、DAILYSAVE 23:03:58；游戏没开，运行时文件 `ui_state.txt / ui_cmd.txt / ui_gem.txt` 仍是清空状态，测试脚本只写自己的临时目录。工作区与游戏目录 7 个 lua 仍一致（未改）。

**v10（锁定觉识，12-24 01:2x 实测）**

- 新增：`Scripts/awareness.lua`（锁定觉识：挂 `BP_CharacterSubsystem_C` 的 `ModifyAwareness / ModifyAwareness_Percent / SetAwarenessRatio` 钩子 + 轮询写回；开关 `aware_lock`，排查用 `test_aware / test_aware_set`）、`panel/sections/aware.py`（「觉识」卡片，放在「时间」下面，面板高 888 = 原 782 + 94）；改 `Scripts/main.lua`（`MODULES` 加 `"awareness"`）、`Scripts/panel.lua`（`ui_state.txt` 增写 `aware_locked / aware_value / aware_lock_val / aware_blocks / aware_hooks`）、`panel/modlink.py`（`read_state` 加这 5 个字段，旧 `ui_state.txt` 没有这些行时用默认值不炸）、`panel/sections/__init__.py`（注册卡片）、`panel/trainer.py`（顶部注释）、`README.md`。备份：改前游戏目录 lua 在 `_tools\backup_scripts_0125`。测试脚本：`_tools\test_aware.py`（离线解析 + 4 张真 Tk 渲染截图 `aware_render_{unlocked,locked,loading,offline}.png`）、`_tools\test_aware_live.py`（实时截面板）。
- 探测结论（临时 Mod `AwareProbe`，测完已删、`mods.txt` 已恢复只剩 `AbyssalCorruption : 1`，日志在 `_tools\probe_out\awareprobe*.txt`）：觉识唯一来源是 `BP_CharacterSubsystem_C.Awareness`（0～100，实测 192.919）；`GetAwarenessPercent()` = 值/100；`ModifyAwareness_Percent(pct, FName, false, false)` 一次可把觉识从 0 加到 100（执行中内部会多次回调 `ModifyAwareness`，一帧约 4 次）；`SetAwarenessRatio(0.05)` 使 Awareness=5 且 `AppliedAwarenessPowerFactor` 被改成 0。
- 钩子验证（`awareprobe5`）：锁着时 `SetAwarenessRatio(0.05)` 被写回（was 5 → 5 被拦、后又 was 192.919）；`ModifyAwareness_Percent(0.05)` 被写回（was 10.6562，hits=3）；解锁后 `ModifyAwareness_Percent(0.05)` 正常 0 → 11.6875；最终恢复 Awareness=0。
- 正式模块实时测试（读档后游戏时间 735=12:15 第 48 天，`ui_state.txt`：`aware_locked=0 aware_value=192.919 aware_lock_val=0.000 aware_blocks=0 aware_hooks=1`，日志「觉识钩子已就绪」）：
  - 锁开：`locked=1 val=192.919 lock_val=192.919 blocks=0`；发 `test_aware 0.05`（内部 192.92 → 204.61）被钩子写回 192.92，`blocks=1`，日志「锁住：把觉识 204.61% 写回 192.92%（ModifyAwareness，第 1 次）」；
  - 锁定中 `test_aware_set 20` → 显示 20.00 一瞬后被轮询写回 192.92，`blocks=2`（日志「（轮询，第 2 次）」）；
  - 解锁后 `test_aware_set 12.3` → 12.30 保持；`test_aware 0.05` → 23.99（+11.69）；再写回 192.919 恢复；
  - 第二次：设 12.3 → 锁定 → `test_aware 0.05` 被拦（`locked=1 val=12.300 lock_val=12.300 blocks=1`，日志「把觉识 23.99% 写回 12.30%（ModifyAwareness，第 1 次）」），以此状态用真 `Trainer` 截整张面板（`_tools\panel_aware_live.png`，448x888）：觉识卡片「当前觉识 12.3% / 锁定觉识 / 已钉在 12.3%，拦下 1 次 / 开关开（蓝色）」，上面四张卡片布局不变、完整显示；
  - 收尾：`aware_lock 0` 解锁、`test_aware_set 192.919` 恢复原值（`aware_locked=0 aware_value=192.919`），关游戏，清 `ui_state.txt / ui_cmd.txt / ui_gem.txt`。
- 局限：角色挂机时觉识本来就不变（实测 192.919 持续 8 秒+ 不动），所以「自然跑图/挖矿让觉识上涨时被钉住」没在真实涨的过程中看过——涨觉识的入口（上面三个函数与直接赋值）都验证会被写回，等你开着面板在游戏里干活时看数值是否钉住。
- 探测期间两次崩溃（**都是临时 Mod `AwareProbe` 在蓝图函数钩子回调里调 `Context:get()` 引起的，不是正式功能**）：一次 `AwareProbe` 首版（dmp 未留）；一次 01:16:52 `UE4SS.dll + 0x2DB871` 读 0x70 访问冲突，dmp `crash_2026_12_24_01_16_52.1954775.dmp` 已挪到 `_tools\crash_dumps`。修复：回调里不碰 `Context`、只操作闭包里预先 `FindObjects` 找好的实例，probe4 重跑和 probe5 均正常；正式 `awareness.lua` 就是这个写法。`Mods\AwareProbe` 已删、`mods.txt` 恢复为只有 `AbyssalCorruption : 1`。
- 存档：`珠宝匠1` 仍是 01:09:48（她 01:09 自己存的）、AUTOSAVE1/2/3 00:53:10、DAILYSAVE 23:03:58，本轮测试全程未变（只改内存，没存档）。工作区与游戏目录 7 个 lua 校验一致：`awareness.lua` = `2569d51d5afd0e1654b32a1c66310698`、`main.lua` = `562dbdb4cc74118b95e718fc49d9c4cb`、`panel.lua` = `0ebc31a930bbf923b4ce8307bfb2a295`，其余 4 个未变（`core` 8ed804f4、`ore` 1181d855、`pause` 38a34d9c、`gems` cdc3b243）。

**v9（宝石属性卡片，19:30 实测）**

- 新增：`Scripts/gems.lua`（只读取值写 `ui_gem.txt`）、`panel/sections/gems.py`（「宝石属性」卡片，放在「腐化」和「时间」之间）、`panel/modlink.py` 的 `read_gem()`、`main.lua` 的 `MODULES` 加 `"gems"`、README。面板高度自动变 782（原 494）。备份：`_tools\backup_scripts_2015`（改前游戏目录）、`_tools\crash_dumps`（下面两次探测崩溃的 dmp）。
- 离线（`_tools\test_gems.py`）：解析测试全过（正常样本 / 全满样本 / found=0 / 文件缺失 / 写到一半没有 `end=1` / 数值为空 / minerals 为空）；用真 Tk 渲染了四张卡片截图（正常、多矿物换行截断、无目标、未连接）核对排版。
- 真游戏（19:30 读档 `Ore_R4_类玉`，`ui_gem.txt` 实际内容）：`类玉矿石 R4`、cost=797、pervoxel=0.257682、quality=4 卓越、qdet=0、inspected=0、purity=1.0、total=1219、corrupt=0.644009、activity=0.242727、impurity/aspect/convexity=0、facet=0、toobig=1、minerals=`RedJadeite:3:0`——和之前探测读到的原始字段逐项一致。日志无报错、无新崩溃、无新 dmp；存档 `珠宝匠1` 仍 00:36 未动（AUTOSAVE1 仍 18:59）。
- 面板实时截图（`_tools\panel_gem_live.png`，`_tools\test_gems_live.py` 用真 `Trainer` + 后台不抢焦点模式读游戏里正在写的 `ui_gem.txt`）：目标卡 64%、宝石属性卡片显示 类玉矿石 R4 / Ore_R4_类玉 / **797** / 0.2577 / 卓越（未检测） / 100.0% / 1219 / 64.4% / 0.2427 / 0.0% / 0.00 / 0.000 / 过大 / 未检视 / 否 / 否 / RedJadeite·优良，时间卡片正常，整张 448x782 完整显示。注：测试时她正在玩别的游戏（管理员权限），普通权限脚本没法模拟 Insert/F1 也没法把地渊切到前台（会被系统拦），所以实时截图改用面板现成的「后台临时呼出（NOACTIVATE）」方式，前台没被动过。
- 探测期间两次崩溃（**都是临时探测 Mod `GemProbe` 引起的，不是正式功能，测完已删**）：19:19:17 `GemProbe` 构造越界参数调函数 → `UE4SS.dll + 0x2BE607` 访问冲突（dmp `crash_2026_12_23_19_19_17`）；19:25:55 `GetPurity()` 之后在 Lua 里调 `GetOreValue(nil,false,11 个输出表)` → 进程直接消失（Windows 事件日志 GCMC 错误偏移 0xca6ad5）。结论：带输出参数的矿石函数从 Lua 调不稳定，正式 `gems.lua` 不调它们；`Mods\GemProbe` 已删、`mods.txt` 恢复为只有 `AbyssalCorruption : 1`，两个 dmp 挪到 `_tools\crash_dumps`；存档自始至终没动。
- 收尾：测试游戏已关、调试用面板进程已杀，运行时文件 `ui_state.txt / ui_gem.txt / ui_cmd.txt` 已清，面板用新代码重启隐藏待命。工作区与游戏目录 6 个 lua 校验一致（`gems.lua` = `cdc3b243433dcf0dbfe0038a66ebfed3`，`main.lua` = `5fe1da02fe642639a67475634d639041`）。

**v8（+N% 超过表面上限自动补内核，能停在 90% 这类目标，19:00 实测）**

- **只改了 `Scripts/ore.lua`**，面板 / 其它脚本没动；测试前备份源码 `_tools\backup_scripts_1900`、存档 `_tools\save_backup\before_target_1900`（珠宝匠1 / AUTOSAVE1 / DAILYSAVE1）。
- 做法：「+N%」表面阶段连续 8 次（约 2 秒）没涨、还没到目标 → 不改判「到头了」，而是记日志「表面腐化到上限了（XX%），改走内核补到目标 YY%」并转内核阶段，目标 = 当前 + N%（封顶 99.5%）。内核阶段在目标不到 100% 时按 `ceil((目标-当前)*总voxel数)` 限制本轮 `SpawnNum`（最多 80），差几个补几个；目标到 100% 时既不限量也不受贪心限制（见下面「修的问题」）。
- `Ore_R4_类玉`（存档 64.4%）设单次增加 25.6% 点「腐化 +25.6%」：表面 53 秒喂 192 次到 74.75% → 自动转内核 → 13 秒补到 **0.9007（面板显示 90%）**，note 为空，全程 67 秒；日志三段齐全：「表面腐化到上限了（75%），改走内核补到目标 90%」→「内部补不动了，改为连靠近表面的位置一起补」→「完成 Ore_R4_类玉：腐化度 64% -> 90%（喂了 192 次表面，表面到上限后补内核，到达目标）」。
- 同一颗接着测：单次增加 5% → 32 秒到 **0.9510（95%）**；再点「直接拉满 100%」→ 12 秒到 **0.9957（100%）**。三次 `note` 都为空，无崩溃、无卡顿、无新 crash dmp。
- 修的问题：第一版给内核阶段也一律按「还差几个 voxel」限量（每轮只补 1～2 个），结果拉满时停在 99.35%～99.37%、连续 20 轮不涨，报了「已到腐化上限 99%」；改成只在目标 < 99.5% 时限量、拉满照旧每轮 80 个后，从 95% 拉满 12 秒到 100%。修复前 64%→90%、90%→95% 正常（超目标 0.03%）。
- 测完把「单次增加」恢复成 10%（`settings.txt` `step=0.1000`）；运行时 `ui_state.txt / ui_cmd.txt` 已清；游戏已关；面板（没改代码）重启隐藏待命。存档 `珠宝匠1` 仍是 00:36:27/28 未动；`AUTOSAVE1` 在 18:59 读档时被游戏自己写过一次（备份在 `before_target_1900`）。最终脚本校验：`ore.lua` = `1181d855b5f3463d5bf64cf7f7929f06`，工作区与游戏目录 5 个 lua 一致。

**v7（后台小工具条：呼出的面板不抢焦点，18:56 实测）**

- **只改了面板两个文件**：`panel/winapi.py` 加 `set_noactivate / is_noactivate`（`WS_EX_NOACTIVATE` 开关，`Get/SetWindowLongPtrW`）；`panel/trainer.py` 加 `in_bg_mode()`——游戏不在前台临时呼出时：显示前设 `WS_EX_NOACTIVATE`（不激活自己），`focus_poll` 不抢焦点，拖动只按屏幕范围；切回游戏贴游戏时再清掉该样式。另修了启动瞬间的两个小问题：Tk 创建窗口可能把前台吸到自己身上 → 记下创建前的前台，初始化完还回去；`_show()` 显示前记下 `prev_fg`，避免刚显示就被误判「游戏不在前台」而缩回去。Lua 一行没动。
- 离线（不启动游戏，用一个普通 Tk 窗口冒充正在玩的别的游戏）：`_tools\test_noact.py` 11 项全过——无游戏启动保持隐藏；Insert 呼出面板后前台仍是该窗口、面板带 `WS_EX_NOACTIVATE`；直接点「腐化 +10%」→ `ui_cmd.txt` 写出 `cmd=corrupt_step`，前台不变；拖标题栏能移动 (240,160)→(190,190)，前台不变；再按 Insert 收起，前台不变。
- 真游戏回归（地渊 1600x900 窗口在 (480,246)，`_tools\test_noact_game.py` + 现场探针）：游戏在前台时面板贴在 (500,266)-(948,760)、样式 0x80088（**无** NOACTIVATE）；点「腐化 +10%」→ 日志「完成 Ore_R6_滤管薄垢：腐化度 0% → 17%」；切到别的程序 → 面板 1.5 秒内隐藏、前台不变；在别的程序前按 Insert → 面板呼出到同一位置、带 NOACTIVATE、前台不变，点按钮写入 `cmd=corrupt_step`，再按 Insert 收起；切回 AzurPromilia 后面板自动隐藏（现场探针也复现）。修完启动补丁后又用现场探针复测：面板启动后直接贴到 (500,266)，样式无 NOACTIVATE，前台一直是 GCMC（启动不再吸走前台）。「鼠标移进面板 → 拿到焦点、移出 → 还给游戏」这两项只在 v6 测过（focus_poll 非后台分支与 v6 相同，v7 未改）；补丁后没再重跑是因为当时桌面窗口被频繁切换，会干扰使用。
- 测试小插曲：18:47–18:52 期间桌面前台频繁切换（Azur / WorkBuddy / QQ），有几项断言因此误判（比如 Insert 全局热键把另一只面板也呼了出来），后来拆成离线（冒充窗口）+ 现场探针分开验证；旧面板 26472 已换成新代码 27468（隐藏待命）。存档始终未动（珠宝匠1 仍 00:36:27/28）。

**v6（后台使用，18:40 实测）**

- 测试前备份存档到 `_tools\save_backup\before_bg_test_1835`；改面板前源码备份在 `_tools\backup_scripts_1835`。**只改了 `panel/trainer.py`，Lua 一行没动**（实测后台/最小化时 Mod 本来就照常跑）。
- 离线状态机测试 `_tools\test_panel_logic.py`（假 winapi，不弹窗）：17 项全过——游戏/别的窗口/面板自己占焦点/游戏最小化时的前后台判定、Insert 在游戏里切 visible、在别的窗口切 bg_show、焦点归还优先给原来那个程序（失效才回退地渊）、拖动夹取范围；另测无游戏时启动面板：窗口保持隐藏（`IsWindowVisible=0`）。
- 真实游戏（AzurPromilia 在前台，地渊窗口在后面 / 最小化，全程 `fg=AzurPromilia`）：
  - 后台（未最小化）：`ui_state.txt` 持续刷新；发 `corrupt_step` 对 `Ore_R6_滤管薄垢` 0% → 17%（1.2 秒，日志「喂了 3 次，到达目标」）。
  - 最小化（iconic=True）：`ui_state.txt` 继续刷新；发 `corrupt_full` 17% → 100%（4.5 秒，日志有「开始补内核」→「改为连靠近表面的位置一起补」→「完成」）；`pause 1` → `paused=1`，`test_time 5` 被拦（时钟 1326.92 不动、blocked=1），`pause 0` 恢复。
- 真实面板（新代码，真实 GCMC 窗口 + AzurPromilia 在前台）：
  - 地渊窗口在前台时面板显示在客户区内 (500,266)-(948,760)（游戏客户区 (480,246,1600,900) 内），焦点在游戏；
  - 切到 AzurPromilia 后 1.5 秒内面板隐藏（`IsWindowVisible(面板窗口)=0`），之后 2 秒前台一直是 AzurPromilia，没被抢；
  - 在别的普通窗口前台时按 Insert：面板呼出到 (500,266)-(948,760)，焦点仍在原窗口；鼠标移进面板 → 面板拿到焦点；鼠标移出 → 焦点还给原窗口（不是地渊）；再按 Insert → 面板收起；
  - 关掉测试窗口后前台自动回到 AzurPromilia。
  - 注：AzurPromilia 是管理员权限运行的，从普通权限脚本模拟按键/切前台会被系统拦住（所以「在 Azur 前台按 Insert」这一项改用普通权限的测试窗口验证，面板读的是全局按键状态，真人按键不受影响）。
- 存档：测试期间 `珠宝匠1` 三个文件仍是 00:36:27/28，`AUTOSAVE1` 仍是 00:33，未变动。测完已关游戏与面板、清运行时文件。
- 顺带发现：旧面板在地渊珠宝匠**没运行时**还会自己留在屏幕上（最顶层占位），这次一并改成没游戏时默认不显示。

**v5（拉满 100% 走内核补腐化，16:13 实测）**

- 测试前已备份存档到 `_tools\save_backup\before_core_1539`（珠宝匠1 / AUTOSAVE1 / DAILYSAVE1）。
- `Ore_R4_类玉`（存档里 64.4%，表面上限 74.75%）：走正式代码路径拉满，64% → 100%（99.5%，内核补腐化）用时 24 秒；16:13:55 切到 nearAir=true，16:14:07 完成。游戏没崩没卡。
- `Ore_R6_滤管薄垢`：先 `+10%` 指令 0% → 17%（1.8 秒，表面腐化，note 为空）；再拉满 17% → 100%（4.8 秒）。
- 最终干净版（删掉诊断模块后）读档冒烟测试：`corrupt_full` 0% → 100% 5.5 秒，日志正常；MD5 与游戏目录一致。
- 诊断期间有两次**测试操作导致游戏卡死**、只能强杀进程（15:49 同帧连调 200 次 `CorruptSurfaceVoxelFacingLocation`；15:52 直接调 `VoxelGCMC:SpreadCorruption`）；生成的 crash dmp 已删掉，**存档文件时间仍是 00:36:28，没动过**。正式 Mod 功能不调用这两个函数，没有卡死或崩溃。
- 测完已关游戏与面板、清掉运行时文件与临时诊断模块。

**v4（腐化率标签 + 上限提示，15:32 实测）**

- 面板目标卡片右上角：`Ore_R6_滤管薄垢　腐化率 17%`，数字左边多了「腐化率」标签（真实游戏连接 + 读状态截图核对）。
- 「去仓库拿 Ore_R4_类玉」这类界面操作没再模拟：用一份假 `ui_state.txt`（`ABYSSAL_MOD_DIR` 指向临时目录）离线核对「已到腐化上限 75%」在目标卡片第二行右侧正常显示。
- 真实游戏里发指令跑了一遍：`corrupt_step` 0% → 17%（喂 3 次，到达目标，`note` 为空）；`corrupt_full` → 100%（喂 8 次，到达目标，`note` 为空）。日志、`ui_state.txt` 里 `note=` 字段正常。
- 期间游戏崩溃 1 次（15:17:48）：是诊断用的临时 Lua 命令里 `StaticFindObject` 查蓝图类 / 遍历 `CorruptionCtl` 属性引起的 Fatal Error，**不是界面鼠标操作、也不是 Mod 正常功能**；崩溃转储写到 `ue4ss\crash_2026_12_23_15_17_48_*.dmp` 后已删掉，当时存档没有变动（仍是 00:36）。之后诊断只调矿石实例上的函数，没有再崩。
- 测试完已关游戏与面板、清掉运行时文件；**存档文件时间仍是 00:36，没动过**。

**v3（改名 + 卡片式排版 + 代码拆分，12:51 实测）**

- 新 Lua 模块加载正常：日志 `已加载「地渊珠宝匠训练家」`、`时间钩子已就绪`。
- 真实鼠标点面板：点「时间暂停」开 → 状态 `paused=1`；暂停中直接调 `ProceedTime(5.0)` → 时钟 1331.92 不动、已拦截 1 次；再点开关关 → `paused=0`，再调 `ProceedTime(5.0)` → 时钟 +5 分钟（1331.92 → 1336.92）。
- 点「直接拉满 100%」：`Ore_R5_类玉` 0% → 100%（喂 18 次，日志有记录）。
- 点滑块中段：「单次增加」变成 51%，`settings.txt` 写入 `step=0.5100`，按钮跟着变成「腐化 +51%」。
- 面板截图检查过未连接 / 已连接 / 暂停中三种状态，排版、分隔线、间距正常；游戏没崩溃或卡死，**存档时间仍是 00:36，没动过**。

**前两版（同样方式实测通过）**

- 面板贴游戏窗口左上角，Insert 隐藏 / F1 呼出，鼠标在面板上时接键鼠、移出还给游戏。
- 腐化 +10%：0% → 11%（约 1.7 秒）；拉满：11% → 100%（约 3 秒）。
- 暂停拦截与恢复、工具钩子时代的历史记录不再赘述（v3 已把自动放行全部去掉）。

## 你上手时要留意的一件事

「真进加工台拿工具刻一下」这一步我没法替你操作（模拟点击进加工台视角容易把游戏卡死，上次试过就不碰 UI 自动化了）。

你实际用时，开着时间暂停、随便拿工具刻几下，看面板时间卡片左下角「游戏时间」和右下角「已拦截」次数：

- 时钟完全不动、已拦截次数在涨 = 一切正常；
- 时钟还在走 = 说明还有别的没挂在 `ProceedTime / ProceedTimeSafe` 上的推进路径，把 `Scripts\corruption_log.txt` 最后几十行发我，我再补挂点；
- 记着要恢复时间就手动把开关关掉（关掉后游戏立刻恢复正常推进）。

## 文件说明

```
AbyssalCorruption\
  启动面板.bat            双击启动面板（用系统的 pythonw，不留黑框）
  panel\                  面板代码，见上面「代码结构」
  Scripts\                Mod 代码（改完要同步到游戏的 ue4ss\Mods\AbyssalCorruption\Scripts\）
  README.md               本文件
```

运行时会在 `Scripts\` 下生成（删掉不影响）：

- `corruption_log.txt`：日志
- `ui_state.txt`：Mod 写给面板看的状态（目标、腐化度、时钟、拦截次数、时间暂停、以及觉识的 `aware_locked / aware_value / aware_lock_val / aware_blocks / aware_hooks` 和显示用的百分比 `aware_pct / aware_lock_pct`；`aware_value / aware_lock_val` 是 raw 原始值）
- `ui_gem.txt`：Mod 写给面板看的当前目标宝石属性（`gems.lua` 每约 0.6 秒重写一遍）
- `ui_cmd.txt`：面板写给 Mod 的指令（点一次按钮 / 拖完滑块写一次）
- `settings.txt`：记住的「单次增加」数值

面板和 Mod 靠这几个 txt 说话，所以面板关掉 / 重开不影响已经开着的时间暂停状态；关游戏前记得把时间暂停关掉（默认下次启动是关的，不会残留）。

## 想改数值 / 调参

面板里能拖的都在面板里改。常量和位置：

- `panel/theme.py`：`W`（面板宽）、`PADX`（左右留白）、`GAP`（卡片间距）、`TITLE_H`、`FOOTER_H`、配色。
- `panel/sections/*.py`：每张卡片自己的 `HEIGHT` 和内部坐标。
- `Scripts/ore.lua` 顶部：`TICK_MS = 280`（表面腐化每 280ms 喂一次，游戏约 300ms 结算一次），`SURFACE_STALL_SWITCH = 8`（+N% 时表面连续几次没涨就改走内核补），`MAX_DIST = 1200`（找不到工作台矿石时找多远以内的，厘米）；内核补腐化有 `CORE_SPAWN_NUM = 80`、`CORE_MAX_ATTEMPTS = 4000`、`CORE_WAIT_MS = 250`、`CORE_STALL_SWITCH = 4`（几轮不涨后切 nearAir）、`CORE_STALL_LIMIT = 20`（再几轮不涨算到头）。调大 `CORE_MAX_ATTEMPTS` 会更快、但单帧开销也更大。
- `Scripts/main.lua`：`POLL_MS = 120`（主轮询间隔）；`Scripts/gems.lua` 里 `tick % 5 ~= 1` 控制宝石属性多久刷新一次（5 个主轮询 ≈ 0.6 秒）。
- `Scripts/awareness.lua`：写回判差阈值 `0.0005`（`enforce` 里，Awareness raw 差超过它才写回）、未锁显示刷新阈值 `0.005`；每 12 轮重新 `FindObjects` 找一次子系统、每 15 轮重试挂一次还没挂上的钩子；拦下的日志前 3 次都记、之后每 50 次记一次；`HOOK_FUNCS` 里是挂的 3 个函数名；`aware_set` 目标夹在 0～100；兜底判断「离目标 > 0.5 个百分点」。
- `panel/sections/aware.py`：`HEIGHT = 182`（面板总高 976）；`target_pct` 默认 50（0～100）；滑块几何 `sx0 = x0 + 96`、`sx1 = x0 + 306`；按钮行 `y0 + 126..166`。
- `panel/sections/gems.py`：`HEIGHT = 276`、`ry += 20` 每行行距、`y0 + 118` 属性表起始位置；两列位置 `c1_val = x0 + 200`、`c2_lab = x0 + 216`。

## 卸载

1. 关掉面板（右下角「退出」），关游戏；
2. 删掉 `ue4ss\Mods\AbyssalCorruption` 文件夹；
3. 从 `ue4ss\Mods\mods.txt` 里删掉 `AbyssalCorruption : 1` 这一行。

如果连 UE4SS 都不要：删掉 `GCMC\Binaries\Win64` 下的 `dwmapi.dll` 和 `ue4ss` 文件夹即可。

## 存档

- 腐化 / 时间 / 觉识都是改内存，只有游戏自己存档时才会写进存档；想留着效果就正常存一次档。
- 存档在 `%LOCALAPPDATA%\GCMC\Saved\SaveGames\`；动之前想稳妥就先复制一份备份。
