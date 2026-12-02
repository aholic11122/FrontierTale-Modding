using System;
using System.Collections.Generic;
using UnityEngine;

namespace FrontierTale.Modding
{
    #region Definitions

    public enum ModSkillTrigger { Manual, Auto, AttackHit, HealthChanged }
    public enum ModSkillEvent { Started, Prepared, Released, Ended, Cancelled }
    public enum ModBuffKind { Beneficial, Harmful, Other }
    public enum ModBuffEvent { Applied, Tick, StacksChanged, Refreshed, DamageTaken, DamageDealt, Removed }

    public sealed class ModSkillDefinition
    {
        public string Id;
        public string Name;
        public ModSkillTrigger Trigger;
        public float Cooldown = 3f;
        public float AutoInterval = 2f;
        public float Damage;
        public float Radius;
        public string BuffId;
    }

    public sealed class ModBuffDefinition
    {
        public string Id;
        public string Name;
        public string Description;
        public ModBuffKind Kind = ModBuffKind.Other;
        public float Duration = 3f;
        public float TickInterval;
        public float DamagePerTick;
        public int MaxStacks = 1;
        public Dictionary<string, float> AttributeAdjustments;
    }

    #endregion

    #region Effect and cast lifetime

    /// <summary>A new effect can be created for each cast.</summary>
    public abstract class ModSkillEffect
    {
        public abstract void OnEvent(ModSkillEvent skillEvent, ModCombatContext context);
    }

    /// <summary>A new effect can be created for each applied Buff instance.</summary>
    public abstract class ModBuffEffect
    {
        public abstract void OnEvent(ModBuffEvent buffEvent, ModCombatContext context);
    }

    /// <summary>Keep the returned handle until the behavior node ends or is interrupted.</summary>
    public abstract class ModSkillCast : IDisposable
    {
        public abstract bool Prepare();
        public virtual bool Prepare(Vector3 position) => Prepare();
        public abstract bool Release();
        public abstract void Cancel();
        public abstract void Dispose();
    }

    #endregion

    #region Combat context

    public abstract class ModCombatContext
    {
        public abstract string Id { get; }
        public abstract bool IsActive { get; }
        public abstract Transform Source { get; }
        public abstract Transform Target { get; }
        public abstract Vector3 Position { get; }
        public virtual Vector3? PreparedPosition => null;
        public abstract float HealthRatio { get; }
        public abstract int Stacks { get; }
        public abstract Transform Other { get; }
        public abstract float DamageResult { get; }

        public abstract Transform[] FindEnemies(Vector3 center, float radius);
        public abstract bool DealDamage(Transform target, float amount);
        public abstract bool ApplyBuff(string buffId, Transform target);
        public abstract bool RemoveBuff(string buffId, Transform target);
        public abstract void OnCleanup(Action cleanup);
    }

    #endregion
}
