(() => {
  "use strict";
  const player = document.getElementById("reel");
  const clips = Array.from(document.querySelectorAll("a[data-time]"));
  const narrow = window.matchMedia("(max-width: 620px) and (orientation:portrait)");
  function format(portrait) {
    player.classList.toggle("portrait", portrait);
    player.parentElement.classList.toggle("vertical", portrait);
    player.classList.toggle("landscape", !portrait);
    player.poster = "r52/poster-" + (portrait ? "mobile" : "wide") + ".webp";
    player.width = portrait ? 900 : 1600;
    player.height = portrait ? 1600 : 900;
  }
  // Browsers that ignore the media attribute select the first source on every screen.
  const usePortrait = narrow.matches;
  const preferred = player.querySelectorAll("source")[usePortrait ? 0 : 1].src;
  if (player.currentSrc !== preferred) player.src = preferred;
  format(usePortrait);
  player.addEventListener("loadedmetadata", () => format(player.videoHeight > player.videoWidth));
  let active = null;
  function highlight() {
    const at = player.currentTime;
    const link = at >= 57 ? null : clips.filter(c => Number(c.dataset.time) <= at).pop();
    if (active === link) return;
    if (active) active.removeAttribute("aria-current");
    active = link;
    if (link) link.setAttribute("aria-current", "true");
  }
  function start(at) {
    if (player.error || !player.canPlayType("video/mp4")) return false;
    player.currentTime = at;
    player.play().catch(() => {});
    player.scrollIntoView({block:"center"});
    highlight();
    return true;
  }
  player.addEventListener("timeupdate", highlight);
  player.addEventListener("seeked", highlight);
  clips.forEach(link => link.addEventListener("click", event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    if (start(Number(link.dataset.time))) event.preventDefault();
  }));
  document.querySelector(".watch").addEventListener("click", event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    if (start(0)) event.preventDefault();
  });
  const manual = document.getElementById("manual");
  function reveal() {
    if (location.hash === "#manual") manual.open = true;
  }
  reveal();
  window.addEventListener("hashchange", reveal);
})();
