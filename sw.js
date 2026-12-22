/* Il Borgo Romagnolo – fonctionne aussi hors connexion. Pages et menu du jour : réseau d'abord. */
const C='borgo-v11';
const FILES=['./','index.html','it.html','legal.html','legale.html','charte.html','carta.html','dispo.js','manifest.webmanifest','images/logo.png','images/favicon.png','images/icon-180.png','images/app-192.png','images/app-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=='GET'||u.origin!==location.origin)return;
  const fresh=e.request.mode==='navigate'||u.pathname.endsWith('.html')||u.pathname.endsWith('dispo.js');
  if(fresh){e.respondWith(fetch(e.request).then(r=>{const cp=r.clone();caches.open(C).then(c=>c.put(e.request,cp));return r}).catch(()=>caches.match(e.request).then(r=>r||caches.match('index.html'))));return}
  e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request)));
});
