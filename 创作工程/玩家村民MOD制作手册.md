# 开拓物语村民 MOD 制作手册

这份手册带你做一个独立村民。示例「森林向导」进入存档后会自动出现在待雇佣名单，雇佣后可以留村工作，也可以设为随从。第一遍沿用原版外观，确认招募流程后，再换上自己的头像、立绘、Spine 骨架和动画。

**直接换原版图集贴图，或者导入 Spine 4.2 原始资源，都无需安装 Unity 编辑器。** 游戏可以直接读取 PNG、骨架 JSON 和图集。当前使用 C# 入口 DLL 提交村民定义，并决定角色何时解锁。照抄示例即可使用自动解锁流程。

## 1. 准备游戏版本与工具

| 准备项 | 用途 |
| --- | --- |
| 支持村民 MOD 的 Windows x64 Mono 游戏版本 | 游戏内测试需要宿主实现 `RegisterVillager` 和 `UnlockVillagerAsync`。使用原始 Spine 文件时，宿主还须支持 `ModVillagerDefinition.RawSpine`。 |
| 与目标游戏匹配的 SDK 引用 | 随套件的工程使用 `创作工程/lib/FrontierTale.ModSDK.dll` 和游戏 `FrontierTale_Data/Managed` 中的运行时程序集。单独复制工程时也可引用匹配版本游戏中的 SDK。 |
| Windows x64 .NET SDK | 用 `dotnet build` 编译 DLL。可安装 .NET 10 SDK，在 PowerShell 中用 `dotnet --list-sdks` 检查安装。 |
| 文本编辑器 | 新建 `.cs`、`.csproj` 和 `.json`。使用 UTF-8 无 BOM，并确认文件扩展名正确。 |

只用原版模板时，可以直接完成第 2 至第 5 节。沿用原版动作时，可按原图集的尺寸和布局替换 PNG。完全自制地图外观需要 Spine 4.2 导出的骨架、图集和贴图。头像和立绘可以先单独制作成透明 PNG。

