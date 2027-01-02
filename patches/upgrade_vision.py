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
        <button class="btn" id="screenBotScan" type="button">📷 Quét màn hình</button>
        <button class="btn" id="screenBotImage" type="button">🖼 Chọn ảnh bàn cờ</button>
        <input id="screenBotFile" type="file" accept="image/*" hidden>
      </div>
      <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:5px;margin-top:8px">
        <label style="font-size:10px;color:#a7c4d8">X %<input id="screenBotX" type="number" value="0" min="0" max="90" style="width:100%"></label>
        <label style="font-size:10px;color:#a7c4d8">Y %<input id="screenBotY" type="number" value="18" min="0" max="90" style="width:100%"></label>
        <label style="font-size:10px;color:#a7c4d8">Rộng %<input id="screenBotW" type="number" value="100" min="10" max="100" style="width:100%"></label>
        <label style="font-size:10px;color:#a7c4d8">Cao %<input id="screenBotH" type="number" value="56" min="10" max="100" style="width:100%"></label>
      </div>
      <img id="screenBotPreview" alt="Ảnh bàn cờ đã cắt" style="display:none;width:100%;max-height:180px;object-fit:contain;margin-top:8px;border-radius:8px;background:#0d151d">
      <p style="font-size:10px;color:#a7c4d8;margin:7px 0 0">Có thể chọn ảnh để xem vùng bàn cờ. Nhận diện quân tự động cần mô hình AI/cầu nối Android.</p>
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
 const status=byId('screenBotStatus');
 const setStatus=t=>{if(status)status.textContent=t;};
 const bridge=()=>window.AndroidBot||window.ChessBridge||null;
 function capture(){
  const b=bridge();
  if(!b)return null;
  for(const name of ['captureBoardBase64','captureScreenBase64','takeScreenshotBase64','getScreenBase64']){
   try{if(typeof b[name]==='function'){const v=b[name]();if(v)return String(v).startsWith('data:')?v:'data:image/png;base64,'+v;}}catch(e){}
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
   let occupied=0;
   for(let r=0;r<8;r++)for(let col=0;col<8;col++){
    const d=ctx.getImageData(col*64+8,r*64+8,48,48).data;let extremes=0,n=0;
    for(let i=0;i<d.length;i+=16){const lum=.299*d[i]+.587*d[i+1]+.114*d[i+2];if(lum>205||lum<45)extremes++;n++;}
    if(extremes/Math.max(1,n)>.22)occupied++;
   }
   setStatus('● Đã cắt ảnh · ước lượng '+occupied+' ô có quân');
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
