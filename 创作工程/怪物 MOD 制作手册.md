# 开拓物语怪物 MOD 制作手册

这份手册面向想把原创怪物放进地图的制作者。第一次制作可以从一只普通怪开始，先做出巡逻、警觉、普攻和丢失目标后的追踪，再添加自定义技能、Buff 或 BOSS 表现。文中以「熊猫拳手」为例，它由一张透明形象图做成 Spine 角色。

已有成品的玩家可以直接跳到「安装并进入测试地图」。

想在游戏内改外观、普通攻击、额外技能或掉落时，在游戏里点「创作 → 新建素材包 → ＋怪物 → 挑选游戏里的怪物」。按缩略图选模板，编辑面板会显示原始和调整后的属性，顶栏可直接试玩。下文介绍原创外观和玩法。

### 编译随手册提供的示例

[巡逻怪工程](examples/patrol/PatrolMod.csproj)使用作者目录中的[公开 SDK 程序集](lib/FrontierTale.ModSDK.dll)和匹配游戏的 Managed 程序集。安装 .NET SDK，打开示例所在目录并运行以下命令，把路径参数换成自己的游戏安装目录。

```text
dotnet build PatrolMod.csproj -c Release "-p:GameDir=你的游戏安装目录"
```

编译成功后，打开 `bin/Release/netstandard2.1/Mods/`。里面有两个可直接安装的文件夹：

| 复制哪个文件夹 | 进游戏后能看到什么 |
| --- | --- |
| `patrol` | 巡逻小怪沿用游戏外观，使用自定义巡逻行为。启用并重启后，可在自己的地图编辑器里直接摆怪或把它加入刷怪池。 |
| `rune` | 林间符文和琥珀符文共享一套原创 Spine 骨架、四段动作和同一个技能。林间符文使用青色图集，琥珀符文使用独立绘制的琥珀色图集。 |

在主菜单「模组 → 本地模组」复制路径，将想体验的文件夹整体放进去。回游戏启用相应作品，重启游戏，再到「创作」选择模组怪物。两包可同时启用。编译和试玩需使用支持怪物注册接口、与作者套件匹配的游戏版本。

## 快速上手 · 沿用原版外观，用 C# 写行为

如果打算沿用游戏里的怪物外观，可以从下面的代码开始。成品只需要 `manifest.json` 和入口 DLL，制作过程无需打开 Unity。引用支持 `BehaviorFactory` 的 `FrontierTale.ModSDK.dll` 和匹配的 Unity 运行时程序集，再用作者模板的 .NET 构建命令编译。

```csharp
using FrontierTale.Modding;
using UnityEngine;

namespace Example.MonsterMod
{
    public sealed class PatrolMod : GameMod
    {
        public override void Load(ModContext context)
        {
            context.RegisterMonster(new ModMonsterDefinition
            {
                Id = "quiet-patrol",
                Name = "巡逻小怪",
                TemplateMonsterId = 1,
                UseTemplateAppearance = true,
                BehaviorFactory = () => new PatrolBehavior(),
                FixedSpawnMap = "Map_Rogue_Congling1",
                FixedSpawnPosition = new Vector3(5.499f, .04f, 51.683f)
            });
        }
    }

    public sealed class PatrolBehavior : ModMonsterBehavior
    {
        private bool patrolling;
        private float wait;

        public override void OnStart(MonsterContext monster)
        {
            patrolling = false;
            wait = 0f;
        }

        public override void OnUpdate(MonsterContext monster, float deltaTime)
        {
            if (patrolling && monster.ContinuePatrol()) return;
            if (patrolling)
            {
                monster.Stop();
                monster.PlayAnimation("idle", true);
                patrolling = false;
                wait = 1f;
            }

            wait -= deltaTime;
            if (wait > 0f) return;
            patrolling = monster.BeginPatrol();
            wait = 1f;
        }

        public override void OnStop(MonsterContext monster) => monster.Stop();
    }
}
```

