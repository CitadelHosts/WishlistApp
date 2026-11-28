<script>
  import { api } from '../lib/api.js';
  import { toast } from '../lib/state.svelte.js';
  import ItemCard from '../components/ItemCard.svelte';
  import Ornament from '../components/Ornament.svelte';

  let recipients = $state(null);
  let error = $state('');

  $effect(() => {
    api('/claims/mine')
      .then((d) => (recipients = d.recipients))
      .catch((e) => (error = e.message));
  });

  async function unclaim(item) {
    if (!confirm(`Stop getting “${item.title}”? Others will be able to claim it.`)) return;
    try {
      await api(`/items/${item.id}/claim`, { method: 'DELETE' });
      recipients = recipients
        .map((r) => ({ ...r, items: r.items.filter((i) => i.id !== item.id) }))
        .filter((r) => r.items.length);
      toast('Released it back to their list');
    } catch (e) {
      toast(e.message, 'error');
    }
  }
</script>

<main class="container">
  <h1 class="page-title">My Shopping List</h1>
  <p class="page-sub">Everything you've promised to get. Keep it secret! 🤫</p>

  {#if error}
    <div class="error">{error}</div>
  {:else if recipients === null}
    <p class="page-sub">Loading…</p>
  {:else if recipients.length === 0}
    <div class="card striped empty">
      <span class="big">🛷</span>
      Your sleigh is empty. Open a group and claim something from someone's list!
    </div>
  {:else}
    <div class="stack">
      {#each recipients as r (r.owner.id)}
        <section class="card striped green">
          <a class="who" href="#/list/{r.owner.id}">
            <Ornament name={r.owner.name} size={40} />
            <h2>For {r.owner.name}</h2>
          </a>
          <div class="stack">
            {#each r.items as item (item.id)}
              <ItemCard {item}>
                <button class="btn ghost small" onclick={() => unclaim(item)}>Release</button>
              </ItemCard>
            {/each}
          </div>
        </section>
      {/each}
    </div>
  {/if}
</main>

<style>
  .who {
    display: flex;
    align-items: center;
    gap: 12px;
    text-decoration: none;
    margin-bottom: 12px;
  }
  .who h2 {
    margin: 0;
    color: var(--green) !important;
  }
</style>
