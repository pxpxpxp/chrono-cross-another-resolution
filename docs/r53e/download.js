(() => {
  "use strict";
  const name = "Chrono_Cross_Another_Resolution_R53E.zip";
  const digest = "782d54c47c2721aac6827bc0adbad57912a90e61a4c6faa7d7a041b089c7ed6b";
  const buttons = document.querySelectorAll("a[data-kit]");
  const notices = document.querySelectorAll("[data-progress]");
  const manual = document.querySelector("details#manual");
  let busy = false;
  let verified = false;

  for (const notice of notices) notice.setAttribute("role", "status");
  function status(message) {
    for (const notice of notices) notice.textContent = message;
  }

  async function download(event) {
    if (verified || event.button !== 0 || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
    event.preventDefault();
    if (busy) return;
    busy = true;
    const button = event.currentTarget;
    for (const link of buttons) link.setAttribute("aria-busy", "true");
    let failure = "This browser cannot verify the ZIP.";
    let controller, timeout;
    try {
      if (!window.crypto?.subtle || !window.fetch || !window.AbortController ||
          !URL.createObjectURL || !("download" in button)) throw new Error();
      failure = "The download was interrupted.";
      status("Downloading the offline installer and both patches…");
      controller = new AbortController();
      timeout = setTimeout(() => controller.abort(), 120000);
      const sizes = [6711083, 6711083, 6711081];
      const parts = await Promise.all(sizes.map(async (size, index) => {
        const response = await fetch("r53e/r53e-782d54c4.part" + index, {signal: controller.signal});
        if (!response.ok) throw new Error();
        const bytes = await response.arrayBuffer();
        if (bytes.byteLength !== size) throw new Error();
        return bytes;
      }));
      status("Checking the ZIP…");
      failure = "The ZIP failed verification.";
      const zip = new Blob(parts, {type: "application/zip"});
      const hash = await crypto.subtle.digest("SHA-256", await zip.arrayBuffer());
      if (Array.from(new Uint8Array(hash), b => b.toString(16).padStart(2, "0")).join("") !== digest) throw new Error();

      // Keep a normal download link for browsers that require a second user gesture.
      failure = "The browser could not save the ZIP.";
      const url = URL.createObjectURL(zip);
      for (const link of buttons) {
        link.href = url;
        link.download = name;
      }
      verified = true;
      status("ZIP verified. If it didn’t save, select Download again.");
      button.click();
    } catch {
      controller?.abort();
      status(failure + " Retry or use the manual download below.");
      if (manual) {
        manual.open = true;
        manual.scrollIntoView({block: "center"});
      }
    } finally {
      clearTimeout(timeout);
      busy = false;
      for (const link of buttons) link.removeAttribute("aria-busy");
    }
  }

  for (const button of buttons) button.addEventListener("click", download);
})();
