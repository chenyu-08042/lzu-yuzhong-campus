'use strict';
const TRAILS=/*@DATA@*/;
const $=id=>document.getElementById(id), {routes,pins,bounds,color}=TRAILS;
const fields=$('choose'),slider=$('cursor'),map=$('map'),plot=$('section'),layers={};
const num=(x,n=1)=>x.toFixed(n),sign=(x,n=1)=>(x>=.5*10**(-n)?'+':'')+num(Math.abs(x)<.5*10**(-n)?0:x,n);
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const dim='#4d655c',ink='#113d34',gold='#a3501c',copper='#b15121';
const family='"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif';
const kinds=['跨区步行','主干道','楼前入口','步行分段'];
let route,active,index=0,canvasMode='shade',playing=false,prevTime,percent=0;
let center=[0,0],scale=1,drag=null,plotBounds,planImage,planId;
const sectionOf=r=>r?.plan&&TRAILS.plans[r.plan];
function twinOf(r){
  return r.kind==='楼前入口'&&routes.find(a=>a!==r&&a.kind===r.kind&&a.plan===r.plan);
}
function setPlate(r){
  const key=r.plan;
  $('plan').hidden=!key;
  if(key&&key!==planId){
    const active=planImage=new Image();
    planId=key;
    active.onload=()=>{if(active===planImage&&route.plan===key){$('planPrint').disabled=false;drawMap();}};
    $('planPrint').disabled=true;
    active.src=sectionOf(r).image;
  }
  layer(key?'plan':(canvasMode==='plan'?'shade':canvasMode),false);
}
const buttons=new Map();
function button(label,action,parent){
  const b=document.createElement('button');b.textContent=label;b.onclick=action;parent.append(b);return b;
}
for(const k of kinds)buttons.set(k,button(k,()=>select(routes.find(r=>r.kind===k)), $('groups')));
function updateOptions(){
  active=routes.filter(r=>r.kind===route.kind);
  fields.replaceChildren(...active.map(r=>new Option(r.name,r.id)));
  fields.value=route.id;
  $('kind').textContent=route.kind;
  $('index').textContent=(active.indexOf(route)+1)+' / '+active.length;
  for(const [k,b] of buttons)b.setAttribute('aria-pressed',route.kind===k);
}
function setMetric(id,value){
  $(id).textContent=value;
  const u=document.createElement('small');u.textContent=' m';$(id).append(u);
}
function select(r,write=true){
  pause();route=r;updateOptions();setPlate(r);
  document.title=r.name+' · 地形与步行剖面';
  if(write)try{history.replaceState(null,'','#'+r.id)}catch{}
  setMetric('len',num(r.length,r.length>=100?1:2));
  setMetric('gain',sign(r.change,2));
  $('note').textContent=r.desc;
  $('cross').hidden=!r.width;
  if(r.width)$('width').textContent='路宽 '+num(r.width)+' m';
  slider.max=r.samples.length-1;
  $('stations').replaceChildren();
  const stops=r.marks.length?r.marks:[[0,'起点'],[.25,'¼'],[.5,'中点'],[.75,'¾'],[1,'终点']];
  for(const [u,title] of stops){
    const k=Math.round(u*(r.samples.length-1));
    const b=button(title,()=>{pause();seek(k);ensureVisible()},$('stations'));b.dataset.step=k;
    const h=document.createElement('small');h.textContent=sign(r.samples[k][2])+' m';b.append(h);
  }
  const twins=r.kind==='楼前入口'?routes.filter(x=>x.kind===r.kind&&x.name.split(' · ')[0]===r.name.split(' · ')[0]):[];
  $('entries').hidden=twins.length<2;$('twins').replaceChildren();
  for(const t of twins){
    const btn=button(t.name.split(' · ')[1]+'  '+num(t.length)+' m',()=>select(t),$('twins'));
    btn.setAttribute('aria-pressed',t===r);
  }
  $('missing').textContent=!r.samples.some(q=>q[3]!=null)?'这条路线在 V4 中缺少可通行的对照段。':r.samples.some(q=>q[3]==null)?'虚线留白处在 V4 中不可通行、离障碍物过近或超出范围。':'两版使用同一平面坐标，沿 V5 路线采样。';
  fit();
  seek(r.marks.length>2?Math.round(r.marks[Math.floor(r.marks.length/2)][0]*(r.samples.length-1)):Math.round((r.samples.length-1)*.5));
}
const embeddedPath=/\/previews\//i.test(location.pathname)||
  location.pathname.endsWith(encodeURI('/02 校景画册与导览/地形与步行剖面.html'));