安装 .NET 时选择 Windows x64 SDK。 [Windows 安装 .NET SDK](https://learn.microsoft.com/en-us/dotnet/core/install/windows)

公开发布前，请用打算提供给玩家的游戏版本重新测试。模组清单里的 `sdkVersion` 是加载协议版本。即使清单使用 `1`，旧版游戏也可能还没有村民接口或原始 Spine 加载功能。 [开拓物语通用模组作者套件](https://github.com/aholic11122/FrontierTale-Modding)

**第一次制作可以直接运行「森林向导」。** 完整解压作者套件，在[村民示例目录](examples/forest-guide)打开终端，执行第 4 节的编译命令。将生成的 `bin/Release/netstandard2.1/Mods/forest-guide` 文件夹复制到游戏「模组 → 本地模组 → 复制路径」显示的目录。启用并重启，进入测试存档，在领地的村民名单中找「森林向导」。想先改一个值，可以把示例源码里的 `HirePrice` 从 100 改为 50，重新编译后用新存档查看雇佣价格。

下载的森林向导工程默认使用青斗篷原创角色，已经做好八个装备栏的外观。招募后点「跟随」，打开背包的「随从」标签。先试着穿上狂战士铠甲、戴黏黏手套，再戴一顶帽子，观察肩、手和头部各自的变化。准备好两枚戒指后可分别戴上，再单独摘下一枚。

想用铜红配色，在 `ForestGuideMod.cs` 把 `Appearance` 改为 `GuideLook.RecoloredSpine`；想从原版角色开始，选 `GuideLook.GameTemplate`。重新编译、安装并重启即可切换。三种路线共用同一个村民 ID。

## 2. 建立目录和清单

在游戏目录外新建工作目录。照着下面的结构建文件。`ForestGuideMod.dll` 会在第 4 节生成，`preview.png` 可留到准备投稿时再做。

```text
ForestGuide/
├─ ForestGuideMod.csproj
├─ ForestGuideMod.cs
└─ forest-guide/
   ├─ manifest.json
   └─ preview.png
```

在 `forest-guide` 里新建 `manifest.json`，写入下面的内容。

```json
{
  "schemaVersion": 1,
  "sdkVersion": 1,
  "type": "code",
  "id": "yourname.forest-guide",
  "version": "1.0.0",
  "title": "森林向导",
  "description": "进入存档后自动解锁，可在领地雇佣的森林向导。",
  "assembly": "ForestGuideMod.dll",
  "entryType": "ForestGuide.ForestGuideMod",
  "files": []
}
```

| 字段 | 填写方法 |
| --- | --- |
| `id` | 模组的唯一 ID。把示例中的 `yourname` 改成自己的英文作者标识。可使用英文字母、数字、点、下划线和连字符。 |
| `version` | 模组自己的发布版本，第一次可以填 `1.0.0`。 |
| `title`、`description` | 模组管理页里的作品名称和介绍。村民本人的名字和简介在 C# 里填写。 |
| `assembly` | 编译生成的 DLL 文件名。 |
| `entryType` | C# 命名空间加类名。本例是 `ForestGuide.ForestGuideMod`。 |
| `files` | DLL 和清单之外的运行资源。使用原版外观时填空数组。稍后把骨架 JSON、图集、各页 PNG、头像和立绘加进这里。 |

将运行文件直接放在 `forest-guide` 根目录，文件名使用英文、数字、点、下划线和连字符，并以字母、数字、下划线或连字符开头。`manifest.json`、入口 DLL 和封面 `preview.png` 由加载器单独处理，`files` 只列其他随包资源。清单支持最多 64 个资源文件，单个资源最多 64 MiB，入口 DLL 最多 16 MiB。

## 3. 写入完整 C# 示例

在工作目录根部新建 `ForestGuideMod.cs`。以下示例用米娅的 NPC 配置作为模板，创建一名有自己身份的新村民。模板提供默认外观、装备和基础属性。示例另设名字、对白、作息、技艺和雇佣价格。

```csharp
using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using FrontierTale.Modding;
using UnityEngine;

namespace ForestGuide
{
    public sealed class ForestGuideMod : GameMod
    {
        #region 注册村民
        private ModContext context;
        private string villagerId;
        private Task<ModVillagerUnlockResult> pendingUnlock;
        private float nextUnlockCheck;

        public override void Load(ModContext modContext)
        {
            context = modContext;

            var definition = new ModVillagerDefinition
            {
                Id = "forest-guide",
                TemplateNpcId = 29000010,
                Name = "森林向导",
                Description = "熟悉林间小路的向导。",
                DailyDialogue = "今天的风是从树林深处吹来的。",
                HirePrice = 100,
                FellingSkill = 6,
                SleepTime = "22_6"
            };

            // 在这一行上面加入自制外观或多语言配置。
            villagerId = context.RegisterVillager(definition);
        }
        #endregion

        #region 存档内自动解锁
        public override void OnFrame()
        {
            if (pendingUnlock != null)
            {
                if (!pendingUnlock.IsCompleted)
                    return;

                var result = pendingUnlock.GetAwaiter().GetResult();
                pendingUnlock = null;
                if (result == ModVillagerUnlockResult.UnknownVillager)
                    throw new InvalidOperationException($"村民定义未加载：{villagerId}");
            }

            if (Time.unscaledTime < nextUnlockCheck)
                return;

            nextUnlockCheck = Time.unscaledTime + 1f;
            pendingUnlock = context.UnlockVillagerAsync(villagerId);
        }

        public override void Unload()
        {
            pendingUnlock = null;
            context = null;
        }
        #endregion
    }
}
```

代码分两步完成入册。`RegisterVillager` 在模组启动时定义角色，返回 `模组ID:村民ID` 形式的完整 ID。`UnlockVillagerAsync` 在当前存档中把角色放进待雇佣名单。示例每秒尝试一次，使玩家切换存档后也能自动入册，只等待一个进行中的请求。游戏会识别已经解锁的同一角色，所以重复检查不会增加人数。

| 解锁结果 | 含义 |
| --- | --- |
| `Unlocked` | 已加入当前存档的待雇佣名单。 |
| `AlreadyUnlocked` | 当前存档已有该村民，保留已有雇佣或随从状态。 |
| `NoActiveSave` | 还在标题界面、读档或切图。等到存档和地图就绪后重试。 |
| `UnknownVillager` | 该角色定义当前未加载。核对注册返回值和模组加载结果。 |

若希望在作者自己的任务、对话或交互结束后才解锁，可在主线程的对应回调中调用 `UnlockVillagerAsync`，用这段逻辑替换示例的自动检查。

## 4. 编译 DLL

在工作目录根部新建 `ForestGuideMod.csproj`。

```xml
<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>netstandard2.1</TargetFramework>
    <AssemblyName>ForestGuideMod</AssemblyName>
    <DisableImplicitFrameworkReferences>true</DisableImplicitFrameworkReferences>
    <NoStdLib>true</NoStdLib>
    <GameManaged>$(GameDir)\FrontierTale_Data\Managed</GameManaged>
    <AuthorSdk Condition="Exists('$(MSBuildThisFileDirectory)../../lib/FrontierTale.ModSDK.dll')">$(MSBuildThisFileDirectory)../../lib/FrontierTale.ModSDK.dll</AuthorSdk>
    <AuthorSdk Condition="'$(AuthorSdk)' == ''">$(GameManaged)/FrontierTale.ModSDK.dll</AuthorSdk>
  </PropertyGroup>

  <ItemGroup>
    <Reference Include="$(GameManaged)/mscorlib.dll;$(GameManaged)/netstandard.dll;$(GameManaged)/System.Core.dll">
      <Private>false</Private>
    </Reference>
    <Reference Include="FrontierTale.ModSDK">
      <HintPath>$(AuthorSdk)</HintPath>
      <Private>false</Private>
    </Reference>
    <Reference Include="UnityEngine.CoreModule">
      <HintPath>$(GameManaged)\UnityEngine.CoreModule.dll</HintPath>
      <Private>false</Private>
    </Reference>
  </ItemGroup>

  <Target Name="CheckGameReferences" BeforeTargets="ResolveAssemblyReferences">
    <Error Condition="'$(GameDir)' == ''"
           Text="请通过 -p:GameDir 指定包含 FrontierTale_Data 的游戏目录。" />
    <Error Condition="!Exists('$(AuthorSdk)')"
           Text="找不到 FrontierTale.ModSDK.dll，请完整解压作者套件或使用匹配版本的游戏。" />
    <Error Condition="!Exists('$(GameManaged)\UnityEngine.CoreModule.dll')"
           Text="找不到 UnityEngine.CoreModule.dll，请检查游戏路径。" />
  </Target>
  <Target Name="PackageVillager" AfterTargets="Build">
    <ItemGroup>
      <VillagerFiles Include="$(MSBuildThisFileDirectory)forest-guide/*" Exclude="$(MSBuildThisFileDirectory)forest-guide/*.dll" />
    </ItemGroup>
    <Copy SourceFiles="$(TargetPath);@(VillagerFiles)" DestinationFolder="$(TargetDir)Mods/forest-guide" />
  </Target>
</Project>
```

在 PowerShell 中进入工作目录。把第一行改成自己的游戏安装路径，路径指向包含 `FrontierTale_Data` 的那一层。

```powershell
$gameDir = 'D:\SteamLibrary\steamapps\common\FrontierTale'
dotnet --list-sdks
dotnet build .\ForestGuideMod.csproj -c Release "-p:GameDir=$gameDir"
```

成品在 `bin/Release/netstandard2.1/Mods/forest-guide`，打开它能看到 `manifest.json` 和 `ForestGuideMod.dll`。把制作的贴图、Spine 数据及可选封面放在源码侧的 `forest-guide` 文件夹，按下文更新清单后重新编译。若删过资源，可在打包前清理成品目录，以便安装包只带清单中的资源和封面。

SDK 和 Unity 程序集用于编译。若出现 `CS1061` 并提示 `RegisterVillager` 或 `RawSpine` 不存在，请核对作者套件与目标游戏版本。[dotnet build 官方文档](https://learn.microsoft.com/zh-cn/dotnet/core/tools/dotnet-build)

## 5. 安装并验证第一名村民

1. 在主菜单的「模组 → 本地模组」复制本地目录路径，把编译产物中的 `forest-guide` 文件夹整体放进去。安装后的清单应位于 `Mods/forest-guide/manifest.json`。
2. 启动游戏，在「模组 → 本地」启用「森林向导」，然后重启游戏。每次替换 DLL、清单或素材后都重启再测。
3. 进入测试存档，回到领地打开村民面板。等地图加载结束，确认列表里只有一名「森林向导」。
4. 用原版面板雇佣她，示例价格是 100。测试派工，再切换为随从，确认角色可跟随并参加原版战斗。
5. 保存测试档，重启并读档，检查雇佣状态和装备是否恢复。再次进入这个档时仍应只有一名森林向导。

测试用 Unity 工程时，本地目录是工程根目录下的 `Mods`。日常安装和制作原始资源模组都可以在 Windows 玩家版完成。

## 6. 制作自定义外观

### 沿用原版骨架和动作，仅换贴图

将替换图 `guide-skin.png` 放到模组根目录，在 `manifest.json` 的 `files` 里加入这个文件名。在 `RegisterVillager` 前添加下面的配置，留空 `Bundle`。

```csharp
definition.AtlasTextures = new System.Collections.Generic.Dictionary<string, string>
{
    ["ZJ"] = "guide-skin.png"
};
```

`ZJ` 是原版图集的一页，尺寸为 2048 × 2041。键名使用原贴图资源名并区分大小写。替换图要沿用原图的尺寸、部件坐标和 Alpha 格式。只需要填要替换的页，其他页继续引用模板资源。骨架、动作、材质和装备附件沿用原版。

### 使用原始 Spine 文件制作独立外观

要自制地图角色，先准备 Spine 4.2 骨架。导出时选标准 `JSON`，勾选 `Pack` 同时打包纹理图集，输出 PNG 页。最终需要 `.json`、`.atlas` 和图集里的每一个 `.png`。如果拿到的是较早版本的素材，应从可用的 Spine 工程重新导出 4.2，或先完成版本转换并预览动画。只改版本号无法转换旧格式。 [Spine 官方导出说明](https://us.esotericsoftware.com/spine-export/) · [图集打包设置](https://en.esotericsoftware.com/spine-texture-packer)

### 放置文件

假设你的图集只用一页，文件如下。若 `.atlas` 还列了 `guide-sheet2.png`，也将它放到同一目录并写入 `files`。图集里的每个页文件名与实际 PNG 一致，包含大小写。若改名，同步改图集记录。原始资源模式的图集后缀用 `.atlas`。

```text
forest-guide/
├─ manifest.json
├─ ForestGuideMod.dll
├─ guide.json
├─ guide.atlas
├─ guide-sheet.png
├─ guide-avatar.png
├─ guide-portrait.png
└─ preview.png
```

把清单中的 `files` 改成以下内容。

```json
"files": [
  "guide.json",
  "guide.atlas",
  "guide-sheet.png",
  "guide-avatar.png",
  "guide-portrait.png"
]
```

### 指定骨架与动画

在 `ForestGuideMod.cs` 的 `RegisterVillager` 调用前插入下面的配置。示例假设 Spine 中的动作名为 `idle`、`move`、`work`、`sleep`、`die`、`hurt` 和 `attack`。将等号右侧的值改成你自己的 Spine 动作名。若素材只有一个朝向，可把同类的 `FS` 和 `BS` 映射到同一段动作。

```csharp
definition.RawSpine = new ModVillagerRawSpine
{
    SkeletonJson = "guide.json",
    Atlas = "guide.atlas",
    StandingHeight = 3.0f  // 接近普通村民的站立身高
};

definition.Avatar = "guide-avatar.png";
definition.Portrait = "guide-portrait.png";

definition.Animations = new Dictionary<string, string>
{
    ["idle_FS"] = "idle",
    ["idle_BS"] = "idle",
    ["run_FS"] = "move",
    ["run_BS"] = "move",
    ["gather"] = "work",
    ["gather2"] = "work",
    ["Watering"] = "work",
    ["attack_FuTou_FS"] = "work",
    ["attack_GaoZi_FS"] = "work",
    ["attack_WQ2_FS"] = "work",
    ["attack_WQ2_BS"] = "work",
    ["sleep"] = "sleep",
    ["die"] = "die",
    ["hurt"] = "hurt",
    ["attack"] = "attack"
};
```

| 游戏动作名 | 要准备的动画 |
| --- | --- |
| `idle_FS`、`idle_BS` | 两个朝向的待机。 |
| `run_FS`、`run_BS` | 两个朝向的移动。角色位移由游戏处理，优先做原地步态，检查画面里脚底是否漂移。 |
| `gather`、`gather2`、`Watering` | 通用工作、照料动物和浇水。可先共用一段工作动作。 |
| `attack_FuTou_FS`、`attack_GaoZi_FS` | 斧头开垦和镐子开垦。 |
| `attack_WQ2_FS`、`attack_WQ2_BS` | 建造和协助采集会用到，部分武器攻击也会走这些动作。若为武器提供专用映射，要同时检查工作表现和攻击时机。 |
| `sleep`、`die` | 入睡与倒地。睡眠动作结尾要保留可见的卧姿，读档恢复睡眠时会直接用结束姿势。 |
| `attack`、`attack_FS`、`attack_BS` | 全武器可共用一个 `attack`。若绘制了正面和背面两种攻击，分别映射 `attack_FS` 和 `attack_BS`。单种武器可用 `attack_WQ数字_FS`、`attack_WQ数字_BS` 覆盖。旧包的 `attack_WQ0_FS`、`attack_WQ0_BS` 继续可用。 |
| `hurt`、`hold_WQ数字_FS`、`hold_WQ数字_BS` | 可选的受击与持武器姿态。 |

动作名区分大小写，尤其是 `Watering`。骨架已有游戏原名的动作时，那一项可省略映射。如果素材没有受击动作，可省略 `hurt`。只做头像或立绘时，可保留原版地图外观，仅填写 `Avatar`、`Portrait` 并声明对应 PNG。

### 八个装备栏怎样显示在角色身上

可以直接编译完整示例体验，也可以只给自己的角色做一顶帽子或一套衣服。装备的战斗属性仍由游戏按玩家实际穿戴的道具结算。下面的设置只决定穿上以后画什么。测试八槽换装时，请使用已经支持按装备编号显示外观的游戏客户端。旧版客户端要先更新游戏，再重启加载模组。

| 背包位置 | 作者使用的键 | 可以把美术放在哪里 |
| --- | --- | --- |
| 武器 | `Weapon` | 武器挂在手骨，使用游戏武器时保留 `WuQi` 握点。右侧「默认武器」是空手时回到的那把武器。 |
| 衣服 | `Clothes` | 衣身、护胸和肩甲跟躯干，分别准备正面和背面。 |
| 鞋子 | `Leg` | 两只靴子各跟一条腿，迈步时交错运动。 |
| 手套 | `Hand` | 左右手分别戴上，握柄的位置留在手心。 |
| 饰品 | `Accessory` | 可画胸前的项链、护符或胸针。 |
| 头饰 | `Headwear` | 帽子、羽饰跟着头动，转身时仍保留角色自己的脸和头发。 |
| 第一枚戒指 | `LeftRing` | 在一只手上建独立的戒指插槽。 |
| 第二枚戒指 | `RightRing` | 在另一只手上建另一个插槽。这样即使同时戴两枚同款戒指，也能分别显示、分别摘下。 |

**只做两件装备**时，先在自己的 Spine 骨架中画好两套皮肤，再把道具编号指向它们。使用随游戏发布的稳定道具 ID。下例用的是森林向导已经画好的皮肤名，可以直接在它的注册代码中试用。

```csharp
definition.EquipmentSkins = new Dictionary<string, string>
{
    ["Clothes/10010530"] = "gear/berserker", // 狂战士铠甲
    ["Hand/10010977"] = "gear/sticky"        // 黏黏手套
};
```

**要做完整换装**时可照用示例里的 `FittedGearExample.FittedGearMap.Create()`。按中文名称在索引中找到装备，在映射表里找到它所用的皮肤，再修改部件。索引收录这个版本可给随从穿戴的 222 件具名道具。武器直接取游戏内的武器外观，其余 103 件由示例提供合身造型。11 种戒指分别配有左右手外观。[装备名称和道具 ID](examples/forest-guide/equipment-index.json) · [完整换装映射](examples/forest-guide/FittedGearMap.cs)

如果想给 AI 一个小任务，可以让它只改狂战士铠甲的肩部轮廓，并保持其他装备原样。美术源文件和映射表都在 `examples/forest-guide`。在该目录运行 `python courier_art.py --output my-art --write-mappings FittedGearMap.cs` 可重新生成图集、骨架和对应的 C# 映射表。把 `my-art` 中清单声明的文件放回 `forest-guide` 素材目录，再编译和试玩。图案绘制需要 Pillow，直接编译现成示例只需第 1 节的编译工具。[装备美术源码](examples/forest-guide/courier_gear.py)

### 调整比例、透明边缘和武器

想亲手试一次衣服怎么画，可以从森林向导的蓝灰色衬衣开始。示例已经带好两位角色的美术。若要改图，在 `examples/forest-guide` 打开终端，安装 Python 的 Pillow 后，运行 `python courier_art.py --output my-art`。新目录里会生成骨架、图集和肖像，编辑原工程前可以先留一份作对照。[森林向导美术生成源码](examples/forest-guide/courier_art.py)

例如，把源码中 `gear-coat` 肩部的蓝灰色改成紫色，再生成一次。将 `my-art` 中与清单 `files` 同名的文件复制到 `forest-guide` 素材目录，按第 4 节重新构建、安装并重启。穿上「粗布衬衣」应看到新的肩色，换上「探索者皮甲」应看到另一件皮甲。沿用示例图集时可直接编译。

- **先定身高，再看脚底。** 做普通身形的原创随从，可以从 `RawSpine.StandingHeight = 3.0f` 开始。游戏在注册时测量正面待机动作第一帧的可见附件，然后等比缩放骨长、皮肤附件和动作位移。把两脚落点画在骨架原点的 Y = 0 附近，第一帧只展示正常站姿，让特效、过头的武器在后面的动作中出现。小个子或巨人可填写自己的身高。沿用游戏骨架换贴图时，直接保留模板的比例。
- **进游戏对照。** 把新村民与原版村民放在同一块平地、同一镜头下，看头顶和脚底。然后在角色页点跟随，换武器走几步并攻击。身高应和领地里一致，握点应随手骨运动。曾经按每像素大小制作的旧包可以继续用 `Scale`（默认 `0.01f`）。`StandingHeight` 和新增的角色档案字段需要游戏自带的 SDK 提供对应属性，给旧客户端制作时使用对应版本支持的字段。
- **透明边缘。** 游戏默认按图集每页的 `pma` 标志识别预乘 Alpha。没有标志的页按直通 Alpha 处理。如果贴图导出选项与图集标志不一致，在 `RawSpine` 中将 `PremultipliedAlpha` 明确设为 `true` 或 `false`。先确认贴图导出选项，再调整这个开关。
- **基础皮肤。** 多套皮肤可以用 `BodySkin` 选择一套。填 Spine 里的皮肤名，普通默认皮肤可以留空。
- **只换贴图。** 沿用模板骨架时保留它的插槽、动作和装备皮肤。把一个村民设为随从，在武器栏装上平底锅，检查她手上是否出现锅，再换另一把武器。
- **给原创骨架装上游戏武器。** 在 Spine 的手骨下建一个插槽，取名 `WuQi`，设置姿势中的附件名也填 `WuQi`。手骨可以叫自己的名字。在挥击、走路等动作中给这根骨打关键帧。游戏换装时把当前武器的原版附件挂到这个槽，挥动哪只手、握把的朝向和手指的前后层次由你的骨架决定。下面是 Spine 骨架文件中一项插槽的写法，`grip` 是作者已建好的骨骼。

  ```json
  {"name":"WuQi","bone":"grip","attachment":"WuQi"}
  ```

- **让衣服合身。** 对着自己的角色绘制穿衣后的身体、戴手套的手和穿鞋的脚。在 Spine 中把这些部件放入三套皮肤，使用角色原有的槽、附件名和骨骼。举例说，斗篷的正面附件叫 `coat`，背面叫 `coat-back`，新皮肤就在这两个位置各放一张合身的图。让手脚分别跟随对应的手骨和脚骨。未制作某部位的适配皮肤时，玩家仍可装备它并获得属性，外观保留作者画的身体。
- **给一类装备共用外观，也给喜欢的单件画专属款。** 以下设置使一般衣服穿上短外套，装备探索者皮甲时显示专属皮衣。手套和鞋各有一套通用款式。游戏会先找单件的精确映射，再找角色骨架内与该装备同名的皮肤，最后查找对应的通用款式。脱下装备会恢复原造型。

  ```csharp
  definition.EquipmentSkins = new Dictionary<string, string>
  {
      ["Clothes/*"] = "gear/clothes",
      ["Hand/*"] = "gear/gloves",
      ["Leg/*"] = "gear/boots",
      ["Clothes/Cloth_TanSuoZhePiJia"] = "gear/workcoat"
  };
  ```

- **验证换装。** 先记下空装备时的模样，依次穿粗布衬衣、换探索者皮甲，再脱下。转身、走几步、挥一次武器，检查衣领一直跟肩、鞋跟脚、手套跟手。要给平底锅画专属款可再加 `definition.EquipmentSkins["Weapon/WQ2_PingDiGuo"] = "my-pan"`；其他武器会继续使用手骨上的游戏武器。卸下手持武器后，随从按游戏规则切回默认武器。
- **远程与命中。** `ProjectileBone` 可填枪口或持弓发射点的骨骼名。攻击动画可以加一个 `pre_attack_split` 事件，让游戏按这一帧安排命中或发射。省略此事件时沿用现有的零前摇处理。先试常规攻击，再试你准备支持的远程武器。

完成修改后，重新编译 DLL，复制整份模组目录，重启并沿用第 5 节的测试流程。已有匹配游戏版本的 Windows AssetBundle 时，仍可用 `Bundle` 和 `SkeletonData` 加载。选用这一方式时，`Avatar`、`Portrait` 填包内资源路径，清单声明 `.bundle`。同一角色地图外观从 `RawSpine`、`SkeletonData` 或 `AtlasTextures` 中选一种，`AtlasTextures` 用于沿用原版骨架并替换原版图集页。

## 7. 设置名字、作息和能力

| 字段 | 用途 |
| --- | --- |
| `Id` | 模组内唯一的村民短 ID。使用 1 至 80 位英文字母、数字、点、下划线和连字符，区分大小写。 |
| `TemplateNpcId` | 原版模板的 NPC 配置 ID，示例用 `29000010`。工作技艺、基础战斗属性等未覆盖字段按模板取值。 |
| `Name`、`Description` | 角色名和村民面板简介。必填 `Name`。 |
| `Age`、`Race`、`Sign`、`Personality` | 角色页的年龄、种族、星座、人格。年龄以岁为单位，填非负整数。后三项写面向玩家的名称。未填写的身份项目显示「—」。 |
| `AbilityDescription` | 在「能力」下说明这名村民实际上能做什么，例如「伐木技艺 6，可到伐木场工作」。另在 `FellingSkill` 填 6 使派工生效。留空时收起该栏，个人简介仍显示在「信息」里。 |
| `DailyDialogue` | 一条可重复交谈的日常对白。 |
| `HirePrice` | 雇佣价格，填非负整数。`0` 表示免费。 |
| `SleepTime` | 格式为 `开始小时_结束小时`。`22_6` 表示 22 点至次日 6 点，`0_0` 表示不睡觉。省略该字段时继承模板作息。 |
| `BuildSpeed`、`MagicSkill`、`ClearSkill` | 建造、魔法和清洁技艺，用非负整数覆盖模板值。 |
| `WormSkill`、`ExploitSkill`、`FellingSkill`、`BreedSkill`、`PlantingSkill` | 养虫、开采、伐木、养殖和种植技艺。 |
| `MaxHealth`、`MaxMana`、`Attack`、`MoveSpeed` | 生命、魔力、基础攻击和移动速度。生命与移动速度须为正数，魔力和攻击可填零。 |

要做一位只擅长伐木的村民，可以在注册前这样填写。工作数值大于 0 时，角色页显示对应的技艺图标。省略某项工作数值会沿用模板能力。填 0 可关闭那项技艺。

```csharp
definition.Age = 32;
definition.Race = "人类";
definition.Sign = "金牛座";
definition.Personality = "沉稳";
definition.AbilityDescription = "伐木技艺 6，可到伐木场工作。";
definition.FellingSkill = 6;
definition.MagicSkill = definition.ClearSkill = definition.WormSkill = 0;
definition.ExploitSkill = definition.BreedSkill = definition.PlantingSkill = 0;
```

要做多语言，在注册前补上下面的配置。`zh_CN`、`zh_TW`、`en_US`、`ja_JP` 均可使用。角色切换语言时按对应翻译显示，缺少的字段使用原文。

```csharp
definition.Translations = new Dictionary<string, ModVillagerTranslation>
{
    ["en_US"] = new ModVillagerTranslation
    {
        Name = "Forest Guide",
        Description = "A guide who knows the forest paths.",
        Race = "Human", Sign = "Taurus", Personality = "Steadfast",
        AbilityDescription = "Felling 6. This guide can work at the lumber mill.",
        DailyDialogue = "The wind is coming from deep in the forest today."
    }
};
```

雇佣、装备、派工、离线工作和随从战斗沿用游戏规则。作者可用 C# 决定自己的解锁条件。双持独立冷却、替玩家挡致命伤等专属机制需要对应的装备或战斗扩展能力。

## 8. 更新与存档兼容

- 发布后保留清单 `id` 和村民定义 `Id`。游戏用两个 ID 组成的完整身份识别存档里的角色。更名时改显示名，更新时递增清单版本。
- 停用 MOD 后读档，游戏暂存角色、装备和雇佣状态。MOD 重新启用后读档，可恢复同一实例。原来的随从仍可用且玩家没有选用另一名随从时，游戏会尝试恢复原选择。
- 先在专用测试档验证更新。依次试一遍「旧版存档读入新版」「停用后读档」「重新启用后读档」，检查角色数量、雇佣状态、装备和随从选择。

## 9. 打包与投稿

1. 为测试过的安装目录准备 `preview.png`。投稿封面用小于 1 MiB、宽高均不超过 2048 像素的 PNG。封面可展示地图上的角色，头像和立绘使用各自的文件。
2. 压缩整个 `forest-guide` 文件夹。解压后应有一层模组目录，打开这一层就能看到 `manifest.json`、DLL 和已声明的资源。`.cs`、`.csproj`、编译缓存和游戏程序集留在开发目录。
3. 本地验证通过后，从主菜单「模组 → 本地」选择作品，打开投稿界面，填写标题、简介、封面和可见度。首次投稿按 Steam 提示完成协议步骤。用有权发布的素材，并按授权要求标记作者与来源。
4. 发布说明写清适用的游戏版本、解锁方式、雇佣价格、角色特色和更新内容。更新同一作品时沿用原模组 ID，并使用原投稿账号操作。

公开前可先用私有作品自测，或通过非公开作品链接请其他玩家验证订阅。测试时只启用一个来源的同 ID 模组，便于确认游戏载入的是哪一份文件。

## 10. 常见问题

| 现象 | 先检查什么 |
| --- | --- |
| `dotnet` 找不到，或 `dotnet --list-sdks` 没有结果 | 确认安装的是 .NET SDK，安装后重新打开 PowerShell。 |
| 编译找不到 `FrontierTale.Modding` 或 `RegisterVillager` | 检查 `GameDir` 是否包含 `FrontierTale_Data`，以及 `Managed` 内的 SDK 是否与目标游戏相配。 |
| 本地模组列表没有作品 | 看 `Mods/forest-guide/manifest.json` 是否多套了一层，确认清单是有效 JSON。 |
| 模组存在但启动失败 | 核对 `assembly`、`entryType` 和 DLL 的文件名、命名空间及类名。确认使用含村民接口的游戏版本。 |
| 模组已启用但面板没有角色 | 启用后重启游戏，等存档与地图就绪。检查代码是否实际调用了解锁接口，以及是否一直返回 `NoActiveSave`。 |
| 报缺少 `.atlas` 或 PNG | 按清单核对每一个资源，再检查 `.atlas` 内的页文件名和 PNG 的实际名字。 |
| 报 `requires Spine 4.2 JSON` | 核对骨架导出版本，使用 4.2 导出或正确转换旧素材。 |
| 报 `missing action` 或武器动作异常 | 看提示里的动作名，再核对 `Animations` 的左右两侧。检查朝向、大小写，以及 `pre_attack_split` 是否放在实际出手帧。 |
| 角色轮廓发黑、发白或有光边 | 核对贴图的预乘 Alpha 导出设置、atlas 的 `pma` 标记和 `PremultipliedAlpha`。 |
| 装了武器却看不到 | 先在随从状态确认手持武器，再查导出的骨架是否有 `WuQi` 插槽、设置姿势附件 `WuQi`，以及挥击动作是否移动该手骨。使用自绘皮肤时，核对 `EquipmentSkins` 映射和槽的附件名。 |
| 穿上衣服没有变样，或者转身时衣服消失 | 原创骨架需提供对应部位的皮肤。查 `EquipmentSkins` 的单件名或 `Clothes/*`，以及皮肤中正、背面附件名与动画切换的名称。只换原版骨架贴图的村民沿用游戏的装备外观。 |

报告问题时附上游戏版本、MOD 版本、清单、出现问题的动作名，以及从启动游戏到出现问题的操作步骤。先用第 3 节的原版模板版测试，如果模板版可雇佣，再逐一接回头像、骨架和动作，比较哪一步首次出错。
