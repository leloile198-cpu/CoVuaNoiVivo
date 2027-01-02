import sys
from pathlib import Path
p=Path(sys.argv[1])
s=p.read_text()
def rep(old,new,label):
    global s
    if old not in s: raise SystemExit("Missing patch target: "+label)
    s=s.replace(old,new,1)
rep('.moves{display:flex;flex-wrap:wrap;gap:5px;max-height:190px;overflow:auto}.move-chip{padding:5px 8px;border-radius:7px;background:#111d28;border:1px solid #344658;color:#dbe7ef;font-size:12px}.move-chip.latest{border-color:#299e79;color:#9ff0cf;background:#15372e}.empty{font-size:12px;color:var(--muted);padding:10px;background:#111b25;border-radius:10px}.footnote{font-size:11px;color:#8798a9;line-height:1.5;margin-top:12px}',
'''.moves{display:flex;flex-wrap:wrap;gap:5px;max-height:190px;overflow:auto}.move-chip{padding:5px 8px;border-radius:7px;background:#111d28;border:1px solid #344658;color:#dbe7ef;font-size:12px}.move-chip.latest{border-color:#299e79;color:#9ff0cf;background:#15372e}.empty{font-size:12px;color:var(--muted);padding:10px;background:#111b25;border-radius:10px}.footnote{font-size:11px;color:#8798a9;line-height:1.5;margin-top:12px}
.candidate-list{display:grid;gap:6px;margin-top:9px}.candidate{display:flex;align-items:center;gap:8px;width:100%;padding:8px 9px;border:1px solid #344658;border-radius:9px;background:#111d28;color:#dce8f1;text-align:left;font-size:12px}.candidate.active{border-color:#36b98b;background:#17382f}.candidate-num{display:grid;place-items:center;width:20px;height:20px;border-radius:6px;background:#2a4051;font-weight:800}.candidate-move{font-weight:850;min-width:40px}.candidate-line{color:#a9bac8;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1}.candidate-eval{color:#a6efd1;font-variant-numeric:tabular-nums}.extra-controls{margin-top:7px}.extra-controls .btn{font-size:11px;padding:7px 9px;min-height:34px}.io-dialog{position:fixed;inset:0;z-index:10020;background:#000b;display:grid;place-items:center;padding:14px}.io-dialog[hidden]{display:none}.io-card{width:min(100%,430px);background:#1b2a38;border:1px solid #567087;border-radius:16px;padding:14px;box-shadow:0 15px 50px #000b}.io-card h3{margin:0 0 7px;font-size:16px}.io-card p{margin:0 0 9px;color:#aebfce;font-size:12px}.io-card textarea{width:100%;min-height:128px;resize:vertical;border:1px solid #496174;border-radius:9px;background:#101a24;color:#eef6fb;padding:10px;font:12px/1.4 monospace}.io-actions{display:flex;gap:8px;margin-top:9px}.io-actions .btn{flex:1}.io-error{min-height:16px;color:#ffb2a8;font-size:11px;margin-top:5px}
''','CSS');
rep('<div class="controls"><button class="btn primary" id="undo">↶ Lùi nước</button><button class="btn" id="flip">⟳ Lật bàn</button><button class="btn subtle" id="reset">＋ Ván mới</button></div>',
'<div class="controls"><button class="btn primary" id="undo">↶ Lùi nước</button><button class="btn" id="flip">⟳ Lật bàn</button><button class="btn subtle" id="reset">＋ Ván mới</button></div><div class="controls extra-controls"><button class="btn subtle" id="copyPgn">⧉ Sao chép PGN</button><button class="btn subtle" id="importGame">⇩ Nhập PGN / FEN</button></div>','toolbar');
rep('<div class="hint-note" id="hintNote">Mũi tên xanh trên bàn cờ sẽ chỉ nước được đề xuất.</div></div>',
'<div class="hint-note" id="hintNote">Mũi tên xanh trên bàn cờ sẽ chỉ nước được đề xuất.</div><div class="candidate-list" id="candidateList"><div class="empty">Chưa có phương án phân tích.</div></div></div>','candidate box');
rep('</main>\n<script>',
'''</main>
<div class="io-dialog" id="ioDialog" hidden><div class="io-card" role="dialog" aria-modal="true" aria-labelledby="ioTitle">
<h3 id="ioTitle">Nhập thế cờ hoặc ván cờ</h3><p>Dán FEN để mở một thế cờ, hoặc PGN để khôi phục cả ván.</p>
<textarea id="ioText" spellcheck="false" placeholder="Dán FEN hoặc PGN tại đây"></textarea><div class="io-error" id="ioError"></div>
<div class="io-actions"><button class="btn" id="cancelImport" type="button">Hủy</button><button class="btn primary" id="applyImport" type="button">Mở thế cờ</button></div>
</div></div>
<script>''','import dialog');
rep('let suggested = null;\nlet requestVersion = 0;','let suggested = null;\nlet candidates = [];\nlet activeCandidate = 0;\nlet requestVersion = 0;\nconst STORAGE_KEY = "chess-assistant-last-game-v2";','state vars');
a=s.index('function drawArrow() {'); b=s.index('\nfunction render() {',a)
s=s[:a]+'''function drawArrow() {
 const svg=document.getElementById('arrows'),list=candidates.length?candidates:(suggested?[suggested]:[]);
 if(!list.length){svg.innerHTML='';return;}
 const colors=['#20d99b','#62c7ff','#f2bc68'];
 const defs=colors.map((c,i)=>'<marker id="ah'+i+'" markerWidth="8" markerHeight="8" refX="5" refY="3" orient="auto"><path d="M0,0 L0,6 L6,3 z" fill="'+c+'"/></marker>').join('');
 const paths=list.slice(0,3).map((m,i)=>{
  const f=m.from,t=m.to,fc=files.indexOf(f[0]),fr=Number(f[1]),tc=files.indexOf(t[0]),tr=Number(t[1]);
  const x1=(flipped?7-fc:fc)*100+50,y1=(flipped?fr-1:8-fr)*100+50,x2=(flipped?7-tc:tc)*100+50,y2=(flipped?tr-1:8-tr)*100+50;
  const c=colors[i],w=i===activeCandidate?9:6;
  return '<circle cx="'+x1+'" cy="'+y1+'" r="'+(i===activeCandidate?17:13)+'" fill="'+c+'" opacity=".45"/><path d="M'+x1+' '+y1+' L'+x2+' '+y2+'" stroke="#061019" stroke-width="'+(w+5)+'" stroke-linecap="round" opacity=".35"/><path d="M'+x1+' '+y1+' L'+x2+' '+y2+'" stroke="'+c+'" stroke-width="'+w+'" stroke-linecap="round" marker-end="url(#ah'+i+')"/>';
 }).join('');
 svg.innerHTML='<defs>'+defs+'</defs>'+paths;
}
function renderCandidates(){
 const box=document.getElementById('candidateList');box.innerHTML='';
 if(!candidates.length){box.innerHTML='<div class="empty">Chưa có phương án phân tích.</div>';return;}
 candidates.slice(0,3).forEach((c,i)=>{
  const b=document.createElement('button');b.type='button';b.className='candidate'+(i===activeCandidate?' active':'');
  const n=document.createElement('span');n.className='candidate-num';n.textContent=String(i+1);
  const m=document.createElement('span');m.className='candidate-move';m.textContent=c.san;
  const l=document.createElement('span');l.className='candidate-line';l.textContent=c.line||'Phương án '+(i+1);
  const e=document.createElement('span');e.className='candidate-eval';e.textContent=c.eval||'';
  b.append(n,m,l,e);b.addEventListener('click',()=>{activeCandidate=i;suggested=c;renderCandidates();drawArrow();});box.appendChild(b);
 });
}
function saveGame(){try{localStorage.setItem(STORAGE_KEY,JSON.stringify({pgn:game.pgn(),side:playerSide,flipped:flipped}));}catch(e){}}
function restoreGame(){
 try{const v=JSON.parse(localStorage.getItem(STORAGE_KEY)||'null');if(!v)return;
  if(v.pgn&&!game.load_pgn(v.pgn))return;
  if(v.side==='w'||v.side==='b')playerSide=v.side;flipped=!!v.flipped;
  const h=game.history({verbose:true});lastMove=h.length?{from:h[h.length-1].from,to:h[h.length-1].to}:null;
 }catch(e){}
}
'''+s[b:]
rep('  renderHistory();\n  drawArrow();','  renderHistory();\n  renderCandidates();\n  drawArrow();','render candidate list');
rep('lastMove={from:move.from,to:move.to};selected=null;legal=[];suggested=null;render();requestHint();return;',
'lastMove={from:move.from,to:move.to};selected=null;legal=[];suggested=null;candidates=[];activeCandidate=0;saveGame();render();requestHint();return;','save after move');
a=s.index('async function requestHint() {'); b=s.index('\nfunction chooseSide(side) {',a)
s=s[:a]+'''async function requestHint(){
 const version=++requestVersion,fen=game.fen();suggested=null;candidates=[];activeCandidate=0;drawArrow();renderCandidates();
 if(game.game_over()){setHintState('Ván đã kết thúc','—','Ván cờ đã kết thúc. Bạn có thể sao chép PGN hoặc tạo ván mới.');return;}
 setHintState('Đang tìm…','Đang tính','Đang tìm tối đa 3 phương án. Cần kết nối Internet.');
 let source='';
 try{
  const r=await fetch('https://lichess.org/api/cloud-eval?fen='+encodeURIComponent(fen)+'&multiPv=3',{cache:'no-store'});
  if(r.ok){const data=await r.json();
   for(const pv of (data.pvs||[]).slice(0,3)){
    const u=String(pv.moves||'').trim().split(/\\s+/)[0];if(!/^[a-h][1-8][a-h][1-8][qrbn]?$/i.test(u))continue;
    const g=new Chess(fen),first=g.move({from:u.slice(0,2),to:u.slice(2,4),promotion:u[4]||'q'});if(!first)continue;
    const lg=new Chess(fen),line=[];
    for(const token of String(pv.moves||'').trim().split(/\\s+/).slice(0,7)){
     const m=token.match(/^([a-h][1-8])([a-h][1-8])([qrbn])?$/i);if(!m)break;
     const made=lg.move({from:m[1],to:m[2],promotion:m[3]||'q'});if(!made)break;line.push(made.san);
    }
    const ev=Number.isFinite(pv.mate)?'M'+pv.mate:(Number.isFinite(pv.cp)?((pv.cp>=0?'+':'')+(pv.cp/100).toFixed(2)):'');
    candidates.push({from:first.from,to:first.to,san:first.san,line:line.slice(1).join(' '),eval:ev});
   }
   if(candidates.length)source='Lichess'+(data.depth?' · độ sâu '+data.depth:'');
  }
 }catch(e){}
 if(!candidates.length){
  try{const r=await fetch('https://stockfish.online/api/s/v2.php?fen='+encodeURIComponent(fen)+'&depth=15',{cache:'no-store'});
   if(r.ok){const d=await r.json(),m=String(d.bestmove||'').match(/[a-h][1-8][a-h][1-8][qrbn]?/i);
    if(d.success&&m){const u=m[0],g=new Chess(fen),mv=g.move({from:u.slice(0,2),to:u.slice(2,4),promotion:u[4]||'q'});
     if(mv)candidates.push({from:mv.from,to:mv.to,san:mv.san,line:'Stockfish trực tuyến',eval:''});source='Stockfish trực tuyến';}}
  }catch(e){}
 }
 if(version!==requestVersion||fen!==game.fen())return;
 if(candidates.length){suggested=candidates[0];activeCandidate=0;renderCandidates();drawArrow();
  setHintState('Có '+candidates.length+' phương án',candidates[0].san,source+' · Xanh lá: 1, xanh dương: 2, vàng: 3.');}
 else{renderCandidates();setHintState('Chưa có dữ liệu','—','Không lấy được gợi ý. Kiểm tra Internet hoặc thử lại sau.');}
}
'''+s[b:]
rep("playerSide=side;flipped=side==='b';render();","playerSide=side;flipped=side==='b';saveGame();render();",'save side');
rep('suggested=null;render();requestHint();\n});','suggested=null;candidates=[];activeCandidate=0;saveGame();render();requestHint();\n});','save undo');
rep('game.reset();selected=null;legal=[];lastMove=null;suggested=null;render();requestHint();',
'game.reset();selected=null;legal=[];lastMove=null;suggested=null;candidates=[];activeCandidate=0;saveGame();render();requestHint();','save reset');
rep('render();requestHint();\n// Mini-window mode:',
'''// Export/import PGN and FEN.
document.getElementById('copyPgn').addEventListener('click',async()=>{
 const pgn=game.pgn()||'[Event "New game"]\\n\\n*';let ok=false;
 try{if(navigator.clipboard?.writeText){await navigator.clipboard.writeText(pgn);ok=true;}}catch(e){}
 if(!ok){const t=document.createElement('textarea');t.value=pgn;t.style.position='fixed';t.style.opacity='0';document.body.appendChild(t);t.select();try{ok=document.execCommand('copy');}catch(e){}t.remove();}
 setHintState(ok?'Đã sao chép PGN':'Không sao chép được',ok?'PGN đã lưu':'Thử lại','PGN có thể dán vào ứng dụng hoặc gửi cho bạn bè.');
});
const ioDialog=document.getElementById('ioDialog');
document.getElementById('importGame').addEventListener('click',()=>{document.getElementById('ioText').value='';document.getElementById('ioError').textContent='';ioDialog.hidden=false;});
document.getElementById('cancelImport').addEventListener('click',()=>ioDialog.hidden=true);
document.getElementById('applyImport').addEventListener('click',()=>{
 const v=document.getElementById('ioText').value.trim();if(!v){document.getElementById('ioError').textContent='Bạn chưa nhập FEN hoặc PGN.';return;}
 const first=v.split(/\\s+/)[0];let ok=false;
 try{ok=/^[rnbqkp1-8/]+$/i.test(first)&&first.includes('/')?game.load(v):game.load_pgn(v);}catch(e){}
 if(!ok){document.getElementById('ioError').textContent='FEN/PGN không hợp lệ.';return;}
 selected=null;legal=[];suggested=null;candidates=[];activeCandidate=0;
 const h=game.history({verbose:true});lastMove=h.length?{from:h[h.length-1].from,to:h[h.length-1].to}:null;
 saveGame();ioDialog.hidden=true;render();requestHint();
});
restoreGame();render();requestHint();
// Mini-window mode:''','startup + IO handlers');

