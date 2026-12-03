'use strict';
const $=(s,r=document)=>r.querySelector(s);
const esc=(s='')=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const statusTr={open:'Katılım açık',closed:'Katılım kapalı',drawn:'Çekiliş tamamlandı',active:'Onaylı',inactive:'Pasif',pending:'Onay bekliyor',revoked:'Bilet iptal',waiting:'Ödül onayı bekliyor',accepted:'Kabul edildi',declined:'Vazgeçti',expired:'Süresi doldu',exhausted:'Yedek kalmadı',reserve:'Sırada',promoted:'Yedekten çağrıldı'};
const glyph={home:'▦',people:'♧',qr:'▦',draw:'✧',sources:'⇄',log:'≡',active:'✓',pending:'◷',inactive:'−',ticket:'▤',plus:'＋',open:'↗',arrow:'→',key:'⚿'};
function icon(k){return '<span class="icon" aria-hidden="true">'+esc(glyph[k]||k)+'</span>';}
function pill(k){return '<span class="pill s-'+esc(k)+'"><i></i>'+esc(statusTr[k]||k)+'</span>';}
function btn(t,a,k='',cl='',attrs=''){return '<button type="button" class="btn '+cl+'" data-a="'+esc(a)+'" '+attrs+'>'+(k?icon(k):'')+esc(t)+'</button>';}
function link(t,u,cl='',more=''){return '<a class="btn '+cl+'" href="'+esc(u)+'" '+more+'>'+esc(t)+'</a>';}
function ext(t,u,cl=''){return link(t,u,cl,'target="_blank" rel="noopener"');}
function field(t,html,help=''){return '<label class="field"><span>'+esc(t)+'</span>'+html+(help?'<small>'+esc(help)+'</small>':'')+'</label>';}
function inp(k,attrs=''){return '<input name="'+k+'" '+attrs+'>';}
function options(items,v){return items.map(([k,t])=>'<option value="'+esc(k)+'" '+(k===v?'selected':'')+'>'+esc(t)+'</option>').join('');}
function form(id,html,t){return '<form id="'+id+'">'+html+'<div class="actions foot"><button type="submit" class="btn primary">'+esc(t)+'</button></div></form>';}
function card(title,body,right=''){return '<section class="card"><div class="section"><h2>'+esc(title)+'</h2>'+right+'</div>'+body+'</section>';}
function empty(s){return '<div class="empty">'+esc(s)+'</div>';}
function vals(f){return Object.fromEntries(new FormData(f));}
function dt(s){return new Date(s*1000).toLocaleString('tr-TR',{day:'2-digit',month:'short',hour:'2-digit',minute:'2-digit'});}
async function api(url,data){
 let r;try{r=await fetch(url,data===undefined?{cache:'no-store'}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data),cache:'no-store'});}catch{throw Error('Sunucuya ulaşılamadı. Ağ bağlantını ve TekHak penceresini kontrol et.');}
 const v=await r.json();if(!r.ok){const e=Error(v.error||'İşlem başarısız.');e.status=r.status;throw e;}return v;
}
const dialog=$('#dialog');let cleanup=null,toastTimer;
function modal(t,html){if(cleanup){cleanup();cleanup=null;}dialog.innerHTML='<header><h2>'+esc(t)+'</h2>'+btn('Kapat','dismiss','','small')+'</header><div class="inside">'+html+'<p class="err" role="alert"></p></div>';if(!dialog.open)dialog.showModal();}
dialog.addEventListener('close',()=>{if(cleanup){cleanup();cleanup=null;}});
function toast(s,bad=false){const t=$('#toast');t.textContent=s;t.className='show'+(bad?' bad':'');clearTimeout(toastTimer);toastTimer=setTimeout(()=>t.className='',3800);}
function error(e){const p=$('.err',dialog);if(dialog.open&&p)p.textContent=e.message;else toast(e.message,true);}
function listen(event,fn){document.addEventListener(event,async e=>{try{await fn(e);}catch(err){error(err);}});}
listen('click',e=>{if(e.target.closest('[data-a="dismiss"]'))dialog.close();});
async function copy(v){try{await navigator.clipboard.writeText(v);}catch{const t=document.createElement('textarea');t.value=v;(dialog.open?dialog:document.body).append(t);t.select();const ok=document.execCommand('copy');t.remove();if(!ok){modal('Metni kopyala','<textarea readonly>'+esc(v)+'</textarea>');return;}}toast('Panoya kopyalandı.');}
function metrics(c){return '<div class="metrics">'+[['Kayıtlı',c.active+c.pending+c.inactive,'people'],['Onaylı',c.active,'active'],['Onay bekleyen',c.pending,'pending'],['Pasif',c.inactive,'inactive']].map(([t,n,i])=>'<article><div><span class="tile '+i+'">'+icon(i)+'</span>'+t+'</div><strong>'+n+'</strong></article>').join('')+'</div>';}
let decoderLoad;
async function decoder(){if(!decoderLoad)decoderLoad=new Promise((yes,no)=>{const s=document.createElement('script');s.src='/static/jsQR.js';s.onload=yes;s.onerror=()=>{decoderLoad=null;no(Error('QR okuyucu yüklenemedi.'));};document.head.append(s);});await decoderLoad;}
function scan(img,w,h){const scale=Math.min(1,1500/Math.max(w,h)),can=document.createElement('canvas');can.width=Math.max(1,Math.round(w*scale));can.height=Math.max(1,Math.round(h*scale));const ctx=can.getContext('2d',{willReadFrequently:true});ctx.drawImage(img,0,0,can.width,can.height);const p=ctx.getImageData(0,0,can.width,can.height);return window.jsQR(p.data,p.width,p.height)?.data;}
async function qrFile(f){if(!f)return '';if(f.size>20e6)throw Error('20 MB altında bir görsel seç.');await decoder();const u=URL.createObjectURL(f);try{const i=new Image();i.src=u;await i.decode();const v=scan(i,i.naturalWidth,i.naturalHeight);if(!v)throw Error('QR okunamadı. Net bir fotoğraf seç veya kodunu gir.');return v;}finally{URL.revokeObjectURL(u);}}
async function camera(next){
 if(!navigator.mediaDevices?.getUserMedia)throw Error('Kamerayla çek seçeneğini kullan veya bilet kodunu gir.');
 await decoder();
 let stream;
 try{stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:'environment'}},audio:false});}
 catch{throw Error('Kamera açılamadı. Tarayıcıdan izin ver, QR görselini seç veya kodu gir.');}
 modal('Bilet QR’ını okut','<video autoplay muted playsinline></video>');
 let live=true;
 cleanup=()=>{live=false;stream.getTracks().forEach(track=>track.stop());};
 const video=$('video',dialog);
 video.srcObject=stream;
 try{await video.play();}
 catch{cleanup();dialog.close();throw Error('Kamera görüntüsü açılamadı. QR görselini seç veya kodu gir.');}
 function tick(){
  if(!live||!dialog.open)return;
  const value=video.videoWidth>0&&video.readyState>=2&&scan(video,video.videoWidth,video.videoHeight);
  if(value){
   cleanup();
   dialog.close();
   next(value).catch(error);
  }else setTimeout(tick,220);
 }
 tick();
}
