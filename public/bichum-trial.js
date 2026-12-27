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

  // Do not start the game until this tab has received its own save.
  const channel = crypto.randomUUID();
  let active = false;
  let start;
  window.bichumReady = new Promise(resolve => { start = resolve; });
  const send = (type, extra) => parent.postMessage({ type, game, play, channel, ...extra }, site);
  const slots = new Map();
  // The device wallet also stores a home town and multiplayer room references.
  // Only earned progress crosses the frame boundary, even on a round finish.
  const walletKey = 'dongne-wallet';
  const city = id => typeof id === 'string' && /^[a-z]{1,20}$/.test(id);
  function progress(raw) {
    const { points, open, free, games } = JSON.parse(raw);
    return {
      points: Number.isSafeInteger(points) && points >= 0 ? points : 0,
      open: Array.isArray(open) ? open.filter(id => city(id) && id !== free) : [],
      games: Array.isArray(games) ? games.filter(id => typeof id === 'string' && /^[a-z0-9]+-[a-z0-9]+$/.test(id)).slice(-60) : [],
    };
  }
  function snapshot() {
    const saved = Object.fromEntries(slots);
    if (walletKey in saved) {
      try {
        const wallet = progress(saved[walletKey]);
        if (!wallet.open.includes(saved['dongne-pack'])) delete saved['dongne-pack'];
        saved[walletKey] = JSON.stringify(wallet);
      } catch {
        delete saved[walletKey];
        delete saved['dongne-pack'];
      }
    } else delete saved['dongne-pack'];
    return saved;
  }
  let dirty = false;
  let timer;
  function publish(finished = false, detail = '') {
    if (!active || (!dirty && !finished)) return;
    clearTimeout(timer);
    dirty = false;
    send(finished ? 'bichum:finish' : 'bichum:save', { slots: snapshot(), detail });
  }
  function changed() {
    dirty = true;
    clearTimeout(timer);
    timer = setTimeout(publish, 160);
  }
  // The frame receives game fields only. Other settings, lobby identities,
  // network session keys and backups never leave this document.
  function mount(data) {
    const allowed = new Set(data.keys);
    const transient = new Map();
    const values = key => allowed.has(key) ? slots : transient;
    for (const [key, value] of Object.entries(data.slots)) {
      if (allowed.has(key) && typeof value === 'string') slots.set(key, value);
    }
    if (slots.has(walletKey)) {
      try { slots.set(walletKey, JSON.stringify(progress(slots.get(walletKey)))); }
      catch { slots.delete(walletKey); }
    }
    // A board change reloads the frame. Keep the local choice for that one
    // navigation only, scoped to this tab and separate from the account.
    // Cross-site frames can have all Web Storage disabled. The frame's own
    // history entry survives reload without placing the choice in its URL.
    const transfer = 'dongne:change-board';
    try {
      const handoff = history.state?.[transfer];
      if (handoff) history.replaceState(null, '');
      if (handoff && Date.now() - handoff.time < 60000 && handoff.guest === data.guest && handoff.pack === pack) {
        const wallet = progress(slots.get(walletKey) || '{}');
        const { home, free, moved } = handoff;
        if (free && !wallet.open.includes(free)) wallet.open.push(free);
        slots.set(walletKey, JSON.stringify({ ...wallet, home, free, moved }));
      }
    } catch { /* A missing handoff must never prevent entry. */ }
    addEventListener('dongne:change-board', event => {
      try {
        const { home, free, moved } = JSON.parse(slots.get(walletKey));
        event.detail[transfer] = {
          home, free, moved, guest: data.guest, time: Date.now(), pack: slots.get('dongne-pack'),
        };
      } catch { /* The new board can still open by URL. */ }
      publish();
    });
    const storage = {
      get length() { return slots.size + transient.size; },
      key(n) { return [...slots.keys(), ...transient.keys()][n] ?? null; },
      getItem(key) { return values(key).get(key) ?? null; },
      setItem(key, value) {
        value = String(value);
        if (values(key).get(key) === value) return;
        values(key).set(key, value);
        if (allowed.has(key)) changed();
      },
      removeItem(key) {
        if (values(key).delete(key) && allowed.has(key)) changed();
      },
      clear() { transient.clear(); if (slots.size) { slots.clear(); changed(); } },
    };
    Object.defineProperty(window, 'localStorage', { configurable: true, value: storage });
    window.bichumGuest = data.guest === true;
  }
  addEventListener('message', event => {
    const data = event.data;
    if (event.source !== parent || parent !== top || event.origin !== site) return;
    if (data?.game !== game || data.play !== play) return;
    if (data.type === 'bichum:screen' && active && data.channel === channel && typeof data.fullscreen === 'boolean') {
      const port = window.DongnePlaygroundScreen;
      if (port) {
        port.state = data.fullscreen ? 'on' : 'off';
        port.onmessage?.({ data: data.failed ? 'failed' : port.state });
      }
      return;
    }
    if (data.type !== 'bichum:enter' || active) return;
    if (data.channel && data.channel !== channel) return;
    if (start) {
      if (data.channel && Array.isArray(data.keys) && data.slots) mount(data);
      if (data.channel === channel && typeof data.fullscreen === 'boolean') {
        window.DongnePlaygroundScreen = {
          state: data.fullscreen ? 'on' : 'off',
          postMessage(op) {
            if (op === 'sync') this.onmessage?.({ data: this.state });
            else if (active && (op === 'toggle' || op === 'start')) send('bichum:screen', { op });
          },
        };
      }
      start();
      start = null;
    }
    active = true;
    root.inert = false;
    root.style.removeProperty('visibility');
  });
  addEventListener('pagehide', () => {
    publish();
    active = false;
    root.inert = true;
    root.style.visibility = 'hidden';
  });
  document.addEventListener('visibilitychange', () => { if (document.hidden) publish(); });
  addEventListener('pageshow', event => { if (event.persisted) location.reload(); });
  addEventListener('bichum:finish', event => {
    // Settlement may write rewards synchronously after announcing the result.
    queueMicrotask(() => publish(true, event.detail));
  });
  if (parent === top) send('bichum:ready');
})();
