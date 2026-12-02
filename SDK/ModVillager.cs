using System.Collections.Generic;

namespace FrontierTale.Modding
{
    public sealed class ModVillagerDefinition
    {
        #region 身份、雇佣与本地化
        public string Id { get; set; }
        public ulong TemplateNpcId { get; set; }
        public string Name { get; set; }
        public string Description { get; set; }
        public string DailyDialogue { get; set; }
        // 语言代码沿用游戏，例如 zh_CN、zh_TW、en_US、ja_JP。
        public IDictionary<string, ModVillagerTranslation> Translations { get; set; }
        public int HirePrice { get; set; }
        #endregion

        #region 外观资源和动作
        public string Bundle { get; set; }
        public string Avatar { get; set; }
        public string Portrait { get; set; }
        public string SkeletonData { get; set; }
        public ModVillagerRawSpine RawSpine { get; set; }
        public string BodySkin { get; set; }
        // 原版 atlas 页贴图名 → 同布局的替换贴图资源路径。指定自定义骨架时无需使用。
        public IDictionary<string, string> AtlasTextures { get; set; }
        // 游戏动作名 → 模组动画名。attack 可用作各武器攻击动作的共同后备。
        public IDictionary<string, string> Animations { get; set; }
        // 原版装备皮肤路径 → 新骨架皮肤名，该皮肤的附件决定装备显示的插槽。
        public IDictionary<string, string> EquipmentSkins { get; set; }
        public string ProjectileBone { get; set; }
        #endregion

        #region 工作、作息和战斗属性
        public string SleepTime { get; set; }
        public int? BuildSpeed { get; set; }
        public int? MagicSkill { get; set; }
        public int? ClearSkill { get; set; }
        public int? WormSkill { get; set; }
        public int? ExploitSkill { get; set; }
        public int? FellingSkill { get; set; }
        public int? BreedSkill { get; set; }
        public int? PlantingSkill { get; set; }
        public float? MaxHealth { get; set; }
        public float? MaxMana { get; set; }
        public float? Attack { get; set; }
        public float? MoveSpeed { get; set; }
        #endregion
    }

    public sealed class ModVillagerRawSpine
    {
        #region Spine 原始资源
        public string SkeletonJson { get; set; }
        public string Atlas { get; set; }
        public float Scale { get; set; } = 0.01f;
        // 留空时逐页读取 atlas 的 pma 标记；未标记的页面按直通 Alpha PNG 处理。
        public bool? PremultipliedAlpha { get; set; }
        #endregion
    }

    public sealed class ModVillagerTranslation
    {
        public string Name { get; set; }
        public string Description { get; set; }
        public string DailyDialogue { get; set; }
    }

    public enum ModVillagerUnlockResult
    {
        Unlocked,
        AlreadyUnlocked,
        UnknownVillager,
        NoActiveSave
    }
}
