import sys
from pathlib import Path

p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

if 'id="screenBotCard"' not in s and 'class="vision-card"' not in s:
    card = r"""
  <section class="side-card" id="screenBotCard">
    <div class="section-title"><span class="ico">👁</span> Bot nhìn màn hình</div>
    <div style="border:1px solid #35586d;background:#152b3b;border-radius:13px;padding:11px">
      <div id="screenBotStatus" style="font-size:11px;color:#b9f5dc">● Sẵn sàng</div>
      <div style="display:flex;gap:7px;flex-wrap:wrap;margin-top:8px">
        <button class="btn" id="screenBotScan" type="button">📷 Quét ngay</button>
        <button class="btn" id="screenBotLive" type="button">▶ Theo dõi liên tục</button>
        <button class="btn" id="screenBotImage" type="button">🖼 Chọn ảnh bàn cờ</button>
        <input id="screenBotFile" type="file" accept="image/*" hidden>
      </div>
      <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:5px;margin-top:8px">
        <label style="font-size:10px;color:#a7c4d8">X %<input id="screenBotX" type="number" value="0" min="0" max="90" style="width:100%"></label>
        <label style="font-size:10px;color:#a7c4d8">Y %<input id="screenBotY" type="number" value="18" min="0" max="90" style="width:100%"></label>
        <label style="font-size:10px;color:#a7c4d8">Rộng %<input id="screenBotW" type="number" value="100" min="10" max="100" style="width:100%"></label>
        <label style="font-size:10px;color:#a7c4d8">Cao %<input id="screenBotH" type="number" value="56" min="10" max="100" style="width:100%"></label>
      </div>
      <div id="screenBotLivePanel" style="display:none;margin-top:8px;padding:8px;border:1px solid #20a982;border-radius:10px;background:#0d1c28"><div style="display:flex;justify-content:space-between;gap:6px;font-size:11px"><b>👁 Màn hình đang theo dõi</b><span id="screenBotLiveState">Đang khởi động…</span></div><img id="screenBotLiveImage" alt="Ảnh màn hình trực tiếp" style="display:block;width:100%;max-height:120px;object-fit:contain;margin-top:6px;border-radius:6px"><div id="screenBotLiveMove" style="font-size:13px;font-weight:800;color:#8deac7;margin-top:6px">Chờ nhận diện bàn cờ…</div><button class="btn" id="screenBotStop" type="button" style="width:100%;margin-top:6px">⏸ Dừng theo dõi</button></div>
      <img id="screenBotPreview" alt="Ảnh bàn cờ đã cắt" style="display:none;width:100%;max-height:180px;object-fit:contain;margin-top:8px;border-radius:8px;background:#0d151d">
      <p style="font-size:10px;color:#a7c4d8;margin:7px 0 0">Theo dõi liên tục sẽ cập nhật ảnh màn hình. Bot chưa thể chỉ nước đi chính xác nếu chưa nhận diện đủ vị trí và loại quân.</p>
    </div>
  </section>
"""
    marker = "</aside>"
    if marker not in s:
        raise SystemExit("Không tìm thấy vị trí chèn Bot trong aside")
    s = s.replace(marker, card + marker, 1)

