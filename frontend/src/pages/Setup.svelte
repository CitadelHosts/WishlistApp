<script>
  import { api } from '../lib/api.js';
  import { applyAuth, session, go, toast } from '../lib/state.svelte.js';

  let username = $state('');
  let password = $state('');
  let confirm = $state('');
  let error = $state('');
  let busy = $state(false);

  async function submit(e) {
    e.preventDefault();
    error = '';
    if (password !== confirm) {
      error = "Passwords don't match";
      return;
    }
    busy = true;
    try {
      const data = await api('/setup', { method: 'POST', body: { username, password } });
      applyAuth(data);
      session.needsSetup = false;
      toast('Workshop ready! Create your first group. 🎄');
      go('/admin');
    } catch (err) {
      error = err.message;
    } finally {
      busy = false;
    }
  }
</script>

<main class="container narrow">
  <div class="hero">🎅</div>
  <h1 class="page-title">Welcome to the Workshop</h1>
  <p class="page-sub">First things first: create the admin account that runs this wishlist.</p>

  <form class="card striped stack" onsubmit={submit}>
    <h2>Head Elf Setup</h2>
    <div class="field">
      <label for="u">Admin username</label>
      <input id="u" bind:value={username} autocomplete="username" required maxlength="40" />
    </div>
    <div class="field">
      <label for="p">Password</label>
      <input id="p" type="password" bind:value={password} autocomplete="new-password" required minlength="6" />
    </div>
    <div class="field">
      <label for="c">Confirm password</label>
      <input id="c" type="password" bind:value={confirm} autocomplete="new-password" required minlength="6" />
    </div>
    {#if error}<div class="error">{error}</div>{/if}
    <button class="btn block" disabled={busy}>{busy ? 'Wrapping up…' : 'Create admin account'}</button>
  </form>
</main>

<style>
  .narrow {
    max-width: 460px;
    padding-top: 40px;
  }
  .hero {
    font-size: 4rem;
    text-align: center;
  }
</style>
