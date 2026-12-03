'use strict';
const parts=location.pathname.split('/').filter(Boolean),code=parts[1]||'',stage=parts[0]==='salon',path=op=>'/api/public/'+code+'/'+op;
const sharedBase=new URLSearchParams(location.search).get('base')||(!['127.0.0.1','localhost'].includes(location.hostname)?location.origin:'');
const key='tk.bilet.'+code;
let token='',me=null,ev=null,result=null,wheel=true,index=0,view='',rev=0,busy=false,ticketMode=false;
try{token=sessionStorage.getItem(key)||'';}catch{}
function remember(v){token=v;try{if(v)sessionStorage.setItem(key,v);else sessionStorage.removeItem(key);}catch{}}
const fragment=new URLSearchParams(location.hash.slice(1)).get('b');if(fragment){remember(fragment);history.replaceState(null,'',location.pathname+location.search);}
function lookup(){return '<div class="mobilebox">'+card('Etkinliği aç',form('lookup',field('Etkinlik kodu',inp('code','required maxlength="24" placeholder="Salondaki kod"')),'Etkinliğe git'))+'</div>';}
function auth(){
 const demo=ev.demo&&ev.state==='open';
 if(demo&&!ticketMode){
  const names=field('Ad',inp('first_name','id="first-name" required maxlength="55" autocomplete="given-name" placeholder="Deniz"'))
   +field('Soyad',inp('last_name','id="last-name" required maxlength="55" autocomplete="family-name" placeholder="Örnek"'));
  return `<h1>Çekilişe katıl</h1><p>Adını ve soyadını yaz. Deneme biletin ve bir çekiliş hakkın oluşsun.</p>
   ${form('demo-join',names,'Giriş yap')}<div class="actions">${btn('Biletle giriş yap','ticket-mode')}</div>`;
 }
 const capture=navigator.mediaDevices?.getUserMedia
  ?btn('Kamerayı aç','camera')
  :'<label class="filebtn">Kamerayla çek<input id="photo-camera" accept="image/*" type="file" capture="environment"></label>';
 return `<h1>Biletini doğrula</h1><p>Kişisel QR biletini okut ya da kodunu gir.</p>
  ${form('verify',field('Kişisel bilet kodu',inp('ticket','id="ticket" required autocomplete="off" maxlength="1500"')),'Biletimi doğrula')}
  <div class="actions">${capture}<label class="filebtn">QR görseli seç<input id="photo" accept="image/*" type="file"></label>
  ${demo?btn('Ad soyadla katıl','name-mode'):''}</div>`;
}
function personal(){
 if(!me)return auth();const e=me.event,r=me.rank,o=me.offer;
 let body=`<span class="tile">▤</span><h1>${esc(me.name)}</h1>${pill(me.status)}<div class="claim">`;
 if(e.state==='open'&&e.demo&&me.status==='active'){
  body+='<h2>Çekilişte 1 hakkın var</h2><p>Bu bilet yeniden okutulduğunda aynı kayıt açılır.</p><div class="actions">'+
    btn('Tekrar katılmayı dene','yes','','primary')+btn('Katılmaktan vazgeç','no')+'</div>';
 }else if(e.state==='open'){body+='<h2>Çekilişe katılıyor musun?</h2><p>'+({active:'Katılımın onaylandı. Çekilişte bir hakkın var.',inactive:'Katılmama tercihin kaydedildi.',pending:'Tercihini aşağıdan kaydet.'})[me.status]+'</p><div class="actions">'+btn('Evet, katılıyorum','yes','active','primary')+btn('Hayır, katılmıyorum','no')+'</div>';}
 else if(e.state==='closed')body+='<h2>Katılım kapandı</h2><p>Sonuç açıklandığında biletinde görünecek.</p>';
 else if(o){body+=pill(o.status)+'<h2>'+esc(o.status==='waiting'?(r.kind==='reserve'?'Yedekten çağrıldın!':'Asil kazanan sensin!'):statusTr[o.status])+'</h2><p>Ödülün <b>'+esc(o.label)+'</b></p>';
 if(o.status==='waiting')body+='<p>Son onay '+dt(o.due)+' · <b data-due="'+o.due+'"></b></p><div class="actions">'+btn('Ödülü kabul et','accept','draw','primary')+btn('Vazgeç','decline')+'</div>';}
 else if(r)body+='<h2>'+(r.group_rank||r.n)+'. yedeksin</h2><p>'+esc(r.prize_label||'Sıran gelirse ödül çağrısı biletinde görünür.')+'</p>';
 else body+='<h2>'+(me.status==='active'?'Bu çekilişte seçilmedin':'Çekilişe katılmadın')+'</h2>';
 const codeBox=e.demo&&/^TH-[A-Z2-7-]+$/i.test(token)
  ?`<div class="demo-ticket"><small>Kişisel demo biletin</small><b class="mono">${esc(token)}</b>
   ${btn('Kodu kopyala','copy-ticket','','small')}</div>`:'';
 return body+'</div>'+codeBox+btn('Bileti kapat','forget','','small');
}
function mobile(){return `<div class="mobilebox"><div class="section"><div><span class="eyebrow">${esc(ev.org||'Etkinlik')}</span><h3>${esc(ev.title)}</h3></div>${pill(ev.state)}</div><section class="card">${personal()}</section><p class="center block"><small>Etkinlik kodu ${code} ${ev.state==='drawn'?'· <a href="/salon/'+code+'">Salon sonuçları</a>':''}</small></p></div>`;}
function stagePage(){
 const done=ev.state==='drawn'&&result;
 const head=`<div class="pagehead"><div><span class="eyebrow">${esc(ev.org||'Etkinlik')}</span><h1>${esc(ev.title)}</h1></div><div class="actions screenonly">${done?btn(wheel?'Liste görünümü':'Çark görünümü','toggle'):''}${btn('Tam ekran','fullscreen')}</div></div>`;
 const hint=ev.demo?'QR ile katılım sayfasını aç. Adınla katılabilir veya örnek bilet kullanabilirsin.':'Telefon kameranla ortak QR’ı okut. Açılan sayfada kişisel biletini doğrula.';
 if(!done)return head+`<div class="stage"><div>${pill(ev.state)}<h1>${ev.state==='open'?'Katılımını onayla.':'Katılım kapandı.'}</h1><p>${ev.state==='open'?hint:'Çekiliş kesinleştiğinde sonuçlar bu ekranda görünecek.'}</p></div><div class="stageqr"><img src="${esc(path('qr')+(sharedBase?'?'+new URLSearchParams({base:sharedBase}):''))}" alt="Etkinlik katılım QR kodu"><b>${code}</b></div></div>${metrics(ev.counts)}`;
 return head+raffleBoard(ev,result,index,wheel)+card('Ödül takibi',result.awards.map(a=>`<div class="item award-item"><div class="grow"><b>${esc(a.label)}</b><small>${esc(a.name||'Çağrılacak kişi kalmadı')}</small></div>${pill(a.kind==='reserve'&&a.status==='waiting'?'promoted':a.status)}</div>`).join(''));
}
function timer(){document.querySelectorAll('[data-due]').forEach(t=>{const n=Math.max(0,t.dataset.due-Math.floor(Date.now()/1000));t.textContent=n?(Math.floor(n/60)+' dk '+n%60+' sn'):'Süre doldu';});}
function render(force=false,animate=false){
 const next=JSON.stringify([ev,me,result,wheel,ticketMode]);if(!force&&next===view)return;view=next;
 const fields=['ticket','first-name','last-name'];
 const values=fields.map(id=>document.getElementById(id)?.value);
 const focus=document.activeElement?.id;
 $('#main').innerHTML=stage?stagePage():mobile();
 fields.forEach((id,i)=>{
  const input=document.getElementById(id);
  if(input&&values[i]!==undefined)input.value=values[i];
  if(input&&id===focus)input.focus();
 });
 if(stage&&result)mountDrawWheel(result,index,animate);
 timer();
}
async function update(force=false){const seq=rev,e=await api(path('info'));let person=me,r=null;
 if(!stage&&token){try{person=await api(path('me'),{ticket:token});}catch(err){if(seq!==rev)return;if(err.status!==403)throw err;remember('');person=null;toast(err.message,true);}}
 if(stage&&e.state==='drawn')r=await api(path('results'));if(seq!==rev)return;
 const animate=stage&&ev&&ev.state!=='drawn'&&e.state==='drawn';
 ev=e;me=person;result=r;$('#net').textContent=stage?'Salon ekranı':'Etkinlik katılımı';render(force,animate);}