参考第 5 节的清单，把 `entryType` 改为 `Example.MonsterMod.PatrolMod`，把 `assembly`、模组 ID 和标题换成自己的值，`files` 填 `[]`。启用后进入巨木丛林第 1 个变体，去入口附近找「巡逻小怪」。宿主每次刷怪都调用 `BehaviorFactory`，所以工厂应返回新对象，把目标和计时保存在实例字段中。同一个模组可以重复调用 `RegisterMonster` 注册多种怪物，每种怪可指定自己的工厂。

要接入警觉、追踪和攻击，可在 `OnUpdate` 按第 3 节的上下文规则实现。已有外观资源时，更新纯 C# 行为只需替换 DLL。在 Behavior Designer 里搭建自己的树时，按第 5 节准备 `.bundle`。行为从 `BehaviorFactory` 和 `BehaviorTree` 中选一项，外观从 `UseTemplateAppearance`、`RawSpine` 和包内 `SkeletonData` 中选一项。

### 使用自己的 Spine 外观，无需打包

导出 Spine 4.2 的骨架 JSON、`.atlas` 和所有图集页 PNG，把它们放在 `manifest.json` 同一层。图集中的页名要与 PNG 文件名完全一致，多页图集需要带齐每一页。把上例的 `UseTemplateAppearance = true,` 换成下面的 `RawSpine`，继续使用同一个 `BehaviorFactory`。

```csharp
RawSpine = new ModRawSpine
{
    SkeletonJson = "monster.json",
    Atlas = "monster.atlas",
    Scale = 0.01f
},
```

在清单中填写 `"files": ["monster.json", "monster.atlas", "monster.png"]`，再按图集实际情况补齐其他页。单张 PNG 最多 16,777,216 像素（等同于一张 4096×4096 图），同一图集所有页合计最多 67,108,864 像素，还要满足设备的最大纹理尺寸。骨架需要有 `idle` 动画，或者用 `Animations` 把 `idle` 映射到自己的待机动作。设置 `BleedBone` 时，使用骨架中实际存在的骨骼名。`Scale` 控制导入比例，整个怪物的体型可用 `ModelScale` 调整。游戏默认读取 `.atlas` 每页的 `pma` 设置，也可用 `PremultipliedAlpha` 指定。进地图后检查皮肤、待机、移动、受击挂点和夜间灯光显隐。

## 1. 准备工具与素材

| 准备项 | 用途 |
| --- | --- |
| 支持怪物 MOD 的 Windows x64 Mono 游戏版本 | 安装模组并验证地图、寻路和伤害。记录测试用的游戏版本。 |
| 与游戏版本相配的 `FrontierTale.ModSDK.dll` | 让 C# 代码引用怪物、行为上下文、技能和 Buff 接口。 |
| 与游戏相配的 Unity、Behavior Designer 和 Spine 运行时 | 制作行为树、导入外观并构建 Windows AssetBundle。C# 自定义节点还需要引用对应的 Behavior Designer Runtime。 |
| 透明 PNG、可转成纹理的 GIF，或现成的 Spine 导出资源 | 提供怪物外观。准备一张发布用的 PNG 封面。 |

初次制作建议跑通前面的「巡逻小怪」或「林间符文」。它们随套件提供完整源码和资源。下文的「熊猫拳手」讲解自建行为树与 AssetBundle 所需的步骤，采用 Unity 2022.3.60f1 和 Spine 4.2 数据。要做成这个例子，需要自己准备外观、行为节点和资源包。

## 2. 从形象图做出 Spine 动画

**只有一张图时**，可以用原图作为纹理，给头、身体、手臂和腿设置骨骼。用加权网格让不同部位跟着对应骨骼转动，再制作待机、移动、警觉、攻击和死亡。熊猫拳手就是这个做法，适合动作幅度较小的怪物。

**能提供多张姿势图时**，保留一张站姿作为体型参考，再补一张迈步、一张警觉和两张挥拳图。挥拳最好有收拳蓄力和拳头伸到最远两个姿势。角色比例、画风和观察角度尽量统一，两脚和拳头留完整。可以按这些图制作关键帧，也可以把变化明显的手臂或腿做成替换附件。

**已有 Spine 资源时**，用与目标游戏运行时匹配的版本导出。准备骨骼数据（JSON 或对应版本的二进制）、图集和贴图，在配套 Unity 工程中导入成 `SkeletonDataAsset`。导入后逐个预览动作，检查方向、脚底是否漂移、翻面时挂点是否跟随。

