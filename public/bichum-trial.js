// The web edition runs inside Bichum's first-party session. No account data is exchanged.
(() => {
  if (location.hostname !== 'dmlwjd85.github.io') return;
  const site = 'https://bichum.net';
  const link = new URL('/playground/', site);
  const game = 'dongne';
  const play = '';
  link.searchParams.set('game', game);
  const pack = new URLSearchParams(location.search).get('pack');
  if (pack && /^[a-z]{1,20}$/.test(pack)) link.searchParams.set('pack', pack);
  const root = document.documentElement;
  root.inert = true;
  root.style.visibility = 'hidden';
  if (window === top) {
    location.replace(link.href);
    return;
  }

  let active = false;
  function ready() {
    if (parent === top) parent.postMessage({ type: 'bichum:ready', game, play }, site);
  }
  addEventListener('message', event => {
    const data = event.data;
    if (event.source !== parent || parent !== top || event.origin !== site) return;
    if (data?.type !== 'bichum:enter' || data.game !== game || data.play !== play) return;
    root.inert = false;
    root.style.removeProperty('visibility');
    active = true;
  });
  addEventListener('pagehide', () => {
    active = false;
    root.inert = true;
    root.style.visibility = 'hidden';
  });
  addEventListener('pageshow', ready);
  addEventListener('bichum:finish', () => {
    if (active) parent.postMessage({ type: 'bichum:finish', game, play }, site);
  });
  ready();
})();
