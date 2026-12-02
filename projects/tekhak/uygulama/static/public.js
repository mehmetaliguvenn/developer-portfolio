'use strict';
const parts=location.pathname.split('/').filter(Boolean),code=parts[1]||'',stage=parts[0]==='salon',path=op=>'/api/public/'+code+'/'+op;
const sharedBase=new URLSearchParams(location.search).get('base')||(!['127.0.0.1','localhost'].includes(location.hostname)?location.origin:'');
const key='tk.bilet.'+code;
let token='',me=null,ev=null,result=null,wheel=true,index=0,view='',rev=0,busy=false;
try{token=sessionStorage.getItem(key)||'';}catch{}
function remember(v){token=v;try{if(v)sessionStorage.setItem(key,v);else sessionStorage.removeItem(key);}catch{}}
const fragment=new URLSearchParams(location.hash.slice(1)).get('b');if(fragment){remember(fragment);history.replaceState(null,'',location.pathname+location.search);}
function lookup(){return '<div class="mobilebox">'+card('Etkinliği aç',form('lookup',field('Etkinlik kodu',inp('code','required maxlength="24" placeholder="Salondaki kod"')),'Etkinliğe git'))+'</div>';}
function auth(){return `<span class="tile">▤</span><h1>Biletini doğrula</h1><p>Katılım kararını vermek veya ödül durumuna bakmak için kişisel biletini kullan.</p>${form('verify',field('Kişisel bilet kodu veya QR içeriği',inp('ticket','id="ticket" required autocomplete="off" maxlength="1500"')),'Biletimi doğrula')}<div class="actions"><label class="filebtn">QR görseli seç<input id="photo" accept="image/*" type="file"></label>${btn('Kamerayı aç','camera')}</div>`;}
function personal(){
 if(!me)return auth();const e=me.event,r=me.rank,o=me.offer;
 let body=`<span class="tile">▤</span><h1>${esc(me.name)}</h1>${pill(me.status)}<div class="claim">`;
 if(e.state==='open'){body+='<h2>Çekilişe katılıyor musun?</h2><p>'+({active:'Katılımın onaylandı. Çekilişte bir hakkın var.',inactive:'Katılmama tercihin kaydedildi.',pending:'Tercihini aşağıdan kaydet.'})[me.status]+'</p><div class="actions">'+btn('Evet, katılıyorum','yes','active','primary')+btn('Hayır, katılmıyorum','no')+'</div>';}
 else if(e.state==='closed')body+='<h2>Katılım kapandı</h2><p>Sonuç açıklandığında biletinde görünecek.</p>';
 else if(o){body+=pill(o.status)+'<h2>'+esc(o.status==='waiting'?(r.kind==='reserve'?'Yedekten çağrıldın!':'Asil kazanan sensin!'):statusTr[o.status])+'</h2><p>Ödülün <b>'+esc(o.label)+'</b></p>';
 if(o.status==='waiting')body+='<p>Son onay '+dt(o.due)+' · <b data-due="'+o.due+'"></b></p><div class="actions">'+btn('Ödülü kabul et','accept','draw','primary')+btn('Vazgeç','decline')+'</div>';}
 else if(r)body+='<h2>'+r.n+'. yedeksin</h2><p>Sıran gelirse ödül çağrısı biletinde görünür. Bu sayfayı yeniden açabilirsin.</p>';
 else body+='<h2>'+(me.status==='active'?'Bu çekilişte seçilmedin':'Çekilişe katılmadın')+'</h2>';
 return body+'</div>'+btn('Bileti kapat','forget','','small');
}
function mobile(){return `<div class="mobilebox"><div class="section"><div><span class="eyebrow">${esc(ev.org||'Etkinlik')}</span><h3>${esc(ev.title)}</h3></div>${pill(ev.state)}</div><section class="card">${personal()}</section><p class="center block"><small>Etkinlik kodu ${code} ${ev.state==='drawn'?'· <a href="/salon/'+code+'">Salon sonuçları</a>':''}</small></p></div>`;}
function stagePage(){
 const done=ev.state==='drawn'&&result;
 const head=`<div class="pagehead"><div><span class="eyebrow">${esc(ev.org||'Etkinlik')}</span><h1>${esc(ev.title)}</h1></div><div class="actions screenonly">${done?btn(wheel?'Liste görünümü':'Çark görünümü','toggle'):''}${btn('Tam ekran','fullscreen')}</div></div>`;
 if(!done)return head+`<div class="stage"><div>${pill(ev.state)}<h1>${ev.state==='open'?'Katılımını onayla.':'Katılım kapandı.'}</h1><p>${ev.state==='open'?'Telefon kameranla ortak QR’ı okut. Açılan sayfada kişisel biletini doğrula.':'Çekiliş kesinleştiğinde sonuçlar bu ekranda görünecek.'}</p></div><div class="stageqr"><img src="${esc(path('qr')+(sharedBase?'?'+new URLSearchParams({base:sharedBase}):''))}" alt="Etkinlik katılım QR kodu"><b>${code}</b></div></div>${metrics(ev.counts)}`;
 const list=(kind,title)=>card(title,result.ranks.filter(r=>r.kind===kind).map(r=>`<div class="item"><span class="num">${r.n}</span><div class="grow"><b>${esc(r.name)}</b><small>${esc(r.label||'')}</small></div>${pill(r.status||'reserve')}</div>`).join('')||empty('Yedek kontenjanı ayrılmadı.'));
 const mains=result.ranks.filter(r=>r.kind==='main');
 return head+(wheel?'<section class="card center"><h2>Çekiliş çarkı</h2><canvas width="600" height="600" class="wheel" id="wheel" role="img" aria-label="Asil kazananlar çarkı"></canvas><h3>'+ (index+1)+'. asil · '+esc(mains[index].name)+'</h3>'+(mains.length>1?btn('Sonraki asili göster','next-winner','arrow','small'):'')+'</section>':'')+'<div class="resultgrid block">'+list('main','Asil kazananlar')+list('reserve','Yedek sırası')+'</div>'+card('Ödül teslimi',result.awards.map(a=>`<div class="item"><span class="tile">✧</span><div class="grow"><b>${esc(a.label)}</b><small>${esc(a.name||'Çağrılacak kişi kalmadı')}</small></div>${pill(a.status)}</div>`).join(''));
}
function paint(){
 const el=$('#wheel');if(!el)return;const ctx=el.getContext('2d'),names=result.ranks.filter(r=>r.kind==='main').map(r=>r.name),step=2*Math.PI/names.length;
 const colors=['#3051c4','#197c68','#8057b1','#a34e23','#306c9f','#965478'];
 names.forEach((name,i)=>{const angle=-Math.PI/2+(i-index)*step;ctx.fillStyle=colors[i%colors.length];ctx.beginPath();ctx.moveTo(300,300);ctx.arc(300,300,246,angle-step/2,angle+step/2);ctx.closePath();ctx.fill();ctx.strokeStyle='white';ctx.lineWidth=4;ctx.stroke();if(names.length<=20){ctx.save();ctx.translate(300+Math.cos(angle)*155,300+Math.sin(angle)*155);if(names.length>2)ctx.rotate(Math.cos(angle)<0?angle+Math.PI:angle);ctx.fillStyle='white';ctx.font='bold 21px Inter,Arial';ctx.textAlign='center';ctx.fillText(name,0,5,115);ctx.restore();}});
 ctx.fillStyle='#fff';ctx.beginPath();ctx.arc(300,300,43,0,2*Math.PI);ctx.fill();ctx.fillStyle='#244394';ctx.font='bold 23px Inter,Arial';ctx.textAlign='center';ctx.fillText('TH',300,308);ctx.fillStyle='#172449';ctx.beginPath();ctx.moveTo(281,28);ctx.lineTo(319,28);ctx.lineTo(300,73);ctx.closePath();ctx.fill();
}
function timer(){document.querySelectorAll('[data-due]').forEach(t=>{const n=Math.max(0,t.dataset.due-Math.floor(Date.now()/1000));t.textContent=n?(Math.floor(n/60)+' dk '+n%60+' sn'):'Süre doldu';});}
function render(force=false){
 const next=JSON.stringify([ev,me,result,wheel,index]);if(!force&&next===view)return;view=next;
 const previous=$('#ticket')?.value,focus=document.activeElement?.id;$('#main').innerHTML=stage?stagePage():mobile();if(previous&&$('#ticket')){$('#ticket').value=previous;if(focus==='ticket')$('#ticket').focus();}paint();timer();
}
async function update(force=false){const seq=rev,e=await api(path('info'));let person=me,r=null;
 if(!stage&&token){try{person=await api(path('me'),{ticket:token});}catch(err){if(seq!==rev)return;if(err.status!==403)throw err;remember('');person=null;toast(err.message,true);}}
 if(stage&&e.state==='drawn')r=await api(path('results'));if(seq!==rev)return;ev=e;me=person;result=r;$('#net').textContent=stage?'Salon ekranı':'Etkinlik katılımı';render(force);}