| 动作别名 | 建议安排 |
| --- | --- |
| `idle` | 待机，至少要有一个可播放的待机动作。 |
| `move` 和 `move_run` | 普通移动和追击。第一版可以共用一个动作。 |
| `alert` | 警觉，例如抬头或举拳。行为树在发现目标时播放。 |
| `attack` | 普攻。记下拳头、爪子或武器真正接触的时间，用它触发伤害。 |
| `die` | 可选的死亡动作。宿主完成死亡、掉落和回收。 |

动作别名由代码映射到 Spine 中的真实动画名，例如 `"attack" → "punch_01"`。受击和流血位置可用专门的骨骼，例如 `Effect_Body`。设置了 `BleedBone` 时，所填名字必须存在于骨架里。

### 用同一只符文试换皮，再改成自己的动作

先按开头编译并启用 `rune`，重启游戏，在创作的怪物列表里选「林间符文」或「琥珀符文」。每次只摆一只，出生点与怪物之间留出几米能走的地面。

| 在地图上怎么试 | 应当看到什么 |
| --- | --- |
| 留在远处观察 | 待机时身体上下浮动，两枚侧翼缓慢张合。它找到巡逻路径后滑行，侧翼改为一前一后倾摆的节奏。 |
| 走到 1.5 米以内 | 怪物停步面向你。双翼先向身体收拢，随后向两侧弹开，最后收回。0.36 秒的展开帧判定一次近身攻击，4 秒后可再次起手。 |
| 看到收翼就退开 | 展开时距离已超过 1.5 米，本次挥空。要观察扣血，请在试玩设置中关闭无敌。 |
| 击败它，再换另一种符文 | 两翼散开，核心缩小，三个部件一起淡出。换皮后动作时机、标记和站立大小一致。 |

**只想改颜色或外形**。先看清 [rune.png](examples/rune/rune.png) 和 [amber.png](examples/rune/amber.png) 的对应位置。每张图都是 64 × 32 像素，左侧 32 × 32 是核心，右边 10 × 16 的小区域是侧翼。复制琥珀的整张图，在相同区域内绘制新花纹，保留透明边缘；使用原文件名替换、重新编译，再进游戏看效果。想让两种外观共存，可参考 [RuneMod.cs](examples/patrol/RuneMod.cs) 中两次注册：两张 atlas 各指定自己的 PNG，区域名、尺寸和同一个骨架维持对应；每个可选怪物使用独立注册 ID。

**想自己设计动作**。从 [rune.json](examples/rune/rune.json) 的 `bones`、`slots` 和 `animations` 入手。身体绑定到 `body`，左右侧翼各绑一根子骨；动身体会带动两翼，改单侧翼只影响这一侧。可以在 Spine 4.2 中用分件图重新制作并导出，也可以让能处理 Spine JSON 的工具在工程副本上修改。例如把 `animations.idle.bones.body.translate` 在 0.6 秒的 `y` 从 2.4 增到 4.8，保留 0 秒及 1.2 秒时的零点，试玩时浮动幅度就会加倍。更换一整套骨架时，要同步更新各部件、图集区域、部位挂点和动作名。

游戏里的「待机 / 移动 / 攻击 / 死亡」在这份工程中分别使用 `idle / glide / pulse / extinguish`。代码用 `PlayAnimation("attack", false, restore: false)` 开始攻击，再读取当前 Spine 轨道的真实播放时间。接触时间（`Contact`）与收招时间（`Recovery`）位于 `RuneBehavior`。如果把两翼完全展开的关键帧从 0.36 秒移到 0.5 秒，也要同步修改 `Contact`；收招时间需落在动作结尾。这样动画被打断或玩家躲开时，本次攻击不会扣血。

**比较大小**。本例两种配色都用 `RawSpine.Scale = 0.03` 和默认 `ModelScale = 1`，32 像素高的核心在生成的骨架中高 0.96 个单位。先用同样尺寸的画布和骨架单位测试两种外观，然后在地图里把怪摆到角色旁边比较；透明留白也会改变肉眼看到的轮廓。攻击判定半径和体型是独立设置，如果改变了模型的体型，再试玩检查实际接触距离。