const walkFile=(embeddedPath?'../':'./')+'榆中漫游.html';
$('standPath').textContent=embeddedPath?'在新窗口里选方向，按空格启停。':'单独下载时请把「榆中漫游.html」放在本页旁边。';
function seek(k){
  index=clamp(Math.round(k),0,route.samples.length-1);
  slider.value=index;const a=route.samples,[x,y,h,old]=a[index],stride=route.length/(a.length-1);
  const dist=index*stride,u0=index/(a.length-1);
  $('stand').setAttribute('href',walkFile+'#trail='+route.id+','+dist.toFixed(3));
  const [,key]=route.plates.reduce((p,q)=>Math.abs(q[0]-u0)<Math.abs(p[0]-u0)?q:p);
  if($('visual').dataset.key!==String(key)){
    $('visual').dataset.key=key;
    $('plate').src=TRAILS.images[key];
    $('plate').alt=pins[key][0]+'漫游站位渲染';
    $('place').textContent='V5 站位 · '+pins[key][0];
  }
  $('dist').textContent=num(dist,dist>=100?1:2)+' m';
  $('elev').textContent=sign(h,2)+' m';
  $('before').textContent=old==null?'无对照':sign(old,2)+' m';
  $('v4').hidden=$('missing').hidden=!$('compare').checked;
  const radius=Math.max(1,Math.round((route.length>=100?2.5:.5)/stride));
  const u=Math.max(0,index-radius),v=Math.min(a.length-1,index+radius),m=(v-u)*stride;
  $('grade').textContent=sign((a[v][2]-a[u][2])/m*100)+'%';
  $('range').textContent='纵坡（约 '+num(m)+' m）';
  $('enu').textContent='东 '+num(x,2)+' m　北 '+num(y,2)+' m';
  slider.setAttribute('aria-valuetext','距起点 '+num(dist)+' 米，相对东门 '+sign(h,2)+' 米');
  for(const b of $('stations').children)b.setAttribute('aria-pressed',Number(b.dataset.step)===index);
  drawMap();drawPlot();
  if(route.width)drawCross();
}
function change(d){select(active[(active.length+active.indexOf(route)+d)%active.length])}
function layer(key,paint=true){
  canvasMode=key;
  for(const k of ['shade','guide','plan'])$(k).setAttribute('aria-pressed',k===key);
  $('palette').hidden=key!=='shade';
  $('planPrint').hidden=key!=='plan';
  if(paint){fit();drawMap();}
}
function canvas(el){
  const w=el.clientWidth,h=el.clientHeight,p=Math.min(3,Math.max(1,window.devicePixelRatio||1));
  if(el.width!==Math.round(w*p)||el.height!==Math.round(h*p)){
    el.width=Math.round(w*p);el.height=Math.round(h*p);
  }
  const c=el.getContext('2d');
  c.setTransform(p,0,0,p,0,0);c.clearRect(0,0,w,h);
  c.lineJoin='round';c.lineCap='round';c.font='12px '+family;c.textBaseline='middle';return [c,w,h];
}
function line(c,points,col,width=1,dash=[]){
  c.beginPath();let add=false;
  for(const pt of points){
    if(pt===null){add=false;continue}
    if(!add)c.moveTo(...pt);else c.lineTo(...pt);
    add=true;
  }
  c.setLineDash(dash);c.strokeStyle=col;c.lineWidth=width;c.stroke();c.setLineDash([]);
}
function dot(c,x,y,r,fill,border='#fff',width=2){
  c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fillStyle=fill;c.fill();c.lineWidth=width;c.strokeStyle=border;c.stroke();
}
function label(c,x,y,name,size=12,align='center',fg=ink,halo='#fffdf1ed'){
  c.font='550 '+size+'px '+family;c.textAlign=align;c.strokeStyle=halo;c.lineWidth=3.4;
  if(halo)c.strokeText(name,x,y);
  c.fillStyle=fg;c.fillText(name,x,y);
}
function fit(){
  const other=canvasMode==='plan'&&map.clientWidth>=500&&twinOf(route);
  const a=other?route.samples.concat(other.samples):route.samples,xx=a.map(p=>p[0]),yy=a.map(p=>p[1]);
  const west=Math.min(...xx),east=Math.max(...xx),north=Math.max(...yy),south=Math.min(...yy);
  center=[(west+east)/2,(north+south)/2];
  scale=clamp(Math.min((map.clientWidth-Math.min(146,map.clientWidth*.42))/Math.max(1,east-west),(map.clientHeight-112)/Math.max(1,north-south)),.065,canvasMode==='plan'?21:6.7);
}
function onMap(pt){
  return [(pt[0]-center[0])*scale+map.clientWidth*.5,(center[1]-pt[1])*scale+map.clientHeight*.5];
}
function drawMap(){
  if(!route)return;
  const [c,w,h]=canvas(map);
  const [west,south,east,north]=bounds;
  const plate=canvasMode==='plan'&&sectionOf(route);
  const img=layers[plate?'shade':canvasMode];
  c.fillStyle='#e0e7da';c.fillRect(0,0,w,h);
  if(img?.naturalWidth){
    const [left,top]=onMap([west,north]);
    c.drawImage(img,left,top,(east-west)*scale,(north-south)*scale);
  }
  if(plate&&planImage?.naturalWidth){
    const [a,b,d,e]=plate.bounds,[x,y]=onMap([a,e]);
    c.drawImage(planImage,x,y,(d-a)*scale,(e-b)*scale);
    const twin=twinOf(route);
    if(twin){
      const alt=twin.samples.map(onMap);
      line(c,alt,'#fffff0aa',4.2);
      line(c,alt,'#426c67c9',2.15,[5,4]);
    }
  }
  const pts=route.samples.map(onMap);
  line(c,pts,'#fffdf2',plate?5.6:7);
  line(c,pts,ink,plate?3.1:3.8);
  line(c,pts.slice(0,index+1),copper,plate?3.1:3.8);
  const marks=route.marks.length?route.marks:[[0,'起点'],[1,'终点']];
  const blocked=[[0,0,plate?190:136,56],[w-55,0,w,h],[w-122,h-50,w,h],[0,h-51,150,h],[w/2-172,h-51,w/2+172,h]];
  const valid=(x,y,a,b)=>x>2&&a<w-2&&y>2&&b<h-2&&!blocked.some(([l,t,r,q])=>x<r&&a>l&&y<q&&b>t);
  function tag(name,x,y,priority){
    const size=priority?13:11;
    c.font='550 '+size+'px '+family;
    const width=c.measureText(name).width+10;
    const candidates=priority?[[0,-21],[0,21],[-width*.46,-21],[width*.46,-21],[-width*.46,21],[width*.46,21],[0,-42],[0,42]]:[[0,0],[0,14],[0,-14]];
    for(const [dx,dy] of candidates){
      const l=x+dx-width/2,t=y+dy-11;
      if(!valid(l,t,l+width,t+22))continue;
      blocked.push([l-5,t-3,l+width+5,t+25]);
      if(priority)line(c,[[x,y],[x+dx,y+dy]],'#305344b3',1);
      label(c,x+dx,y+dy,name,size,'center',priority?ink:'#465941e8',priority?'#fffefaef':'#fffef2cc');
      return;
    }
  }
  for(const [u,text] of marks){
    const [x,y]=pts[Math.round(u*(pts.length-1))];
    tag(plate&&route.kind==='楼前入口'?(u?'平台':'路旁'):text,x,y,true);dot(c,x,y,3.7,'#fff',ink,1.6);
  }
  const [x,y]=pts[index];blocked.push([x-10,y-10,x+10,y+10]);
  for(const [text,e,n] of pins){
    if(marks.some(q=>q[1]===text)||['中轴全景','山城远眺','东门内侧'].includes(text))continue;
    const [u,v]=onMap([e,n]);
    if(u<0||u>w||v<0||v>h)continue;
    if(pts.some((p,i)=>i%8===0&&Math.abs(p[0]-u)<36&&Math.abs(p[1]-v)<19))continue;
    tag(text,u,v,false);
  }
  if(route.width&&scale*route.width>5){
    const p=pts[Math.max(0,index-1)],q=pts[Math.min(pts.length-1,index+1)];
    const v=Math.atan2(q[1]-p[1],q[0]-p[0]);
    const s=.5*route.width*scale,dx=s*Math.sin(v),dy=s*Math.cos(v);
    line(c,[[x-dx,y+dy],[x+dx,y-dy]],'#fffaf3',2.5);
  }
  dot(c,x,y,8.2,'#ffffffb0','#18393270',1);
  dot(c,x,y,5.2,'#d15c25','#fff',2.1);
  const unit=[1,2,5,10,20,50,100,200,500,1000].filter(n=>n*scale<79).at(-1)||1;
  $('scale').querySelector('b').style.width=unit*scale+'px';$('scale').querySelector('span').textContent=unit+' m';
}
function ensureVisible(){
  const [x,y]=onMap(route.samples[index]);
  if(x<28||x>map.clientWidth-52||y<25||y>map.clientHeight-51){
    center=route.samples[index].slice(0,2);drawMap();
  }
}
function zoom(factor,x=map.clientWidth/2,y=map.clientHeight/2){
  const next=clamp(scale*factor,.065,canvasMode==='plan'?44:11);
  center[0]+=(x-map.clientWidth/2)*(1/scale-1/next);
  center[1]-=(y-map.clientHeight/2)*(1/scale-1/next);
  scale=next;drawMap();
}

