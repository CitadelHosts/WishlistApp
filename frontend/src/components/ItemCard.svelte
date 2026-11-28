<script>
  // One wishlist item. `children` renders the action area (edit buttons, claim button…).
  let { item, dimmed = false, children } = $props();

  const priorityLabel = { 3: '⭐ Must-have', 2: 'Would love', 1: 'Nice to have' };

  function host(url) {
    try {
      return new URL(url).hostname.replace(/^www\./, '');
    } catch {
      return url;
    }
  }
</script>

<article class="item" class:dimmed class:must={item.priority === 3}>
  <div class="body">
    <div class="top">
      <h3>{item.title}</h3>
      <div class="badges">
        {#if item.price}<span class="badge green">{item.price}</span>{/if}
        <span class="badge" class:gold={item.priority === 3}>{priorityLabel[item.priority]}</span>
      </div>
    </div>
    {#if item.notes}<p class="notes">{item.notes}</p>{/if}
    {#if item.url}
      <a class="link" href={item.url} target="_blank" rel="noopener noreferrer">🔗 {host(item.url)}</a>
    {/if}
  </div>
  {#if children}
    <div class="actions">{@render children()}</div>
  {/if}
</article>

<style>
  .item {
    background: #fff;
    border: 2px solid var(--line);
    border-radius: 16px;
    padding: 16px 18px;
    display: flex;
    gap: 14px;
    align-items: center;
    flex-wrap: wrap;
    transition: opacity 0.2s, transform 0.15s;
  }
  .item.must {
    border-color: #f0d48a;
    background: linear-gradient(135deg, #fffdf5, #fff);
  }
  .item.dimmed {
    opacity: 0.62;
    background: var(--paper-2);
  }
  .item.dimmed h3 {
    text-decoration: line-through;
    text-decoration-color: var(--red);
    text-decoration-thickness: 2px;
  }
  .body {
    flex: 1 1 260px;
    min-width: 0;
  }
  .top {
    display: flex;
    gap: 8px 12px;
    align-items: baseline;
    flex-wrap: wrap;
  }
  h3 {
    font-family: var(--body);
    font-weight: 800;
    font-size: 1.12rem;
    margin: 0;
    overflow-wrap: anywhere;
  }
  .badges {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
  }
  .notes {
    margin: 6px 0 0;
    color: var(--ink-soft);
    white-space: pre-wrap;
    overflow-wrap: anywhere;
  }
  .link {
    display: inline-block;
    margin-top: 6px;
    font-weight: 700;
    font-size: 0.92rem;
    overflow-wrap: anywhere;
  }
  .actions {
    display: flex;
    gap: 8px;
    align-items: center;
    flex-wrap: wrap;
    margin-left: auto;
  }
</style>
