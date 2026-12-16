(() => {
  const button = document.getElementById('get-d42a');
  const status = document.getElementById('d42a-status');
  const expected = '608cb2660f4b81267fd4abfef070223f4b96af958162efd0b19a45a691848d8b';
  const sizes = [9600000, 9600000, 9195514];
  const parts = Array.from(document.querySelectorAll('#manual-d42a a[download]'));
  let active = false;
  let ready;
  button.addEventListener('click', async event => {
    if (ready) return;
    event.preventDefault();
    if (active) return;
    active = true;
    button.setAttribute('aria-busy', 'true');
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 240000);
    try {
      let done = 0;
      status.textContent = 'Downloading the patcher…';
      const bytes = await Promise.all(parts.map(async (link, i) => {
        const response = await fetch(link.href, {signal: controller.signal});
        if (!response.ok) throw Error('The server returned ' + response.status);
        const chunk = await response.arrayBuffer();
        if (chunk.byteLength !== sizes[i]) throw Error('Incomplete download');
        done += chunk.byteLength;
        status.textContent = (done / 1e6).toFixed(1) + ' of 28.4 MB received';
        return chunk;
      }));
      const zip = new Blob(bytes, {type: 'application/zip'});
      const hash = await crypto.subtle.digest('SHA-256', await zip.arrayBuffer());
      const hex = Array.from(new Uint8Array(hash), x => x.toString(16).padStart(2, '0')).join('');
      if (hex !== expected) throw Error('Checksum mismatch');
      ready = URL.createObjectURL(zip);
      button.href = ready;
      button.download = 'another-resolution-r51-d42a.zip';
      status.textContent = 'ZIP verified. If your download didn’t start, tap Download again.';
      button.click();
    } catch (err) {
      controller.abort();
      status.textContent = 'Couldn’t verify the ZIP. Try again or use the manual download below.';
      document.getElementById('manual-d42a').open = true;
    } finally {
      clearTimeout(timeout);
      button.removeAttribute('aria-busy');
      active = false;
    }
  });
})();
