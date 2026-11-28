<script>
  import { api } from '../lib/api.js';
  import { session, inviteLink, toast } from '../lib/state.svelte.js';
  import Ornament from '../components/Ornament.svelte';

  let { id } = $props();

  let data = $state(null);
  let error = $state('');

  $effect(() => {
    api(`/groups/${id}`)
      .then((d) => (data = d))
      .catch((e) => (error = e.message));
  });
</script>

<main class="container">
  {#if error}
    <div class="card striped empty"><span class="big">🧊</span>{error}</div>
  {:else if !data}
    <p class="page-sub">Loading…</p>
  {:else}
    <h1 class="page-title">{data.group.name}</h1>
    <p class="page-sub">
      {data.group.description || 'Pick someone to see their wishlist.'}
    </p>

    {#if data.members.length === 0}
      <div class="card empty"><span class="big">🏚️</span>No one here yet.</div>
    {:else}
      <div class="grid">
        {#each data.members as m (m.id)}
          <a class="card tag" href={m.is_me ? '#/my-list' : `#/list/${m.id}`}>
            <span class="hole" aria-hidden="true"></span>
            <Ornament name={m.name} />
            <div>
              <h3>{m.name}{#if m.is_me}<span class="you"> (you)</span>{/if}</h3>
              <span class="muted">
                {m.item_count === 0 ? 'No wishes yet' : `${m.item_count} ${m.item_count === 1 ? 'wish' : 'wishes'}`}
              </span>
            </div>
          </a>
        {/each}
      </div>
    {/if}
  {/if}
</main>

<style>
  .tag {
    display: flex;
    align-items: center;
    gap: 16px;
    text-decoration: none;
    color: var(--ink);
    padding-left: 34px;
    transition: transform 0.15s;
    clip-path: polygon(18px 0, 100% 0, 100% 100%, 18px 100%, 0 50%);
    border-radius: 0 var(--radius) var(--radius) 0;
  }
  .tag:hover {
    transform: translateY(-3px) rotate(-1deg);
  }
  .hole {
    position: absolute;
    left: 14px;
    top: 50%;
    width: 10px;
    height: 10px;
    margin-top: -5px;
    border-radius: 50%;
    background: var(--night-2);
    box-shadow: inset 0 1px 2px rgba(0, 0, 0, 0.5);
  }
  h3 {
    font-family: var(--body);
    font-weight: 800;
    font-size: 1.2rem;
    margin: 0 0 2px;
    color: var(--ink);
  }
  .you {
    margin-left: 4px;
    color: var(--ink-soft);
    font-weight: 600;
    font-size: 0.9rem;
  }
</style>
