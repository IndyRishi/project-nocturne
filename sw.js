self.addEventListener("install", event => {
  event.waitUntil(
    caches.open("skymap-v1").then(cache => {
      return cache.addAll([
        "/",
        "https://unpkg.com/leaflet/dist/leaflet.css",
        "https://unpkg.com/leaflet/dist/leaflet.js",
        "https://unpkg.com/leaflet.heat/dist/leaflet-heat.js"
      ]);
    })
  );
});

self.addEventListener("fetch", event => {
  event.respondWith(
    caches.match(event.request).then(response => {
      return response || fetch(event.request);
    })
  );
});self.addEventListener("install", event => {
  event.waitUntil(
    caches.open("skymap-v1").then(cache => {
      return cache.addAll([
        "/",
        "https://unpkg.com/leaflet/dist/leaflet.css",
        "https://unpkg.com/leaflet/dist/leaflet.js",
        "https://unpkg.com/leaflet.heat/dist/leaflet-heat.js"
      ]);
    })
  );
});

self.addEventListener("fetch", event => {
  event.respondWith(
    caches.match(event.request).then(response => {
      return response || fetch(event.request);
    })
  );
});