## 3. 制作行为树

在配套 Unity 工程中创建 Behavior Designer 的 `ExternalBehaviorTree`，把行为节点接进树。可以用多个节点组织行为，也可以像熊猫拳手一样，用一个自定义节点管理几种状态。自定义节点的类型放进入口 DLL；游戏会先加载 DLL，再解析行为树。

| 状态 | 节点怎么做 |
| --- | --- |
| 巡逻 | 用 `BeginPatrol()` 开始，逐帧调用 `ContinuePatrol()`。一轮结束后停步，再等待下一轮。 |
| 警觉 | 用 `CanSeeTarget(距离, 角度)` 查视野，发现目标时记录位置，调用 `SetResponding(true)`，转向并播放警觉动作。 |
| 接近 | 目标可见时持续记录它的位置，用 `MoveTo()` 请求寻路。确认 `HasMovementPath` 后播放移动动作。 |
| 普攻 | 进入攻击范围后停步，锁定这次出拳的目标，播放攻击动画。到命中帧重新核对目标和距离，调用一次 `AttackTarget()`。 |
| 丢失后追踪 | 失去视野时追向最后看到的位置。抵达或超时后停步转向搜索；重新看到目标就继续追击，搜索超时则退出响应并恢复巡逻。 |

每个实例通过 `MonsterContext.From(Owner)` 拿到自己的怪物上下文。每帧先判断怪物是否存活，使用目标前也要检查引用是否仍有效。节点结束时停止本轮移动，清除目标和本轮命中标记。开始动作时可以用 `PlayAnimation("attack", false, restore: false)` 保留攻击轨道，然后用 `TryGetAnimationTime("attack", out seconds)` 读取进度，在收招时主动切回待机或移动。

熊猫拳手的实际参数是警觉约 0.65 秒、约 2 米内起手、动画 0.36 秒检查命中。目标丢失后最多追踪 4 秒，再转向搜索约 2 秒。换了攻击动画后，按新动作的接触帧重新校准。

## 4. 注册怪物并安排刷新

入口类继承 `GameMod`，在 `Load(ModContext)` 调用 `RegisterMonster`。下面是熊猫拳手的注册示例。将自己的行为节点（下文称为 `PandaBrain`）与入口一起编译，在注册信息中填入自己构建的 AssetBundle 名称、资源路径和刷点。

```csharp
using System.Collections.Generic;
using FrontierTale.Modding;
using UnityEngine;

namespace FrontierTale.PandaBrawler
{
    public sealed class PandaMod : GameMod
    {
        public override void Load(ModContext context)
        {
            context.RegisterMonster(new ModMonsterDefinition
            {
                Id = "panda-brawler",
                Name = "熊猫拳手",
                TemplateMonsterId = 1,
                MaxHealth = 55f,
                Attack = 8f,
                MoveSpeed = 4.5f,
                PatrolRadius = 3.5f,
                Bundle = "panda-brawler.bundle",
                BehaviorTree = "Assets/PandaBrawler/PandaAI.asset",
                SkeletonData = "Assets/PandaBrawler/PandaSkeleton.asset",
                BleedBone = "Effect_Body",
                FixedSpawnMap = "Map_Rogue_Congling1",
                FixedSpawnPosition = new Vector3(5.499f, .04f, 51.683f),
                Animations = new Dictionary<string, string>
                {
                    ["idle"] = "idle",
                    ["move"] = "move",
                    ["move_run"] = "move",
                    ["alert"] = "alert",
                    ["attack"] = "attack",
                    ["die"] = "die"
                }
            });
        }
    }
}
```