function drawPlot(){
  const [c,w,h]=canvas(plot);
  const a=route.samples,N=a.length-1,show=$('compare').checked;
  const before=show?a.filter(p=>p[3]!=null).map(p=>p[3]):[];
  const lo=Math.min(route.min,...before),hi=Math.max(route.max,...before);
  const rough=Math.max(.05,(hi-lo)/4.7),p10=10**Math.floor(Math.log10(rough));
  const step=[1,2,2.5,5,10].map(d=>p10*d).find(d=>d>=rough)||10*p10;
  const min=lo-.23*step,max=hi+.26*step;
  const left=step<.1?47:39,right=w-17,base=h-27,top=23;
  const X=i=>left+i/N*(right-left),Y=h=>base-(h-min)/(max-min)*(base-top);
  plotBounds=[left,right];
  for(let x=Math.ceil(min/step)*step;x<max;x+=step){
    const y=Y(x);
    line(c,[[left,y],[right,y]],Math.abs(x)<.0005?'#afbeb0':'#d4dcd1');
    label(c,left-8,y,String(+x.toFixed(2)),11,'right',dim,null);
  }
  const unit=route.length<100?1:0;
  const ticks=w<440?3:w<680?4:6;
  for(let i=0;i<=ticks;i++){
    const x=X(i/ticks*N);
    line(c,[[x,base],[x,base+4]],'#a5b3a6');
    label(c,x,base+14,num(route.length*i/ticks,unit)+(i===ticks?' m':''),11,i===ticks?'right':'center',dim,null);
  }
  const trace=a.map((v,i)=>[X(i),Y(v[2])]);
  const fill=c.createLinearGradient(0,top,0,base);
  fill.addColorStop(0,'#568d7166');fill.addColorStop(1,'#b3c2a31c');
  c.beginPath();c.moveTo(left,base);
  for(const q of trace)c.lineTo(...q);
  c.lineTo(right,base);c.closePath();c.fillStyle=fill;c.fill();
  for(const [t] of route.marks){
    const m=Math.round(t*N);
    line(c,[[X(m),Y(a[m][2])],[X(m),base]],'#2b634688',1,[2,3]);
  }
  line(c,trace,ink,2.4);
  if(show)line(c,a.map((v,i)=>v[3]==null?null:[X(i),Y(v[3])]),gold,1.8,[5,4]);
  const [x,y]=trace[index];
  line(c,[[x,top-1],[x,base]],'#ae5a22ac',1.2);
  if(show&&a[index][3]!=null)dot(c,x,Y(a[index][3]),3.3,'#fff',gold,1.5);
  dot(c,x,y,4.6,copper);
  label(c,clamp(x,left+49,right-51),10,num(index*route.length/N,unit)+' m   /   '+sign(a[index][2],2)+' m',11,'center',ink,'#f6f5ef');
}
function drawCross(){
  const [c,w,h]=canvas($('cut')),row=route.samples[index],middle=row[2];
  const cm=row.slice(4).reverse().map(v=>(v-middle)*100);
  const span=Math.max(2.5,...cm.map(Math.abs)),x=i=>18+(w-36)*i/8,y=t=>h*.48-t/span*h*.24;
  line(c,[[18,y(0)],[w-18,y(0)]],'#9eb4a6',1,[3,3]);
  line(c,cm.map((v,i)=>[x(i),y(v)]),ink,2);
  for(const i of [0,4,8]){
    dot(c,x(i),y(cm[i]),3.5,copper);
    label(c,x(i),y(cm[i])-14,sign(cm[i])+' cm',11,i===4?'center':i===0?'left':'right',dim,'#f6f5ef');
    label(c,x(i),h-10,['左侧','中线','右侧'][i/4],11,'center',ink,null);
  }
  $('crossNote').textContent='朝前看，标注为各点相对路面中线的高差。纵向比例放大。';
}
function pause(){
  playing=false;
  $('animate').lastChild.textContent='沿线查看';
  $('animate').querySelector('use').setAttribute('href','#i-play');
  $('animate').setAttribute('aria-label','沿线查看');
}
function start(){
  if(playing){pause();return}
  playing=true;prevTime=performance.now();percent=index/(route.samples.length-1);
  if(percent>=.999)percent=0;
  $('animate').lastChild.textContent='暂停';
  $('animate').querySelector('use').setAttribute('href','#i-stop');
  $('animate').setAttribute('aria-label','暂停');
  requestAnimationFrame(run);
}
function run(t){
  if(!playing)return;
  const elapsed=t-prevTime;
  if(elapsed>=33){
    percent+=Math.min(120,elapsed)/(11000+Math.min(20000,route.length*15));
    prevTime=t;seek(percent*(route.samples.length-1));ensureVisible();
  }
  if(percent>=1)pause();else requestAnimationFrame(run);
}
// Export an architectural sheet at the original plate's aspect ratio. The
// section and station labels refer to the same horizontal coordinate system.
function sheet(){
  const r=route,img=planImage,plan=sectionOf(r);
  if(!plan||!img?.naturalWidth||planId!==r.plan)return;
  pause();
  const [x0,y0,x1,y1]=plan.bounds,side=80,top=184,width=1770;
  const factor=width/(x1-x0),height=Math.round(factor*(y1-y0)),below=top+height;
  const total=width+side*2,base=below+409;
  const page=document.createElement('canvas');page.width=total;page.height=base;
  const c=page.getContext('2d');
  c.fillStyle='#f8f7f0';c.fillRect(0,0,total,base);
  c.lineJoin='round';c.lineCap='round';c.textBaseline='middle';
  const type=(u,v,name,n=22,col=ink,end=false,weight=500)=>{
    c.textAlign=end?'right':'left';c.fillStyle=col;
    c.font=weight+' '+n+'px '+family;c.fillText(name,u,v);
  };
  const right=total-side,station=r.samples[index],steps=r.samples.length-1,dist=index*r.length/steps;
  const alt=twinOf(r),entry=r.kind==='楼前入口';
  type(side,51,'萃英山下　 /　 兰州大学榆中校区　 ·　 V5',23,dim);
  type(right,51,'水平剖切　'+sign(plan.cut,2)+' m　 /　 相对东门',22,dim,true);
  type(side,119,r.name,48,ink,false,640);
  type(right,118,'水平长度　'+num(r.length,2)+' m　　 净升降　'+sign(r.change,2)+' m',27,ink,true);
  c.drawImage(img,side,top,width,height);
  const mapPoint=([x,y])=>[side+(x-x0)*factor,top+(y1-y)*factor];
  if(alt){
    const branch=alt.samples.map(mapPoint);
    line(c,branch,'#fffcf0c0',10);line(c,branch,'#3a655a',5,[13,12]);
  }
  const pts=r.samples.map(mapPoint);
  line(c,pts,'#fffef5',14);line(c,pts,ink,7.5);line(c,pts.slice(0,index+1),copper,7.5);
  for(const i of [0,steps]){
    const [u,v]=pts[i],dy=Math.sign(v-pts[steps-i][1])||1;
    const name=(entry?(i?'入口平台':'路边'):(i?'终点':'起点'))+'  '+sign(r.samples[i][2],2)+' m';
    const align=u>right-220?'right':'left',offset=align==='left'?1:-1;
    const a=u+offset*48,b=v+dy*48;
    line(c,[[u,v],[a,b],[a+offset*25,b]],ink,2.5);
    dot(c,u,v,9,'#fffef6',ink,4);
    c.font='560 25px '+family;const span=c.measureText(name).width+34;
    c.fillStyle='#fffef4f5';c.fillRect(a+offset*24-(offset<0?span:0),b-23,span,46);
    type(a+offset*41,b,name,25,ink,offset<0,560);
  }
  dot(c,...pts[index],14.5,'#b4592d','#fffdf7',5);
  const nx=right-56,ny=top+70;
  c.fillStyle='#fffef4eb';c.fillRect(right-99,top+17,82,123);
  c.fillStyle=ink;c.beginPath();c.moveTo(nx,ny);c.lineTo(nx+20,ny+53);c.lineTo(nx,ny+42);c.lineTo(nx-20,ny+53);c.fill();
  type(nx-10,top+45,'N',26,ink,false,660);
  const u=[1,2,5,10,20,50,100].filter(q=>factor*q<260).at(-1);
  const a=side+46,y=below-38,b=a+u*factor;
  c.fillStyle='#fffef4ef';c.fillRect(a-23,y-59,b-a+46,75);
  line(c,[[a,y-10],[a,y],[b,y],[b,y-10]],ink,3);
  type(a,y-31,'0',20);type(b,y-31,u+' m',20,ink,true);
  type(side,below+46,'行走剖面　　距起点 '+num(dist,2)+' m　　站位 '+sign(station[2],2)+' m',27,ink,false,570);
  if(alt){
    line(c,[[right-390,below+47],[right-306,below+47]],dim,5,[14,10]);
    type(right,below+46,'另一条路　'+alt.name.split(' · ')[1]+' '+num(alt.length,1)+' m',23,dim,true);
  }else type(right,below+46,'橙色圆点为当前站位',22,dim,true);
  const low=Math.min(...r.samples.map(p=>p[2])),high=Math.max(...r.samples.map(p=>p[2])),ran=Math.max(.2,high-low);
  const left=side+134,end=right-4;
  for(const q of [0,.5,1]){
    const v=below+236-q*132;
    type(side,v,sign(low+ran*q,2)+' m',22,dim);
    line(c,[[left,v],[end,v]],'#c4cdc2',2);
  }
  const graph=r.samples.map((p,i)=>[left+i*(end-left)/steps,below+236-132*(p[2]-low)/ran]);
  line(c,graph,ink,4);line(c,graph.slice(0,index+1),copper,5);
  const [px,py]=graph[index];line(c,[[px,below+95],[px,below+248]],copper,2);dot(c,px,py,9,copper,'#fff',3);
  for(const i of [0,.25,.5,.75,1]){
    label(c,left+(end-left)*i,below+274,num(i*r.length,1)+' m',21,i===0?'left':i===1?'right':'center',dim,null);
  }
  line(c,[[side,below+305],[right,below+305]],'#b0bfb3',2);
  type(side,below+344,'模型水平投影　/　高程图纵轴单独缩放　/　'+(r.plan==='courts'?'西侧一副简易羽网，东侧匹克球场片数为推定':'局部构造与高度含推定，不能用作现场测量'),21,dim);
  type(right,below+344,'模型坐标  E '+num(station[0],2)+'　N '+num(station[1],2)+' m',21,dim,true);
  type(side,below+379,'© OpenStreetMap contributors　/　Copernicus DEM　/　Contains modified Copernicus Sentinel data 2026',18,dim);
  return page;
}
$('planPrint').onclick=()=>{
  const drawing=sheet(),name=route.name;
  drawing?.toBlob(blob=>{
    if(!blob)return;
    const a=document.createElement('a');a.href=URL.createObjectURL(blob);
    a.download=name+'-站位与平面.png';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),8000);
  });
};
function save(){
  const a=route.samples;
  const headings=['平面里程_m','东_m','北_m','V5相对东门高_m','V4相对同一零点高_m'];
  if(route.width)for(let i=-4;i<=4;i++)headings.push('相对中线向左'+num(i*route.width/8,3)+'m处的高程_m');
  const csv=[headings.join(','),...a.map((r,i)=>[num(route.length*i/(a.length-1),3),...r].join(','))];
  const link=document.createElement('a');
  link.download=route.name+'-模型剖面.csv';
  link.href=URL.createObjectURL(new Blob(['\uFEFF'+csv.join('\r\n')+'\r\n'],{type:'text/csv;charset=utf-8'}));
  link.click();setTimeout(()=>URL.revokeObjectURL(link.href),2000);
}
map.onpointerdown=e=>{
  if(e.button!==0||drag)return;
  pause();
  map.setPointerCapture(e.pointerId);
  drag={id:e.pointerId,x:e.clientX,y:e.clientY,center:[...center]};
};
map.onpointermove=e=>{
  if(!drag||drag.id!==e.pointerId)return;
  center=[drag.center[0]-(e.clientX-drag.x)/scale,drag.center[1]+(e.clientY-drag.y)/scale];
  center[0]=clamp(center[0],bounds[0],bounds[2]);center[1]=clamp(center[1],bounds[1],bounds[3]);drawMap();
};
map.onpointercancel=map.onlostpointercapture=()=>{drag=null};
map.onpointerup=e=>{
  if(!drag||drag.id!==e.pointerId)return;
  if(Math.hypot(e.clientX-drag.x,e.clientY-drag.y)<7){
    const b=map.getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top;
    let dist=Infinity,best=0;
    route.samples.forEach((pt,i)=>{
      const [u,v]=onMap(pt),d=Math.hypot(u-x,v-y);
      if(d<dist){best=i;dist=d}
    });
    seek(best);
  }
  drag=null;
};
map.addEventListener('wheel',e=>{
  if(!e.ctrlKey)return;
  e.preventDefault();zoom(Math.exp(-clamp(e.deltaY,-160,160)*.003),e.offsetX,e.offsetY);
},{passive:false});
function slide(e){
  e.preventDefault();pause();
  const [a,b]=plotBounds,x=e.clientX-slider.getBoundingClientRect().left;
  seek((x-a)/(b-a)*(route.samples.length-1));ensureVisible();
}
slider.onpointerdown=e=>{slider.focus({preventScroll:true});slider.setPointerCapture(e.pointerId);slide(e)};
slider.onpointermove=e=>{if(slider.hasPointerCapture(e.pointerId))slide(e)};
slider.oninput=()=>{pause();seek(+slider.value);ensureVisible()};
fields.onchange=()=>select(routes.find(r=>r.id===fields.value));
$('prev').onclick=()=>change(-1);$('next').onclick=()=>change(1);
$('animate').onclick=start;$('save').onclick=save;
$('compare').onchange=()=>seek(index);
$('in').onclick=()=>zoom(1.5);$('out').onclick=()=>zoom(1/1.5);
$('locate').onclick=()=>{center=route.samples[index].slice(0,2);scale=Math.max(scale,2.8);drawMap()};
$('reset').onclick=()=>{fit();drawMap()};
$('plan').onclick=()=>layer('plan');
$('explain').onclick=()=>{pause();$('methods').showModal()};
$('close').onclick=()=>$('methods').close();
$('visual').onclick=()=>{
  pause();$('placeTitle').textContent=$('place').textContent;
  $('still').src=$('plate').src;$('still').alt=$('plate').alt;
  $('render').showModal();
};
$('back').onclick=()=>$('render').close();
$('datum').textContent=num(TRAILS.gate,2);
$('palette').querySelector('i').style.background='linear-gradient(90deg,'+color.map(([n,c])=>c+' '+(n+26)*100/251+'%').join(',')+')';
for(const [key,name] of [['shade','shade'],['guide','map']]){
  const im=layers[key]=new Image();
  im.onload=drawMap;im.src=TRAILS[name];$(key).onclick=()=>layer(key);
}
function readHash(){select(routes.find(r=>r.id===location.hash.slice(1))||routes[0],false)}
readHash();
window.addEventListener('hashchange',readHash);
window.addEventListener('resize',()=>{fit();seek(index)});
window.addEventListener('keydown',e=>{
  if(e.target===slider||e.target===fields||e.ctrlKey||e.altKey||e.metaKey||document.querySelector('dialog[open]'))return;
  if(['ArrowLeft','ArrowRight'].includes(e.key)){
    e.preventDefault();pause();seek(index+(e.key==='ArrowLeft'?-1:1)*(e.shiftKey?20:1));ensureVisible();
  }
});
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
