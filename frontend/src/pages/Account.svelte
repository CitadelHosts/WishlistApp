<script>
  import { api } from '../lib/api.js';
  import { session, toast } from '../lib/state.svelte.js';
  import Ornament from '../components/Ornament.svelte';

  let currentPin = $state('');
  let newPin = $state('');
  let newPin2 = $state('');
  let pinError = $state('');

  let currentPw = $state('');
  let newPw = $state('');
  let newPw2 = $state('');
  let pwError = $state('');

  async function changePin(e) {
    e.preventDefault();
    pinError = '';
    if (newPin !== newPin2) {
      pinError = "New PINs don't match";
      return;
    }
    try {
      await api('/me/pin', { method: 'POST', body: { current_pin: currentPin, new_pin: newPin } });
      currentPin = newPin = newPin2 = '';
      toast('PIN updated 🔐');
    } catch (err) {
      pinError = err.message;
    }
  }

  async function changePassword(e) {
    e.preventDefault();
    pwError = '';
    if (newPw !== newPw2) {
      pwError = "New passwords don't match";
      return;
    }
    try {
      await api('/me/password', {
        method: 'POST',
        body: { current_password: currentPw, new_password: newPw },
      });
      currentPw = newPw = newPw2 = '';
      toast('Password updated 🔐');
    } catch (err) {
      pwError = err.message;
    }
  }
</script>

<main class="container narrow">
  <div class="head">
    <Ornament name={session.user.name} size={72} />
    <h1 class="page-title">{session.user.name}</h1>
  </div>

  <div class="stack">
    <form class="card striped stack" onsubmit={changePin}>
      <h2>{session.user.is_admin ? 'PIN login' : 'Change PIN'}</h2>
      {#if session.user.is_admin}
        <p class="muted">Optional: set a PIN so you can also log in with your name + PIN like everyone else. Leave "current PIN" empty if you've never set one.</p>
      {/if}
      <div class="field">
        <label for="cp">Current PIN</label>
        <input id="cp" type="password" inputmode="numeric" maxlength="8" bind:value={currentPin} required={!session.user.is_admin} autocomplete="current-password" />
      </div>
      <div class="row">
        <div class="field grow">
          <label for="np">New PIN</label>
          <input id="np" type="password" inputmode="numeric" pattern="\d{'{'}4,8{'}'}" maxlength="8" bind:value={newPin} required autocomplete="new-password" />
        </div>
        <div class="field grow">
          <label for="np2">Confirm new PIN</label>
          <input id="np2" type="password" inputmode="numeric" pattern="\d{'{'}4,8{'}'}" maxlength="8" bind:value={newPin2} required autocomplete="new-password" />
        </div>
      </div>
      {#if pinError}<div class="error">{pinError}</div>{/if}
      <button class="btn green">Save PIN</button>
    </form>

    {#if session.user.is_admin}
      <form class="card striped stack" onsubmit={changePassword}>
        <h2>Admin password</h2>
        <div class="field">
          <label for="cpw">Current password</label>
          <input id="cpw" type="password" bind:value={currentPw} required autocomplete="current-password" />
        </div>
        <div class="row">
          <div class="field grow">
            <label for="npw">New password</label>
            <input id="npw" type="password" minlength="6" bind:value={newPw} required autocomplete="new-password" />
          </div>
          <div class="field grow">
            <label for="npw2">Confirm</label>
            <input id="npw2" type="password" minlength="6" bind:value={newPw2} required autocomplete="new-password" />
          </div>
        </div>
        {#if pwError}<div class="error">{pwError}</div>{/if}
        <button class="btn green">Save password</button>
      </form>
    {/if}
  </div>
</main>

<style>
  .narrow {
    max-width: 560px;
  }
  .head {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
  }
</style>
