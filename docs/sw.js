// Mã phiên bản và danh sách file do build.py điền vào.
const CACHE='gian-dan-0c16f5d132e3',FILES=["./", "fonts/bvp-400-latin-ext.woff2", "fonts/bvp-400-latin.woff2", "fonts/bvp-400-vietnamese.woff2", "fonts/bvp-600-latin-ext.woff2", "fonts/bvp-600-latin.woff2", "fonts/bvp-600-vietnamese.woff2", "fonts/bvp-800-latin-ext.woff2", "fonts/bvp-800-latin.woff2", "fonts/bvp-800-vietnamese.woff2", "fonts/fonts.css", "icon-180.png", "icon-192.png", "icon-512.png", "manifest.webmanifest"];
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'reload'})))).then(()=>self.skipWaiting())));
// Chỉ xóa cache cũ của app này: các trang khác trên cùng github.io dùng chung kho cache.
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('gian-dan-')&&x!==CACHE).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||!e.request.url.startsWith(self.registration.scope))return;
  e.respondWith(caches.open(CACHE).then(async c=>await c.match(e.request,{ignoreSearch:true})||(e.request.mode==='navigate'&&await c.match('./'))||fetch(e.request)))});
