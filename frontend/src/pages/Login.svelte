<script>
  import { api } from '../lib/api.js';
  import { applyAuth, toast } from '../lib/state.svelte.js';

  let mode = $state('member'); // 'member' | 'admin'
  let name = $state('');
  let pin = $state('');
  let password = $state('');
  let error = $state('');
  let busy = $state(false);

  async function submit(e) {
    e.preventDefault();
    error = '';
    busy = true;
    try {
      const data =
        mode === 'member'
          ? await api('/auth/login', { method: 'POST', body: { name, pin } })
          : await api('/auth/admin-login', { method: 'POST', body: { username: name, password } });
      applyAuth(data);
      toast(`Welcome back, ${data.user.name}! ✨`);
    } catch (err) {
      error = err.message;
      pin = '';
      password = '';
    } finally {
      busy = false;
    }
  }

  function switchMode(m) {
    mode = m;
    error = '';
  }
</script>

<main class="container narrow">
  <div class="hero">🎁</div>
  <h1 class="page-title">Christmas Wishlist</h1>
  <p class="page-sub">Make your list, check it twice, and never get the same gift twice.</p>

  <form class="card striped" onsubmit={submit}>
    <div class="tabs" role="tablist">
      <button type="button" role="tab" aria-selected={mode === 'member'} class:on={mode === 'member'} onclick={() => switchMode('member')}>
        Family &amp; Friends
      </button>
      <button type="button" role="tab" aria-selected={mode === 'admin'} class:on={mode === 'admin'} onclick={() => switchMode('admin')}>
        Admin
      </button>
    </div>

    <div class="stack">
      <div class="field">
        <label for="name">{mode === 'member' ? 'Your name' : 'Admin username'}</label>
        <input id="name" bind:value={name} autocomplete="username" required maxlength="40" />
      </div>

      {#if mode === 'member'}
        <div class="field">
          <label for="pin">PIN</label>
          <input
            id="pin"
            class="pin"
            bind:value={pin}
            type="password"
            inputmode="numeric"
            pattern="\d{'{'}4,8{'}'}"
            maxlength="8"
            autocomplete="current-password"
            placeholder="••••"
            required
          />
        </div>
      {:else}
        <div class="field">
          <label for="pw">Password</label>
          <input id="pw" type="password" bind:value={password} autocomplete="current-password" required />
        </div>
      {/if}

      {#if error}<div class="error">{error}</div>{/if}
      <button class="btn block" disabled={busy}>{busy ? 'Checking the list…' : 'Log in'}</button>

      {#if mode === 'member'}
        <p class="muted center small">New here? Ask your group organizer for an invite link. 🔗</p>
      {/if}
    </div>
  </form>
</main>

<style>
  .narrow {
    max-width: 440px;
    padding-top: 30px;
  }
  .hero {
    font-size: 4rem;
    text-align: center;
    animation: wiggle 2.5s ease-in-out infinite;
  }
  @keyframes wiggle {
    0%,
    80%,
    100% {
      transform: rotate(0);
    }
    85% {
      transform: rotate(-10deg);
    }
    90% {
      transform: rotate(10deg);
    }
    95% {
      transform: rotate(-6deg);
    }
  }
  .tabs {
    display: flex;
    background: var(--paper-2);
    border-radius: 999px;
    padding: 4px;
    margin-bottom: 20px;
  }
  .tabs button {
    flex: 1;
    border: none;
    background: none;
    font: inherit;
    font-weight: 800;
    padding: 9px;
    border-radius: 999px;
    cursor: pointer;
    color: var(--ink-soft);
  }
  .tabs button.on {
    background: #fff;
    color: var(--red);
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.1);
  }
  .pin {
    font-size: 1.5rem;
    letter-spacing: 0.5em;
    text-align: center;
  }
  .small {
    font-size: 0.9rem;
    margin: 4px 0 0;
  }
</style>
