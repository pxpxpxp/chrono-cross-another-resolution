(() => {
  const video = document.querySelector('#showcase video');
  if (!video || !video.canPlayType('video/mp4')) return;

  for (const link of document.querySelectorAll('.timings a[href*="#t="]')) {
    link.addEventListener('click', event => {
      if (event.button !== 0 || event.metaKey || event.ctrlKey ||
          event.altKey || event.shiftKey || video.error) return;
      const seconds = Number(link.hash.slice(3));
      if (!Number.isFinite(seconds)) return;
      video.currentTime = seconds;
      const playback = video.play();
      event.preventDefault();
      video.scrollIntoView({ block: 'center', behavior: 'instant' });
      video.focus({ preventScroll: true });
      // Leave native controls available if the browser requires a second tap.
      if (playback) playback.catch(() => {});
    });
  }
})();
