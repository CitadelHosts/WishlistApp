<script>
  import { session, route, logout } from '../lib/state.svelte.js';

  let open = $state(false);

  const links = $derived([
    { href: '/', label: 'Home', icon: '🏠' },
    { href: '/my-list', label: 'My Wishlist', icon: '📜' },
    { href: '/shopping', label: 'Shopping List', icon: '🛍️' },
    ...(session.user?.is_admin ? [{ href: '/admin', label: 'Workshop', icon: '🔧' }] : []),
    { href: '/account', label: 'Account', icon: '👤' },
  ]);

  function isActive(href) {
    return href === '/' ? route.path === '/' : route.path.startsWith(href);
  }
</script>

<header>
  <a class="brand" href="#/" onclick={() => (open = false)}>
    <span class="tree">🎄</span>
    <span class="title">Wishlist</span>
  </a>

  <button class="menu" aria-label="Menu" aria-expanded={open} onclick={() => (open = !open)}>
    {open ? '✕' : '☰'}
  </button>

  <nav class:open>
    {#each links as l}
      <a href="#{l.href}" class:active={isActive(l.href)} onclick={() => (open = false)}>
        <span aria-hidden="true">{l.icon}</span>
        {l.label}
      </a>
    {/each}
    <button class="logout" onclick={logout}>Log out</button>
  </nav>
</header>

<!-- string of holiday lights -->
<div class="lights" aria-hidden="true">
  {#each Array(24) as _, i}
    <span style="--i:{i}"></span>
  {/each}
</div>

<style>
  header {
    position: relative;
    z-index: 5;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 14px 16px 6px;
    max-width: 1100px;
    margin: 0 auto;
  }
  .brand {
    display: flex;
    align-items: center;
    gap: 8px;
    text-decoration: none;
    color: #fff;
  }
  .tree {
    font-size: 1.9rem;
  }
  .title {
    font-family: var(--display);
    font-weight: 700;
    font-size: 1.9rem;
    color: #fff;
    text-shadow: 0 2px 0 var(--red-dark);
  }
  nav {
    display: flex;
    align-items: center;
    gap: 4px;
    flex-wrap: wrap;
  }
  nav a,
  .logout {
    color: #e5edf9;
    text-decoration: none;
    font-weight: 700;
    padding: 8px 12px;
    border-radius: 999px;
    font-size: 0.95rem;
    display: inline-flex;
    gap: 6px;
    align-items: center;
  }
  nav a:hover,
  .logout:hover {
    background: rgba(255, 255, 255, 0.1);
  }
  nav a.active {
    background: var(--paper);
    color: var(--red);
  }
  .logout {
    background: none;
    border: 2px solid rgba(255, 255, 255, 0.25);
    font: inherit;
    font-weight: 700;
    cursor: pointer;
    margin-left: 6px;
  }
  .menu {
    display: none;
    background: rgba(255, 255, 255, 0.12);
    color: #fff;
    border: none;
    font-size: 1.3rem;
    width: 44px;
    height: 44px;
    border-radius: 12px;
    cursor: pointer;
  }

  .lights {
    position: relative;
    z-index: 4;
    display: flex;
    justify-content: space-between;
    max-width: 1100px;
    margin: 0 auto 22px;
    padding: 0 16px;
    height: 22px;
    background: radial-gradient(ellipse 60% 14px at 50% 0, transparent 96%, #2d4a2d 97%, transparent 100%) 0 0 / calc(100% / 12) 22px repeat-x;
  }
  .lights span {
    width: 10px;
    height: 15px;
    border-radius: 50% 50% 50% 50% / 60% 60% 40% 40%;
    margin-top: calc(4px + (var(--i) % 2) * 3px);
    background: var(--c);
    box-shadow: 0 0 10px 2px var(--c);
    animation: twinkle 1.6s ease-in-out infinite;
    animation-delay: calc(var(--i) * -0.27s);
    --c: #ff4d5e;
  }
  .lights span:nth-child(4n + 2) {
    --c: #ffd34d;
  }
  .lights span:nth-child(4n + 3) {
    --c: #4dff8f;
  }
  .lights span:nth-child(4n + 4) {
    --c: #4dc3ff;
  }
  .lights span:nth-child(n + 13) {
    display: var(--wide, block);
  }
  @keyframes twinkle {
    50% {
      opacity: 0.35;
      box-shadow: 0 0 3px 0 var(--c);
    }
  }

  @media (max-width: 760px) {
    .menu {
      display: block;
    }
    nav {
      display: none;
      position: absolute;
      top: 64px;
      right: 16px;
      left: 16px;
      flex-direction: column;
      align-items: stretch;
      background: var(--night-2);
      border-radius: 16px;
      padding: 10px;
      box-shadow: var(--shadow);
    }
    nav.open {
      display: flex;
    }
    .logout {
      margin: 6px 0 0;
      justify-content: center;
    }
    .lights span:nth-child(n + 13) {
      display: none;
    }
  }
</style>
