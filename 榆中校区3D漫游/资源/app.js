'use strict';
/* 榆中校区三维漫游 / 本地模式。运行中不需要网络、账户、文件读取许可或服务进程。 */
(async()=>{
const $=id=>document.getElementById(id), view=$('view'), M=window.YZMODEL;
const clamp=(x,lo,hi)=>Math.min(hi,Math.max(lo,x)), interp=(a,b,t)=>a+t*(b-a), norm=(x,y)=>Math.hypot(x,y), deg=Math.PI/180;
const sleepUI=()=>new Promise(ok=>setTimeout(ok,0));
const progress=(percent,step)=>{ $('bar').style.width=percent+'%'; $('stage').textContent=step+'　'+Math.round(percent)+'%'; };
if(!M||!window.YZRenderer)throw Error('缺少本地模型或渲染文件。请完整解压并保留同目录下的「资源」文件夹。');
if(!window.DecompressionStream)throw Error('此浏览器不支持本地解压。请使用较新版本的 Microsoft Edge 或 Chrome。');
const renderer=new YZRenderer(view);
let lost=false;
view.addEventListener('webglcontextlost',event=>{event.preventDefault();lost=true;YZFAIL('浏览器已释放图形内存。请关闭其他大型应用，再点击「重新打开」。')});
function receive(n,filename){
 return new Promise((resolve,reject)=>{
   let done=false;
   const tag=document.createElement('script'),timer=setTimeout(()=>finish(null),30000);
   function finish(chunk){
      if(done)return;done=true;clearTimeout(timer);tag.remove();delete window.YZPART;
      if(chunk)resolve(chunk);else reject(Error('无法读取「资源 / '+filename+'」。请将所有文件解压至同一个文件夹，再双击打开。'));
   }
   window.YZPART=(index,s)=>finish(index===n?s:null);
   tag.dataset.chunk=String(n);tag.src='./资源/'+filename;
   tag.onerror=()=>finish(null);tag.onload=()=>finish(null);document.body.append(tag);
 });
}
function unpack(bytes,signed=false){
  const n=bytes.length>>>1,o=signed?new Int16Array(n):new Uint16Array(n);
  let p=0;
  for(let i=0;i<n;i++)o[i]=p=(p+(bytes[i]|bytes[i+n]<<8))&65535;
  return o;
}
async function payload(i){
  const [file,,len,compressed,sha]=M.parts[i];
  let packet=await receive(i,file),bin;
  if(Uint8Array.fromBase64)bin=Uint8Array.fromBase64(packet);
  else{const raw=atob(packet);bin=new Uint8Array(raw.length);for(let j=0;j<raw.length;j++)bin[j]=raw.charCodeAt(j);}
  packet=null;
  const bad='文件校验失败：'+file+'。请重新解压完整漫游包。';
  if(bin.length!==compressed)throw Error(bad);
  if(window.crypto&&crypto.subtle){
     const digest=new Uint8Array(await crypto.subtle.digest('SHA-256',bin));
     if([...digest].map(x=>x.toString(16).padStart(2,'0')).join('')!==sha)throw Error(bad);
  }
  const stream=new Blob([bin]).stream().pipeThrough(new DecompressionStream('gzip'));
  const bytes=new Uint8Array(await new Response(stream).arrayBuffer());
  if(bytes.length!==len)throw Error(bad);
  return bytes;
}
let data=[],bytes=0,totalBytes=M.parts.reduce((sum,x)=>sum+x[3],0);
progress(4,'检查离线资源');
for(let i=0;i<M.parts.length;i++){
 data.push(await payload(i));
 bytes+=M.parts[i][3];progress(4+70*bytes/totalBytes,i<3?'铺设地面与道路':(i===3?'准备光影':'还原建筑与植被'));
 await sleepUI();
}
const floorCM=unpack(data[0],true),block=data[1], planMask=data[2];
await renderer.upload(M,data[4],data[5],data[6],unpack(data[3]),t=>progress(74+t*23,'构建三维场景'));
data=null;
if(lost)return;
const [W,H,x0,y0,cell]=M.grid,[xl,yl,xh,yh]=M.bounds;
function index(x,y){
  const col=Math.round((x-x0)/cell),row=Math.round((y-y0)/cell);
  return col<0||col>=W||row<0||row>=H?-1:row*W+col;
}
function floorAt(x,y){
 const a=clamp((x-x0)/cell,0,W-1.001),b=clamp((y-y0)/cell,0,H-1.001),i=(b|0)*W+(a|0),u=a%1;
 return .01*interp(interp(floorCM[i],floorCM[i+1],u),interp(floorCM[i+W],floorCM[i+1+W],u),b%1);
}
function open(x,y){
 const i=index(x,y);return i>=0&&!(block[i>>>3]&(1<<(i&7)));
}
function nearby(x,y){
 x=clamp(x,xl+.4,xh-.4);y=clamp(y,yl+.4,yh-.4);
 if(open(x,y))return [x,y];
 const p=Math.round((x-x0)/cell),q=Math.round((y-y0)/cell);
 let best=Infinity,xy=null;
 function test(col,row){const a=x0+col*cell,b=y0+row*cell,d=(x-a)**2+(y-b)**2;
   if(d<best&&open(a,b)){best=d;xy=[a,b];}}
 for(let r=1;r<285&&r*r*cell*cell<best+3;r++){
   for(let s=-r;s<=r;s++){test(p+s,q+r);test(p+s,q-r);if(Math.abs(s)<r){test(p+r,q+s);test(p-r,q+s);}}
 }
 return xy;
}
const titles=['正门','坚守·奋斗','至公楼东侧','至公楼西侧','树帜大道','天山堂','安亭大道','昆仑堂','博物馆西侧','校园中轴'];
const presets=M.cams,cam={x:0,y:0,z:0,yaw:0,pitch:0,fov:75,alt:0},eyeHeight=1.70;
const ui=$('hud'),drawer=$('drawer'),held=new Set(),pointer=new Map();
let walk=false,pivot=[0,0,0],radius=240,station=9,dirty=true,quick=0,coarse=matchMedia('(pointer:coarse)').matches;
let speed=1,route=null,pad=[0,0],toastTimer=0,lastBump=-Infinity,preventNotice=false;
function notify(message,ms=2150){
 if(preventNotice)return;
 $('notice').textContent=message;$('notice').hidden=false;clearTimeout(toastTimer);
 toastTimer=setTimeout(()=>$('notice').hidden=true,ms);
}
function redraw(fast=false){ dirty=true;quick=fast?performance.now()+230:0; }
function clearInputs(){ held.clear();pointer.clear();pad=[0,0];$('pad').firstElementChild.style.transform=''; }
function posAt(d){
 const c=Math.cos(cam.pitch);
 return [cam.x+Math.cos(cam.yaw)*d*c,cam.y+Math.sin(cam.yaw)*d*c,cam.z+Math.sin(cam.pitch)*d];
}
function lookAt(eye,target,fov){
 const x=target[0]-eye[0],y=target[1]-eye[1],z=target[2]-eye[2];
 pivot=target.slice();radius=Math.hypot(x,y,z);
 Object.assign(cam,{x:eye[0],y:eye[1],z:eye[2],yaw:Math.atan2(y,x),pitch:Math.atan2(z,norm(x,y)),fov});
}
function freeClamp(){
 cam.x=clamp(cam.x,xl+1,xh-1);cam.y=clamp(cam.y,yl+1,yh-1);
 cam.z=clamp(cam.z,floorAt(cam.x,cam.y)+1.08,1120);
 pivot=posAt(radius);
}
function orbit(){
 const c=radius*Math.cos(cam.pitch);
 cam.x=pivot[0]-Math.cos(cam.yaw)*c;
 cam.y=pivot[1]-Math.sin(cam.yaw)*c;
 cam.z=pivot[2]-Math.sin(cam.pitch)*radius;
 freeClamp();
}
function pan(dx,dy,dz=0){
 const c=Math.cos(cam.yaw),s=Math.sin(cam.yaw);
 cam.x+=s*dx+c*dy;cam.y+=-c*dx+s*dy;cam.z+=dz;
 freeClamp();
}
function groundMove(dx,dy){
 let moved=false,n=Math.max(1,Math.ceil(norm(dx,dy)/.095));
 dx/=n;dy/=n;
 function accept(x,y){
   if(!open(x,y)||Math.abs(floorAt(x,y)-floorAt(cam.x,cam.y))>.48)return false;
   cam.x=x;cam.y=y;return true;
 }
 for(let i=0;i<n;i++){
   if(accept(cam.x+dx,cam.y+dy))moved=true;
   else{
     if(Math.abs(dx)>.0001&&accept(cam.x+dx,cam.y))moved=true;
     if(Math.abs(dy)>.0001&&accept(cam.x,cam.y+dy))moved=true;
   }
 }
 if(!moved&&lastBump+3250<performance.now()){lastBump=performance.now();notify('前方无法通行，试试侧移或打开地图。',1450);}
 return moved;
}
function modes(){
 ui.classList.toggle('walking',walk);
 ui.classList.toggle('guided',!!route);
 $('walk').setAttribute('aria-pressed',String(walk));$('air').setAttribute('aria-pressed',String(!walk));
 $('up').hidden=$('down').hidden=walk;$('speed').hidden=!walk;$('speed').textContent=speed+'×';
 $('pad').hidden=!coarse||!walk;
 $('runner').hidden=!route;
 $('hints').textContent=route?'拖动看四周　·　空格暂停　·　WASD 接手':walk?'WASD 行走　·　拖动转头　·　Shift 加速':'左拖环绕　·　右拖平移　·　滚轮缩放　·　双击聚焦';
}
function jump(i){
 $('notice').hidden=true;clearTimeout(toastTimer);clearInputs();endRoute(false);
 if(i===9)walk=false;
 const [,desc,eye,target,fov]=presets[i];
 station=i;lookAt(eye,target,fov);
 if(walk){
   const q=nearby(cam.x,cam.y);if(!q)return;
   [cam.x,cam.y]=q;cam.z=floorAt(...q)+eyeHeight;
 }
 modes();redraw();
}
function toggle(next){
 if(next===walk)return;
 clearInputs();endRoute(false);
 if(next){
   const xy=nearby(cam.x,cam.y);
   if(!xy){notify('附近没有可通行的地面，请在地图选择一个地标。');return;}
   const shift=norm(xy[0]-cam.x,xy[1]-cam.y);
   [cam.x,cam.y]=xy;cam.z=floorAt(...xy)+eyeHeight;cam.pitch=clamp(cam.pitch,-.07,.22);cam.fov=81;
   if(shift>1.2)notify('已落在附近的可通行地面。');
 }else{
   radius=28; pivot=posAt(radius);cam.fov=74;
 }
 walk=next;modes();redraw();
}
function reset(){
 if(route){beginRoute(route.i);return;}
 jump(walk&&station===9?0:station);
}
function zoom(factor){
 if(walk)cam.fov=clamp(cam.fov*factor,38,108);
 else{radius=clamp(radius*factor,1.25,1280);orbit();}
 redraw(true);
}
function takeOver(){ if(route)endRoute(false); }
function faster(){
 speed=speed===1?2:speed===2?4:1;modes();notify('步行速度 '+speed+'×',1000);
}
const routeSets=M.routes.map(([title,P],i)=>{
 let a=[0];for(let j=1;j<P.length;j++)a.push(a[j-1]+norm(P[j][0]-P[j-1][0],P[j][1]-P[j-1][1]));
 const len=a.at(-1);
 function at(d){
   d=clamp(d,0,len);let j=1;while(j<a.length-1&&a[j]<d)j++;
   const t=(d-a[j-1])/(a[j]-a[j-1]);
   return [interp(P[j-1][0],P[j][0],t),interp(P[j-1][1],P[j][1],t)];
 }
 return {title,P,i,len,at};
});
function beginRoute(i){
 $('notice').hidden=true;clearTimeout(toastTimer);clearInputs();
 route={...routeSets[i],d:0,paused:false,yawadd:0};
 walk=true;station=i===0?1:8;
 $('pause').textContent='暂停';$('routename').textContent=route.title;
 const q=route.at(0);[cam.x,cam.y]=q;cam.z=floorAt(...q)+eyeHeight;cam.fov=79;cam.pitch=.048;
 updateRoute(0);modes();redraw();
}
function updateRoute(ds){
 const a=route;
 if(!a||a.paused)return;
 a.d=Math.min(a.len,a.d+ds);
 const q=a.at(a.d),ahead=a.at(a.d+6),back=a.at(a.d-2.15);
 const dx=q[0]-cam.x,dy=q[1]-cam.y;
 if(ds>0){
    groundMove(dx,dy);
    if(norm(q[0]-cam.x,q[1]-cam.y)>.04){endRoute(false);notify('此处无法自动通过，已切换为自由步行。');return;}
 }
 cam.yaw=Math.atan2(ahead[1]-back[1],ahead[0]-back[0])+a.yawadd;
 $('line').style.width=100*a.d/a.len+'%';$('distance').textContent=Math.floor(a.d)+' / '+Math.round(a.len)+' m';
 if(a.d>=a.len){station=a.i===0?6:8;endRoute(false);notify('已到达路线终点，可继续行走。');}
}
function pause(){if(!route)return;route.paused=!route.paused;$('pause').textContent=route.paused?'继续':'暂停';redraw();}
function endRoute(say=true){
 if(!route)return;
 route=null;modes();if(say)notify('沿路漫游已结束，可自由行走。',1600);redraw();
}

// The base plan and position arrows are painted from this model's own facades and road axes.
const base=document.createElement('canvas');base.width=M.mapGrid[0];base.height=M.mapGrid[1];
const ctx=base.getContext('2d',{alpha:false}),mw=base.width,mh=base.height;
const px=x=>x-M.mapGrid[2],py=y=>M.mapGrid[3]-y;
function makePlan(){
 const img=ctx.createImageData(mw,mh),out=img.data;
 const palette=[[229,235,220],[149,167,157],[180,191,175]];
 for(let i=0;i<planMask.length;i++){const p=palette[planMask[i]];out[i*4]=p[0];out[i*4+1]=p[1];out[i*4+2]=p[2];out[i*4+3]=255;}
 ctx.putImageData(img,0,0);
 ctx.lineJoin='round';ctx.lineCap='round';
 for(const outline of [true,false])for(const [cat,,width,P]of M.roads){
    ctx.lineWidth=Math.max(1.6,width)+(outline?2.5:0);ctx.strokeStyle=outline?'#ced7c7':cat==='walk'?'#f5f2e8':'#fffefa';ctx.beginPath();
    for(const [x,y]of P)ctx.lineTo(px(x),py(y));ctx.stroke();
 }
 ctx.fillStyle='#faf7ea';ctx.beginPath();ctx.arc(px(75),py(-118),26,0,Math.PI*2);ctx.fill();
 for(const [x,y,tag] of [[-435,302,'西区'],[486,255,'东区'],[-113,-382,'南区'],[-655,23,'萃英山']]){
    ctx.font='500 31px "Microsoft YaHei UI",sans-serif';ctx.textAlign='center';ctx.fillStyle='#738573';ctx.fillText(tag,px(x),py(y));
 }
}
makePlan();
const markerRel=[[50,45],[-12,-46],[57,31],[0,43],[42,-31],[-14,-83],[-15,74],[-41,-29],[-69,9],[28,-79]];
const mini=$('mini'),plan=$('plan');
function markerPos(i){
 const p=presets[i][2];return [px(p[0])+markerRel[i][0],py(p[1])+markerRel[i][1]];
}
function drawMap(canvas,large){
 const g=canvas.getContext('2d'),w=canvas.width,h=canvas.height,scale=large?1:walk?1.05:clamp(265/Math.max(10,cam.alt),.32,.92);
 const u=large?0:clamp(px(cam.x)-w/(2*scale),0,mw-w/scale),v=large?0:clamp(py(cam.y)-h/(2*scale),0,mh-h/scale);
 g.setTransform(scale,0,0,scale,-u*scale,-v*scale);g.drawImage(base,0,0);
 for(const r of routeSets){
   if(!large&&(!route||route.i!==r.i))continue;
   g.strokeStyle=route&&route.i===r.i?'#a85619':'#ae601fd0';g.lineWidth=(large?9:4)/scale;g.lineJoin='round';g.lineCap='round';
   g.beginPath();for(const [x,y]of r.P)g.lineTo(px(x),py(y));g.stroke();
   if(large)for(const [x,y] of [r.P[0],r.P.at(-1)]){g.beginPath();g.arc(px(x),py(y),10,0,Math.PI*2);g.fillStyle='#a85619';g.fill();g.lineWidth=3;g.strokeStyle='#fff';g.stroke();}
 }
 if(large){
   for(let j=0;j<presets.length;j++){
     const [x,y]=markerPos(j),p=presets[j][2],chosen=station===j;
     g.strokeStyle='#3f6c61';g.lineWidth=2.8;g.beginPath();g.moveTo(x,y);g.lineTo(px(p[0]),py(p[1]));g.stroke();
   }
   for(let j=0;j<presets.length;j++){
     const [x,y]=markerPos(j),chosen=station===j;
     g.lineWidth=3;g.strokeStyle='#fff';g.fillStyle=chosen?'#a05c20':'#1c534c';
     g.beginPath();g.arc(x,y,29,0,Math.PI*2);g.fill();g.stroke();
     g.textBaseline='middle';g.textAlign='center';g.font='bold 28px "Segoe UI",sans-serif';g.fillStyle='#fff';g.fillText(String(j+1).padStart(2,'0'),x,y+1);
   }
 }
 const sz=(large?2.35:1.5)/scale;
 g.save();g.translate(px(cam.x),py(cam.y));g.scale(sz,sz);g.rotate(-cam.yaw);
 g.fillStyle='#e7892b47';g.beginPath();g.moveTo(0,0);g.arc(0,0,31,-.51,.51);g.closePath();g.fill();
 g.fillStyle='#cf6322';g.strokeStyle='#fff';g.lineWidth=2;g.beginPath();g.moveTo(11,0);g.lineTo(-6.5,-7.7);g.lineTo(-4,0);g.lineTo(-6.5,7.7);g.closePath();g.fill();g.stroke();g.restore();
 g.setTransform(1,0,0,1,0,0);g.save();g.translate(w-(large?63:30),large?67:31);if(large)g.scale(1.65,1.65);
 g.fillStyle='#fcfdf8ec';g.beginPath();g.arc(0,0,22,0,2*Math.PI);g.fill();g.fillStyle='#214d46';g.font='bold 14px "Segoe UI",sans-serif';g.textAlign='center';g.textBaseline='alphabetic';g.fillText('N',0,-3);
 g.beginPath();g.moveTo(0,0);g.lineTo(6,13);g.lineTo(0,10);g.lineTo(-6,13);g.closePath();g.fill();g.restore();
}
function placeTitle(){
 const dst=presets[station][2],d=norm(cam.x-dst[0],cam.y-dst[1]);
 if(route)return route.i?'博物馆西侧':'雕塑广场 → 安亭大道';
 if(d<20)return titles[station];
 let nearest=100,name='';
 for(let i=0;i<9;i++){
   const p=presets[i][2],dd=norm(cam.x-p[0],cam.y-p[1]);
   if(dd<nearest){nearest=dd;name=titles[i]+'附近';}
 }
 return name||(walk?'校园漫步':'榆中校区');
}
function syncMap(){
 view.dataset.camera=JSON.stringify({...cam,mode:walk?'walk':'free',triangles:renderer.last,route:route?route.i:null,driver:renderer.compat?'compatibility':'standard'});
 const heading=((Math.round(cam.yaw/(Math.PI/4))%8)+8)%8;
 $('dir').textContent='向'+['东','东北','北','西北','西','西南','南','东南'][heading];
 $('height').textContent=walk?'步行 · '+speed+'×':'离地 '+Math.round(cam.alt)+' 米';
 $('cap').textContent=placeTitle();
 if(!ui.hidden)drawMap(mini,false);
}
function showPage(key){
 clearInputs();$('notice').hidden=true;
 for(const id of ['mapPage','sourcePage','helpPage'])$(id).hidden=key!==id;
 $('title').textContent={mapPage:'校区地图',sourcePage:'模型与数据来源',helpPage:'操作指南'}[key];
 drawer.classList.toggle('small',key!=='mapPage');
 if(key==='mapPage'){
   drawMap(plan,true);
   [...$('spots').children].forEach((el,j)=>el.classList.toggle('active',station===j));
 }
 if(!drawer.open)drawer.showModal();drawer.scrollTop=0;
}
function openMap(){showPage('mapPage');}
function choose(j){
 drawer.close();jump(j);notify(titles[j]+' · '+presets[j][1],1700);view.focus({preventScroll:true});
}
for(let j=0;j<titles.length;j++){
 const b=document.createElement('button');b.type='button';b.title=presets[j][1];b.dataset.station=String(j+1);
 const n=document.createElement('span');n.textContent=String(j+1).padStart(2,'0');b.append(n,document.createTextNode(titles[j]));
 b.onclick=()=>choose(j);$('spots').append(b);
}
plan.addEventListener('click',e=>{
 const rect=plan.getBoundingClientRect(),a=(e.clientX-rect.left)/rect.width*mw,b=(e.clientY-rect.top)/rect.height*mh;
 for(let i=0;i<presets.length;i++){
   const [x,y]=markerPos(i);if(norm(x-a,y-b)<35){choose(i);return;}
 }
 const x=a+M.mapGrid[2],y=M.mapGrid[3]-b;
 drawer.close();endRoute(false);
 if(walk){
    const xy=nearby(x,y);if(!xy){notify('附近没有可通行的地面，请再选一个点。');return;}
    [cam.x,cam.y]=xy;cam.z=floorAt(...xy)+eyeHeight;cam.pitch=.035;cam.fov=79;
    if(norm(xy[0]-x,xy[1]-y)>2)notify('已移动到附近的可通行地面。');
 }else{
    pivot=[clamp(x,xl+1,xh-1),clamp(y,yl+1,yh-1),floorAt(x,y)+3.2];
    radius=clamp(radius,95,310);cam.pitch=Math.min(cam.pitch,-.61);orbit();
 }
 redraw();
});
$('credits').textContent=M.credit;
$('atlas').onclick=$('minimap').onclick=$('toMap').onclick=openMap;
$('guide').onclick=()=>showPage('helpPage');$('source').onclick=()=>showPage('sourcePage');
$('close').onclick=()=>drawer.close();
drawer.addEventListener('click',e=>{
 if(e.target!==drawer)return; const r=drawer.getBoundingClientRect();
 if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)drawer.close();
});
drawer.addEventListener('close',()=>{clearInputs();view.focus({preventScroll:true});redraw();});
$('go0').onclick=()=>{drawer.close();beginRoute(0);};$('go1').onclick=()=>{drawer.close();beginRoute(1);};
$('pause').onclick=pause;$('stop').onclick=()=>endRoute();
$('walk').onclick=()=>toggle(true);$('air').onclick=()=>toggle(false);$('speed').onclick=faster;
$('reset').onclick=reset;
$('plus').onclick=()=>zoom(.8);$('minus').onclick=()=>zoom(1.25);
function rise(amount){
 if(walk)return;
 pan(0,0,amount*Math.max(1.9,radius*.12));redraw();
}
$('up').onclick=()=>rise(1);$('down').onclick=()=>rise(-1);
function hud(){
 ui.hidden=!ui.hidden;$('reveal').hidden=!ui.hidden;redraw();
}
$('hide').onclick=$('reveal').onclick=hud;
async function full(){
 try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen();}
 catch(err){notify('浏览器未允许全屏，可按 F11 试试。');}
}
$('full').onclick=full;
window.addEventListener('resize',()=>redraw(true));
window.addEventListener('blur',clearInputs);
document.addEventListener('visibilitychange',()=>{
 clearInputs();if(document.hidden&&route&&!route.paused)pause();redraw();
});
const directions=['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowLeft','ArrowDown','ArrowRight'];
addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||e.isComposing)return;
 const key=e.code;
 if(drawer.open){if(key==='KeyM'){e.preventDefault();drawer.close();}return;}
 if(e.target.tagName==='BUTTON'&&['Enter','Space'].includes(key)&&!(route&&key==='Space'))return;
 if(directions.includes(key)||['KeyQ','KeyE','ShiftLeft','ShiftRight'].includes(key)){
   if(directions.includes(key))takeOver();
   held.add(key);if(!key.startsWith('Shift'))e.preventDefault();return;
 }
 if(e.repeat)return;
 const cmd={'KeyV':()=>toggle(!walk),'KeyR':reset,'Home':()=>jump(9),'KeyH':hud,'KeyF':full,'KeyM':openMap,'Slash':()=>showPage('helpPage'),'KeyX':()=>{if(walk)faster();},'Space':pause,'Minus':()=>zoom(1.2),'Equal':()=>zoom(1/1.2),'Escape':()=>{if(ui.hidden)hud();else if(route)endRoute();else if(walk)toggle(false);}}[key];
 if(cmd){e.preventDefault();cmd();}
});
addEventListener('keyup',e=>held.delete(e.code));
view.oncontextmenu=e=>e.preventDefault();
view.addEventListener('wheel',e=>{
 e.preventDefault();zoom(Math.exp(clamp(e.deltaY*(e.deltaMode===1?.03:.00125),-.36,.36)));
},{passive:false});
view.addEventListener('dblclick',e=>{
 if(walk||e.button!==0)return;
 const r=view.getBoundingClientRect(),p=renderer.draw(cam,false,1,[(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height]);
 if(p){
   lookAt([cam.x,cam.y,cam.z],p[0],cam.fov);
   radius=clamp(radius*.77,1.25,1250);orbit();
 }else notify('请双击地面或建筑物。',1250);
 redraw();
});
view.addEventListener('pointerdown',e=>{
 view.focus({preventScroll:true});view.setPointerCapture(e.pointerId);
 pointer.set(e.pointerId,[e.clientX,e.clientY,e.button]);
});
function between(){
 const [a,b]=[...pointer.values()];return Math.max(1,norm(a[0]-b[0],a[1]-b[1]));
}
view.addEventListener('pointermove',e=>{
 const m=pointer.get(e.pointerId);if(!m)return;
 const dx=e.clientX-m[0],dy=e.clientY-m[1],pinch=pointer.size===2,span=pinch?between():0;
 m[0]=e.clientX;m[1]=e.clientY;
 if(pinch){zoom(span/between());return;}
 const gain=clamp(3.2/view.clientWidth,.002,.006);
 if(walk){
    cam.yaw-=gain*dx;cam.pitch=clamp(cam.pitch-gain*dy,-1.33,1.35);
    if(route)route.yawadd-=gain*dx;
 }else if(m[2]!==0||e.shiftKey){
    const factor=2*radius*Math.tan(cam.fov*deg/2)/Math.max(1,view.clientWidth);
    pan(-dx*factor,dy*factor);
 }else{
    cam.yaw+=gain*dx;cam.pitch=clamp(cam.pitch+gain*dy,-1.545,1.16);orbit();
 }
 redraw(true);
});
for(const ev of ['pointerup','pointercancel','lostpointercapture'])view.addEventListener(ev,e=>pointer.delete(e.pointerId));
const joystick=$('pad');
function joy(e){
 const r=joystick.getBoundingClientRect(),x=(e.clientX-r.left-r.width/2)/31,y=(e.clientY-r.top-r.height/2)/31,a=Math.max(1,norm(x,y));
 pad=[x/a,-y/a];joystick.firstElementChild.style.transform='translate('+(27*pad[0])+'px,'+(-27*pad[1])+'px)';
}
joystick.onpointerdown=e=>{joystick.setPointerCapture(e.pointerId);takeOver();joy(e);};
joystick.onpointermove=e=>{if(joystick.hasPointerCapture(e.pointerId))joy(e);};
joystick.onlostpointercapture=()=>{pad=[0,0];joystick.firstElementChild.style.transform='';};

let lastTime=performance.now(),settle=false,lastMap=-Infinity;
const has=(...codes)=>Number(codes.some(c=>held.has(c)));
function frame(t){
 if(lost)return;
 const dt=clamp((t-lastTime)/1000,0,.125);lastTime=t;
 let moved=false;
 if(!drawer.open&&!document.hidden){
   const x=has('KeyD','ArrowRight')-has('KeyA','ArrowLeft')+pad[0];
   const y=has('KeyW','ArrowUp')-has('KeyS','ArrowDown')+pad[1];
   const z=has('KeyE')-has('KeyQ'),mag=Math.max(1,norm(x,y)),boost=has('ShiftLeft','ShiftRight');
   if(route&&!route.paused){
       updateRoute(dt*2.70*speed*(boost?2:1));moved=true;
   }else if(x||y||(!walk&&z)){
       if(walk){
          const c=Math.cos(cam.yaw),s=Math.sin(cam.yaw),ds=dt*(boost?4.55:1.92)*speed/mag;
          moved=groundMove((x*s+y*c)*ds,(-x*c+y*s)*ds);
       }else{
          const step=dt*clamp(radius*.51,8,186)*(boost?2.4:1);
          pan(x*step/mag,y*step/mag,z*step);moved=true;
       }
   }
   if(walk){
      const target=floorAt(cam.x,cam.y)+eyeHeight;
      if(Math.abs(cam.z-target)>.0006){
        cam.z=interp(cam.z,target,1-Math.exp(-17*dt));moved=true;
      }
   }
 }
 if(moved)redraw(true);
 if((dirty||(settle&&performance.now()>=quick))&&renderer.ready()){
    cam.alt=cam.z-floorAt(cam.x,cam.y);
    const fast=performance.now()<quick;
    renderer.draw(cam,fast,1);
    if(!fast||t-lastMap>70){syncMap();lastMap=t;}
    settle=fast;dirty=false;
 }
 requestAnimationFrame(frame);
}
jump(9);
progress(99,'绘制校园');
cam.alt=cam.z-floorAt(cam.x,cam.y);dirty=false;
renderer.draw(cam,false,1);
if(lost)return;
progress(100,'场景已就绪');
if(renderer.compat){$('sourcePage').querySelector('p').textContent+=' 检测到软件图形驱动：移动时降低内部渲染分辨率，始终保留完整几何。';}
ui.hidden=false;$('loading').hidden=true;syncMap();
if(renderer.compat)notify('当前使用软件图形驱动。开启浏览器图形加速会更流畅。',3800);
view.focus({preventScroll:true});
requestAnimationFrame(frame);
})().catch(window.YZFAIL);