- **模板与体型**。上例用现有普通怪 `Monster_1` 作模板，游戏据此建立怪物实例、身体与战斗组件。需要改体型时可设 `ModelScale`，再复核受击范围和可通行空间。需要 BOSS 分类时可设 `IsBoss`。
- **固定刷点**。用 `FixedSpawnMap` 填内部地图名，用 `FixedSpawnPosition` 填地图根节点下的本地坐标。每次加载这个地图实例生成一只，击杀后切出再重新加载地图才能补刷。
- **随机刷怪**。用 `SpawnPools` 填现有 `SpawnConfig` 的数字 ID。怪物会参加该池的随机抽取；采用同一刷怪池的各地图变体都有机会刷到。
- **命名**。模组清单 ID 和怪物短 ID 都应稳定。宿主用 `模组ID:怪物ID` 区分不同作者的怪物。更新原作品时保留这两个 ID，提升清单版本号。

地图菜单里的同一个名字可以对应多个地图变体。熊猫拳手固定在巨木丛林第 1 个变体 `Map_Rogue_Congling1`。有 GM 测试入口时可用传送点 `14010010`，到入口附近世界坐标 X 约 40.4、Z 约 32.7 查看。上面 C# 填的是地图本地坐标，和游戏中看到的世界坐标对应。

## 5. 打包资源和入口 DLL

1. 在匹配的 Unity 工程里，把需要使用的包内资源加入 AssetBundle。包内行为树使用 `ExternalBehaviorTree`，包内 Spine 使用 `SkeletonDataAsset`，两者都使用时放在同一个包里。确认贴图、材质和图集依赖会一起打包。构建目标选择 `StandaloneWindows64`。
2. 参考配套作者模板编译入口 DLL，引用目标版本的 SDK、Unity 运行时和 Behavior Designer Runtime。入口类必须是公开、可实例化的 `GameMod` 子类。自定义行为节点和入口类一起进入 DLL。
3. 在独立模组目录里放好 `manifest.json`、主 DLL、AssetBundle 和可选的 `preview.png`。游戏已提供的 SDK 和运行时 DLL用于编译引用，随包交付时保留入口 DLL 和清单声明的模组资源。

```text
panda-brawler/
  manifest.json
  PandaMod.dll
  panda-brawler.bundle
  preview.png
```

```json
{
  "schemaVersion": 1,
  "sdkVersion": 1,
  "type": "code",
  "id": "frontiertale.panda-brawler",
  "version": "1.0.0",
  "title": "熊猫拳手",
  "description": "巨木丛林第 1 个变体的普通近战怪物。",
  "assembly": "PandaMod.dll",
  "entryType": "FrontierTale.PandaBrawler.PandaMod",
  "files": ["panda-brawler.bundle"]
}
```

`entryType` 要写命名空间加类名。`files` 写随包分发的资源文件名，文件位于模组根目录。`BehaviorTree` 和 `SkeletonData` 则写包内的 Unity 资源路径。发布时可选用小于 1 MiB、宽高均不超过 2048 像素的 PNG 封面。

## 6. 安装并进入测试地图

1. 在游戏主菜单打开「模组 → 本地」，确认模组目录。Windows 玩家包通常使用 `FrontierTale_Data/Mods`，Unity 编辑器使用工程根目录的 `Mods`。
2. 将解压后的模组目录放进去，检查 `manifest.json` 就在该模组目录的第一层。
3. 在本地列表中**手动勾选模组**。代码包默认停用。勾选后重启游戏；用编辑器时退出并重新进入 Play。列表显示模组，代表游戏已识别安装目录；启动后的开关决定 DLL 是否加载。
4. 进入指定的地图变体。先确认固定刷点和外观，再跑一遍下方的验收路线。

### 一遍走完的验收路线

- 在视野外观察，确认怪物有待机、走动和停步，模型朝向跟实际移动方向一致。
- 在普攻范围外进入视野，确认先警觉再接近。站在墙后再试一次，核对遮挡判定。
- 进近战范围让它攻击一次，在下一次前摇时退出范围，分别确认有效命中和挥空。观察一次动作是否重复掉血。
- 让怪物看见你后绕开，使它丢失视野。观察它是否先追最后位置，再搜索；搜索时重新出现，确认能恢复追击。
- 击杀、切图、重进和停用模组各试一次，确认死亡、回收和刷新符合预期。计划投稿时，用对应的 Windows 玩家包再跑一遍。

### 常见问题

