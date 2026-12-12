self.addEventListener('install', e => { e.waitUntil(caches.open(C).then(c => c.addAll(CORE).then(() => Promise.all(AUDIO.map(u => c.add(u).catch(() => {})))))); self.skipWaiting(); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== C && k.startsWith('geo-')).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const r = e.request; if (r.method !== 'GET') return;
  const u = new URL(r.url); if (u.origin !== location.origin) return;
  if (u.pathname.includes('/audio/')) { e.respondWith(caches.open(C).then(c => c.match(r.url).then(hit => hit || fetch(r).then(res => { if (res.ok && res.status === 200) c.put(r.url, res.clone()); return res; })))); return; }
  e.respondWith(caches.open(C).then(c => c.match(r, {ignoreSearch: u.pathname.endsWith('/') || u.pathname.endsWith('index.html')}).then(hit => hit || fetch(r).then(res => { if (res.ok && res.status === 200) c.put(r, res.clone()); return res; }).catch(() => c.match('index.html')))));
});
