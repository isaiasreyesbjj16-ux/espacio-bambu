/*
  Service worker de ESPACIO BAMBU (PWA).

  Estrategia:
  - estaticos (css, js, iconos): cache primero, red despues (copia nueva
    en segundo plano con "stale-while-revalidate").
  - paginas (navegaciones): red primero; si no hay internet, se sirve
    lo ultimo cacheado.
  - llamadas /api/: jamas se cachean (son datos vivos del alumno).
*/

const CACHE = "bambu-v1";
const ESTATICOS = [
  "/",
  "/static/estilo.css",
  "/static/manifest.json",
  "/static/favicon.svg",
  "/static/icon-192.png",
  "/static/icon-512.png",
  "/static/apple-touch-icon.png"
];

self.addEventListener("install", (evento) => {
  evento.waitUntil(
    caches.open(CACHE).then((c) => c.addAll(ESTATICOS)).then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (evento) => {
  evento.waitUntil(
    caches.keys()
      .then((nombres) => Promise.all(
        nombres.filter((n) => n !== CACHE).map((n) => caches.delete(n))
      ))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (evento) => {
  const req = evento.request;
  if (req.method !== "GET") return;

  const url = new URL(req.url);
  // los datos del alumno nunca se cachean
  if (url.pathname.startsWith("/api/")) return;

  // paginas: red primero, cache como respaldo
  if (req.mode === "navigate") {
    evento.respondWith(
      fetch(req)
        .then((res) => {
          const copia = res.clone();
          caches.open(CACHE).then((c) => c.put("/", copia)).catch(() => {});
          return res;
        })
        .catch(() => caches.match("/"))
    );
    return;
  }

  // estaticos: cache primero y actualizacion en segundo plano
  if (url.origin === location.origin) {
    evento.respondWith(
      caches.match(req).then((cachado) => {
        const red = fetch(req)
          .then((res) => {
            if (res && res.ok) {
              const copia = res.clone();
              caches.open(CACHE).then((c) => c.put(req, copia)).catch(() => {});
            }
            return res;
          })
          .catch(() => cachado);
        return cachado || red;
      })
    );
  }
});
