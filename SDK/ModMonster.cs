using System;
using System.Collections.Generic;
using UnityEngine;

namespace FrontierTale.Modding
{
    public sealed class ModMonsterDefinition
    {
        #region Identity and gameplay

        public string Id;
        public string Name;
        public int TemplateMonsterId;
        public ulong[] SpawnPools;
        public ulong DropId;
        public ulong BeastDropId;
        public float? MaxHealth;
        public float? Attack;
        public float? MoveSpeed;
        public float? PatrolRadius;
        public string[] SkillIds;
        public float ModelScale = 1f;
        public bool IsBoss;
        public string FixedSpawnMap;
        public Vector3 FixedSpawnPosition;

        #endregion

        #region Resources

        public string Bundle;
        public string BehaviorTree;
        public string SkeletonData;
        /// <summary>Load a Spine 4.2 JSON, atlas, and its PNG pages from the mod package.</summary>
        public ModRawSpine RawSpine;
        /// <summary>Use the native template's Spine appearance and animation data.</summary>
        public bool UseTemplateAppearance;
        /// <summary>Use the built-in tree and return a new behavior object for each monster.</summary>
        public Func<ModMonsterBehavior> BehaviorFactory;
        public string BleedBone;
        public Dictionary<string, string> Animations;

        #endregion
    }

    public sealed class ModRawSpine
    {
        #region Spine source

        public string SkeletonJson { get; set; }
        public string Atlas { get; set; }
        public float Scale { get; set; } = 0.01f;
        /// <summary>When unset, use each atlas page's pma setting.</summary>
        public bool? PremultipliedAlpha { get; set; }

        #endregion
    }

    /// <summary>Behavior driven by the host tree. Each spawned monster owns a separate instance.</summary>
    public abstract class ModMonsterBehavior
    {
        #region Lifecycle

        public virtual void OnStart(MonsterContext monster) { }
        public abstract void OnUpdate(MonsterContext monster, float deltaTime);
        public virtual void OnStop(MonsterContext monster) { }

        #endregion
    }

    /// <summary>Access to the monster instance that owns a behavior tree node.</summary>
    public abstract class MonsterContext
    {
        #region Instance and state

        public static MonsterContext From(Component owner)
            => owner ? owner.GetComponent<MonsterContextBinding>()?.Context : null;

        public abstract string Id { get; }
        public abstract bool IsAlive { get; }
        public abstract float HealthRatio { get; }
        public abstract Vector3 Position { get; }
        public abstract Transform Target { get; }

        #endregion

        #region Actions

        public abstract bool MoveTo(Vector3 destination);
        public virtual void FaceTowards(Vector3 position) { }
        public virtual bool TryBeginAttackDash(Vector3 destination, out Vector3 landing)
        {
            landing = Position;
            return false;
        }
        public virtual bool AdvanceAttackDash(float progress) => false;
        public virtual void CancelAttackDash() { }
        public virtual bool HasMovementPath => false;
        public virtual bool BeginPatrol() => false;
        public virtual bool ContinuePatrol() => false;
        public virtual bool CanSeeTarget(float range, float angle) => false;
        public virtual bool SetResponding(bool responding) => false;
        public abstract bool Stop();
        public abstract bool PlayAnimation(string action, bool loop = false);
        public virtual bool PlayAnimation(string action, bool loop, bool restore) => PlayAnimation(action, loop);
        public virtual bool TryGetAnimationTime(string action, out float time)
        {
            time = 0f;
            return false;
        }
        public abstract bool AttackTarget();
        public abstract bool RequestDeath();
        public virtual ModSkillCast BeginSkillCast(string skillId, Transform target = null) => null;
        public virtual bool ApplyBuff(string buffId, Transform target = null) => false;

        #endregion
    }
}
