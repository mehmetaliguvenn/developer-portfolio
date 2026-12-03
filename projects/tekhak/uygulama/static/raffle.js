'use strict';

function positionList(rows, quota, kind) {
 const title=kind==='main'?'Asil kazananlar':'Yedek sırası';
 const items=rows.map(row=>{
  const state=row.kind==='reserve'&&row.status==='waiting'?'promoted':row.status||'reserve';
  return `<li class="rank-entry">
   <span class="rank-number">${row.group_rank||row.n}</span>
   <b>${esc(row.name)}</b>
   ${pill(state)}
  </li>`;
 }).join('');
 return `<div class="rank-column"><h4>${title} <span>${quota}</span></h4>
 ${items?`<ol class="rank-list" ${rows.length>8?`tabindex="0" aria-label="${title}"`:''}>${items}</ol>`
  :`<p class="rank-empty">${quota?'Sonuç bekleniyor.':'Yedek ayrılmadı.'}</p>`}</div>`;
}

function resultGroups(event, results) {
 const groups=event.prize_groups?.length?event.prize_groups:[{
  position:null,label:'Çekiliş listesi',quantity:event.mains,reserves:event.reserves
 }];
 return groups.map(group=>{
  const rows=results.ranks.filter(row=>group.position===null||row.group===group.position);
  return `<section class="card prize-result">
   <h3>${esc(group.label)}</h3>
   <div class="rank-columns">
    ${positionList(rows.filter(row=>row.kind==='main'),group.quantity,'main')}
    ${positionList(rows.filter(row=>row.kind==='reserve'),group.reserves??group.quantity,'reserve')}
   </div>
  </section>`;
 }).join('');
}

function raffleBoard(event, results, index, showWheel) {
 const winners=results.ranks.filter(row=>row.kind==='main');
 const selected=winners[index];
 const wheel=showWheel?`<section class="card raffle-wheel-card">
  <div class="section"><h2>Çekiliş çarkı</h2><span class="pool-count">${results.pool.length} uygun kişi</span></div>
  <div class="wheel-disc">
   <canvas id="raffle-wheel" width="640" height="640" role="img"
    aria-label="${results.pool.length} uygun katılımcının eşit dilimlere ayrıldığı çekiliş çarkı"></canvas>
   <span class="wheel-pointer" aria-hidden="true"></span>
   <span class="wheel-hub" aria-hidden="true"><img src="/static/mark.svg" alt=""></span>
  </div>
  <div class="wheel-result" aria-live="polite"><small id="wheel-caption">${selected?`${selected.group_rank||selected.n}. asil`:'Çekiliş havuzu'}</small>
  <b id="wheel-winner">${selected?esc(selected.name):results.pool.length?'Çekilişe hazır':'Katılımcı bekleniyor'}</b>
  <span id="wheel-prize">${selected?esc(selected.prize_label||selected.label||''):''}</span></div>
  ${selected?`<div class="actions wheel-actions">${btn('Dönüşü tekrar göster','replay-wheel','','small')}
   ${winners.length>1?btn('Sonraki asili göster','next-winner','','small'):''}</div>`:''}
 </section>`:'';
 return `<div class="raffle-board ${showWheel?'':'list-only'}">${wheel}
  <div class="raffle-ranks">${resultGroups(event,results)}</div>
 </div>`;
}

function wheelLabel(name) {
 const words=name.split(/\s+/);
 return words.length>1?`${words[0]} ${words.at(-1)[0]}.`:name;
}

function paintWheel(canvas, pool) {
 const ctx=canvas.getContext('2d');
 const radius=304, center=320;
 const colors=['#2455c3','#15785d','#966000','#ab3c44','#6652aa','#28718d','#395899','#277548'];
 const slices=pool.length||12, step=2*Math.PI/slices;
 for(let i=0;i<slices;i++){
  const angle=-Math.PI/2+i*step;
  ctx.beginPath();
  ctx.moveTo(center,center);
  ctx.arc(center,center,radius,angle-step/2,angle+step/2);
  ctx.closePath();
  ctx.fillStyle=pool.length?colors[i%colors.length]:i%2?'#dbe5fc':'#ebf1ff';
  ctx.fill();
  ctx.strokeStyle='#fff';
  ctx.lineWidth=slices>90?1:2.5;
  ctx.stroke();
  if(!pool.length||slices>36)continue;
  ctx.save();
  ctx.translate(center+Math.cos(angle)*196,center+Math.sin(angle)*196);
  if(slices>3)ctx.rotate(Math.cos(angle)<-0.01?angle+Math.PI:angle);
  ctx.fillStyle='#fff';
  ctx.font=`700 ${slices>18?18:23}px Inter, sans-serif`;
  ctx.textAlign='center';
  ctx.textBaseline='middle';
  ctx.fillText(slices>24?String(i+1):wheelLabel(pool[i].name),0,0,158);
  ctx.restore();
 }
}

function mountDrawWheel(results, index, animate=false) {
 const canvas=$('#raffle-wheel');
 if(!canvas)return;
 if(!canvas.dataset.painted){
  paintWheel(canvas,results.pool);
  canvas.dataset.painted='true';
 }
 const selected=results.ranks.filter(row=>row.kind==='main')[index];
 const slice=results.pool.findIndex(person=>person.id===selected?.person_id);
 if(slice<0)return;
 const landing=(360-slice*360/results.pool.length)%360;
 const stand=`rotate(${landing}deg)`;
 canvas.getAnimations().forEach(animation=>animation.cancel());
 canvas.style.transform=stand;
 const caption=$('#wheel-caption'), winner=$('#wheel-winner'), prize=$('#wheel-prize');
 function showWinner(){
  caption.textContent=`${selected.group_rank||selected.n}. asil`;
  winner.textContent=selected.name;
  prize.textContent=selected.prize_label||selected.label||'';
 }
 if(!animate||matchMedia('(prefers-reduced-motion: reduce)').matches){
  showWinner();
  return;
 }
 caption.textContent='Sonuç açıklanıyor';
 winner.textContent='Çark dönüyor…';
 prize.textContent='';
 const motion=canvas.animate([{transform:'rotate(0deg)'},{transform:`rotate(${1800+landing}deg)`}],
  {duration:3300,easing:'cubic-bezier(.12,.68,.15,1)'});
 motion.onfinish=showWinner;
}
