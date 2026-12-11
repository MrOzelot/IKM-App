const V='ikm-shell-3';
const SHELL=['./','index.html','manifest.webmanifest','key.json','icons/icon-192.png','icons/icon-512.png','icons/maskable-512.png','icons/apple-touch-icon.png','icons/favicon.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('ikm-shell-')&&k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
const net=(req,cache)=>fetch(req).then(r=>{if(r.ok){const c=r.clone();caches.open(cache).then(x=>x.put(req,c))}return r});
self.addEventListener('fetch',e=>{const req=e.request;if(req.method!=='GET')return;const u=new URL(req.url);
  if(/^fonts\.(googleapis|gstatic)\.com$/.test(u.hostname)){e.respondWith(caches.open('ikm-fonts').then(c=>c.match(req).then(hit=>hit||fetch(req).then(r=>{if(r.ok||r.type==='opaque')c.put(req,r.clone());return r}))));return}
  if(u.origin!==location.origin)return;
  const p=u.pathname;
  if(p.endsWith('/data.enc')||p.endsWith('/key.json')){
    e.respondWith(net(new Request(u.pathname,{cache:'no-cache'}),'ikm-data').catch(()=>caches.match(u.pathname,{cacheName:'ikm-data'}).then(r=>r||caches.match(req)).then(r=>r||new Response('',{status:504}))));return}
  if(p.includes('/o/')){
    e.respondWith(caches.open('ikm-orig').then(c=>c.match(req).then(hit=>hit||fetch(req).then(r=>{if(r.ok)c.put(req,r.clone());return r}).catch(()=>new Response('',{status:504})))));return}
  if(req.mode==='navigate'){
    e.respondWith(fetch(req).then(r=>{const c=r.clone();caches.open(V).then(x=>x.put('index.html',c));return r}).catch(()=>caches.match('index.html',{cacheName:V})));return}
  e.respondWith(caches.match(req,{cacheName:V}).then(hit=>{const f=fetch(req).then(r=>{if(r.ok){const c=r.clone();caches.open(V).then(x=>x.put(req,c))}return r}).catch(()=>hit);return hit||f}));
});
