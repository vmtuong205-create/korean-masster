(()=>{
 let promptEvent=null;const standalone=()=>matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;
 const button=document.createElement('button');button.textContent='📲 Cài Lumora Masster miễn phí';button.style.cssText='display:block;margin:8px auto 12px;background:#f3e5ff;color:#703bc1;font-weight:700;border:1px solid #dec5ff;';
 const update=()=>{button.hidden=standalone();button.style.display=standalone()?'none':'block'};
 const target=document.querySelector('main')||document.body;target.prepend(button);update();
 window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();promptEvent=e;update()});
 window.addEventListener('appinstalled',()=>{promptEvent=null;update()});
 button.addEventListener('click',async()=>{if(promptEvent){const p=promptEvent;promptEvent=null;try{await p.prompt();await p.userChoice}catch{}update();return;}alert(/iPhone|iPad|iPod/.test(navigator.userAgent)||navigator.maxTouchPoints>1&&/Mac/.test(navigator.platform)?'Safari: nhấn Chia sẻ → Thêm vào màn hình chính → Thêm.':'Chrome: mở menu ⋮ → Cài đặt ứng dụng hoặc Thêm vào màn hình chính.');});
 if('serviceWorker' in navigator)navigator.serviceWorker.register('/sw.js',{updateViaCache:'none'}).catch(console.warn);
})();

// Quiet version checks; one floating notification per new build per device.
(()=>{
 const local=document.querySelector('meta[name="lumora-build"]')?.content;
 const valid=v=>typeof v==='string'&&/^[a-f0-9]{20}$/.test(v);
 let busy=false,remote=null;const shown=new Set();
 const banner=document.createElement('div');banner.setAttribute('role','status');
 banner.style.cssText='position:fixed;top:calc(env(safe-area-inset-top, 0px) + 12px);left:50%;transform:translateX(-50%);z-index:10000;box-sizing:border-box;width:min(92vw,480px);padding:16px;border:1px solid #e4d1fa;border-radius:20px;background:#fff3ff;color:#6334a1;box-shadow:0 8px 30px #6334a144;text-align:center;display:none';
 const message=document.createElement('p');message.textContent='🌸 Có phiên bản Lumora Masster mới!';message.style.margin='0 0 12px';
 const now=document.createElement('button');now.textContent='Cập nhật ngay';
 const later=document.createElement('button');later.textContent='Để sau';
 banner.append(message,now,later);document.body.append(banner);
 function hide(){banner.style.display='none'}
 function already(v){try{return shown.has(v)||localStorage.getItem('lumora-notified-build')===v}catch{return shown.has(v)}}
 function mark(v){shown.add(v);try{localStorage.setItem('lumora-notified-build',v)}catch{}}
 now.onclick=()=>{if(!remote)return;if(!confirm('Cập nhật sẽ tải lại trang. Hãy lưu hoặc nộp bài đang làm trước. Tiếp tục?'))return;const url=new URL(location.href);url.searchParams.set('lm_update',remote);location.replace(url.href)};
 later.onclick=hide;
 async function check(){
  if(busy)return;busy=true;
  try{
   const r=await fetch('/api/app-version',{cache:'no-store',credentials:'same-origin'});
   if(!r.ok)return;const d=await r.json();if(!valid(d.version))return;
   if(local!==d.version){remote=d.version;if(!already(remote)){mark(remote);banner.style.display='block'}}else{remote=null;hide()}
   if('serviceWorker' in navigator)navigator.serviceWorker.getRegistration().then(reg=>reg?.update()).catch(()=>{});
  }catch{}finally{busy=false}
 }
 window.addEventListener('pageshow',check);window.addEventListener('focus',check);window.addEventListener('online',check);
 document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')check()});
 setInterval(()=>{if(document.visibilityState==='visible')check()},60000);check();
})();