| 看到的现象 | 先查哪里 |
| --- | --- |
| 模组列表找不到作品 | 检查目录层级、`manifest.json` 文件名，以及是否把 ZIP 解压到了正确的 Mods 目录。 |
| 列表有作品，地图上没有怪物 | 查启用开关和重启情况，再确认实际地图变体。采用固定刷点时，进入登记的地图变体才能刷到。 |
| 启动时报行为树节点找不到 | 核对行为节点完整类型名、入口 DLL 和 Behavior Designer 版本。改过类名后重新保存树并打包。 |
| 有怪物，但模型或动画不对 | 核对 Spine 运行时版本、AssetBundle 依赖、动作映射和挂点名，再看地图里的模型比例与碰撞体。 |
| 玩家贴身才有反应 | 先在攻击范围外验证 `CanSeeTarget()`，检查视野角度、距离和障碍物，以及行为树是否把近战范围当成警觉条件。 |
| 丢失视野后仍追着玩家跑 | 只在目标可见时更新最后位置，失去视野后把保存的位置交给寻路。 |

## 7. 为怪物添加技能和 Buff

从第 4 节已经能刷出的熊猫拳手继续。给它加一个「重拳」技能，每次触发时提交额外伤害，并让目标减速 2 秒。技能有 4 秒冷却。这个例子沿用已有的出拳动画和 `PandaBrain`，只需修改 `PandaMod.Load`。

### 7.1 注册 Buff、注册技能、装备技能

把下面这段放进 `PandaMod.Load(ModContext context)`，紧接在 `context.RegisterMonster(...)` 前。第 4 节已引入 `System.Collections.Generic` 和 `FrontierTale.Modding`。

```csharp
string slow = context.RegisterBuff(new ModBuffDefinition
{
    Id = "panda-slow",
    Name = "重拳减速",
    Kind = ModBuffKind.Harmful,
    Duration = 2f,
    MaxStacks = 1,
    AttributeAdjustments = new Dictionary<string, float>
    {
        ["MoveSpeedPercent"] = -25f
    }
});

string heavyPunch = context.RegisterSkill(new ModSkillDefinition
{
    Id = "heavy-punch",
    Name = "重拳",
    Trigger = ModSkillTrigger.AttackHit,
    Cooldown = 4f,
    Damage = 12f,
    Radius = 0f,
    BuffId = slow
});
```

在第 4 节的 `new ModMonsterDefinition { ... }` 里加入下面这一行，例如放在 `Attack = 8f,` 后。已有 `SkillIds` 时，将 `heavyPunch` 加进同一个数组。

```csharp
SkillIds = new[] { heavyPunch },
```

`RegisterBuff` 返回的字符串交给技能的 `BuffId`，`RegisterSkill` 返回的字符串交给怪物的 `SkillIds`。短 ID 允许 1–80 位英文字母、数字、下划线、点和连字符，区分大小写。同一模组内，技能和 Buff 各自使用唯一的 ID。发布后保留这些 ID，游戏负责生成内部编号。

### 7.2 进游戏验收

1. 重新编译并替换 `PandaMod.dll`，再启用模组并重启游戏。沿用第 6 节的地图与刷点。这个例子可继续使用原来的 AssetBundle。
2. 进入近战范围让熊猫拳手打中一次。原行为节点会在约 0.36 秒的出拳接触帧检查目标和距离，再调用 `AttackTarget()`。此时会尝试触发重拳。观察普攻之外的额外扣血和移动减速，约 2 秒后移动恢复。
3. 保持近战距离再挨一拳。如果第二拳在 4 秒冷却内发生，应只结算普攻。冷却结束后的下一次有效出拳可以再次触发重拳。
4. 下一次出拳前摇时走出攻击范围。原节点在接触帧检查失败，普攻和重拳都应挥空。

如果只有普攻，先确认已替换入口 DLL 并重启，再检查 `SkillIds` 是否包含该技能以及行为树有没有实际调用 `AttackTarget()`。如果伤害正常但减速有误，先核对 `BuffId` 和属性键 `MoveSpeedPercent` 的拼写。

### 7.3 调整数值和触发方式

