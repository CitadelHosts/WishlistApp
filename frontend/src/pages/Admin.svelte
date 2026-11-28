<script>
  import { api } from '../lib/api.js';
  import { inviteLink, refreshMe, session, toast } from '../lib/state.svelte.js';
  import Ornament from '../components/Ornament.svelte';

  let tab = $state('groups');
  let groups = $state(null);
  let users = $state(null);
  let newName = $state('');
  let newDesc = $state('');
  let busy = $state(false);
  let addSelections = $state({});

  async function load() {
    try {
      const [g, u] = await Promise.all([api('/admin/groups'), api('/admin/users')]);
      groups = g.groups;
      users = u.users;
    } catch (e) {
      toast(e.message, 'error');
    }
  }

  $effect(() => {
    load();
  });

  // Run an admin action, then reload everything (and my own session in case I changed my groups).
  async function act(fn, success) {
    try {
      await fn();
      if (success) toast(success);
      await Promise.all([load(), refreshMe()]);
    } catch (e) {
      toast(e.message, 'error');
    }
  }

  async function createGroup(e) {
    e.preventDefault();
    busy = true;
    await act(
      () => api('/admin/groups', { method: 'POST', body: { name: newName, description: newDesc } }),
      `Group “${newName}” created! Share its invite link. 🔗`
    );
    newName = newDesc = '';
    busy = false;
  }

  function editGroup(g) {
    const name = prompt('Group name', g.name);
    if (name === null) return;
    const description = prompt('Description (optional)', g.description);
    if (description === null) return;
    act(() => api(`/admin/groups/${g.id}`, { method: 'PATCH', body: { name, description } }), 'Group updated');
  }

  function deleteGroup(g) {
    if (!confirm(`Delete “${g.name}”? Members keep their accounts and wishlists, but the group is gone.`)) return;
    act(() => api(`/admin/groups/${g.id}`, { method: 'DELETE' }), 'Group deleted');
  }

  function regenerate(g) {
    if (!confirm('Make a new invite link? The old link will stop working.')) return;
    act(() => api(`/admin/groups/${g.id}/invite`, { method: 'POST' }), 'New invite link ready');
  }

  async function copy(g) {
    const link = inviteLink(g.invite_code);
    try {
      await navigator.clipboard.writeText(link);
      toast('Invite link copied! 📋');
    } catch {
      prompt('Copy this invite link:', link);
    }
  }

  function removeMember(g, u) {
    if (!confirm(`Remove ${u.name} from ${g.name}?`)) return;
    act(() => api(`/admin/groups/${g.id}/members/${u.id}`, { method: 'DELETE' }), `${u.name} removed`);
  }

  function addMember(g) {
    const userId = +addSelections[g.id];
    if (!userId) return;
    addSelections[g.id] = '';
    act(() => api(`/admin/groups/${g.id}/members`, { method: 'POST', body: { user_id: userId } }), 'Added to group');
  }

  function renameUser(u) {
    const name = prompt(`New name for ${u.name}`, u.name);
    if (!name || name === u.name) return;
    act(() => api(`/admin/users/${u.id}`, { method: 'PATCH', body: { name } }), 'Renamed');
  }

  function resetPin(u) {
    const pin = prompt(`New PIN for ${u.name} (4–8 digits). They'll be logged out everywhere.`);
    if (pin === null) return;
    if (!/^\d{4,8}$/.test(pin)) {
      toast('PIN must be 4 to 8 digits', 'error');
      return;
    }
    act(() => api(`/admin/users/${u.id}`, { method: 'PATCH', body: { pin } }), `PIN reset for ${u.name}`);
  }

  function deleteUser(u) {
    if (!confirm(`Delete ${u.name}? Their wishlist and everything they've claimed will be removed.`)) return;
    act(() => api(`/admin/users/${u.id}`, { method: 'DELETE' }), `${u.name} deleted`);
  }

  function nonMembers(g) {
    const ids = new Set(g.members.map((m) => m.id));
    return (users ?? []).filter((u) => !ids.has(u.id));
  }
</script>

