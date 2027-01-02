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
p.write_text(s)
print("Patched",p)
