<script>
  import { api } from '../lib/api.js';
  import { session, refreshMe } from '../lib/state.svelte.js';

  let myCount = $state(null);
  let shoppingCount = $state(null);

  $effect(() => {
    refreshMe().catch(() => {});
    api('/items/mine').then((d) => (myCount = d.items.length)).catch(() => {});
    api('/claims/mine')
      .then((d) => (shoppingCount = d.recipients.reduce((n, r) => n + r.items.length, 0)))
      .catch(() => {});
  });

  const daysToChristmas = $derived.by(() => {
    const now = new Date();
    let xmas = new Date(now.getFullYear(), 11, 25);
    if (now > new Date(now.getFullYear(), 11, 25, 23, 59)) xmas = new Date(now.getFullYear() + 1, 11, 25);
    const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    return Math.round((xmas - today) / 86400000);
  });
</script>

<main class="container">
  <h1 class="page-title">Ho ho ho, {session.user.name}!</h1>
  <p class="page-sub">
    {#if daysToChristmas === 0}
      🎄 It's Christmas Day! 🎄
    {:else}
      <span class="countdown">{daysToChristmas}</span>
      {daysToChristmas === 1 ? 'sleep' : 'sleeps'} until Christmas
    {/if}
  </p>

  <div class="quick">
    <a class="card striped tile" href="#/my-list">
      <span class="emoji">📜</span>
      <span>
        <strong>My Wishlist</strong>
        <span class="muted">{myCount === null ? '…' : `${myCount} ${myCount === 1 ? 'wish' : 'wishes'}`}</span>
      </span>
    </a>
    <a class="card striped green tile" href="#/shopping">
      <span class="emoji">🛍️</span>
      <span>
        <strong>My Shopping List</strong>
        <span class="muted">
          {shoppingCount === null ? '…' : `${shoppingCount} ${shoppingCount === 1 ? 'gift' : 'gifts'} to get`}
        </span>
      </span>
    </a>
  </div>

  <h2 class="section">Your groups</h2>
  {#if session.groups.length === 0}
    <div class="card empty">
      <span class="big">☃️</span>
      {#if session.user.is_admin}
        You're not in any groups yet. Head to the <a href="#/admin">Workshop</a> to create one, then add yourself.
      {:else}
        You're not in any groups yet. Ask an organizer for an invite link!
      {/if}
    </div>
  {:else}
    <div class="grid">
      {#each session.groups as g (g.id)}
        <a class="card group" href="#/group/{g.id}">
          <span class="bow" aria-hidden="true">🎀</span>
          <h3>{g.name}</h3>
          {#if g.description}<p class="muted desc">{g.description}</p>{/if}
          <span class="badge red">{g.member_count} {g.member_count === 1 ? 'member' : 'members'}</span>
        </a>
      {/each}
    </div>
  {/if}
</main>

<style>
  .countdown {
    font-family: var(--display);
    font-size: 2rem;
    color: var(--gold);
    font-weight: 700;
    vertical-align: middle;
  }
  .quick {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 18px;
    margin-bottom: 34px;
  }
  .tile {
    display: flex;
    align-items: center;
    gap: 16px;
    text-decoration: none;
    color: var(--ink);
    transition: transform 0.15s;
  }
  .tile:hover,
  .group:hover {
    transform: translateY(-3px) rotate(-0.5deg);
  }
  .tile strong {
    display: block;
    font-size: 1.15rem;
  }
  .emoji {
    font-size: 2.4rem;
  }
  .section {
    color: #fff;
    font-size: 2.1rem;
  }
  .group {
    text-decoration: none;
    color: var(--ink);
    transition: transform 0.15s;
    background:
      linear-gradient(90deg, transparent calc(50% - 7px), var(--red) calc(50% - 7px), var(--red) calc(50% + 7px), transparent calc(50% + 7px)),
      var(--paper);
    padding-top: 38px;
    text-align: center;
  }
  .group h3 {
    font-size: 1.9rem;
    color: var(--green);
    background: var(--paper);
    display: inline-block;
    padding: 0 10px;
    border-radius: 10px;
  }
  .desc {
    background: var(--paper);
    border-radius: 8px;
    margin: 0 0 10px;
    padding: 2px 6px;
  }
  .bow {
    position: absolute;
    top: 2px;
    left: 50%;
    transform: translateX(-50%);
    font-size: 1.8rem;
  }
</style>
