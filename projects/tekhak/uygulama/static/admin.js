'use strict';
const tabs={home:'Genel bakış',people:'Katılımcılar',qr:'Salon ve QR',draw:'Çekiliş ve ödüller',sources:'Entegrasyonlar',log:'İşlem geçmişi'};
let events=[],bases=[],base='',code='',tab='home',data=null,page=0,filters={s:'',tag:'',q:''},csvText='',action=null,epoch=0,polling=false;
const route=(s='')=>'/api/admin/event/'+code+(s?'/'+s:'');
const post=(s,v)=>api(route(s),v);
const bq=()=>'?'+new URLSearchParams({base});
const join=()=>base+'/katil/'+code;
const hall=()=>'/salon/'+code+bq();
const rec=(s)=>{try{return localStorage.getItem('tk.'+s);}catch{return '';}};
const save=(k,v)=>{try{localStorage.setItem('tk.'+k,v);}catch{}};
async function boot(preferred){
 const r=await api('/api/admin/events');events=r.events;bases=r.bases;base=bases.includes(rec('base'))?rec('base'):bases[0];
 const want=preferred||rec('event');code=events.some(e=>e.code===want)?want:(events[0]?.code||'');
 if(code)save('event',code);epoch++;data=null;page=0;await refresh(true);
}
async function refresh(force=false){
 const n=epoch;if(code){const v=await api(route());if(n!==epoch)return;const changed=JSON.stringify(v)!==JSON.stringify(data);data=v;$('#net').textContent='● Yerel sunucu';if(!changed&&!force)return;}
 sidebar();render();
}
function sidebar(){
 $('#side').innerHTML=`<div class="sidebrand"><a class="brand" href="/yonetim"><img src="/static/mark.svg" alt="">Tek<span>Hak</span></a></div>
 <div class="switch"><label for="eventsel">Etkinliğim</label><select id="eventsel" aria-label="Etkinlik seç">${!events.length?'<option>Etkinlik seç</option>':''}${options(events.map(e=>[e.code,e.title+' · '+e.code]),code)}<option value="+">＋ Yeni etkinlik</option></select></div><span class="navtitle">Etkinlik yönetimi</span>
 <nav>${Object.entries(tabs).map(([k,v])=>btn(v,'nav-'+k,k,tab===k?'sel':'',!code&&k!=='home'?'disabled':'')).join('')}</nav>
 <div class="sidefoot">${btn('Yeni etkinlik','new','plus')}<div class="block"><b>Mehmet Ali Güven</b><small>Magüven Studio · TekHak 1.0</small></div></div>`;
}
function hero(e){return `<div class="hero"><div><span class="eyebrow">${esc(e.org||'Etkinlik')}</span><h2>${esc(e.title)}</h2><p>${esc(code)} · ${statusTr[e.state]}</p><div class="actions">${ext('Salon ekranını aç',hall(),'light')}${btn('Katılım linkini kopyala','copy-join','','ghost')}</div></div><div class="badgeqr"><img alt="Ortak katılım QR’ı" src="/api/public/${code}/qr${esc(bq())}"><b>${esc(code)}</b></div></div>`;}
function welcome(){return `<div class="hero"><div><h2>İlk etkinliğini oluştur</h2><p>Katılımcıları kaydet, biletleri doğrula ve ödülleri çek.</p><div class="actions">${btn('Yeni etkinlik','new','plus','light')}${btn('Örnek etkinliği aç','demo','arrow','ghost')}</div></div><img class="art" src="/static/mark.svg" alt=""></div><div class="three block">${[['Kişisel bilet','Kendi biletlerini üret veya mevcut giriş sisteminden kayıt al.'],['Salon QR’ı','Ortak kodu yansıt. Her kişi kendi biletiyle kararını verir.'],['Asil ve yedek','Ödül kabul edilmezse sıradaki yedek çağrılır.']].map(([t,p])=>card(t,'<p>'+p+'</p>')).join('')}</div>`;}
function personRow(p){const parts=p.name.split(/\s+/);return `<div class="item"><span class="avatar a${p.id%4}">${esc(parts[0][0]+(parts.length>1?parts.at(-1)[0]:''))}</span><div class="grow"><b>${esc(p.name)}</b><small>${esc(p.uid)}</small></div>${pill(p.revoked?'revoked':p.status)}</div>`;}
function home(){
 const e=data.event,c=e.counts,tot=c.active+c.pending+c.inactive;
 return hero(e)+metrics(c)+'<div class="two">'+card('Son kayıtlar',data.people.slice(0,4).map(personRow).join('')||empty('Henüz katılımcı yok.'),btn('Tümünü gör','nav-people','arrow','small'))+
 card('Çekiliş hazırlığı',`<h3>${e.mains} asil · ${e.reserves} yedek</h3><p>Her ödül çağrısı için ${e.minutes} dakika</p><div class="bar"><i style="width:${100*c.active/(tot||1)}%"></i></div><p>${c.active} kişi çekilişe katılmayı onayladı.</p><div class="block">${btn('Çekilişi yönet','nav-draw','arrow')}</div>`,pill(e.state))+'</div>';
}
function people(){
 const tt=[...new Set(data.people.flatMap(p=>p.tags))].sort((a,b)=>a.localeCompare(b,'tr'));
 const closed=data.event.state==='open'?'':'disabled';
 return card('Katılımcı listesi',`<div class="filter"><input id="search" aria-label="Katılımcı ara" placeholder="İsim, kimlik veya etiket ara" value="${esc(filters.q)}"><select id="status-filter" aria-label="Durum filtresi">${options([['','Tüm durumlar'],...['active','pending','inactive','revoked'].map(x=>[x,statusTr[x]])],filters.s)}</select><select id="tag-filter" aria-label="Etiket filtresi">${options([['','Tüm etiketler'],...tt.map(x=>[x,x])],filters.tag)}</select></div><div id="roster"></div>`,'<div class="actions">'+link('CSV indir',route('people.csv'),'small')+btn('CSV içe aktar','import','','small',closed)+btn('Katılımcı ekle','add','plus','primary',closed)+'</div>');
}
function table(){
 const q=filters.q.trim().toLocaleLowerCase('tr');const rows=data.people.filter(p=>(!filters.tag||p.tags.includes(filters.tag))&&(!filters.s||(p.revoked?'revoked':p.status)===filters.s)&&(!q||[p.name,p.uid,...p.tags].join(' ').toLocaleLowerCase('tr').includes(q)));
 const pages=Math.max(1,Math.ceil(rows.length/25));page=Math.min(page,pages-1);
 const view=rows.slice(page*25,(page+1)*25).map(p=>`<tr><td><b>${esc(p.name)}</b><small>${esc(p.uid)}</small></td><td>${pill(p.revoked?'revoked':p.status)}</td><td>${esc(data.sources.find(x=>x.id===p.source)?.label||'')}<small>${esc(p.tags.join(' · '))}</small></td><td><div class="actions">${btn('Bilet','ticket','','small','data-id="'+p.id+'"')}${btn('Düzenle','edit','','small','data-id="'+p.id+'"')}</div></td></tr>`).join('');
 $('#roster').innerHTML=(view?'<div class="scroll"><table><thead><tr><th>Katılımcı</th><th>Katılım</th><th>Kaynak ve etiket</th><th>İşlemler</th></tr></thead><tbody>'+view+'</tbody></table></div>':empty('Eşleşen kayıt yok.'))+'<div class="pager"><small>'+rows.length+' kayıt · '+(page+1)+' / '+pages+'</small><div class="actions">'+btn('Önceki','prev','','small',page?'':'disabled')+btn('Sonraki','next','','small',page+1<pages?'':'disabled')+'</div></div>';
}
function qrPage(){return '<div class="two">'+card('Ortak katılım QR’ı',`<div class="center"><img class="qrbig" src="/api/public/${code}/qr${esc(bq())}" alt="Salon QR"><h2>${esc(code)}</h2><div class="actions block">${link('QR indir','/api/public/'+code+'/qr'+bq(),'','download="'+code+'-salon.svg"')}${ext('Salon ekranını aç',hall(),'primary')}</div></div>`)+card('Telefon bağlantısı','<p>Bilgisayar ve telefon aynı yerel ağa bağlı olmalı. Wi-Fi veya Ethernet adresini seç.</p><div class="block">'+field('Paylaşım adresi','<select id="base">'+options(bases.map(x=>[x,x+(x.includes('127.0.0.1')?' · Bu bilgisayar':'')]),base)+'</select>')+'</div><pre>'+esc(join())+'</pre><div class="actions">'+btn('Bağlantıyı kopyala','copy-join')+ext('Katılımı aç',join())+'</div><p class="help">Her kişi salondaki ortak QR’ı açar ve kendi biletiyle katılım kararını verir.</p>')+'</div>';}
function ranking(rows,kind){return rows.filter(r=>r.kind===kind).map(r=>`<div class="item"><span class="num">${r.n}</span><div class="grow"><b>${esc(r.name)}</b><small>${esc(r.label||'')}</small></div>${pill(r.status||'reserve')}</div>`).join('')||empty('Henüz sonuç yok.');}
function draw(){
 const e=data.event,r=data.results,missing=e.mains+e.reserves-e.counts.active,done=e.state==='drawn';
 const controls=e.state==='open'?btn('Katılımı kapat','close','','primary'):e.state==='closed'?btn('Çekilişi yap','draw','','primary')+btn('Katılımı yeniden aç','reopen'):ext('Sonuçları salonda aç',hall(),'primary');
 return card('Çekiliş oturumu',`<div class="split"><div><h3>${e.mains} asil · ${e.reserves} yedek</h3><p>${e.counts.active} onaylı kişi · Her çağrı için ${e.minutes} dakika</p></div>${done?link('Sonuçları indir',route('results.csv'),'small'):btn('Ayarları düzenle','settings','','small')}</div>${!done&&missing>0?'<p class="help">'+missing+' onaylı kişi daha gerekiyor. İstersen kontenjanı değiştirebilirsin.</p>':''}<div class="actions block">${controls}</div>`,pill(e.state))+(done?card('Ödül teslimi',r.awards.map(a=>`<div class="item"><span class="tile">✧</span><div class="grow"><b>${esc(a.label)}</b><small>${esc(a.name||'Çağrılacak kişi kalmadı')} ${a.status==='waiting'?'· '+dt(a.due):''}</small></div>${pill(a.status)}</div>`).join('')):'')+'<div class="two block">'+card('Asil kazananlar',ranking(r.ranks,'main'))+card('Sıralı yedekler',ranking(r.ranks,'reserve'))+'</div>';
}
function sources(){return card('Bilet ve giriş kaynakları','<p>Her kaynağa bir QR okuma kuralı, otomatik etiketler ve kendi API anahtarını ver.</p>'+data.sources.map(s=>`<div class="item"><span class="tile">⇄</span><div class="grow"><b>${esc(s.label)}</b><small>${esc(({exact:'Tam içerik',prefix:'Sabit önek',query:'URL parametresi'})[s.mode])} ${esc(s.arg)} · ${esc(s.tags.join(' · '))} ${s.enabled?'':' · Kapalı'}</small></div>${s.id!=='local'?'<div class="actions">'+btn('API bilgileri','source-info','','small','data-id="'+s.id+'"')+btn(s.enabled?'Kapat':'Aç',s.enabled?'disable':'enable','','small','data-id="'+s.id+'"')+'</div>':''}</div>`).join(''),btn('Kaynak ekle','new-source','plus','primary'))+'<div class="two block">'+card('CSV ile bağla','<p>Sütun adları farklı olsa da dosyanı içe aktarırken alanları kendin eşleştirebilirsin.</p><div class="block">'+btn('CSV içe aktar','import','','',data.event.state==='open'?'':'disabled')+'</div>')+card('API ile bağla','<p>Mevcut sistemin doğrulanmış girişi JSON olarak gönderir. İstek alanları, örnek istemci ve etiket kuralları paketteki ENTEGRASYON.md dosyasındadır.</p>')+'</div>';}
function historyPage(){return card('Son işlemler',data.history.map(r=>`<div class="item"><div class="grow"><b>${esc(r.action)}</b><small>${esc(r.detail)}</small></div><small>${dt(r.at)}</small></div>`).join(''),link('Tüm geçmişi indir',route('log.csv'),'small'))+card('Veri yönetimi','<div class="actions">'+link('Tüm etkinlikleri yedekle','/api/admin/backup')+btn('Etkinliği sil','delete','','danger')+'</div>');}
function render(){const t=tabs[tab];$('#crumb').textContent=t;$('#main').innerHTML='<div class="pagehead"><div><h1>'+esc(data?t:'Etkinlik yönetimi')+'</h1>'+(data&&tab!=='home'?'<p>'+esc(data.event.title)+' · '+code+'</p>':'')+'</div>'+(data&&tab==='home'?btn('Yeni etkinlik','new','plus'):'')+'</div>'+(data?({home,people,qr:qrPage,draw,sources,log:historyPage}[tab])():welcome());if(tab==='people'&&data)table();}
function config(e={mains:1,reserves:1,minutes:15,prizes:['Etkinlik hediyesi']}){return '<div class="pair">'+[['Asil sayısı','mains',1,200],['Yedek sayısı','reserves',0,200],['Onay süresi (dakika)','minutes',1,10080]].map(([t,k,min,max])=>field(t,inp(k,`type="number" required step="1" min="${min}" max="${max}" value="${Number(e[k])}"`))).join('')+'</div>'+field('Ödül adları','<textarea name="prizes" required>'+esc(e.prizes.join('\n'))+'</textarea>','Ortak bir ödül adı veya her asil için ayrı bir satır.');}
const sourceSel=()=>field('Bilet kaynağı','<select name="source">'+options(data.sources.filter(s=>s.enabled).map(s=>[s.id,s.label]),'local')+'</select>');
function confirmBox(t,msg,fn){action=fn;modal(t,'<p>'+esc(msg)+'</p><div class="actions block">'+btn('Geri dön','dismiss')+btn('Onayla','confirm','','primary')+'</div>');}
async function showTicket(id){const t=await api(route('ticket/'+id)+bq());modal('Kişisel bilet',`<div class="center"><h2>${esc(t.name)}</h2><img class="qrbig" src="${esc(route('ticket-qr/'+id)+bq())}" alt="Kişisel bilet QR kodu"><b class="mono">${esc(t.ticket)}</b><p class="help">Bu bileti yalnızca sahibine ver.</p><div class="actions">${btn('Kodu kopyala','copy','','','data-value="'+esc(t.ticket)+'"')}${btn('Kişisel bağlantı','copy','','','data-value="'+esc(t.url)+'"')}${btn('Yazdır','print')}</div></div>`);}
function sourceInfo(s,key=''){const url=base+'/api/v1/checkins/'+code+'/'+s.id;modal(s.label+' · API bilgileri',`<p>Doğrulanmış girişi bu adrese POST ile gönder.</p><pre>${esc(url)}</pre>${key?'<p class="help">Bu anahtar bir kez gösterilir. Bağlı sistemin sunucu ayarlarına kaydet.</p><pre id="key">'+esc(key)+'</pre>'+btn('Anahtarı kopyala','copy','','','data-value="'+esc(key)+'"'):''}<pre>Authorization: Bearer &lt;ANAHTAR&gt;
Content-Type: application/json

{"external_id":"uye-104","name":"Deniz Örnek",
 "ticket":"BILET-104","tags":["Atölye"]}</pre><div class="actions">${btn('Adresi kopyala','copy','','','data-value="'+esc(url)+'"')}${btn('Anahtarı yenile','rotate','','','data-id="'+s.id+'"')}</div>`);}