<main class="container">
  <h1 class="page-title">Santa's Workshop</h1>
  <p class="page-sub">Create groups, share invite links, and keep the elves in line.</p>

  <div class="tabs">
    <button class:on={tab === 'groups'} onclick={() => (tab = 'groups')}>🎄 Groups</button>
    <button class:on={tab === 'people'} onclick={() => (tab = 'people')}>🧑‍🎄 People</button>
  </div>

  {#if tab === 'groups'}
    <form class="card striped" onsubmit={createGroup}>
      <h2>New group</h2>
      <div class="row">
        <div class="field grow">
          <label for="gn">Name</label>
          <input id="gn" bind:value={newName} required maxlength="80" placeholder="The Smith Family" />
        </div>
        <div class="field grow">
          <label for="gd">Description <span class="muted">(optional)</span></label>
          <input id="gd" bind:value={newDesc} maxlength="500" placeholder="Gift exchange at Grandma's" />
        </div>
      </div>
      <button class="btn green create" disabled={busy}>➕ Create group</button>
    </form>

    {#if groups === null}
      <p class="page-sub">Loading…</p>
    {:else if groups.length === 0}
      <div class="card empty spaced"><span class="big">🎁</span>No groups yet. Create one above!</div>
    {:else}
      <div class="stack spaced">
        {#each groups as g (g.id)}
          <section class="card striped green">
            <div class="ghead">
              <div>
                <h2 class="gname">{g.name}</h2>
                {#if g.description}<p class="muted desc">{g.description}</p>{/if}
              </div>
              <div class="row">
                <button class="btn ghost small" onclick={() => editGroup(g)}>✏️ Edit</button>
                <button class="btn ghost small" onclick={() => deleteGroup(g)}>🗑️ Delete</button>
              </div>
            </div>

            <label for="inv-{g.id}">Invite link</label>
            <div class="invite">
              <input id="inv-{g.id}" readonly value={inviteLink(g.invite_code)} onfocus={(e) => e.target.select()} />
              <button class="btn small" onclick={() => copy(g)}>📋 Copy</button>
              <button class="btn ghost small" onclick={() => regenerate(g)} title="Make a new link; the old one stops working">🔄 New link</button>
            </div>

            <h3 class="mhead">Members ({g.members.length})</h3>
            {#if g.members.length === 0}
              <p class="muted">No one yet. Send the invite link!</p>
            {:else}
              <div class="chips">
                {#each g.members as m (m.id)}
                  <span class="chip">
                    <Ornament name={m.name} size={22} />
                    {m.name}
                    <button aria-label="Remove {m.name}" onclick={() => removeMember(g, m)}>✕</button>
                  </span>
                {/each}
              </div>
            {/if}

            {#if nonMembers(g).length}
              <div class="add">
                <select bind:value={addSelections[g.id]} aria-label="Add an existing person">
                  <option value="">Add an existing person…</option>
                  {#each nonMembers(g) as u (u.id)}
                    <option value={u.id}>{u.name}{u.id === session.user.id ? ' (me)' : ''}</option>
                  {/each}
                </select>
                <button class="btn green small" onclick={() => addMember(g)} disabled={!addSelections[g.id]}>Add</button>
              </div>
            {/if}
          </section>
        {/each}
      </div>
    {/if}
  {:else}
    <section class="card striped">
      <h2>Everyone</h2>
      {#if users === null}
        <p class="muted">Loading…</p>
      {:else}
        <div class="people">
          {#each users as u (u.id)}
            <div class="person">
              <Ornament name={u.name} size={40} />
              <div class="pinfo">
                <strong>{u.name}</strong>
                {#if u.is_admin}<span class="badge gold">Admin</span>{/if}
                <div class="muted small">
                  {u.item_count} {u.item_count === 1 ? 'wish' : 'wishes'} ·
                  {u.groups.length ? u.groups.map((g) => g.name).join(', ') : 'no groups'}
                </div>
              </div>
              <div class="row">
                <button class="btn ghost small" onclick={() => renameUser(u)}>Rename</button>
                <button class="btn ghost small" onclick={() => resetPin(u)}>{u.has_pin ? 'Reset PIN' : 'Set PIN'}</button>
                {#if u.id !== session.user.id}
                  <button class="btn ghost small" onclick={() => deleteUser(u)} aria-label="Delete {u.name}">🗑️</button>
                {/if}
              </div>
            </div>
          {/each}
        </div>
      {/if}
    </section>
  {/if}
</main>

<style>
  .tabs {
    display: flex;
    justify-content: center;
    gap: 8px;
    margin-bottom: 20px;
  }
  .tabs button {
    font: inherit;
    font-weight: 800;
    border: 2px solid rgba(255, 255, 255, 0.3);
    background: transparent;
    color: #fff;
    padding: 9px 20px;
    border-radius: 999px;
    cursor: pointer;
  }
  .tabs button.on {
    background: var(--paper);
    color: var(--red);
    border-color: var(--paper);
  }
  .create {
    margin-top: 14px;
  }
  .spaced {
    margin-top: 22px;
  }
  .ghead {
    display: flex;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
    margin-bottom: 12px;
  }
  .gname {
    color: var(--green) !important;
    margin: 0;
  }
  .desc {
    margin: 4px 0 0;
  }
  .invite {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
  }
  .invite input {
    flex: 1 1 240px;
    font-family: ui-monospace, monospace;
    font-size: 0.85rem;
    background: var(--paper-2);
  }
  .mhead {
    font-family: var(--body);
    font-weight: 800;
    font-size: 1rem;
    margin: 20px 0 10px;
  }
  .chips {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
  .chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: #fff;
    border: 2px solid var(--line);
    border-radius: 999px;
    padding: 3px 6px 3px 8px;
    font-weight: 700;
  }
  .chip button {
    border: none;
    background: var(--paper-2);
    color: var(--ink-soft);
    width: 24px;
    height: 24px;
    border-radius: 50%;
    cursor: pointer;
    font-size: 0.75rem;
  }
  .chip button:hover {
    background: var(--red);
    color: #fff;
  }
  .add {
    display: flex;
    gap: 8px;
    margin-top: 14px;
    max-width: 420px;
  }
  .people {
    display: flex;
    flex-direction: column;
  }
  .person {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 12px 0;
    border-bottom: 1px dashed var(--line);
    flex-wrap: wrap;
  }
  .person:last-child {
    border-bottom: none;
  }
  .pinfo {
    flex: 1 1 200px;
    min-width: 0;
  }
  .small {
    font-size: 0.88rem;
  }
</style>
