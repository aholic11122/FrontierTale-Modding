using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using FrontierTale.Modding;
using UnityEngine;

namespace ForestGuide
{
    public sealed class ForestGuideMod : GameMod
    {
        // 一次选择一种外观再编译，村民 ID、存档身份和招募逻辑都沿用同一份。
        private enum GuideLook { GameTemplate, OriginalSpine, RecoloredSpine }
        private static readonly GuideLook Appearance = GuideLook.GameTemplate;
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
                Age = 26,
                Race = "人类",
                FellingSkill = 6,
                AbilityDescription = "擅长伐木，伐木技艺为 6。",
                // 其余工作显式设为零，让角色页和派工只显示向导会做的工作。
                BuildSpeed = 0, MagicSkill = 0, ClearSkill = 0,
                WormSkill = 0, ExploitSkill = 0, BreedSkill = 0, PlantingSkill = 0,
                SleepTime = "22_6"
            };

            // 在这一行上面加入自制外观或多语言配置。
            if (Appearance != GuideLook.GameTemplate)
            {
                bool recolored = Appearance == GuideLook.RecoloredSpine;
                definition.RawSpine = new ModVillagerRawSpine
                {
                    SkeletonJson = "courier.json",
                    Atlas = recolored ? "smith.atlas" : "courier.atlas",
                    StandingHeight = 3.0f
                };
                // 远程武器从持握骨的位置发射，和手里的武器同步移动。
                definition.ProjectileBone = "grip";
                // 用向导自己的身体、手和脚画衣物；探索者皮甲另用一套专属衣装。
                definition.EquipmentSkins = new Dictionary<string, string>
                {
                    ["Clothes/*"] = "gear/clothes", ["Hand/*"] = "gear/gloves", ["Leg/*"] = "gear/boots",
                    ["Clothes/Cloth_TanSuoZhePiJia"] = "gear/workcoat"
                };
                definition.Avatar = recolored ? "smith-avatar.png" : "courier-avatar.png";
                definition.Portrait = recolored ? "smith-portrait.png" : "courier-portrait.png";
                definition.Animations = new Dictionary<string, string>
                {
                    ["idle_FS"] = "idle", ["idle_BS"] = "idle-back",
                    ["run_FS"] = "move", ["run_BS"] = "move-back",
                    ["gather"] = "work", ["gather2"] = "work", ["Watering"] = "work",
                    ["attack_FuTou_FS"] = "work", ["attack_GaoZi_FS"] = "work",
                    ["attack_FuTou_BS"] = "work-back", ["attack_GaoZi_BS"] = "work-back",
                    ["attack_FS"] = "attack", ["attack_BS"] = "attack-back"
                };
            }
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
