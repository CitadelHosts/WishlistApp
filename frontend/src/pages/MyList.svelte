<script>
  import { api } from '../lib/api.js';
  import { session, toast } from '../lib/state.svelte.js';
  import ItemCard from '../components/ItemCard.svelte';
  import ItemForm from '../components/ItemForm.svelte';

  let items = $state(null);
  let editingId = $state(null);
  let busy = $state(false);
  let loadError = $state('');

  function sort(list) {
    return list.sort((a, b) => b.priority - a.priority || a.id - b.id);
  }

  $effect(() => {
    api('/items/mine')
      .then((d) => (items = d.items))
      .catch((e) => (loadError = e.message));
  });

  async function add(data) {
    busy = true;
    try {
      const item = await api('/items', { method: 'POST', body: data });
      items = sort([...items, item]);
      toast('Added to your list! ✨');
      return true;
    } catch (e) {
      toast(e.message, 'error');
      return false;
    } finally {
      busy = false;
    }
  }

  async function save(id, data) {
    busy = true;
    try {
      const updated = await api(`/items/${id}`, { method: 'PATCH', body: data });
      items = sort(items.map((i) => (i.id === id ? updated : i)));
      editingId = null;
      toast('Wish updated');
      return true;
    } catch (e) {
      toast(e.message, 'error');
      return false;
    } finally {
      busy = false;
    }
  }

  async function remove(item) {
    if (!confirm(`Remove “${item.title}” from your list?`)) return;
    try {
      await api(`/items/${item.id}`, { method: 'DELETE' });
      items = items.filter((i) => i.id !== item.id);
      toast('Removed from your list');
    } catch (e) {
      toast(e.message, 'error');
    }
  }
</script>

<main class="container">
  <h1 class="page-title">My Wishlist</h1>
  <p class="page-sub">
    {#if session.groups.length}
      Shared with {session.groups.map((g) => g.name).join(', ')}.
    {:else}
      Join a group to share your list.
    {/if}
    Claimed gifts stay hidden from you: no peeking! 🤫
  </p>

  <section class="card striped">
    <h2>Add a wish</h2>
    <ItemForm onsave={add} {busy} />
  </section>

  <section class="card striped green list">
    <h2 class="green-h">
      Dear Santa…
      {#if items?.length}<span class="badge">{items.length}</span>{/if}
    </h2>
    {#if loadError}
      <div class="error">{loadError}</div>
    {:else if items === null}
      <p class="muted">Loading…</p>
    {:else if items.length === 0}
      <div class="empty">
        <span class="big">🦌</span>
        Your list is empty. Add your first wish above!
      </div>
    {:else}
      <div class="stack">
        {#each items as item (item.id)}
          {#if editingId === item.id}
            <div class="editing">
              <ItemForm
                initial={item}
                submitLabel="Save changes"
                {busy}
                onsave={(d) => save(item.id, d)}
                oncancel={() => (editingId = null)}
              />
            </div>
          {:else}
            <ItemCard {item}>
              <button class="btn ghost small" onclick={() => (editingId = item.id)}>✏️ Edit</button>
              <button class="btn ghost small" onclick={() => remove(item)} aria-label="Remove {item.title}">🗑️</button>
            </ItemCard>
          {/if}
        {/each}
      </div>
    {/if}
  </section>
</main>

<style>
  .list {
    margin-top: 24px;
  }
  .green-h {
    color: var(--green) !important;
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .editing {
    border: 2px dashed var(--green);
    border-radius: 16px;
    padding: 16px;
    background: #fff;
  }
</style>
