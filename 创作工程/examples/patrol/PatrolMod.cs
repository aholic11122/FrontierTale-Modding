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