async function handle(a,b){const id=b.dataset.id,e=data?.event;
 if(a.startsWith('nav-')){tab=a.slice(4);page=0;sidebar();render();window.scrollTo(0,0);return;}
 switch(a){
 case 'retry':location.reload();break;
 case 'new':modal('Yeni etkinlik',form('new-event',field('Etkinlik adı',inp('title','required maxlength="120"'))+field('Topluluk veya kurum',inp('org','maxlength="100"'))+field('Etkinlik kodu',inp('code','maxlength="24" placeholder="Örn. BULUSMA26"'),'Boş bırakırsan üretilir.')+config(),'Etkinliği oluştur'));break;
 case 'demo':{const r=await api('/api/admin/demo',{});tab='home';await boot(r.code);break;}
 case 'copy-join':await copy(join());break;case 'copy':await copy(b.dataset.value);break;case 'print':window.print();break;
 case 'prev':case 'next':page+=a==='prev'?-1:1;table();break;
 case 'ticket':await showTicket(id);break;
 case 'add':modal('Katılımcı ekle',form('add-person',field('Ad soyad',inp('name','required maxlength="120"'))+field('Sabit kişi kimliği',inp('external_id','required maxlength="150"'),'Aynı kişi için aynı kimliği kullan.')+sourceSel()+field('Mevcut bilet veya QR içeriği',inp('ticket','id="external-ticket" maxlength="1500"'),'Boş bırakırsan TekHak bileti üretilir.')+'<label class="filebtn">QR görselinden oku<input type="file" id="entry-qr" accept="image/*"></label><div class="block">'+field('Etiketler',inp('tags','placeholder="Atölye, Kampüs"'))+'</div>','Kaydet ve bileti göster'));break;
 case 'edit':{const p=data.people.find(x=>x.id===Number(id));modal(p.name,form('edit-person',inp('id','type="hidden" value="'+id+'"')+field('Etiketler',inp('tags','value="'+esc(p.tags.join(', '))+'"')),'Etiketleri kaydet')+(e.state!=='drawn'?btn(p.revoked?'Bileti yeniden aç':'Biletleri iptal et',p.revoked?'unrevoke':'revoke','','danger','data-id="'+id+'"'):''));break;}
 case 'revoke':case 'unrevoke':confirmBox('Bilet durumu değişsin mi?','Kişinin tüm biletleri bu tercihten etkilenir ve katılım durumu pasife alınır.',()=>post('person/'+id,{revoke:a==='revoke'}));break;
 case 'settings':modal('Çekiliş ayarları',form('config',config(e),'Ayarları kaydet'));break;
 case 'close':confirmBox('Katılım kapatılsın mı?','Onay vermeyen kayıtlar pasife alınacak. Çekilişten önce katılımı yeniden açabilirsin.',()=>post('close',{}));break;
 case 'reopen':await post('reopen',{});await refresh(true);break;
 case 'draw':confirmBox('Çekiliş kesinleşsin mi?',e.counts.active+' onaylı kişiden '+e.mains+' asil ve '+e.reserves+' yedek seçilecek.',()=>post('draw',{}));break;
 case 'confirm':if(action){await action();action=null;dialog.close();await refresh(true);}break;
 case 'delete':modal('Etkinliği sil',form('delete-event','<p>Bu etkinliğin kayıtları silinecek. Onaylamak için <b>'+code+'</b> yaz.</p>'+field('Etkinlik kodu',inp('confirm','required')),'Etkinliği sil'));break;
 case 'new-source':modal('Kaynak ekle',form('add-source',field('Kaynak adı',inp('label','required maxlength="60"'))+field('QR okuma kuralı','<select id="mode" name="mode">'+options([['exact','Tam içerik'],['prefix','Sabit öneki kaldır'],['query','URL içinden parametre']])+'</select>')+'<div id="arg"></div>'+field('Otomatik etiketler',inp('tags','placeholder="Kampüs, Atölye"')),'Kaynak ve anahtar oluştur'));break;
 case 'source-info':sourceInfo(data.sources.find(x=>x.id===id));break;
 case 'rotate':modal('Anahtar yenilensin mi?','<p>Eski anahtar kapanacak. Yeni anahtarı sürekli kullanan sisteme kaydet.</p><div class="actions block">'+btn('Geri dön','dismiss')+btn('Yeni anahtar üret','rotate-ok','','primary','data-id="'+id+'"')+'</div>');break;
 case 'rotate-ok':{const r=await post('source/'+id,{action:'rotate'});sourceInfo(data.sources.find(x=>x.id===id),r.key);break;}
 case 'enable':case 'disable':confirmBox('Kaynak durumu değişsin mi?','Bu kaynağın biletleri ve API çağrıları birlikte açılır veya duraklatılır.',()=>post('source/'+id,{action:a}));break;
 case 'import':modal('CSV içe aktar',form('csv-first',sourceSel()+field('CSV dosyası','<input type="file" id="csv-file" accept=".csv,.tsv,text/plain,text/csv">')+field('Veya CSV metni','<textarea id="csv-text" placeholder="external_id;name;ticket;tags"></textarea>','UTF-8, en fazla 2.000 kayıt.'),'Sütunları eşleştir'));break;
 }}
