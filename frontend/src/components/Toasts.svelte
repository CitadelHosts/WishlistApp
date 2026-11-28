<script>
  import { toasts } from '../lib/state.svelte.js';
</script>

<div class="toasts" role="status" aria-live="polite">
  {#each toasts.list as t (t.id)}
    <div class="toast {t.kind}">{t.message}</div>
  {/each}
</div>

<style>
  .toasts {
    position: fixed;
    bottom: 20px;
    left: 50%;
    transform: translateX(-50%);
    z-index: 100;
    display: flex;
    flex-direction: column;
    gap: 8px;
    width: min(420px, calc(100vw - 32px));
  }
  .toast {
    background: var(--green);
    color: #fff;
    font-weight: 700;
    padding: 12px 18px;
    border-radius: 14px;
    box-shadow: var(--shadow);
    animation: pop 0.25s ease-out;
  }
  .toast.error {
    background: var(--red);
  }
  @keyframes pop {
    from {
      transform: translateY(12px) scale(0.96);
      opacity: 0;
    }
  }
</style>
