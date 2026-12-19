'use strict';
const rows=/*@DATA@*/;
const el=id=>document.getElementById(id), image=el('image'), rule=el('rule'), mat=el('mat'), stops=el('stops'), area=el('area');
const list=Array.from(new Set(rows.map(r=>r.area)));
for(const v of list)area.add(new Option(v,v));
let picks=rows,current=rows[0],ratio=.49,mode='split',z=1,dx=0,dy=0,large=false;
const buttons=new Map(),pointers=new Map();
function make(tag,label,parent){
  const part=document.createElement(tag);
  if(label)part.textContent=label;
  parent.append(part);
  return part;
}
for(const r of rows){
  const btn=make('button','',stops),img=make('img','',btn),name=make('span','',btn);
  btn.dataset.id=r.id;
  img.alt='';img.src=r.thumb;
  make('small',r.id+'    /    '+r.area,name);
  name.append(r.subject);
  btn.title=r.subject+'　·　'+r.sub;
  btn.onclick=()=>choose(r);
  buttons.set(r,btn);
}
function reveal(){
  const button=buttons.get(current);
  if(!button || large)return;
  const b=button.getBoundingClientRect(),s=stops.getBoundingClientRect();
  if(b.top<s.top || b.bottom>s.bottom)stops.scrollTop+=b.top-s.top-(s.height-b.height)*.48;
  if(b.left<s.left||b.right>s.right)stops.scrollLeft+=b.left-s.left-(s.width-b.width)*.48;
}
function choose(row,writeHash=true){
  if(!picks.includes(row))filter('',false);
  current=row;
  el('serial').textContent=row.id;
  el('subject').textContent=row.subject;
  el('sub').textContent=`${row.sub}　·　${row.season}`;
  el('count').textContent=`${String(picks.indexOf(row)+1).padStart(2,'0')} / ${String(picks.length).padStart(2,'0')}`;
  el('caption').textContent=row.caption;
  el('details').textContent=`相机位置　东 ${row.pose[0]} m　北 ${row.pose[1]} m　上 ${row.pose[2]} m　·　水平视角 ${row.pose[6]}°`;
  document.title=row.subject+' · 萃英山下同机位对照';
  for(const [r,b] of buttons)b.setAttribute('aria-current',r===row);
  for(const [id,key] of [['four','V4'],['five','V5']]){
    const im=el(id);
    im.src=row[key];im.alt=key+'　'+row.subject;
  }
  reset();
  if(writeHash && location.hash!=='#'+row.id){
    try{history.replaceState(null,'','#'+row.id)}catch{}
  }
  reveal();
}
function turn(delta){choose(picks[(picks.indexOf(current)+delta+picks.length)%picks.length])}
function filter(value,select=true){
  area.value=value;
  picks=rows.filter(r=>!value||r.area===value);
  for(const [r,b] of buttons)b.hidden=!picks.includes(r);
  if(select)choose(picks.includes(current)?current:picks[0]);
}
function cut(x){
  ratio=Math.max(0,Math.min(1,x));
  image.style.setProperty('--ratio',ratio*100+'%');
  rule.setAttribute('aria-valuenow',Math.round(ratio*100));
  el('layer4').querySelector('.label').hidden=mode==='split'&&ratio<.12;
  el('layer5').querySelector('.label').hidden=mode==='split'&&ratio>.88;
}
function compare(key){
  mode=key;image.dataset.mode=key;
  for(const b of el('modes').children)b.setAttribute('aria-pressed',b.dataset.mode===key);
  rule.hidden=mode!=='split';
  if(mode==='split'&&(ratio<.04||ratio>.96))cut(.5);
  else cut(ratio);
  fit();
}
function size(){
  const box=el('layer4').getBoundingClientRect();
  return [box.width,box.height];
}
function apply(){
  const [w,h]=size(),mx=w*(z-1)*.5,my=h*(z-1)*.5;
  dx=Math.max(-mx,Math.min(mx,dx));
  dy=Math.max(-my,Math.min(my,dy));
  image.style.setProperty('--scale',z);
  image.style.setProperty('--dx',dx+'px');
  image.style.setProperty('--dy',dy+'px');
  image.classList.toggle('zoomed',z>1);
  el('scale').textContent=Math.round(z*100)+'%';
  el('minus').disabled=z<=1;
  el('plus').disabled=z>=5;
}
function reset(){z=1;dx=dy=0;apply()}
function anchor(x,y){
  let b=el('layer4').getBoundingClientRect();
  if(mode==='side' && (x>b.right||y>b.bottom))b=el('layer5').getBoundingClientRect();
  return [x-b.left-b.width/2,y-b.top-b.height/2];
}
function zoom(f,x=0,y=0){
  const prev=z;
  z=Math.max(1,Math.min(5,z*f));
  dx=x+(dx-x)*z/prev;dy=y+(dy-y)*z/prev;
  apply();
}
function fit(){
  const ar=mode==='side'?(matchMedia('(max-width:620px)').matches?8/9:32/9):16/9;
  image.style.width=large?Math.min(mat.clientWidth,mat.clientHeight*ar)+'px':'100%';
  apply();
}
function focusView(value){
  large=value;
  document.body.classList.toggle('wide',value);
  const name=value?'退出专注查看':'专注查看';
  el('expand').setAttribute('aria-label',name);
  el('expand').title=name+'  F';
  el('expand').querySelector('use').setAttribute('href',value?'#i-shrink':'#i-expand');
  fit();reveal();
}
area.onchange=()=>filter(area.value);
el('prev').onclick=()=>turn(-1);
el('next').onclick=()=>turn(1);
el('plus').onclick=()=>zoom(1.4);
el('minus').onclick=()=>zoom(1/1.4);
el('scale').onclick=reset;
el('expand').onclick=()=>focusView(!large);
el('method').onclick=()=>el('info').showModal();
el('close').onclick=()=>el('info').close();
for(const b of el('modes').children)b.onclick=()=>compare(b.dataset.mode);
let drag=null,tap=null;
function slide(x){
  const box=image.getBoundingClientRect();
  cut((x-box.left)/box.width);
}
function pinch(){
  const [a,b]=[...pointers.values()];
  return {x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.max(1,Math.hypot(a.x-b.x,a.y-b.y))};
}
image.onpointerdown=e=>{
  if(e.button!==0||pointers.size>=2)return;
  image.setPointerCapture(e.pointerId);
  const x=e.clientX,y=e.clientY;
  pointers.set(e.pointerId,{x,y});
  if(pointers.size===2){drag={op:'pinch',...pinch()};tap=null;return}
  const slideMode=mode==='split'&&(z===1||rule.contains(e.target));
  drag={op:slideMode?'cut':'pan',x,y,dx,dy,time:performance.now()};
  if(slideMode)slide(x);
  else if(z>1)image.classList.add('pan');
};
image.onpointermove=e=>{
  if(!pointers.has(e.pointerId)||!drag)return;
  const x=e.clientX,y=e.clientY;
  pointers.set(e.pointerId,{x,y});
  if(pointers.size===2){
    const p=pinch();
    zoom(p.d/drag.d,...anchor(drag.x,drag.y));
    dx+=p.x-drag.x;dy+=p.y-drag.y;
    drag={op:'pinch',...p};apply();
  }else if(drag.op==='cut')slide(x);
  else if(drag.op==='pan'){dx=drag.dx+x-drag.x;dy=drag.dy+y-drag.y;apply()}
};
function release(e){
  if(!pointers.delete(e.pointerId))return;
  const now=performance.now(),x=e.clientX,y=e.clientY;
  if(e.type==='pointerup'&&drag&&now-drag.time<350&&Math.hypot(x-drag.x,y-drag.y)<8){
    if(tap&&now-tap.time<325&&Math.hypot(x-tap.x,y-tap.y)<20){
      if(z>1)reset();else zoom(2.2,...anchor(x,y));
      tap=null;
    }else tap={time:now,x,y};
  }else tap=null;
  if(!pointers.size){
    image.classList.remove('pan');drag=null;
  }else drag={op:'pan',...[...pointers.values()][0],dx,dy};
}
image.onpointerup=image.onpointercancel=image.onlostpointercapture=release;
image.addEventListener('wheel',e=>{
  if(!large&&!e.ctrlKey&&z===1)return;
  e.preventDefault();
  zoom(Math.exp(-Math.max(-180,Math.min(180,e.deltaY))*.0025),...anchor(e.clientX,e.clientY));
},{passive:false});
window.addEventListener('keydown',e=>{
  if(e.metaKey||e.altKey||e.ctrlKey||el('info').open||e.target.tagName==='SELECT')return;
  const k=e.key.toLowerCase();
  if(e.target===rule&&['arrowleft','arrowright','home','end'].includes(k)){
    cut(k==='home'?0:k==='end'?1:ratio+(k==='arrowleft'?-.04:.04));
  }else if(k==='arrowleft')turn(-1);
  else if(k==='arrowright')turn(1);
  else if(k==='4')compare('old');
  else if(k==='5')compare('new');
  else if(k==='s')compare('split');
  else if(k==='d')compare('side');
  else if(k==='f')focusView(!large);
  else if(k==='escape'&&large)focusView(false);
  else if(k==='+'||k==='=')zoom(1.4);
  else if(k==='-')zoom(1/1.4);
  else if(k==='0')reset();
  else return;
  e.preventDefault();
});
function readHash(){choose(rows.find(r=>r.id===location.hash.slice(1))||rows[0],false)}
window.addEventListener('hashchange',readHash);
window.addEventListener('resize',()=>{fit();reveal()});
new ResizeObserver(fit).observe(mat);
compare('split');readHash();
