<script>
  import { untrack } from 'svelte';

  let { initial = null, onsave, oncancel = null, busy = false, submitLabel = 'Add to my list' } = $props();

  // The form edits a copy of the item it was opened with.
  const start = untrack(() => initial);

  let title = $state(start?.title ?? '');
  let url = $state(start?.url ?? '');
  let price = $state(start?.price ?? '');
  let notes = $state(start?.notes ?? '');
  let priority = $state(start?.priority ?? 2);

  const uid = Math.random().toString(36).slice(2, 8);

  async function submit(e) {
    e.preventDefault();
    const ok = await onsave({ title, url, price, notes, priority: +priority });
    if (ok && !start) {
      title = url = price = notes = '';
      priority = 2;
    }
  }
</script>

<form class="stack" onsubmit={submit}>
  <div class="field">
    <label for="t-{uid}">What do you wish for?</label>
    <input id="t-{uid}" bind:value={title} required maxlength="200" placeholder="Cozy reindeer slippers" />
  </div>
  <div class="row">
    <div class="field grow">
      <label for="u-{uid}">Link <span class="opt">(optional)</span></label>
      <input id="u-{uid}" bind:value={url} maxlength="1000" placeholder="https://…" inputmode="url" />
    </div>
    <div class="field price">
      <label for="p-{uid}">Price <span class="opt">(optional)</span></label>
      <input id="p-{uid}" bind:value={price} maxlength="50" placeholder="$25" />
    </div>
  </div>
  <div class="field">
    <label for="n-{uid}">Notes <span class="opt">(size, color, any details)</span></label>
    <textarea id="n-{uid}" bind:value={notes} maxlength="2000" rows="2"></textarea>
  </div>
  <fieldset class="field">
    <legend>How much do you want it?</legend>
    <div class="prio">
      {#each [[1, '🙂 Nice to have'], [2, '😊 Would love'], [3, '🤩 Must-have']] as [v, label]}
        <label class:on={+priority === v}>
          <input type="radio" name="prio-{uid}" value={v} bind:group={priority} />
          {label}
        </label>
      {/each}
    </div>
  </fieldset>
  <div class="row">
    <button class="btn green" disabled={busy}>{busy ? 'Saving…' : submitLabel}</button>
    {#if oncancel}<button type="button" class="btn ghost" onclick={oncancel}>Cancel</button>{/if}
  </div>
</form>

<style>
  .price {
    flex: 0 1 140px;
  }
  .opt {
    font-weight: 600;
    color: var(--ink-soft);
    font-size: 0.82rem;
  }
  fieldset {
    border: none;
    padding: 0;
    margin: 0;
  }
  legend {
    font-weight: 700;
    font-size: 0.92rem;
    margin-bottom: 6px;
    padding: 0;
  }
  .prio {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
  }
  .prio label {
    margin: 0;
    border: 2px solid var(--line);
    border-radius: 999px;
    padding: 7px 14px;
    cursor: pointer;
    font-weight: 700;
    background: #fff;
    user-select: none;
  }
  .prio label.on {
    border-color: var(--green);
    background: #dcf1e5;
    color: var(--green-dark);
  }
  .prio input {
    position: absolute;
    opacity: 0;
    width: 1px;
    height: 1px;
  }
  .prio label:has(input:focus-visible) {
    box-shadow: 0 0 0 3px rgba(31, 122, 77, 0.3);
  }
</style>
