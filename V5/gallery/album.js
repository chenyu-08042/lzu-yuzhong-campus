'use strict';
const el=k=>document.getElementById(k),symbols=['summer','autumn','winter','spring'];
const season=['夏','秋','冬','春'],names=['盛夏','金秋','雪冬','春日'];
const icon=id=>'<svg class="icon" aria-hidden="true"><use href="#i-'+id+'"/></svg>';
const group=Array.from({length:Math.max(...VIEWS.map(v=>v.group))+1},(_,j)=>VIEWS.filter(x=>x.group===j));
const page=[0,4],two=[1,2],picker=[el('sideA'),el('sideB')];
let tab=0,big=false,before=null;
function find(id,weather){return group[id].find(x=>x.season_id===weather)||group[id][0];}
function link(node,record){
  if(node.dataset.ref!==record.id){node.src=record.src;node.dataset.ref=record.id;}
  node.alt=record.name+'，'+names[record.season_id];
}
function blend(){
  const pct=+el('divider').value/10;
  el('viewer').style.setProperty('--scale',pct+'%');
  el('divider').setAttribute('aria-valuetext','左图 '+pct.toFixed(1)+'%，右图 '+(100-pct).toFixed(1)+'%');
  const slim=el('viewer').clientWidth<570;
  el('leftTag').hidden=pct<(slim?24:13);
  el('rightTag').hidden=!!(!tab&&pct>(slim?76:87));
}
function split(value){el('divider').value=value;blend();}
function compass(v){
  const angle=Math.atan2(v.target[0]-v.eye[0],v.target[1]-v.eye[1]);
  return ['正北','东北','正东','东南','正南','西南','正西','西北'][(8+Math.round(angle*4/Math.PI))%8];
}
function paint(){
  const n=page[tab],a=find(n,two[0]),b=find(n,two[1]);
  const tag=i=>icon(symbols[i])+names[i];
  document.body.classList.toggle('detail',!!tab);
  el('facts').hidden=!tab;el('heading').textContent=compass(b);
  el('fov').textContent=(+b.fov.toFixed(1))+'°';el('month').textContent=names[b.season_id];
  el('count').textContent=String(n+1-tab*4).padStart(2,'0')+' / '+String(tab?group.length-4:4).padStart(2,'0');
  el('name').textContent=el('wideTitle').textContent=b.name;
  el('note').textContent=b.caption;
  el('leftTag').innerHTML=tag(a.season_id);el('rightTag').innerHTML=tag(b.season_id);
  el('pairs').setAttribute('aria-pressed',String(!tab));el('single').setAttribute('aria-pressed',String(!!tab));
  picker.forEach((side,i)=>side.querySelectorAll('button').forEach(btn=>btn.setAttribute('aria-pressed',String(two[i]===Number(btn.dataset.month)))));
  for(const btn of el('stops').children)btn.setAttribute('aria-pressed',String(+btn.dataset.view===n));
  link(el('left'),a);link(el('right'),b);blend();
  const list=el('stops'),here=list.querySelector('[aria-pressed=true]');
  if(!big&&here){
    const rect=here.getBoundingClientRect(),edge=list.getBoundingClientRect();
    if(rect.top<edge.top||rect.bottom>edge.bottom)list.scrollTop+=rect.top-edge.top-(edge.height-rect.height)*.5;
    if(rect.left<edge.left||rect.right>edge.right)list.scrollLeft+=rect.left-edge.left-(edge.width-rect.width)*.5;
  }
}
function pick(which,id){
  if(id===two[1-which])two.reverse();else two[which]=id;
  if(+el('divider').value<50||+el('divider').value>950)split(500);
  paint();
}
for(const [idx,box] of picker.entries())for(const v of [3,0,1,2]){
  const b=document.createElement('button');b.dataset.month=v;
  b.setAttribute('aria-label',(idx?'右图':'左图')+names[v]);
  b.innerHTML=icon(symbols[v])+season[v];
  b.onclick=()=>pick(idx,v);box.append(b);
}
function turn(mode){
  tab=mode;el('stops').replaceChildren();
  const ids=mode?group.map((_,i)=>i).slice(4):[0,1,2,3];
  for(const j of ids){
    const b=document.createElement('button'),image=document.createElement('img'),text=document.createElement('span');
    const q=find(j,[1,0,3,2][j]);
    image.src=q.thumb;image.alt='';b.dataset.view=j;text.textContent=q.name;
    b.append(image,text);b.onclick=()=>{page[mode]=j;paint();};
    el('stops').append(b);
  }
  paint();
}
function step(direction){
  const first=tab?4:0,count=tab?group.length-4:4;
  page[tab]=first+(page[tab]-first+direction+count)%count;
  if(big)setZoom(1);
  paint();
}
function expand(state=!big){
  if(state===big)return;
  if(state)before=document.activeElement;
  big=state;
  document.body.classList.toggle('wide',state);
  el('expand').innerHTML=icon(state?'shrink':'expand');
  setZoom(state&&innerWidth/innerHeight<.87?1.75:1);
  const label=state?'恢复画册':'放大画面';
  el('expand').title=label+' · F';el('expand').setAttribute('aria-label',label);
  for(const n of document.querySelectorAll('header,aside,#control,footer'))n.inert=state;
  (state?el('expand'):before?.focus?before:el('expand')).focus({preventScroll:true});blend();
}
el('pairs').onclick=()=>turn(0);el('single').onclick=()=>turn(1);
el('divider').oninput=blend;el('divider').ondblclick=()=>split(500);
el('flip').onclick=()=>{two.reverse();paint();};
el('expand').onclick=()=>expand();el('about').onclick=()=>el('info').showModal();
el('next').onclick=el('wideNext').onclick=()=>step(1);
el('prev').onclick=el('wideBack').onclick=()=>step(-1);
el('info').addEventListener('click',e=>{
  if(e.target!==el('info'))return;
  const b=e.target.getBoundingClientRect();
  if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)el('info').close();
});
document.addEventListener('keydown',e=>{
  if(e.ctrlKey||e.altKey||e.metaKey||el('info').open||e.isComposing)return;
  if(e.key==='Escape'&&big){expand(false);return;}
  if(e.code==='KeyF'&&!e.repeat){expand();return;}
  if(e.code==='KeyS'&&!tab&&!e.repeat){el('flip').click();return;}
  if((e.key==='ArrowLeft'||e.key==='ArrowRight')&&e.target!==el('divider')){
    e.preventDefault();step(e.key==='ArrowLeft'?-1:1);
  }
});


