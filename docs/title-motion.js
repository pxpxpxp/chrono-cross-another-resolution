(() => {
  "use strict";
  const canvas = document.getElementById("title-motion");
  const button = document.getElementById("motion-toggle");
  const ctx = canvas.getContext("2d", {alpha:false});
  if (!ctx) return;
  const preference = matchMedia("(prefers-reduced-motion: reduce)");
  const interval = 1000 / 15;
  let atlas = [], count = 0, loading = false, visible = false;
  let paused = preference.matches, frame = 0, next = null, request = 0;
  const showLabel = () => { button.textContent = paused ? "Play title animation" : "Pause title animation"; };
  const draw = () => {
    const tile = frame % 36;
    ctx.drawImage(atlas[Math.floor(frame / 36)], (tile % 6) * 320, Math.floor(tile / 6) * 240,
      320, 240, 0, 0, 320, 240);
    canvas.hidden = false;
  };
  function tick(time) {
    request = 0;
    if (paused || !visible || document.hidden) return;
    if (next === null) {
      draw();
      next = time + interval;
    } else if (time >= next) {
      const steps = Math.floor((time - next) / interval) + 1;
      frame = (frame + steps) % count;
      next += steps * interval;
      draw();
    }
    request = requestAnimationFrame(tick);
  }
  async function load() {
    if (loading || atlas.length) return;
    loading = true;
    try {
      const response = await fetch("title-motion-config.json");
      if (!response.ok) throw new Error("Title animation unavailable");
      const config = await response.json();
      if (!Number.isInteger(config.frames) || config.frames < 2 ||
          config.sheets !== Math.ceil(config.frames / 36) || config.sheets > 6) throw new Error("Invalid title atlas");
      atlas = await Promise.all(Array.from({length:config.sheets}, (_, i) => {
        const img = new Image();
        img.src = `title-motion-${i+1}.webp`;
        return img.decode().then(() => img);
      }));
      count = config.frames;
      sync();
    } catch {
      button.hidden = true; // Keep the original, static title image if media fails.
    }
  }
  function sync() {
    if (paused || !visible || document.hidden) {
      if (request) cancelAnimationFrame(request);
      request = 0;
      next = null;
      return;
    }
    if (!atlas.length) { load(); return; }
    if (!request) request = requestAnimationFrame(tick);
  }
  button.addEventListener("click", () => { paused = !paused; showLabel(); sync(); });
  preference.addEventListener("change", () => { paused = preference.matches; if (paused) canvas.hidden = true; showLabel(); sync(); });
  document.addEventListener("visibilitychange", sync);
  showLabel();
  button.hidden = false;
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; sync(); }).observe(canvas.parentElement);
  } else { visible = true; sync(); }
})();
