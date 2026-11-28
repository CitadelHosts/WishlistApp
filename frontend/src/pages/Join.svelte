<script>
  import { api } from '../lib/api.js';
  import { applyAuth, clearAuth, session, go, toast } from '../lib/state.svelte.js';

  let { code } = $props();

  let group = $state(null);
  let loadError = $state('');
  let mode = $state('new'); // 'new' | 'existing'
  let name = $state('');
  let pin = $state('');
  let pin2 = $state('');
  let error = $state('');
  let busy = $state(false);

  const alreadyMember = $derived(!!group && session.groups.some((g) => g.id === group.id));

  $effect(() => {
    api(`/join/${encodeURIComponent(code)}`)
      .then((d) => (group = d.group))
      .catch((e) => (loadError = e.message));
  });

  async function switchUser() {
    try {
      await api('/auth/logout', { method: 'POST' });
    } catch {
      /* ignore */
    }
    clearAuth();
  }

  async function joinAsCurrent() {
    busy = true;
    error = '';
    try {
      applyAuth(await api(`/join/${encodeURIComponent(code)}`, { method: 'POST' }));
      toast(`You joined ${group.name}! 🎉`);
      go(`/group/${group.id}`);
    } catch (e) {
      error = e.message;
    } finally {
      busy = false;
    }
  }

  async function submit(e) {
    e.preventDefault();
    error = '';
    if (mode === 'new' && pin !== pin2) {
      error = "PINs don't match";
      return;
    }
    busy = true;
    try {
      if (mode === 'new') {
        applyAuth(
          await api(`/join/${encodeURIComponent(code)}/register`, { method: 'POST', body: { name, pin } })
        );
        toast(`Welcome, ${session.user.name}! Let's start your wishlist. 📜`);
        go('/my-list');
      } else {
        applyAuth(await api('/auth/login', { method: 'POST', body: { name, pin } }));
        applyAuth(await api(`/join/${encodeURIComponent(code)}`, { method: 'POST' }));
        toast(`You joined ${group.name}! 🎉`);
        go(`/group/${group.id}`);
      }
    } catch (e) {
      error = e.message;
    } finally {
      busy = false;
    }
  }
</script>

<main class="container narrow">
  {#if loadError}
    <div class="card striped center">
      <div class="big">🥶</div>
      <h2>Uh oh, frozen link</h2>
      <p>{loadError}</p>
      <a class="btn" href="#/">Go home</a>
    </div>
  {:else if !group}
    <p class="page-sub">Checking your invitation…</p>
  {:else}
    <div class="hero">💌</div>
    <h1 class="page-title">You're invited!</h1>
    <p class="page-sub">
      Join <strong>{group.name}</strong> to share wishlists and coordinate gifts
      ({group.member_count} {group.member_count === 1 ? 'person' : 'people'} so far).
    </p>

    {#if session.user}
      <div class="card striped green stack center">
        {#if alreadyMember}
          <p>You're already in <strong>{group.name}</strong>.</p>
          <a class="btn green" href="#/group/{group.id}">Open group</a>
        {:else}
          <p>You're logged in as <strong>{session.user.name}</strong>.</p>
          {#if error}<div class="error">{error}</div>{/if}
          <button class="btn green" onclick={joinAsCurrent} disabled={busy}>Join {group.name}</button>
          <p class="muted">
            Not {session.user.name}?
            <button type="button" class="link-btn" onclick={switchUser}>Use a different account</button>
          </p>
        {/if}
      </div>
    {:else}
      <form class="card striped green stack" onsubmit={submit}>
        <h2>{mode === 'new' ? 'Create your account' : 'Log in to join'}</h2>
        <div class="field">
          <label for="jn">Your name</label>
          <input id="jn" bind:value={name} required maxlength="40" placeholder="e.g. Aunt Mary" autocomplete="username" />
          {#if mode === 'new'}<p class="hint">This is how everyone will see you. You'll use it to log in.</p>{/if}
        </div>
        <div class="field">
          <label for="jp">{mode === 'new' ? 'Pick a PIN (4–8 digits)' : 'PIN'}</label>
          <input
            id="jp"
            class="pin"
            type="password"
            inputmode="numeric"
            pattern="\d{'{'}4,8{'}'}"
            maxlength="8"
            bind:value={pin}
            required
            placeholder="••••"
            autocomplete={mode === 'new' ? 'new-password' : 'current-password'}
          />
        </div>
        {#if mode === 'new'}
          <div class="field">
            <label for="jp2">Confirm PIN</label>
            <input
              id="jp2"
              class="pin"
              type="password"
              inputmode="numeric"
              pattern="\d{'{'}4,8{'}'}"
              maxlength="8"
              bind:value={pin2}
              required
              placeholder="••••"
              autocomplete="new-password"
            />
          </div>
        {/if}
        {#if error}<div class="error">{error}</div>{/if}
        <button class="btn green block" disabled={busy}>
          {mode === 'new' ? `Join ${group.name}` : 'Log in & join'}
        </button>
        <p class="center muted">
          {#if mode === 'new'}
            Already have an account from another group?
            <button type="button" class="link-btn" onclick={() => ((mode = 'existing'), (error = ''))}>Log in instead</button>
          {:else}
            New here?
            <button type="button" class="link-btn" onclick={() => ((mode = 'new'), (error = ''))}>Create an account</button>
          {/if}
        </p>
      </form>
    {/if}
  {/if}
</main>

<style>
  .narrow {
    max-width: 460px;
    padding-top: 30px;
  }
  .hero {
    font-size: 4rem;
    text-align: center;
  }
  .big {
    font-size: 3.5rem;
  }
  .pin {
    font-size: 1.5rem;
    letter-spacing: 0.5em;
    text-align: center;
  }
  .hint {
    font-size: 0.85rem;
    color: var(--ink-soft);
    margin: 6px 0 0;
  }
  .page-sub strong {
    color: var(--gold);
  }
</style>
