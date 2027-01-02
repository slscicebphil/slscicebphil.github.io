/*
 * sw.js: keeps the site's own pages on the device, so the site opens with no signal. Raise VERSION with every change (tools/build.py does it).
 * IT TOUCHES ONLY THE FILES IN THE LIST. Everything else, above all /sinulog-duty/ (the scanner, the duty map, the Admin page) and Firebase,
 * goes straight through. Those apps have offline files of their own, and this one must never answer for them or delete theirs.
 */
const PREFIX = 'slsci-site-', VERSION = PREFIX + '0.8.1';
const FILES = ['/', '/team/', '/sinulog/', '/logistics/', '/guides/', '/account/', '/guides/questions/', '/guides/questions/manage/', '/files/', '/guides/base-laptop.pdf', '/guides/if-something-goes-wrong.pdf', '/css/site.css', '/js/site.js', '/js/door.js', '/js/logistics.js', '/js/wall.js', '/js/account.js', '/js/questions.js', '/js/search.js', '/js/faq.js', '/js/manage.js', '/js/team.js', '/js/countdown.js', '/js/ready.js', '/js/files.js', '/fonts/archivo.woff2', '/img/logo.png', '/img/icon-192.png', '/manifest.webmanifest'];
self.addEventListener('install', (e) => e.waitUntil(caches.open(VERSION).then((c) => c.addAll(FILES.map((f) => new Request(f, { cache: 'reload' })))).then(() => self.skipWaiting())));
self.addEventListener('activate', (e) => e.waitUntil(caches.keys().then((k) => Promise.all(k.filter((x) => x.startsWith(PREFIX) && x !== VERSION).map((x) => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener('fetch', (e) => {
  const u = new URL(e.request.url), path = u.pathname.replace(/index\.html$/, '');
  if (e.request.method !== 'GET' || u.origin !== self.location.origin || !FILES.includes(path)) return;
  // The newest from the internet first; the kept copy when there is none, or when it takes longer than 3 seconds.
  const kept = () => caches.open(VERSION).then((c) => c.match(path));
  e.respondWith((async () => {
    const net = fetch(e.request).then((r) => { if (!r.ok) throw new Error('not found'); return r; });
    const slow = new Promise((ok) => setTimeout(async () => { const k = await kept(); if (k) ok(k); }, 3000));
    try { return await Promise.race([net, slow]); } catch (x) { return (await kept()) || Response.error(); }
  })());
});