| 配置 | 制作规则 |
| --- | --- |
| `Damage`、`Radius` | `Damage` 是提交给游戏结算的伤害值，最终扣血由战斗系统处理。`Radius = 0` 使用锁定目标。大于 0 时，以释放那一刻的施法者位置为中心查找范围内敌人。 |
| `Cooldown`、`AutoInterval` | 时间单位为秒。冷却从首次释放起算。自动触发使用 `AutoInterval`，最小为 `0.05` 秒。 |
| `Duration`、`MaxStacks` | 持续时间必须大于 0。`MaxStacks = 1` 时重复施加刷新持续时间。设为更高值时可以叠层，到上限后刷新持续时间。 |
| `TickInterval`、`DamagePerTick` | 两者都为 0 时不造成周期伤害。要做中毒，可例如设 `TickInterval = 1f`、`DamagePerTick = 2f`。有周期伤害时，间隔至少为 `0.05` 秒，每跳伤害按当前层数计算。 |
| `AttributeAdjustments` | 键是游戏 `AdjustAttributeType` 的枚举名。`["MoveSpeedPercent"] = -25f` 表示基础移速百分比减 25 个百分点。Buff 移除时，游戏回收该调整。 |

`Trigger` 决定技能怎么起手。`AttackHit` 随行为节点的 `AttackTarget()` 调用尝试触发，因此距离与命中帧要在节点里检查。`Auto` 按间隔尝试触发。`HealthChanged` 在血量变化时尝试触发。如果效果只应在特定血量生效，把伤害或施加 Buff 的逻辑写在效果回调中，由回调检查 `HealthRatio` 后再执行。`Manual` 由行为节点显式发起，适合有独立前摇、预警或命中帧的技能。

### 7.4 按动画帧释放手动技能

把技能的 `Trigger` 改成 `ModSkillTrigger.Manual`，然后在行为节点中接入以下流程。示例中的 `"heavy-punch"` 是第 7.1 节声明的技能短 ID。

1. **起手**。锁定目标后调用 `monster.BeginSkillCast("heavy-punch", target)`。把返回的 `ModSkillCast` 保存在节点字段里。收到 `null` 就留在当前行为，例如继续接近目标或等待冷却。
2. **前摇**。播放技能动作。需要预警时调用一次 `cast.Prepare()`。也可以把自己算出的预警世界坐标传给 `Prepare(position)`，效果回调通过 `PreparedPosition` 读取该坐标。范围伤害中心按第 7.3 节的 `Radius` 规则计算。
3. **命中帧**。用 `TryGetAnimationTime()` 读动作进度，第一次达到命中时间时再次检查目标和距离，然后调用一次 `cast.Release()`。建议用「大于或等于命中时间」判断，避免掉帧时跳过恰好相等的时间点。受击或目标离开攻击范围时，可按技能设计提前取消。
4. **收招与打断**。正常收招调用 `cast.Dispose()`。动作被打断或节点提前退出时调用 `cast.Cancel()`。处理后把字段清空。释放前取消不消耗冷却，释放后取消保留已经开始的冷却。

### 7.5 添加自定义效果

需要额外逻辑时，给 `RegisterSkill` 或 `RegisterBuff` 传入一个创建效果对象的工厂。例如，把第 7.1 节 `RegisterBuff` 的最后一行改为 `}, () => new PandaSlowEffect());`，再把下面这个类放在 `PandaMod` 的同一命名空间内。第一次施加减速时，可以在日志里确认层数。

```csharp
public sealed class PandaSlowEffect : ModBuffEffect
{
    public override void OnEvent(ModBuffEvent buffEvent, ModCombatContext context)
    {
        if (buffEvent == ModBuffEvent.Applied)
            UnityEngine.Debug.Log($"重拳减速已施加，当前 {context.Stacks} 层");
    }
}
```

技能效果继承 `ModSkillEffect`，可监听 `Prepared` 做预警、监听 `Released` 实现特殊命中规则。Buff 效果继承 `ModBuffEffect`，可监听 `Applied`、`Tick`、`StacksChanged` 和 `Removed` 等事件。效果内可用 `FindEnemies()` 查询敌人、用 `DealDamage()` 提交伤害、用 `ApplyBuff()` 或 `RemoveBuff()` 操作本模组的 Buff。预警物体或事件订阅创建后，立即用 `OnCleanup()` 登记销毁或退订，施法结束、取消或 Buff 移除时由游戏执行清理。

