using UnityEngine;

namespace FrontierTale.Modding
{
    [AddComponentMenu("")]
    public sealed class MonsterContextBinding : MonoBehaviour
    {
        #region Instance context

        public MonsterContext Context { get; private set; }

        public void Bind(MonsterContext context)
        {
            if (Context != null) throw new System.InvalidOperationException("Monster context is already bound.");
            Context = context ?? throw new System.ArgumentNullException(nameof(context));
        }

        #endregion
    }
}
