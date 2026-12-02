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
