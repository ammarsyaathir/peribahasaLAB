{% load static %}/* Service worker PeribahasaLab: cache aset statik + halaman luar talian.
   Halaman dan API sentiasa diambil dari rangkaian (data pengguna tidak dicache). */
const CACHE = "peribahasalab-v4";
const OFFLINE_URL = "{% url 'offline' %}";
const ASSETS = [
  OFFLINE_URL,
  "{% static 'lab/css/app.css' %}",
  "{% static 'lab/js/app.js' %}",
  "{% static 'lab/img/icon.svg' %}",
  "{% static 'lab/img/icon-192.png' %}"
];

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((c) => c.addAll(ASSETS)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;
  if (/^\/(api|admin|accounts)\//.test(url.pathname)) return;

  if (req.mode === "navigate") {
    event.respondWith(fetch(req).catch(() => caches.match(OFFLINE_URL)));
    return;
  }
  if (url.pathname.startsWith("/static/")) {
    event.respondWith(
      caches.open(CACHE).then(async (cache) => {
        const hit = await cache.match(req);
        const net = fetch(req)
          .then((res) => { if (res.ok) cache.put(req, res.clone()); return res; })
          .catch(() => hit);
        return hit || net;
      })
    );
  }
});