const viewer=el('viewer'),contacts=new Map();
let z=1,dx=0,dy=0,startDist=0,action='none';
const bound=(x,a,b)=>Math.min(b,Math.max(a,x));
function position(){
  if(!big)return;
  viewer.style.setProperty('--zoom',z);
  const h=matchMedia('(max-height:520px) and (orientation:landscape)').matches?innerHeight:innerHeight-92;
  const w=Math.min(innerWidth,h*16/9),iw=w*z,ih=iw*9/16;
  const xmax=Math.max(0,(iw-viewer.clientWidth)/2),ymax=Math.max(0,(ih-viewer.clientHeight)/2);
  dx=bound(dx,-xmax,xmax);dy=bound(dy,-ymax,ymax);
  for(const [key,value] of Object.entries({iw,ih,dx,dy}))viewer.style.setProperty('--'+key,value+'px');
  viewer.classList.toggle('grab',z>1);
  el('out').disabled=z<=1;el('in').disabled=z>=5;
  el('reset').textContent=(+z.toFixed(1))+'×';
  blend();
}
function setZoom(value,focus=null){
  const old=z;z=bound(value,1,5);
  if(z===1){dx=dy=0;}
  else if(focus){
    const rect=viewer.getBoundingClientRect(),ratio=z/old;
    dx=ratio*dx+(1-ratio)*(focus[0]-rect.left-rect.width/2);
    dy=ratio*dy+(1-ratio)*(focus[1]-rect.top-rect.height/2);
  }
  position();
}
function gap(){
  if(contacts.size!==2)return 0;
  const [a,b]=Array.from(contacts.values());
  return Math.hypot(a.x-b.x,a.y-b.y);
}
viewer.addEventListener('pointerdown',e=>{
  if(!big||e.target.closest('button')||e.button!==0)return;
  e.preventDefault();viewer.setPointerCapture(e.pointerId);
  const r=viewer.getBoundingClientRect(),x=e.clientX-r.left;
  contacts.set(e.pointerId,{x:e.clientX,y:e.clientY});
  const over=Math.abs(x-r.width*Number(el('divider').value)/1000)<32;
  if(contacts.size===2){startDist=gap();action='pinch';return;}
  action=!tab&&(over||z<1.004)?'divider':'pan';
  if(action==='divider')split(Math.round(x/r.width*1000));
});
viewer.addEventListener('pointermove',e=>{
  const p=contacts.get(e.pointerId);
  if(!big||!p)return;
  const x=e.clientX-p.x,y=e.clientY-p.y;p.x=e.clientX;p.y=e.clientY;
  if(action==='pinch'&&contacts.size===2){
    const d=gap(),both=Array.from(contacts.values());
    if(startDist>2)setZoom(z*d/startDist,[(both[0].x+both[1].x)/2,(both[0].y+both[1].y)/2]);
    startDist=d;
  }else if(action==='divider'){
    const r=viewer.getBoundingClientRect();
    split(bound(Math.round((e.clientX-r.left)/r.width*1000),0,1000));
  }else if(action==='pan'){dx+=x;dy+=y;position();}
});
function finishDrag(e){
  contacts.delete(e.pointerId);startDist=0;
  if(!contacts.size)action='none';else if(action==='pinch')action='pan';
}
for(const event of ['pointerup','pointercancel','lostpointercapture'])viewer.addEventListener(event,finishDrag);
viewer.addEventListener('wheel',e=>{
  if(!big)return;
  e.preventDefault();setZoom(z*Math.exp(-bound(e.deltaY*(e.deltaMode?.06:.0019),-.73,.73)),[e.clientX,e.clientY]);
},{passive:false});
el('out').onclick=()=>setZoom(z/1.33);el('in').onclick=()=>setZoom(z*1.33);
el('reset').onclick=()=>setZoom(1);
window.addEventListener('resize',()=>{position();blend();});
turn(0);
