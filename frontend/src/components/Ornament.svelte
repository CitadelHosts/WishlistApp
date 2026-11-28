<script>
  // A round bauble avatar showing someone's initial, colored from their name.
  let { name = '', size = 56 } = $props();

  const palette = ['#c8102e', '#1f7a4d', '#d99a00', '#2b6cb0', '#8e3fa8', '#d1495b', '#0f8b8d'];
  const color = $derived(
    palette[[...name].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7) % palette.length]
  );
  const initial = $derived(name.trim().charAt(0).toUpperCase() || '?');
</script>

<span class="ornament" style="--c:{color}; --s:{size}px" aria-hidden="true">
  <span class="cap"></span>
  <span class="ball">{initial}</span>
</span>

<style>
  .ornament {
    display: inline-flex;
    flex-direction: column;
    align-items: center;
    flex-shrink: 0;
  }
  .cap {
    width: calc(var(--s) * 0.28);
    height: calc(var(--s) * 0.14);
    background: linear-gradient(90deg, #b8912e, #f2c14e, #b8912e);
    border-radius: 3px 3px 1px 1px;
    margin-bottom: -2px;
    position: relative;
    z-index: 1;
  }
  .ball {
    width: var(--s);
    height: var(--s);
    border-radius: 50%;
    display: grid;
    place-items: center;
    color: #fff;
    font-weight: 800;
    font-size: calc(var(--s) * 0.42);
    background:
      radial-gradient(circle at 32% 28%, rgba(255, 255, 255, 0.55), transparent 32%),
      var(--c);
    box-shadow: inset -4px -6px 10px rgba(0, 0, 0, 0.25);
  }
</style>
