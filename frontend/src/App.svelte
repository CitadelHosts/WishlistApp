<script>
  import { boot, route, session } from './lib/state.svelte.js';
  import Snow from './components/Snow.svelte';
  import Nav from './components/Nav.svelte';
  import Toasts from './components/Toasts.svelte';
  import Setup from './pages/Setup.svelte';
  import Login from './pages/Login.svelte';
  import Join from './pages/Join.svelte';
  import Home from './pages/Home.svelte';
  import MyList from './pages/MyList.svelte';
  import Group from './pages/Group.svelte';
  import UserList from './pages/UserList.svelte';
  import Shopping from './pages/Shopping.svelte';
  import Admin from './pages/Admin.svelte';
  import Account from './pages/Account.svelte';

  boot();

  const match = $derived.by(() => {
    const p = route.path;
    let m;
    if ((m = p.match(/^\/join\/([^/]+)$/))) return { page: 'join', code: decodeURIComponent(m[1]) };
    if ((m = p.match(/^\/group\/(\d+)$/))) return { page: 'group', id: +m[1] };
    if ((m = p.match(/^\/list\/(\d+)$/))) return { page: 'list', id: +m[1] };
    const simple = {
      '/': 'home',
      '/my-list': 'my-list',
      '/shopping': 'shopping',
      '/admin': 'admin',
      '/account': 'account',
    };
    return { page: simple[p] ?? 'home' };
  });
</script>

<Snow />
<div class="ground" aria-hidden="true"></div>

{#if !session.loaded}
  <div class="loading">🎅</div>
{:else if match.page === 'join'}
  {#if session.user}<Nav />{/if}
  <Join code={match.code} />
{:else if session.needsSetup}
  <Setup />
{:else if !session.user}
  <Login />
{:else}
  <Nav />
  {#if match.page === 'home'}
    <Home />
  {:else if match.page === 'my-list'}
    <MyList />
  {:else if match.page === 'group'}
    {#key match.id}<Group id={match.id} />{/key}
  {:else if match.page === 'list'}
    {#key match.id}<UserList id={match.id} />{/key}
  {:else if match.page === 'shopping'}
    <Shopping />
  {:else if match.page === 'admin'}
    {#if session.user.is_admin}<Admin />{:else}<Home />{/if}
  {:else if match.page === 'account'}
    <Account />
  {/if}
{/if}

<Toasts />

<style>
  .loading {
    position: fixed;
    inset: 0;
    display: grid;
    place-items: center;
    font-size: 4rem;
    animation: bob 1s ease-in-out infinite alternate;
  }
  @keyframes bob {
    to {
      transform: translateY(-14px);
    }
  }
</style>