if "function runScreenBotScan()" not in s:
    js = r"""
// Bot nhìn màn hình: dùng cầu nối Android nếu ứng dụng đã cấp quyền chụp màn hình.
(function(){
 const byId=id=>document.getElementById(id);
 let liveTimer=null,liveBusy=false,lastFrame='';
 // Tạo nút điều khiển ẩn nếu giao diện đã có vision-card riêng.
 if(!byId('screenBotLive')){const b=document.createElement('button');b.id='screenBotLive';b.type='button';b.style.display='none';document.body.appendChild(b);}
 const status=byId('screenBotStatus');
 const setStatus=t=>{if(status)status.textContent=t;};
 const bridge=()=>window.AndroidBot||window.ChessBridge||null;
 function capture(){
  const b=bridge();
  if(!b)return null;
  for(const name of ['captureBoardBase64','captureScreenBase64','takeScreenshotBase64','getScreenBase64']){
   try{if(typeof b[name]==='function'){const v=b[name]();if(v)return String(v).startsWith('data:')?v:'data:image/jpeg;base64,'+v;}}catch(e){}
  }
  return null;
 }
 async function inspect(dataUrl){
  const img=new Image();
  img.onload=()=>{
   const x=Math.max(0,Math.min(90,Number(byId('screenBotX').value)||0));
   const y=Math.max(0,Math.min(90,Number(byId('screenBotY').value)||0));
   const w=Math.max(10,Math.min(100-x,Number(byId('screenBotW').value)||100));
   const h=Math.max(10,Math.min(100-y,Number(byId('screenBotH').value)||56));
   const c=document.createElement('canvas');c.width=512;c.height=512;
   const ctx=c.getContext('2d');
   ctx.drawImage(img,img.width*x/100,img.height*y/100,img.width*w/100,img.height*h/100,0,0,512,512);
   const preview=byId('screenBotPreview');preview.src=c.toDataURL('image/jpeg',.85);preview.style.display='block';
   if(byId('screenBotLivePanel')?.style.display!=='none'){byId('screenBotLiveImage').src=preview.src;byId('screenBotLiveState').textContent='Đang xem trực tiếp';byId('screenBotLiveMove').textContent='Đã nhận ảnh. Chưa thể đưa nước đi chính xác nếu chưa nhận diện được quân cờ.';if(byId('aiLivePreview')){byId('aiLivePreview').src=preview.src;byId('aiLivePreview').style.display='block';}if(byId('aiLiveState'))byId('aiLiveState').textContent='Đang xem';if(byId('aiLiveHint'))byId('aiLiveHint').textContent='Ảnh được cập nhật liên tục · chưa nhận diện đủ quân để chỉ nước đi.';}
   let occupied=0;
   for(let r=0;r<8;r++)for(let col=0;col<8;col++){
    const d=ctx.getImageData(col*64+8,r*64+8,48,48).data;let extremes=0,n=0;
    for(let i=0;i<d.length;i+=16){const lum=.299*d[i]+.587*d[i+1]+.114*d[i+2];if(lum>205||lum<45)extremes++;n++;}
    if(extremes/Math.max(1,n)>.22)occupied++;
   }
   setStatus('● Đã cập nhật ảnh · ước lượng '+occupied+' ô có quân');
  };
  img.onerror=()=>setStatus('● Không đọc được ảnh');
  img.src=dataUrl;
 }
 byId('screenBotScan')?.addEventListener('click',()=>{
  setStatus('● Đang yêu cầu chụp màn hình…');
  const data=capture();
  if(data){inspect(data);return;}
  setStatus('● Chưa có cầu nối chụp màn hình Android. Hãy chọn ảnh bàn cờ.');
 });
 byId('screenBotLive')?.addEventListener('click',()=>{if(liveTimer)return;const panel=byId('screenBotLivePanel');if(panel)panel.style.display='block';if(byId('aiLiveState'))byId('aiLiveState').textContent='Đang bật · chờ ảnh';if(byId('aiLiveHint'))byId('aiLiveHint').textContent='Đang kết nối với dịch vụ chụp màn hình Android…';const tick=()=>{if(liveBusy)return;liveBusy=true;const data=capture();if(data){if(data!==lastFrame){lastFrame=data;inspect(data);}if(byId('screenBotLiveState'))byId('screenBotLiveState').textContent='Đang cập nhật ảnh';if(byId('aiLiveState'))byId('aiLiveState').textContent='Đang xem';}else{if(byId('screenBotLiveState'))byId('screenBotLiveState').textContent='Chưa có quyền chụp màn hình';if(byId('screenBotLiveMove'))byId('screenBotLiveMove').textContent='Cấp quyền chia sẻ màn hình Android để bắt đầu.';if(byId('aiLiveState'))byId('aiLiveState').textContent='Chưa kết nối';if(byId('aiLiveHint'))byId('aiLiveHint').textContent='Mở lại app và chấp nhận quyền chia sẻ màn hình Android.';}liveBusy=false;};tick();liveTimer=setInterval(tick,1300);byId('screenBotLive').textContent='● Đang theo dõi';});
 byId('screenBotStop')?.addEventListener('click',()=>{if(liveTimer)clearInterval(liveTimer);liveTimer=null;byId('screenBotLivePanel').style.display='none';byId('screenBotLive').textContent='▶ Theo dõi liên tục';if(byId('aiLiveState'))byId('aiLiveState').textContent='Đã dừng';if(byId('aiLiveHint'))byId('aiLiveHint').textContent='Bấm “Ống kính / Quét màn hình” để theo dõi liên tục.';setStatus('● Đã dừng theo dõi màn hình');});
 byId('screenBotImage')?.addEventListener('click',()=>byId('screenBotFile')?.click());
 byId('screenBotFile')?.addEventListener('change',e=>{
  const f=e.target.files&&e.target.files[0];if(!f)return;
  const reader=new FileReader();reader.onload=()=>inspect(String(reader.result||''));reader.readAsDataURL(f);
 });
})();
"""
    marker = "</script>"
    if marker not in s:
        raise SystemExit("Không tìm thấy script để chèn Bot")
    s = s.replace(marker, js + "\n" + marker, 1)

p.write_text(s, encoding="utf-8")
print("Đã tích hợp giao diện Bot nhìn màn hình và bộ xem/cắt ảnh.")
