// ネットがあれば最新版、なければ保存済みの版で遊ぶ
const BOX='hito-1',FILES=['./','manifest.webmanifest','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(BOX).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{const q=e.request;if(q.method!=='GET'||new URL(q.url).origin!==location.origin)return;
  if(q.url.includes('version.json')||q.cache==='no-store')return;            // 更新の確認は、いつもネットに聞く
  const key=q.mode==='navigate'?'./':q;
  const net=fetch(q,{cache:'no-cache'}).then(async r=>{if(r.ok&&!r.redirected)await(await caches.open(BOX)).put(key,r.clone());return r});
  const late=new Promise(r=>setTimeout(r,4000)).then(()=>caches.match(key)).then(r=>r||net);
  e.waitUntil(net.catch(()=>{}));
  e.respondWith(Promise.race([net,late]).catch(async()=>await caches.match(key)||Response.error()))});
