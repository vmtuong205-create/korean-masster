// Network-only for private pages and API. Offline notice contains no user data.
self.addEventListener('install',e=>e.waitUntil(self.skipWaiting()));
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{
 if(e.request.mode!=='navigate'||e.request.method!=='GET')return;
 const u=new URL(e.request.url);if(u.origin!==self.location.origin||u.pathname!=='/')return;
 e.respondWith(fetch(e.request,{cache:"no-store"}).catch(()=>new Response('<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Lumora Masster</title><body style="font:18px system-ui;padding:24px;background:#fff1f8"><h1>Lumora Masster</h1><p>Bạn đang ngoại tuyến. Kết nối Internet để tiếp tục học.</p><a href="/">Thử lại</a></body></html>',{headers:{'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store'}})));
});
