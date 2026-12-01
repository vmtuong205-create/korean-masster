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

// Check the running document against the deployed build, without touching account storage.
(()=>{
 const local=document.querySelector('meta[name="lumora-build"]')?.content;
 const valid=v=>typeof v==='string'&&/^[a-f0-9]{20}$/.test(v);
 let busy=false,remote=null;
 const panel=document.createElement('section');
 panel.style.cssText='margin:10px auto;max-width:640px;padding:12px;border:1px solid #e4d1fa;border-radius:16px;background:#fff5ff;color:#6334a1;text-align:center';
 panel.setAttribute('aria-label','Cài đặt ứng dụng');
 const status=document.createElement('p');status.style.cssText='font-size:13px;margin:5px';status.setAttribute('role','status');status.textContent='Phiên bản ứng dụng: '+(valid(local)?local.slice(0,8):'chưa xác định');
 const checkBtn=document.createElement('button');checkBtn.textContent='↻ Kiểm tra cập nhật';
 const apply=document.createElement('button');apply.textContent='✨ Cập nhật ứng dụng';apply.hidden=true;
 panel.append(status,checkBtn,apply);(document.querySelector('main')||document.body).prepend(panel);
 const banner=document.createElement('div');banner.style.cssText='position:fixed;top:calc(env(safe-area-inset-top, 0px) + 8px);left:50%;transform:translateX(-50%);z-index:10000;width:min(92vw,480px);padding:12px;border-radius:16px;background:#fff3ff;color:#6334a1;box-shadow:0 4px 22px #6334a144;text-align:center';banner.hidden=true;
 const message=document.createElement('p');message.textContent='🌸 Có phiên bản Lumora Masster mới!';
 const now=document.createElement('button');now.textContent='Cập nhật ngay';
 const later=document.createElement('button');later.textContent='Để sau';
 banner.append(message,now,later);document.body.append(banner);
 function reload(){if(!remote)return;if(!confirm('Cập nhật sẽ tải lại trang. Hãy lưu hoặc nộp bài đang làm trước. Tiếp tục?'))return;const url=new URL(location.href);url.searchParams.set('lm_update',remote);location.replace(url.href);}
 apply.onclick=now.onclick=reload;later.onclick=()=>{banner.hidden=true};
 async function check(manual=false){
  if(busy)return;busy=true;checkBtn.disabled=true;
  if(manual)status.textContent='Đang kiểm tra…';
  try{
   const r=await fetch('/api/app-version',{cache:'no-store',credentials:'same-origin'});
   if(!r.ok)throw Error('HTTP '+r.status);
   const d=await r.json();if(!valid(d.version))throw Error('Phiên bản không hợp lệ');
   const changed=local!==d.version;
   if(changed){const newly=remote!==d.version;remote=d.version;apply.hidden=false;status.textContent='Có bản mới: '+remote.slice(0,8);if(newly||manual)banner.hidden=false;}
   else{remote=null;apply.hidden=true;banner.hidden=true;status.textContent='Đã là bản mới nhất · '+local.slice(0,8);}
   if('serviceWorker' in navigator){navigator.serviceWorker.getRegistration().then(reg=>reg?.update()).catch(()=>{});}
  }catch(e){if(manual)status.textContent='Chưa kiểm tra được. Hãy kiểm tra mạng và thử lại.';}
  finally{busy=false;checkBtn.disabled=false;}
 }
 checkBtn.onclick=()=>check(true);
 window.addEventListener('pageshow',()=>check());
 window.addEventListener('focus',()=>check());
 window.addEventListener('online',()=>check());
 document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')check()});
 setInterval(()=>{if(document.visibilityState==='visible')check()},60000);
 check();
})();
