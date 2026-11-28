<script>
  // Gently falling snowflakes, generated once.
  const flakes = Array.from({ length: 40 }, () => ({
    left: Math.random() * 100,
    size: 0.5 + Math.random() * 1.1,
    duration: 9 + Math.random() * 14,
    delay: -Math.random() * 20,
    drift: (Math.random() - 0.5) * 80,
    opacity: 0.35 + Math.random() * 0.6,
    char: Math.random() > 0.5 ? '❄' : '•',
  }));
</script>

<div class="snow" aria-hidden="true">
  {#each flakes as f}
    <span
      style="left:{f.left}%; font-size:{f.size}rem; animation-duration:{f.duration}s; animation-delay:{f.delay}s; opacity:{f.opacity}; --drift:{f.drift}px"
      >{f.char}</span
    >
  {/each}
</div>

<style>
  .snow {
    position: fixed;
    inset: 0;
    pointer-events: none;
    overflow: hidden;
    z-index: 0;
  }
  span {
    position: absolute;
    top: -2rem;
    color: #fff;
    animation-name: fall;
    animation-timing-function: linear;
    animation-iteration-count: infinite;
  }
  @keyframes fall {
    to {
      transform: translate(var(--drift), 110vh) rotate(360deg);
    }
  }
</style>
