/* خواطر ودروس التفسير — عامل الخدمة (PWA) */
var CACHE = "sharawy-tafsir-v1";
var PRECACHE = [
  "./",
  "index.html",
  "css/style.css",
  "js/app.js",
  "js/surahs.js",
  "data/collections.js",
  "manifest.webmanifest",
  "icons/icon-192.png",
  "icons/icon-512.png",
  "icons/apple-touch-icon.png"
];

self.addEventListener("install", function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return Promise.all(PRECACHE.map(function (u) {
        return c.add(u).catch(function () {});
      }));
    }).then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener("activate", function (e) {
  e.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.map(function (k) {
        if (k !== CACHE) return caches.delete(k);
      }));
    }).then(function () { return self.clients.claim(); })
  );
});

self.addEventListener("fetch", function (e) {
  var url = new URL(e.request.url);
  // الصوت: مرّره للشبكة مباشرة (ملفات كبيرة ولا تُخزّن)
  if (e.request.headers.get("Range") || url.pathname.match(/\.(mp3|m4a|wav|aac|ogg)$/i)) return;
  if (e.request.method !== "GET") return;

  e.respondWith(
    caches.match(e.request, { ignoreSearch: true }).then(function (cached) {
      var network = fetch(e.request).then(function (resp) {
        if (resp && resp.ok && url.origin === location.origin) {
          var copy = resp.clone();
          caches.open(CACHE).then(function (c) { c.put(e.request, copy); });
        }
        return resp;
      }).catch(function () { return cached; });
      // استراتيجية: الكاش أولًا للملفات الثابتة، والتحديث في الخلفية
      return cached || network;
    }).catch(function () { return fetch(e.request); })
  );
});