async function verify(v){if(!v)return;const seq=++rev,r=await api(path('me'),{ticket:v});if(seq!==rev)return;remember(v);me=r;ev=r.event;render(true);}
async function decide(op,fields){const seq=++rev,r=await api(path(op),{ticket:token,...fields});if(seq!==rev)return;me=r;ev=r.event;render(true);}
listen('submit',async e=>{e.preventDefault();const d=vals(e.target);if(e.target.id==='lookup'){const c=d.code.trim().toUpperCase();if(!/^[A-Z0-9][A-Z0-9-]{2,23}$/.test(c))throw Error('Geçerli bir etkinlik kodu gir.');location.assign('/katil/'+c);}else if(e.target.id==='verify')await verify(d.ticket.trim());});
listen('change',async e=>{if(e.target.id==='photo')await verify(await qrFile(e.target.files[0]));});
listen('click',async e=>{const b=e.target.closest('[data-a]');if(!b||b.disabled)return;const a=b.dataset.a;b.disabled=true;try{
 if(a==='camera')await camera(verify);
 if(a==='yes'||a==='no')await decide('vote',{active:a==='yes'});
 if(a==='forget'){rev++;remember('');me=null;render(true);}
 if(a==='accept'||a==='decline')modal(a==='accept'?'Ödülü kabul ediyor musun?':'Ödülden vazgeçiyor musun?','<p>'+esc(me.offer.label)+'</p><div class="actions block">'+btn('Geri dön','dismiss')+btn(a==='accept'?'Kabulü onayla':'Vazgeçmeyi onayla','claim','','primary','data-v="'+(a==='accept'?'accepted':'declined')+'" data-id="'+me.offer.id+'"')+'</div>');
 if(a==='claim'){await decide('claim',{offer:Number(b.dataset.id),decision:b.dataset.v});dialog.close();}
 if(a==='fullscreen'){if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen();}
 if(a==='toggle'){wheel=!wheel;render(true);}
 if(a==='next-winner'){index=(index+1)%result.ranks.filter(r=>r.kind==='main').length;render(true);}
 if(a==='retry')location.reload();
 }finally{b.disabled=false;}});
if(code){update(true).catch(e=>{$('#main').innerHTML=card('Etkinlik açılamadı',empty(e.message)+'<div class="actions block">'+link('Etkinlik kodunu gir','/katil')+btn('Yeniden dene','retry')+'</div>');});setInterval(async()=>{if(busy||document.hidden||dialog.open)return;busy=true;try{await update();}catch{$('#net').textContent='Bağlantı kesildi · Yeniden deneniyor';}finally{busy=false;}},4000);setInterval(timer,1000);}
else $('#main').innerHTML=lookup();
