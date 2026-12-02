using System.Collections.Generic;
using FrontierTale.Modding;
using UnityEngine;

namespace Example.MonsterMod
{
    // 符文示例使用同一工程编译，单独的清单和原创贴图随 rune 包分发。
    public sealed class RuneMod : GameMod
    {
        public override void Load(ModContext context)
        {
            var mark=context.RegisterBuff(new ModBuffDefinition {
                Id="mark",Name="符文标记",Kind=ModBuffKind.Harmful,Duration=2f,MaxStacks=1,
                AttributeAdjustments=new Dictionary<string,float>{{"MoveSpeedPercent",-10f}}
            });
            var strike=context.RegisterSkill(new ModSkillDefinition {
                Id="strike",Name="符文打击",Trigger=ModSkillTrigger.AttackHit,Cooldown=4f,Damage=1f,BuffId=mark
            });
            RegisterAppearance(context, "rune", "林间符文", "rune.atlas", strike);
            RegisterAppearance(context, "amber", "琥珀符文", "amber.atlas", strike);
        }

        // 两种外观共用骨骼、动作、尺寸与技能；图集分别指向各自的 PNG。
        private static void RegisterAppearance(ModContext context, string id, string name, string atlas, string strike)
        {
            context.RegisterMonster(new ModMonsterDefinition {
                Id=id,Name=name,TemplateMonsterId=1,Attack=1f,PatrolRadius=2f,
                RawSpine=new ModRawSpine{SkeletonJson="rune.json",Atlas=atlas,Scale=.03f},
                Animations=new Dictionary<string,string>{{"move","glide"},{"attack","pulse"},{"die","extinguish"}},
                BleedBone="body",BehaviorFactory=()=>new RuneBehavior(),SkillIds=new[]{strike}
            });
        }
    }

    // 角色靠近时每四秒命中一次，并由宿主技能结算标记。
    public sealed class RuneBehavior : ModMonsterBehavior
    {
        private const float Range = 1.5f; // 双翼展开时的近身命中距离。
        private const float Contact = .36f; // pulse 动画双翼伸到最远的接触帧。
        private const float Recovery = .68f; // 收翼完成时主动切回待机。
        private float cooldown; // 两次攻击起手之间的间隔。
        private float rest; // 到达巡逻点后稍作停留。
        private bool patrolling; // 当前实例已经开始巡逻寻路。
        private bool attacking; // 当前实例正在出招。
        private bool checkedContact; // 同一动作只判定一次命中，目标可以躲开。
        private Transform lockedTarget; // 起手时的目标，挥空后不转移伤害。

        public override void OnStart(MonsterContext monster)
        {
            cooldown = 1f;
            rest = 1f;
            attacking = patrolling = false;
            lockedTarget = null;
            monster.PlayAnimation("idle", true);
        }

        // 巡逻使用宿主路径和移动动画，近身时先停步再出招。
        public override void OnUpdate(MonsterContext monster, float deltaTime)
        {
            cooldown -= deltaTime;
            if (attacking)
            {
                // 读取真实轨道时间，动画被打断时取消本轮剩余的命中。
                if (monster.TryGetAnimationTime("attack", out float seconds))
                {
                    if (seconds >= Contact && !checkedContact)
                    {
                        checkedContact = true;
                        if (lockedTarget && monster.Target == lockedTarget &&
                            Vector3.Distance(lockedTarget.position, monster.Position) <= Range)
                            monster.AttackTarget();
                    }
                    if (seconds < Recovery) return;
                    monster.PlayAnimation("idle", true);
                }
                attacking = false;
                lockedTarget = null;
                rest = 1f;
            }

            var target = monster.Target;
            if (target && Vector3.Distance(target.position, monster.Position) <= Range)
            {
                if (patrolling)
                {
                    monster.Stop();
                    monster.PlayAnimation("idle", true);
                    patrolling = false;
                }
                if (cooldown <= 0f)
                {
                    monster.FaceTowards(target.position);
                    attacking = monster.PlayAnimation("attack", false, restore: false);
                    lockedTarget = target;
                    checkedContact = false;
                    cooldown = 4f;
                }
                return;
            }

            if (patrolling)
            {
                if (monster.ContinuePatrol()) return;
                monster.Stop();
                monster.PlayAnimation("idle", true);
                patrolling = false;
                rest = 1f;
            }
            rest -= deltaTime;
            if (rest > 0f) return;
            patrolling = monster.BeginPatrol();
            rest = 1f;
        }

        public override void OnStop(MonsterContext monster)
        {
            attacking = patrolling = false;
            lockedTarget = null;
            monster.Stop();
        }
    }
}
