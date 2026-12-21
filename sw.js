const C='animal-friends-v2'; // bump this when you change any file
const CORE=['./','index.html','style.css','app.js','animals.json','manifest.webmanifest','icons/icon-192.png','icons/icon-512.png','icons/apple-touch-icon.png','media/manifest.json'];
self.addEventListener('install',e=>{e.waitUntil((async()=>{
  const c=await caches.open(C);await c.addAll(CORE);
  try{const m=await (await fetch('media/manifest.json',{cache:'no-cache'})).json();
    await Promise.allSettled(Object.values(m).flatMap(o=>Object.values(o)).map(u=>c.add(u)));}catch(e){}
  self.skipWaiting();})());});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()));});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request)));});
