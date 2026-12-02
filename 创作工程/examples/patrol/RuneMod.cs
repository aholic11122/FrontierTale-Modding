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
            context.RegisterMonster(new ModMonsterDefinition {
                Id="rune",Name="林间符文",TemplateMonsterId=1,Attack=1f,
                RawSpine=new ModRawSpine{SkeletonJson="rune.json",Atlas="rune.atlas",Scale=.03f},
                Animations=new Dictionary<string,string>{{"move","idle"},{"die","idle"},{"atk","idle"}},
                BehaviorFactory=()=>new RuneBehavior(),SkillIds=new[]{strike}
            });
        }
    }

    // 角色靠近时每四秒命中一次，并由宿主技能结算标记。
    public sealed class RuneBehavior : ModMonsterBehavior
    {
        private float remaining;
        public override void OnStart(MonsterContext monster){monster.PlayAnimation("idle",true);remaining=1;}
        public override void OnUpdate(MonsterContext monster,float deltaTime)
        {
            remaining-=deltaTime;
            if(remaining>0 || !monster.Target || Vector3.Distance(monster.Target.position,monster.Position)>1.5f)return;
            monster.FaceTowards(monster.Target.position);
            if(monster.AttackTarget())remaining=4;
        }
    }
}
