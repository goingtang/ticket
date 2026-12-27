/* 演唱會搶票日曆提醒 service worker
 * 網頁與資料（HTML、calendar.ics）一律「網路優先」，確保看到最新開賣時間；離線時才用快取。
 * 圖片、CSS 等靜態檔「快取優先、背景更新」。改版時調高 VERSION。 */
const VERSION = "v1-2026-12-27";
const CACHE = "concert-" + VERSION;
const PRECACHE = ["/", "/concert/", "/guide/", "/assets/pages.css", "/assets/hero.webp",
  "/assets/icons/icon-192.png", "/manifest.webmanifest"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(PRECACHE)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys()
    .then((keys) => Promise.all(keys.filter((k) => k.startsWith("concert-") && k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});

function isFresh(req, url) {
  return req.mode === "navigate" || req.destination === "document" ||
    /\.(ics|xml|txt|webmanifest)$/.test(url.pathname) || url.pathname.endsWith("/");
}

self.addEventListener("fetch", (e) => {
  const req = e.request;
  const url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== self.location.origin) return; // 售票平台等外部連結不經過快取
  if (isFresh(req, url)) {
    e.respondWith(fetch(req).then((res) => {
      if (res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); }
      return res;
    }).catch(() => caches.match(req, { ignoreSearch: true })
      .then((hit) => hit || (req.mode === "navigate" ? caches.match("/") : Response.error()))));
    return;
  }
  e.respondWith(caches.match(req).then((hit) => {
    const net = fetch(req).then((res) => {
      if (res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); }
      return res;
    }).catch(() => hit);
    return hit || net;
  }));
});
