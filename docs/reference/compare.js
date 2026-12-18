(() => {
  "use strict";
  const player = document.getElementById("reel");
  const vertical = window.matchMedia("(max-width: 620px) and (orientation:portrait)").matches;
  const buttons = [...document.querySelectorAll("[data-cut]")];
  const quick = [...document.querySelectorAll("[data-start]")];
  const clips = [...document.querySelectorAll("a[data-time]")];
  const links = [...quick,...clips];
  const films = {
    short: ["film/wide.mp4", "film/portrait.mp4", "film/chapters.vtt", "film/highlights.vtt"],
    full: ["reference/comparison-wide.mp4", "reference/comparison-mobile.mp4", "reference/chapters.vtt", "reference/captions-120.vtt"]
  };
  let current = "";
  const timeOf = a => Number(a.dataset.time ?? a.dataset.start);
  function highlight() {
    const t = player.currentTime;
    const full = current === "full";
    const selected = t >= (full ? 116 : 56.5) ? null :
      (full ? clips : quick).filter(a => timeOf(a) <= t).pop();
    for (const a of links) {
      if (selected === a) a.setAttribute("aria-current","true");
      else a.removeAttribute("aria-current");
    }
  }
  function choose(cut, time, play) {
    if (current !== cut) {
      const full = cut === "full";
      const files = films[cut];
      const src = new URL(files[vertical ? 1 : 0], document.baseURI).href;
      const keepCaptions = player.textTracks[1]?.mode === "showing";
      current = cut;
      player.classList.toggle("portrait", vertical);
      player.classList.toggle("landscape", !vertical);
      player.parentElement.classList.toggle("vertical", vertical);
      player.width = vertical ? 900 : 1600;
      player.height = vertical ? 1600 : 900;
      player.poster = full ? "reference/poster-" + (vertical ? "mobile" : "wide") + ".webp"
                           : "film/" + (vertical ? "portrait" : "wide") + ".webp";
      player.setAttribute("aria-label","Chrono Cross on PS1 and Another Resolution, " +
        (full ? "all 27 comparisons" : "one-minute highlights"));
      for (const button of buttons) {
        if (button.dataset.cut === current) button.setAttribute("aria-current","true");
        else button.removeAttribute("aria-current");
      }
      document.querySelector(".jump").hidden = full;
      document.getElementById("download-label").textContent = full ? "Download full comparison" : "Download highlights";
      ["wide-dl","phone-dl"].forEach((id,i) => {
        const a = document.getElementById(id);
        a.href = files[i];
        a.download = "Chrono_Cross_PS1_vs_Another_Resolution" + (full ? "_Full" : "") + (i ? "_Portrait" : "") + ".mp4";
      });
      player.querySelectorAll("track").forEach((track,i) => {
        if (track.getAttribute("src") !== files[i+2]) track.src = files[i+2];
      });
      if ((player.src || player.currentSrc) !== src) {
        player.src = src;
        player.load();
      }
      if (keepCaptions) player.textTracks[1].mode = "showing";
    }
    if (time || play) player.currentTime = time;
    if (play) player.play().catch(() => {});
    highlight();
  }
  function activate(link,cut,t) {
    link.addEventListener("click", event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || !player.canPlayType("video/mp4")) return;
      event.preventDefault();
      choose(cut,t,true);
      player.scrollIntoView({block:"center"});
    });
  }
  buttons.forEach(b => activate(b,b.dataset.cut,0));
  clips.forEach(a => activate(a,"full",timeOf(a)));
  quick.forEach(a => activate(a,"short",timeOf(a)));
  activate(document.querySelector(".watch"),"short",0);
  player.addEventListener("timeupdate", highlight);
  player.addEventListener("seeked", highlight);
  function deepLink() {
    if (location.hash === "#manual") document.getElementById("manual").open = true;
    if (location.hash === "#lettering" || location.hash === "#full") {
      const full = location.hash === "#full";
      choose(full ? "full" : "short", full ? 0 : 7, false);
      player.scrollIntoView({block:"center"});
    }
  }
  choose("short",0,false);
  deepLink();
  window.addEventListener("hashchange", deepLink);
})();