# Compact Vietnamese AI control deck; keep it in the scrollable board column.
if 'id="aiControlDeck"' not in s:
    deck = r"""
<section class="ai-deck" id="aiControlDeck">
 <div class="ai-tabs"><button type="button" class="ai-tab active" id="aiLive">🎮 Trực tiếp</button><button type="button" class="ai-tab" id="aiAutoTab">⚡ Tự động chơi</button><button type="button" class="ai-tab" id="aiOpts">⚙ Cài đặt</button></div>
 <div class="ai-status"><div><span id="aiReady">● Sẵn sàng</span><b id="aiEval">Đánh giá: —</b></div><strong>Nước đi: <span id="aiMove">—</span></strong></div>
 <div class="ai-actions"><button type="button" class="btn primary" id="aiAnalyze">⚡ Phân tích ngay</button><button type="button" class="btn" id="aiAuto">🔁 Tự động: TẮT</button></div>
 <div class="ai-actions"><button type="button" class="btn" id="aiTurn">♟ Lượt: Chỉ lượt của tôi</button><button type="button" class="btn" id="aiFlip">🔃 Lật bàn</button></div>
 <div class="ai-actions ai-small"><button type="button" class="btn" id="aiDraw">⚪ Hòa: TẮT</button><button type="button" class="btn" id="aiDepth">🎯 Độ sâu: 15</button><button type="button" class="btn" id="aiBar">📊 Thanh đánh giá: TẮT</button><button type="button" class="btn danger" id="aiClear">🗑 Xóa</button></div>
 <div class="ai-actions"><button type="button" class="btn" id="aiLens">📷 Ống kính / Quét màn hình</button></div>
 <div class="ai-actions"><button type="button" class="btn" id="aiFen">📋 FEN</button><button type="button" class="btn" id="aiPgn">♟ PGN</button></div>
 <div class="ai-note" id="aiNote">Chọn “Phân tích ngay” để tìm nước đi tốt nhất.</div>
</section>
"""
    s=s.replace('</main>',deck+'\n</main>',1)