## 在素材包和玩家地图中使用注册怪物

1. 在本地模组里启用代码包，重新启动游戏。打开「创作 → 新建素材包 → ＋怪物 → 挑选已安装的模组怪物」，列表显示本次启动成功注册的怪物和来源。选择后能改条目名称并试玩。
2. 地图作者可以直接在「怪物」「模组」或全局搜索选择注册怪物，点击地面摆一只。需要持续出现时，摆放刷怪点，打开「自选怪物 → 添加怪物」，选择同一只并配置权重和存活上限。
3. 手写工程时，用清单 ID 和怪物的注册短 ID 唯一定位一只怪。比如巡逻小怪的组合 ID 是 `example.patrol:quiet-patrol`。要在地图上摆一只，在该对象写 `"role":"monster","monster":{"sdk":"example.patrol:quiet-patrol","model":1}`。要让它反复出现，在[地图刷怪点](地图%20MOD%20制作手册.md#在地图上摆一个商人和一个刷怪点)的 `spawnSettings.choices` 填 `[{"monster":{"sdk":"example.patrol:quiet-patrol","model":1},"weight":1}]`。`model:1` 对应该示例在代码中选择的原型。游戏导出数据包时会将组合 ID 写进清单的 `requiredMonsters`。
4. 代码模组、复用它的素材包和地图分别投稿。在地图和素材包的作品说明里列出依赖的作品名称、工坊链接、兼容版本和模组编号。这样玩家遇到缺失提示时，可以点链接安装对应作品。

### 怪物依赖提示怎么处理

素材包、地图上的一只怪物或刷怪点，都可能引用另一个模组提供的怪物。遇到提示时，可以先保存草稿。草稿会保留怪物和它的摆放位置。

| 游戏提示的状态 | 接下来怎么做 |
| --- | --- |
| 已安装，尚未启用 | 回到主菜单，打开「模组」。按提示进入「本地模组」或「已订阅」，找到提示里的作品名称，勾选左侧方框，然后重启游戏。 |
| 已启用，等待重启 | 退出游戏并重新启动。在 Unity 中测试时，退出 Play 后再进入。 |
| 模组启动失败 | 核对作者标注的游戏版本，安装与当前游戏兼容的模组版本，重启后再打开草稿。仍然失败时，把模组名称、版本和 F6 导出的问题报告交给作者。 |
| 找不到所需的模组 | 打开地图或素材包的作品说明，按作者给的链接订阅，或安装作者提供的本地包。可用提示中的模组编号核对下载的作品；然后勾选并重启游戏。 |
| 模组已加载，找不到指定怪物 | 核对作者要求的模组版本。若你是作者，请核对地图保存的注册短 ID 和代码实际注册的 ID；已发布的地图会继续引用原来的 ID。 |

### 可实际运行的原创外观、技能与 Buff 示例

[符文示例源码](examples/patrol/RuneMod.cs)与巡逻怪共用上面的编译工程。编译产物 `Mods/rune` 已包含入口 DLL 和 [rune 资源](examples/rune)中的清单、骨架 JSON、atlas、PNG。换图时让 atlas 页名与 PNG 文件名一致，重新编译后复制整包。

重启游戏，在创作里选择「挑选已安装的模组怪物 → 林间符文」，摆在出生点附近后试玩。符文巡逻时展开两翼滑行，角色靠近至 1.5 米内时停步蓄力，0.36 秒的展开帧命中时技能额外造成 1 点伤害并施加持续 2 秒的「符文标记」。攻击间隔为 4 秒。想对照修改时，可先改标记的持续时间，重新编译、替换 DLL 后重启再测。

## 8. 交付和投稿

把可安装的模组目录打成 ZIP，随包说明所需游戏版本、进入哪张地图、怎么找到怪物以及主要玩法。可同时交付姿势图、Spine 源数据和 C# 源码供其他作者参考。用游戏内工坊投稿入口时，先用私有可见度验证一次订阅和重启加载，再按目标受众调整可见度。
