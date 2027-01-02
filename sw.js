// Service Worker — إصلاح أوفلاين 2026-12-27 (highway-chase-3d)
const CACHE='highway-chase-3d-fix20261227-v1-ba1e5b23-assets7';
const CORE=["./hero3d.js","./assets3d/car/sedan-sports.glb","./assets3d/car/police.glb","./assets3d/car/taxi.glb","./assets3d/car/truck.glb","./assets3d/city/building-skyscraper-a.glb","./assets3d/city/building-a.glb","./assets3d/roads/light-square.glb","./assets3d/nature/palm-tree.glb","./assets3d/car/Textures/colormap.png","./assets3d/city/Textures/colormap.png","./assets3d/roads/Textures/colormap.png","./", "./index.html", "./sw.js", "./manifest.json", "./icon.svg", "./install.js", "./three.min.js"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>Promise.allSettled(CORE.map(u=>c.add(u)))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('highway-chase-3d-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
 if(e.request.method!=='GET')return;
 const url=new URL(e.request.url);
 if(url.origin!==self.location.origin)return; // خارجي: شبكة فقط، لا نرجع HTML مكان سكريبت
 e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(hit=>{
   const net=fetch(e.request).then(res=>{if(res&&res.ok){const c=res.clone();caches.open(CACHE).then(k=>k.put(e.request,c))}return res}).catch(()=>null);
   if(hit){net.catch(()=>{});return hit}
   return net.then(res=>res||(e.request.mode==='navigate'?caches.match('./index.html'):new Response('',{status:504,statusText:'offline'})));
 }));
});