if '.ai-deck{' not in s:
    css = r"""
.ai-deck{margin:9px 0 3px;padding:9px;border:1px solid #35556b;border-radius:13px;background:#101d29;color:#eef6fb}
.ai-tabs,.ai-actions{display:flex;gap:6px;margin-bottom:6px}.ai-tab,.ai-actions .btn{flex:1;min-width:0}
.ai-tab{border:0;border-radius:9px;padding:9px 4px;background:#223346;color:#cbd9e5;font-weight:800;font-size:11px}.ai-tab.active{background:#079b7c;color:#fff}
.ai-status{padding:9px;border-radius:9px;background:#1c2b40;margin-bottom:7px}.ai-status>div{display:flex;justify-content:space-between;gap:5px;color:#66d9b2;font-size:11px}.ai-status b{color:#f0d58a}.ai-status>strong{display:block;margin-top:5px;font-size:16px}
.ai-small .btn{font-size:10px;padding:5px 3px}.ai-actions .btn{font-size:11px;padding:7px 4px}.ai-actions .danger{background:#c92e28}.ai-note{font-size:10px;color:#aabccb;padding:3px}
"""
    s=s.replace('</style>',css+'\n</style>',1)
if 'AI control deck handlers' not in s:
    js = r"""
// AI control deck handlers: Vietnamese controls.
(function(){
 const $=id=>document.getElementById(id);let auto=false,onlyMine=true,draw=false,bar=false,depth=15,timer=null;
 const note=t=>{$('aiNote').textContent=t;};
 function sync(){ $('aiReady').textContent=$('hintState')?.textContent||'● Sẵn sàng';$('aiMove').textContent=$('hintMove')?.textContent||'—';const ev=(typeof candidates!=='undefined'&&candidates[0]&&candidates[0].eval)||'—';$('aiEval').textContent='Đánh giá: '+ev; }
 $('aiAnalyze').onclick=()=>{note('Đang phân tích thế cờ…');if(typeof requestHint==='function')requestHint();setTimeout(sync,900);};
 $('aiAuto').onclick=()=>{auto=!auto;$('aiAuto').textContent='🔁 Tự động: '+(auto?'BẬT':'TẮT');note(auto?'Đã bật tự động đi theo nước gợi ý.':'Đã tắt tự động chơi.');if(timer)clearInterval(timer);timer=auto?setInterval(()=>{if(typeof suggested==='undefined'||!suggested)return;if(onlyMine&&game.turn()!==playerSide)return;const m=suggested;const moved=game.move({from:m.from,to:m.to,promotion:'q'});if(moved){lastMove={from:moved.from,to:moved.to};selected=null;legal=[];suggested=null;candidates=[];saveGame();render();requestHint();sync();}},1800):null;};
 $('aiTurn').onclick=()=>{onlyMine=!onlyMine;$('aiTurn').textContent='♟ Lượt: '+(onlyMine?'Chỉ lượt của tôi':'Cả hai bên');note(onlyMine?'Tự động chỉ đi khi đến lượt của bạn.':'Tự động đi cả hai bên.');};
 $('aiFlip').onclick=()=>$('flip').click();$('aiClear').onclick=()=>$('reset').click();$('aiFen').onclick=()=>{$('importGame').click();note('Mở hộp nhập để xem hoặc dán FEN.');};$('aiPgn').onclick=()=>$('copyPgn').click();$('aiLens').onclick=()=>{const b=$('screenBotLive');if(b){b.click();$('aiLiveState').textContent='Đang bật · chờ ảnh';$('aiLiveHint').textContent='Đang kết nối với chụp màn hình Android…';note('Đã bật theo dõi màn hình.');}else{note('Không tìm thấy mô-đun xem màn hình. Hãy cài bản APK mới nhất.');}};
 $('aiDraw').onclick=()=>{draw=!draw;$('aiDraw').textContent='⚪ Hòa: '+(draw?'BẬT':'TẮT');note(draw?'Đã bật nhắc trạng thái hòa; không tự động chấp nhận hòa.':'Đã tắt nhắc hòa.');};
 $('aiBar').onclick=()=>{bar=!bar;$('aiBar').textContent='📊 Thanh đánh giá: '+(bar?'BẬT':'TẮT');$('aiEval').style.display=bar?'':'none';note(bar?'Đã hiện điểm đánh giá.':'Đã ẩn điểm đánh giá.');};
 $('aiDepth').onclick=()=>{depth=depth===15?18:depth===18?20:15;$('aiDepth').textContent='🎯 Độ sâu: '+depth;note('Độ sâu mong muốn: '+depth+'. Máy chủ phân tích có thể tự quyết định độ sâu thực tế.');};
 $('aiLive').onclick=()=>{['aiLive','aiAutoTab','aiOpts'].forEach(id=>$(id).classList.toggle('active',id==='aiLive'));note('Chế độ theo dõi trực tiếp.');};
 $('aiAutoTab').onclick=()=>$('aiAuto').click();$('aiOpts').onclick=()=>{['aiLive','aiAutoTab','aiOpts'].forEach(id=>$(id).classList.toggle('active',id==='aiOpts'));note('Cài đặt: lượt tự động, độ sâu và thanh đánh giá.');};
 setInterval(sync,1200);
})();
"""
    s=s.replace('</body>','<script>\n'+js+'\n</script>\n</body>',1)