async function verify(v){if(!v)return;const seq=++rev,r=await api(path('me'),{ticket:v});if(seq!==rev)return;remember(v);me=r;ev=r.event;render(true);}
async function decide(op,fields){const seq=++rev,r=await api(path(op),{ticket:token,...fields});if(seq!==rev)return;me=r;ev=r.event;render(true);}
async function demoJoin(fields){
 const seq=++rev,r=await api(path('demo-join'),fields);
 if(seq!==rev)return;
 const {ticket,...person}=r;
 remember(ticket);me=person;ev=r.event;render(true);
}
listen('submit',async e=>{
 e.preventDefault();
 const form=e.target,d=vals(form),submit=$('button[type="submit"]',form);
 if(submit.disabled)return;
 submit.disabled=true;
 try{
  if(form.id==='lookup'){const c=d.code.trim().toUpperCase();if(!/^[A-Z0-9][A-Z0-9-]{2,23}$/.test(c))throw Error('Geçerli bir etkinlik kodu gir.');location.assign('/katil/'+c);}
  if(form.id==='verify')await verify(d.ticket.trim());
  if(form.id==='demo-join')await demoJoin(d);
 }finally{submit.disabled=false;}
});
listen('change',async e=>{if(['photo','photo-camera'].includes(e.target.id))await verify(await qrFile(e.target.files[0]));});
listen('click',async e=>{const b=e.target.closest('[data-a]');if(!b||b.disabled)return;const a=b.dataset.a;b.disabled=true;try{
 if(a==='camera')await camera(verify);
 if(a==='yes'||a==='no'){
  const repeat=a==='yes'&&me.status==='active';
  await decide('vote',{active:a==='yes'});
  if(repeat)toast('Mevcut bilet yine aynı kaydı açtı. 1 hakkın var.');
 }
 if(a==='ticket-mode'||a==='name-mode'){ticketMode=a==='ticket-mode';render(true);}
 if(a==='copy-ticket')await copy(token);
 if(a==='forget'){rev++;remember('');me=null;ticketMode=true;render(true);}
 if(a==='accept'||a==='decline')modal(a==='accept'?'Ödülü kabul ediyor musun?':'Ödülden vazgeçiyor musun?','<p>'+esc(me.offer.label)+'</p><div class="actions block">'+btn('Geri dön','dismiss')+btn(a==='accept'?'Kabulü onayla':'Vazgeçmeyi onayla','claim','','primary','data-v="'+(a==='accept'?'accepted':'declined')+'" data-id="'+me.offer.id+'"')+'</div>');
 if(a==='claim'){await decide('claim',{offer:Number(b.dataset.id),decision:b.dataset.v});dialog.close();}
 if(a==='fullscreen'){if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen();}
 if(a==='toggle'){wheel=!wheel;render(true);}
 if(a==='replay-wheel')mountDrawWheel(result,index,true);
 if(a==='next-winner'){index=(index+1)%result.ranks.filter(r=>r.kind==='main').length;mountDrawWheel(result,index,true);}
 if(a==='retry')location.reload();
 }finally{b.disabled=false;}});
if(code){update(true).catch(e=>{$('#main').innerHTML=card('Etkinlik açılamadı',empty(e.message)+'<div class="actions block">'+link('Etkinlik kodunu gir','/katil')+btn('Yeniden dene','retry')+'</div>');});setInterval(async()=>{if(busy||document.hidden||dialog.open||$('#raffle-wheel')?.getAnimations().length)return;busy=true;try{await update();}catch{$('#net').textContent='Bağlantı kesildi · Yeniden deneniyor';}finally{busy=false;}},4000);setInterval(timer,1000);}
else $('#main').innerHTML=lookup();