listen('click',async e=>{const b=e.target.closest('[data-a]');if(!b||b.disabled||b.dataset.a==='dismiss')return;b.disabled=true;try{await handle(b.dataset.a,b);}finally{b.disabled=false;}});
listen('submit',async e=>{e.preventDefault();const f=e.target,d=vals(f),send=$('button[type=submit]',f);if(send.disabled)return;send.disabled=true;
 try{
 if(f.id==='new-event'||f.id==='config'){const cfg={mains:Number(d.mains),reserves:Number(d.reserves),minutes:Number(d.minutes),prizes:d.prizes.split('\n').map(v=>v.trim()).filter(Boolean)};if(f.id==='new-event'){const v=await api('/api/admin/events',{...d,...cfg});dialog.close();tab='home';await boot(v.code);return;}await post('settings',cfg);}
 if(f.id==='add-person'){const v=await post('checkin',d);await refresh(true);await showTicket(v.id);return;}
 if(f.id==='edit-person')await post('person/'+d.id,{tags:d.tags});
 if(f.id==='delete-event'){await post('delete',{confirm:d.confirm});dialog.close();tab='home';await boot();return;}
 if(f.id==='add-source'){const r=await post('sources',d);await refresh(true);sourceInfo(data.sources.find(s=>s.id===r.id),r.key);return;}
 if(f.id==='csv-first'){const file=$('#csv-file').files[0];if(file&&file.size>2e6)throw Error('2 MB sınırı aşıldı.');csvText=file?await file.text():$('#csv-text').value;const r=await post('csv-preview',{text:csvText});
 const fields=Object.entries({external_id:'Sabit kişi kimliği',name:'Ad soyad',ticket:'Bilet / QR',tags:'Etiketler'}).map(([k,t])=>field(t,'<select name="'+k+'" '+(['name','external_id'].includes(k)?'required':'')+'>'+options([['','Sütun seç'],...r.headers.map(h=>[h,h])],r.auto[k])+'</select>')).join('');
 modal('CSV sütunlarını eşleştir',form('csv-last',inp('source','type="hidden" value="'+esc(d.source)+'"')+'<p class="help">'+r.total+' satır bulundu. İlk kayıt: '+esc(r.rows[0].join(' · '))+'</p>'+fields,'Aktarımı tamamla'));return;}
 if(f.id==='csv-last'){const {source,...mapping}=d;const r=await post('csv-import',{text:csvText,source,mapping});csvText='';toast(r.new+' yeni kayıt, '+r.matched+' eşleşme.');}
 dialog.close();await refresh(true);
 }finally{send.disabled=false;}
});
listen('change',async e=>{const el=e.target,v=el.value;
 if(el.id==='eventsel'){if(v==='+'){el.value=code;await handle('new',el);}else{tab='home';filters={s:'',tag:'',q:''};await boot(v);}}
 if(el.id==='base'){base=v;save('base',v);render();}
 if(el.id==='mode')$('#arg').innerHTML=v==='exact'?'':field(v==='query'?'Parametre adı':'Kaldırılacak önek',inp('arg','required maxlength="100"'));
 if(el.id==='entry-qr'){const value=await qrFile(el.files[0]);if(value)$('#external-ticket').value=value;}
 if(el.id==='status-filter'||el.id==='tag-filter'){filters[el.id==='tag-filter'?'tag':'s']=v;page=0;table();}
});
listen('input',e=>{if(e.target.id==='search'){filters.q=e.target.value;page=0;table();}});
boot().catch(e=>{$('#main').innerHTML=empty(e.message)+btn('Yeniden dene','retry');});
setInterval(async()=>{if(polling||dialog.open||document.hidden||['INPUT','SELECT','TEXTAREA'].includes(document.activeElement.tagName))return;polling=true;try{await refresh();}catch{$('#net').textContent='Bağlantı kesildi';}finally{polling=false;}},5000);