s=s.replace('body.mini-mode{min-height:0;padding:0;background:transparent;overflow:hidden}','body.mini-mode{min-height:0;height:auto;padding:0;background:transparent;overflow-y:auto;overflow-x:hidden;touch-action:pan-y}')
s=s.replace('body.mini-mode main{position:fixed;z-index:9999;right:10px;bottom:12px;width:min(285px,calc(100vw - 20px));max-width:none;margin:0;border:1px solid #688196;border-radius:15px;background:#172431;box-shadow:0 12px 38px #0009;overflow:hidden}','body.mini-mode main{position:static;z-index:9999;width:100%;max-width:none;margin:0;border:0;border-radius:0;background:#172431;box-shadow:none;overflow:visible}')

# Small live-monitor window in the floating panel.
if 'id="aiLivePreview"' not in s:
    s=s.replace('<div class="ai-note" id="aiNote">', '<div id="aiLiveWindow" class="ai-live-window"><div class="ai-live-head"><b>👁 Màn hình bot đang xem</b><span id="aiLiveState">Đang tắt</span></div><img id="aiLivePreview" alt="Ảnh màn hình đang theo dõi"><div id="aiLiveHint">Bấm “Ống kính / Quét màn hình” để theo dõi liên tục.</div></div><div class="ai-note" id="aiNote">',1)
    s=s.replace('.ai-deck{margin:9px 0 3px;', '.ai-live-window{margin:7px 0;padding:7px;border:1px solid #267e70;border-radius:9px;background:#0c1a25}.ai-live-head{display:flex;justify-content:space-between;gap:6px;font-size:10px}.ai-live-head span{color:#6fe0b5}.ai-live-window img{display:none;width:100%;max-height:92px;object-fit:contain;margin-top:5px;border-radius:5px}.ai-live-window div:last-child{font-size:10px;color:#b3c4d1;margin-top:4px}.ai-deck{margin:9px 0 3px;',1)
    s=s.replace("$('aiLens').onclick=()=>$('scanScreenBtn')?.click();", "$('aiLens').onclick=()=>{const b=$('screenBotLive');if(b)b.click();else note('Chưa có nút theo dõi màn hình trong bản này.');};",1)

p.write_text(s)
print("Patched",p)
