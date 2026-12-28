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
  // A new game selection has an explicit startRegion. Never export legacy
  // residence fields, room numbers, player names or the reconnect key.
  const walletKey = 'dongne-wallet';
  const city = id => typeof id === 'string' && /^[a-z]{1,20}$/.test(id);
  function progress(raw) {
    const { points, open, free, games, startRegion, moved } = JSON.parse(raw);
    const selected = city(startRegion) || (typeof startRegion === 'string' && /^(?:[가-힣]{2,5}군|고성군\((?:강원|경남)\))$/.test(startRegion));
    const unlocked = Array.isArray(open) ? open.filter(id => city(id) && (selected || id !== free)) : [];
    return {
      points: Number.isSafeInteger(points) && points >= 0 ? points : 0,
      open: unlocked,
      ...(selected ? { startRegion, free: unlocked.includes(free) ? free : null,
        moved: Number.isSafeInteger(moved) && moved > 0 ? moved : null } : {}),
      games: Array.isArray(games) ? games.filter(id => typeof id === 'string' && /^[a-z0-9]+-[a-z0-9]+$/.test(id)).slice(-60) : [],
    };
  }
  function snapshot() {
    const saved = Object.fromEntries(slots);
    if (walletKey in saved) {
      try {
        const wallet = progress(saved[walletKey]);
        if (!wallet.open.includes(saved['dongne-pack'])) {
          delete saved['dongne-pack'];
          if (wallet.free) saved['dongne-pack'] = wallet.free;
        }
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
  let pending;
  function checkpoint(value) {
    let queue = Promise.resolve();
    const vault = {
      value,
      write(next) {
        const task = queue.then(() => new Promise((resolve,reject) => {
          const request = crypto.randomUUID();
          const timeout = setTimeout(() => pending?.ack(false), 15000);
          pending = { request, ack(ok) {
            clearTimeout(timeout);
            pending = null;
            if (!ok) return reject(Error('저장 확인 실패'));
            vault.value = next;
            resolve();
          }};
          send('bichum:checkpoint',{ request, value:next });
        }));
        queue = task.catch(() => {});
        return task;
      },
    };
    return vault;
  }
  function mount(data) {
    if (data.guest === false && 'checkpoint' in data) window.dongneCheckpoint = checkpoint(data.checkpoint);
    const allowed = new Set(data.keys);
    const transient = new Map();
    const values = key => allowed.has(key) ? slots : transient;
    for (const [key, value] of Object.entries(data.slots)) {
      if (allowed.has(key) && typeof value === 'string') slots.set(key, value);
    }
    if (slots.has(walletKey)) {
      try {
        const w = progress(slots.get(walletKey));
        slots.set(walletKey, JSON.stringify(w));
        if (!w.open.includes(slots.get('dongne-pack'))) slots.delete('dongne-pack');
      }
      catch { slots.delete(walletKey); }
    }
    if (!slots.has(walletKey)) slots.delete('dongne-pack');
    addEventListener('dongne:change-board', () => publish());
    // This random per-browser profile namespace contains no account identifiers.
    // Room hints are kept on this device, never in a Bichum account save.
    if (typeof data.roomScope === 'string' && /^[a-f0-9-]{36}$/.test(data.roomScope)) {
      window.dongneRoomScope = data.roomScope;
      try { window.dongneRoomStorage = window.localStorage; } catch { /* Third-party storage blocked. */ }
      if (!window.dongneRoomStorage) {
        window.dongneResume = {
          data: data.resume,
          save: value => send('bichum:resume', { value }),
        };
      }
    }
    addEventListener('dongne:region-selected', () => publish());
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
    if (data.type === 'bichum:checkpoint-ack' && active && data.channel === channel &&
        pending && pending.request === data.request) return pending.ack(data.ok === true);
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
