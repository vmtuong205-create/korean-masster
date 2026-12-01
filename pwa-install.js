(()=>{
 let promptEvent=null;const standalone=()=>matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;
 const button=document.createElement('button');button.textContent='📲 Cài Lumora Masster miễn phí';button.style.cssText='display:block;margin:8px auto 12px;background:#f3e5ff;color:#703bc1;font-weight:700;border:1px solid #dec5ff;';
 const update=()=>{button.hidden=standalone();button.style.display=standalone()?'none':'block'};
 const target=document.querySelector('main')||document.body;target.prepend(button);update();
 window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();promptEvent=e;update()});
 window.addEventListener('appinstalled',()=>{promptEvent=null;update()});
 button.addEventListener('click',async()=>{if(promptEvent){const p=promptEvent;promptEvent=null;try{await p.prompt();await p.userChoice}catch{}update();return;}alert(/iPhone|iPad|iPod/.test(navigator.userAgent)||navigator.maxTouchPoints>1&&/Mac/.test(navigator.platform)?'Safari: nhấn Chia sẻ → Thêm vào màn hình chính → Thêm.':'Chrome: mở menu ⋮ → Cài đặt ứng dụng hoặc Thêm vào màn hình chính.');});
 if('serviceWorker' in navigator)navigator.serviceWorker.register('/sw.js').catch(console.warn);
})();
