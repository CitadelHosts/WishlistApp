<script>
  import { api } from '../lib/api.js';
  import { toast } from '../lib/state.svelte.js';
  import ItemCard from '../components/ItemCard.svelte';
  import Ornament from '../components/Ornament.svelte';

  let { id } = $props();

  let owner = $state(null);
  let items = $state(null);
  let error = $state('');
  let pending = $state(null);

  const available = $derived(items ? items.filter((i) => !i.claim).length : 0);

  function load() {
    return api(`/users/${id}/items`)
      .then((d) => {
        owner = d.owner;
        items = d.items;
      })
      .catch((e) => (error = e.message));
  }

  $effect(() => {
    load();
  });

  async function claim(item) {
    pending = item.id;
    try {
      const updated = await api(`/items/${item.id}/claim`, { method: 'POST' });
      items = items.map((i) => (i.id === item.id ? updated : i));
      toast(`🎁 You're getting “${item.title}”. It's on your shopping list!`);
    } catch (e) {
      toast(e.message, 'error');
      if (e.status === 409) load();
    } finally {
      pending = null;
    }
  }

  async function unclaim(item) {
    pending = item.id;
    try {
      const updated = await api(`/items/${item.id}/claim`, { method: 'DELETE' });
      items = items.map((i) => (i.id === item.id ? updated : i));
      toast('Released it back to the list');
    } catch (e) {
      toast(e.message, 'error');
    } finally {
      pending = null;
    }
  }
</script>

<main class="container">
  {#if error}
    <div class="card striped empty"><span class="big">🧊</span>{error}</div>
  {:else if !owner}
    <p class="page-sub">Loading…</p>
  {:else}
    <div class="head">
      <Ornament name={owner.name} size={64} />
      <h1 class="page-title">{owner.name}'s Wishlist</h1>
    </div>
    <p class="page-sub">
      {#if items.length}
        {available} of {items.length} still up for grabs. Claim one so nobody doubles up!
      {:else}
        Nothing here yet.
      {/if}
    </p>

    <section class="card striped">
      {#if items.length === 0}
        <div class="empty">
          <span class="big">🎅</span>
          {owner.name} hasn't added any wishes yet. Check back soon!
        </div>
      {:else}
        <div class="stack">
          {#each items as item (item.id)}
            <ItemCard {item} dimmed={item.claim && !item.claim.is_me}>
              {#if !item.claim}
                <button class="btn small" disabled={pending === item.id} onclick={() => claim(item)}>
                  🎁 I'll get this
                </button>
              {:else if item.claim.is_me}
                <span class="badge green">✓ You're getting this</span>
                <button class="link-btn small" disabled={pending === item.id} onclick={() => unclaim(item)}>Undo</button>
              {:else}
                <span class="badge red">🎁 {item.claim.by_name} is getting this</span>
              {/if}
            </ItemCard>
          {/each}
        </div>
      {/if}
    </section>
  {/if}
</main>

<style>
  .head {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
  }
  .small {
    font-size: 0.9rem;
  }
</style>
