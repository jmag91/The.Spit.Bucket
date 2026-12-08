// Network-first: always tries the live site, falls back to the last copy if you are offline.
// Only same-origin files are stored; line-history data from raw.githubusercontent.com is never cached.
const C = "spit-bucket-v1";
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", (e) => {
  const r = e.request;
  if (r.method !== "GET" || new URL(r.url).origin !== self.location.origin) return;
  e.respondWith(
    fetch(r).then((res) => {
      if (res.ok) { const copy = res.clone(); caches.open(C).then((c) => c.put(r, copy)); }
      return res;
    }).catch(() => caches.match(r))
  );
});
