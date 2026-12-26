// Service worker: offline shell + cached (still encrypted) content.
const VERSION = '0b9247e175';
const SHELL = `pa-shell-${VERSION}`;
const DATA = `pa-data-${VERSION}`;
const ASSETS = [
  './', 'index.html', 'manifest.webmanifest',
  'assets/css/app.css',
  'assets/js/app.js', 'assets/js/api.js', 'assets/js/store.js', 'assets/js/ui.js', 'assets/js/render.js', 'assets/js/anim.js', 'assets/js/scene.js',
  'assets/js/pointer.js', 'assets/js/icons.js', 'assets/js/art.js', 'assets/js/chat.js', 'assets/js/admin.js', 'assets/js/editor.js',
  'assets/fonts/vazirmatn-arabic.woff2', 'assets/fonts/vazirmatn-latin.woff2', 'assets/fonts/stix-two-math.woff2',
  'assets/fonts/naskh-400.woff2', 'assets/fonts/naskh-700.woff2', 'assets/fonts/kufi-arabic.woff2',
  'icons/icon.svg', 'icons/icon-192.png', 'icons/apple-touch-icon.png',
  'c/index.bin',
];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(SHELL).then((c) => c.addAll(ASSETS)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', (e) => {
  e.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter((k) => k.startsWith('pa-') && k !== SHELL && k !== DATA && k !== 'pa-dbmedia').map((k) => caches.delete(k)));
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;
  const path = url.pathname;
  // HTML navigation: network first, fall back to cached shell
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).then((r) => {
      const copy = r.clone();
      caches.open(SHELL).then((c) => c.put('index.html', copy));
      return r;
    }).catch(() => caches.match('index.html')));
    return;
  }
  // encrypted PDF / Word downloads are big: straight from the network, never cached
  if (/\/d\/[^/]+\.bin$/.test(path)) return;
  // encrypted content + images + vendor libs: cache first
  if (/\/(c|m)\/[^/]+\.bin$/.test(path) || path.includes('/vendor/')) {
    e.respondWith(caches.match(req, { ignoreSearch: true }).then((hit) => hit || fetch(req).then((r) => {
      if (r.ok) { const copy = r.clone(); caches.open(DATA).then((c) => c.put(req, copy)); }
      return r;
    })));
    return;
  }
  // app shell: cache first, refresh in background
  e.respondWith(caches.match(req, { ignoreSearch: true }).then((hit) => {
    const net = fetch(req).then((r) => {
      if (r.ok) { const copy = r.clone(); caches.open(SHELL).then((c) => c.put(req, copy)); }
      return r;
    }).catch(() => hit);
    return hit || net;
  }));
});
