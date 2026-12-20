'use strict';
const el=id=>document.getElementById(id);
const drawing=el('drawing'),data=model,west=data.west,east=data.east;
const styles={
  site:{cx:0,cy:33,scale:500,label:'总平面',unit:20},   // 10 viewBox units per metre on a 288 mm wide A3 drawing
  west:{cx:-33.21,cy:28.11,scale:300,label:'西侧羽网',unit:12},
  east:{cx:37.43,cy:32.88,scale:200,label:'东侧匹克球场',unit:10}
};
let page='site',tape=false,ends=[],hover=null,output=[];
const ink='#1b403c',orange='#bd5228',blue='#215d7c',teal='#155b4c',gold='#9a6f49',paper='#faf9f2';
const num=(v,n=2)=>Number(v).toFixed(n),label=(v,n=2)=>num(v,n)+' m';
const metric=()=>5000/styles[page].scale;
function xy(u,v){
  const {cx,cy}=styles[page],k=metric();
  return [720+(u-cx)*k,630+(cy-v)*k];
}
const pt=p=>p.map(a=>num(a)).join(',');
const add=q=>output.push(q);
const points=q=>q.map(p=>pt(xy(...p))).join(' ');
function path(q,c,w=2,dash='',extra=''){
  add(`<polyline fill="none" points="${points(q)}" stroke="${c}" stroke-width="${w}" ${dash?'stroke-dasharray="'+dash+'"':''} ${extra}/>`);
}
function poly(q,fill,c='none',w=1){
  add(`<polygon points="${points(q)}" fill="${fill}" stroke="${c}" stroke-width="${w}"/>`);
}
function rect([x,y,a,b],...args){poly([[x,y],[a,y],[a,b],[x,b]],...args)}
function dot(p,r,c,b='none',w=1){
  const [x,y]=xy(...p);add(`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" stroke="${b}" stroke-width="${w}"/>`);
}
function text([x,y],s,size=20,c=ink,weight=500,angle=0,halo=false,anchor='middle'){
  add(`<text x="${x}" y="${y}" transform="rotate(${angle} ${x} ${y})" text-anchor="${anchor}" dominant-baseline="central" fill="${c}" font-size="${size}" font-weight="${weight}" ${halo?'class="halo"':''}>${s}</text>`);
}
const note=(p,...rest)=>text(xy(...p),...rest);
function dimension(p,q,value,side=1,tint=ink){
  if(!el('dim').checked)return;
  const a=xy(...p),b=xy(...q),vertical=a[0]===b[0],s=vertical?8:0,t=vertical?0:8;
  path([p,q],tint,1.9);
  for(const [x,y] of [a,b])add(`<line stroke="${tint}" stroke-width="2.2" x1="${x-s}" y1="${y-t}" x2="${x+s}" y2="${y+t}"/>`);
  text([(a[0]+b[0])/2-side*2.25*s,(a[1]+b[1])/2-side*2.25*t],value,20,tint,600,vertical?-90:0,true);
}
function linework(){
  const k=metric();
  add('<rect width="1440" height="1260" fill="#e9eddf"/>');
  // Keep trees and minor linework behind the architectural layer.
  for(const r of data.roads)path(r.points,'#f6f4e9',k*(r.carriageway+2*r.pavement));
  for(const r of data.roads)path(r.points,'#cdd5d2',k*r.carriageway);
  for(const r of data.roads)path(r.points,'#fafbf9',2,'16 15');
  for(const a of data.paths)poly(a,paper);
  for(const [u,v,kind,r] of data.trees){
    dot([u+.19,v-.2],k*r,'#dae1d2');
    dot([u,v],k*r,kind==='spruce'||kind==='juniper'?'#87a591':'#b3bf8d',paper,1.5);
    dot([u,v],k*r*.14,'#557b61');
  }
  const [a,b,c,d]=west.surface;
  rect([a,.42,-27.56,b],'#dedbd2');rect(west.surface,'#d2d0c6','#bab8ae',1.3);
  // The concrete joints remain discontinuous at the tree strip.
  for(let j=b+5.4;j<d;j+=5.4)path([[a,j],[c,j]],'#c9c7bd',1.05);
  for(let i=a+5.4;i<c;i+=5.4)path([[i,b],[i,d]],'#c9c7bd',1.05);
  const [u,v]=west.netCentre,half=west.netWidth/2;
  path([[u-half,v],[u+half,v]],teal,.109*k+3);
  for(const s of [-1,1])dot([u+s*half,v],Math.max(5,k*.19),ink,paper,1.1);
  for(const x of [-25.19,-27.77,-30.32])rect([x-.4,-.1,x+.4,.42],'#a29d92',ink);
  for(let j=0;j<5;j++){const x=-31.91-j*2.29;rect([x-.992,.872,x+.992,1.27],'#293f41')}
  for(const y of [6.2,12,20.9,27.4,33,40.2,47.1,53,59])
    for(const d of [-1.13,1.13])rect([-45.62,y+d-.998,-45.11,y+d+.998],'#293f41');
  for(const y of [16.17,35.85,55.65]){
    dot([-46.16,y],k*.21,ink,paper,1.3);
    for(const s of [-1,1])path([[-46.16,y],[-45.4,y+s*.81]],'#f8fcff',3);
  }
  rect([32.705,2.55,35.035,7.566],'#8ca6aa','#50666a',1.2);
  for(let j=0;j<=7;j++)path([[32.705,2.55+j*.713],[35.035,2.55+j*.713]],'#c2d5d7',1.6);
  poly(data.hall.outline,'#dcc9ad','#b99b76',1.8);
  const [wTop,vTop]=data.hall.stairs.at(-1);
  poly([[-wTop,0],[wTop,0],[13.8,-6.48],[-13.8,-6.48]],'#e2ded2');
  for(const [w,d] of data.hall.stairs)path([[-w,d],[w,d]],'#928970',1.3);
  for(const c of data.hall.pillars)dot(c,k*.45,'#79583e','#fcf8ee',1.3);
  for(const s of [-1,1]){
    rect([11.8*s,-3.15,17*s,-.82],'#ad6551','#924f40',1.1);
    dot([13.8*s,-1.79],.94*k,'#607753');
  }
}
function pickle(){
  const k=metric(),a=east.width/2,b=east.length/2,t=east.noVolley;
  rect(east.surface,'#96cdd1');
  for(const c of east.courts){
    const [u,v]=c.centre;
    const w=Math.max(1.55,east.line*k);
    rect([u-a,v-b,u+a,v+b],'#3f609a');
    rect([u-a,v-t,u+a,v+t],'#548bb0');
    const inset=w/(2*k);
    rect([u-a+inset,v-b+inset,u+a-inset,v+b-inset],'none','#fff',w);
    for(const s of [-1,1]){
      const y=v+s*(t-inset);
      path([[u-a,y],[u+a,y]],'#fff',w);
      path([[u,y],[u,v+s*(b-inset)]],'#fff',w);
    }
    path([[u-east.net/2,v],[u+east.net/2,v]],ink,Math.max(3.4,k*.16));
    for(const sign of [1,-1])dot([u+sign*east.net/2,v],3.4,ink);
    if(el('safety').checked){
      const [x,y,a,b]=c.safetyBox;
      path([[x,y],[a,y],[a,b],[x,b],[x,y]],blue,1.55,'5 5','data-part="envelope"');
    }
  }
  const [x,y,r,h]=east.meshAxes,[l,j]=east.gate;
  path([[x,l],[x,y],[r,y],[r,h],[x,h],[x,j]],teal,4);
  for(const [v,s,deg] of [[l,1,69],[j,-1,82]]){
    const a=deg*Math.PI/180;
    path([[x,v],[x+1.305*Math.sin(a),v+s*1.305*Math.cos(a)]],teal,3.2);
    dot([x,v],4.1,teal);
  }
}
function overlays(){
  if(el('guide').checked){
    path(data.hall.guide,gold,3.2,'9 7');
    for(const r of data.roads)path(r.points,gold,2.5,'9 7');
    for(const s of data.sections){
      const left=s.side==='west',q=[s.centre,s.v];
      path([q,[s.outerCourtEdge,s.v]],gold,2.2,'6 5');
      dot([s.innerWalkEdge,s.v],5,gold,paper,1.2);dot(q,5,gold,paper,1.2);
      note([(s.innerWalkEdge+s.outerCourtEdge)*.5,s.v+(left ? .9 : .12)],label(s.gap),page==='site'?15:19,gold,600,0,true);
    }
  }
  if(el('route').checked){
    for(const key of ['steps','ramp','west','east']){
      const p=data.routes[key],secondary=key==='ramp';
      if(!secondary)path(p,paper,7.6);
      path(p,orange,secondary?2.9:4.5,secondary?'8 6':'');
      dot(p.at(-1),6.2,orange,paper,1.7);
    }
  }
  if(!el('survey').checked)return;
  const shifts={'04':[-19,-18],'05':[-22,15],'06':[-18,-22],'07':[16,20],'08':[22,14],'09':[22,-4],'10':[20,-12]};
  for(const s of data.survey){
    const [x,y]=xy(...s.origin),[a,b]=xy(...s.look),id=s.id.slice(-2);
    if(x<33||x>1407||y<33||y>1227)continue;
    const deg=Math.atan2(b-y,a-x)*180/Math.PI;
    add(`<g transform="translate(${x} ${y}) rotate(${deg})"><path d="M 5 0 L 43 15 L 43 -15 Z" fill="#6f528d" fill-opacity=".26"/><path d="M0 0 H40" stroke="#6f528d" stroke-width="2"/></g>`);
    dot(s.origin,6.5,'#6f528d','#fff',2);
    const [dx,dy]=shifts[id];text([x+dx,y+dy],id,19,'#614476',700,0,true);
  }
}
function labels(){
  const site=page==='site',w=west.surface,e=east.surface;
  if(site){
    note([0,35],'闻 欣 堂',36,ink,700);
    note([0,30],'礼堂主楼',20,'#604e36');
    note([0,4],'正门',20,ink,600);
    note([0,-11.14],'隆　基　大　道',24,ink,700,0,true);
    note([57.58,33.2],'博　雅　路',23,ink,600,-90);
    dimension([-16.59,63.25],[16.59,63.25],label(data.hall.modelWidth));
    dimension([13.7,0],[13.7,60.74],label(data.hall.modelDepth));
    note([33.6,1.3],'拱棚',16,ink,600,0,true);
    note([29.6,8.49],'侧门',16,ink,600,0,true);
  }
  if(page!=='east'){
    note([-32.62,47.1],'西侧露天场地',site?23:32,ink,700);
    note([-32.62,site?43.85:44.68],'单副简易羽毛球架',site?18:22);
    note([-32.62,site?41.21:43.02],'模型未绘标准边线',site?16:19);
    note(west.netCentre.map((v,i)=>i?v+(site?2.26:1.55):v),'6.10 m',site?17:20,teal,650,0,true);
    dimension([w[0],61.72],[w[2],61.72],label(w[2]-w[0]));
    dimension([-53.71,w[1]],[-53.71,w[3]],label(w[3]-w[1]));
    if(!site){
      for(const [p,label] of [[[-41,35.89],'双臂灯'],[[-40.82,30],'无靠背长凳'],[[-33.9,4.81],'隔车石'],[[-22.26,14.1],'西翼入口'],[[-10.67,29.4],'主楼西墙']])note(p,label,20,ink,500,0,true);
      path([[-43.4,35.89],[-45.66,35.89]],ink,1.4);
      path([[-44.15,30.0],[-45.11,28.84]],ink,1.4);
      path([[-33.9,4.12],[-29.91,.5]],ink,1.4);
      note([-61.,37.9],'西　侧　道　路',24,ink,600,-90);
      if(el('route').checked)note([-14.3,5.06],'折返坡道（推定）',18,ink,550,-90,true);
    }
  }
  if(page!=='west'){
    if(site){
      note([37.43,67.34],'东侧匹克球场',24,ink,700,0,true);
      note([37.43,64.39],'试排 2 × 2 片',18,ink,500,0,true);
    }else{
      note([57.53,33.2],'博　雅　路',26,ink,700,-90);
      note([12.4,32.5],'主楼东墙',24,ink,600,-90);
      note([18.78,13.74],'东翼',22);
      note([24.21,15.92],'网门',19,ink,600,0,true);
      path([[25.4,15.92],[27.58,14.28]],ink,1.4);
      const [x,y]=east.courts.at(-1).centre;
      dimension([x-east.width/2,y+7.87],[x+east.width/2,y+7.87],label(east.width,3));
      dimension([x+4.34,y-east.length/2],[x+4.34,y+east.length/2],label(east.length,4),-1);
      note([x,y+1.04],'非截击区',17,'white',500);
      note([x-1.54,y+4.31],'发球区',17,'white',500,-90);
      note([x+1.54,y+4.31],'发球区',17,'white',500,-90);
      note([x,y-7.75],'尺寸量至线外缘',17,ink,600);
      note([37.45,34.92],'网间通道',17,ink,600,0,true);
    }
    dimension([e[0],site?57.27:56.17],[e[2],site?57.27:56.17],label(e[2]-e[0]));
    const x=site?51.32:51.19;
    dimension([x,e[1]],[x,e[3]],label(e[3]-e[1]),-1);
  }
}
function furniture(){
  const {unit,rotation_deg}=Object.assign({},styles[page],data.frame),k=metric();
  const x=60,y=1202,span=k*unit;
  add('<rect x="28" y="1144" width="332" height="92" rx="9" fill="#fffef8" fill-opacity=".95"/>');
  for(let i=0;i<4;i++){
    add(`<rect data-scale="tick" x="${x+i*span/4}" y="${y}" width="${span/4}" height="12" fill="${i%2?paper:ink}" stroke="${ink}" stroke-width="1.6"/>`);
  }
  for(const i of [0,2,4])text([x+i*span/4,y-21],(i*unit/4)+(i===4?' m':''),19,ink,550);
  add(`<g transform="translate(1339 85) rotate(${rotation_deg})"><path d="M0 -21 L-16 47 L0 25 L16 47 Z" stroke="#fffef9" stroke-width="3" fill="#163e38"/><path d="M0 -9 L0 21 L10 34 Z" fill="#fffef8"/></g>`);
  text([1341,44],'北',21,ink,700,0,true);
  if(page==='site'){
    text([46,54],'01  /  场地关系',25,ink,650,0,true,'start');
    text([46,92],'面向礼堂，左西右东',19,ink,500,0,true,'start');
    text([1391,1214],'主楼正门中心为局部坐标原点　·　单位  m',18,ink,500,0,true,'end');
  }
}
function redraw(){
  output=[];linework();pickle();overlays();labels();furniture();
  drawing.innerHTML='<title>闻欣堂 · '+styles[page].label+'</title>'+output.join('')+'<g id="mark"></g>';
  updateTape();
}

function difference(rect){return label(rect[2]-rect[0]).slice(0,-2)+' × '+label(rect[3]-rect[1])}
function describe(){
  const w=west.surface,e=east.surface;
  const spans=data.sections.filter(s=>s.side==='east').map(s=>s.gap);
  const rows={
    site:['实拍确认用途 · 尺寸推定','正门的左右两侧',
       '沿隆基大道面向闻欣堂，左手是露天羽毛球架，右手绿色围网内是匹克球场。两处都与楼前的步道相连。',
       [['主楼宽度',label(data.hall.osmWidth)],['主楼进深',label(data.hall.modelDepth)],['西侧硬地',difference(w)],['东侧蓝色地坪',difference(e)],['入口正阶',data.hall.stairs.length+' 级（估计）']],
       '怎样确定场地宽度',
       '以地图中礼堂的主轮廓和道路轴线定标。模型东翼到博雅路之间留出 3 米步道，沿车道留人行道和约 '+num(spans[0])+' 至 '+label(spans[1])+' 的树带。打开「地图底图」可查看两端断面。'],
    west:['现场确认一副羽网','西侧露天场地',
       '从西翼的三块隔车石旁进去，可见一副简易羽网、无靠背长凳和白色双臂灯。积雪遮住了地面细节，模型保留整块硬地。',
       [['场地外接矩形',difference(w)],['简易球网',label(west.netWidth)+'（估计）'],['西侧林带','约 10 m'],['沿楼通行带',label(-16.59-w[2])],['隔车石','3 块']],
       '西侧路线',
       '沿主阶下的步道往西，再转向北。橙色实线可走到羽网前，虚线是为漫游设计的西翼折返坡道。雪下边线、坡道和场地北界仍需核实。'],
    east:['匹克球场 · 数量及朝向推定','四片试排',
       '东侧可见双开绿网门、深蓝场芯、浅蓝外场和低网。依主楼与博雅路的相对位置，试排为南北向两列两排。实拍没有覆盖全场。',
       [['外场地坪',difference(e)],['围网轴线',difference(east.meshAxes)],['单片外缘',num(east.width,3)+' × '+label(east.length,4)],['非截击区单侧',label(east.noVolley,4)],['网高 · 中心 / 端部',num(east.mid,4)+' / '+label(east.end,4)],['标线宽',num(east.line*1000,1)+' mm']],
       '四片能否放下',
       '每片连同缓冲区按 30 × 60 英尺计算。两列两排需 '+num(east.bufferWidth*2,3)+' × '+label(east.bufferLength*2,3)+'，小于围网范围。实际摆向、片数及网门宽度仍待全景确认。']
  }[page];
  for(const [id,i] of [['state',0],['place',1],['desc',2],['why',4],['basis',5]])el(id).textContent=rows[i];
  el('sizes').innerHTML=rows[3].map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+v+'</dd></div>').join('');
  for(const b of document.querySelectorAll('[data-map]'))b.setAttribute('aria-pressed',String(b.dataset.map===page));
  const s=styles[page];
  el('printed').textContent=s.label+'　1∶'+s.scale;
  el('scale').textContent='A3 横向按原尺寸打印，比例 1∶'+s.scale+'。图上 '+s.unit+' 米的标尺应长 '+(s.unit*1000/s.scale)+' 毫米。';
}
function updateTape(){
  output=[];
  const s=el('read');
  const list=(ends.length===1&&hover)?[...ends,hover]:ends;
  s.classList.toggle('active',tape);
  if(!tape)s.innerHTML='<b>按图量距</b>选择「两点量距」后点选两个位置。平面距离由模型坐标计算。';
  else if(!list.length)s.innerHTML='<b>选择起点</b>在图上点两下，读出两点间的水平距离。';
  else if(list.length===1)s.innerHTML='<b>选择终点</b>起点位于局部坐标（'+ends[0].map(v=>num(v)).join('，')+'）。';
  else{
    const dx=list[1][0]-list[0][0],dy=list[1][1]-list[0][1],d=Math.hypot(dx,dy),q=data.frame.rotation_deg*Math.PI/180;
    const ex=dx*Math.cos(q)-dy*Math.sin(q),ny=dy*Math.cos(q)+dx*Math.sin(q);
    const dir=(ex>=0?'向东 ':'向西 ')+label(Math.abs(ex))+'，'+(ny>=0?'向北 ':'向南 ')+label(Math.abs(ny));
    s.innerHTML='<b>'+label(d)+'</b>'+dir+(ends.length===2?'。再次点图可重新量距。':'。点按确定终点。');
    path(list,'#fff',9);path(list,'#a34c25',4.4,'11 7');
    const a=xy(...list[0]),b=xy(...list[1]);
    const x=Math.max(105,Math.min(1335,(a[0]+b[0])/2)),y=Math.max(32,Math.min(1228,(a[1]+b[1])/2-35));
    add(`<rect x="${x-86}" y="${y-25}" width="172" height="50" rx="10" fill="#78361e"/>`);
    text([x,y],label(d),26,'#fff',750);
  }
  for(const p of list)dot(p,8,'#ad4b21','#fff',3);
  el('mark').innerHTML=output.join('');
  el('clear').disabled=!ends.length;
}
function convert(e){
  const {x,y}=new DOMPoint(e.clientX,e.clientY).matrixTransform(drawing.getScreenCTM().inverse()),s=styles[page];
  return [(x-720)/metric()+s.cx,(630-y)/metric()+s.cy];
}
function measure(start){
  tape=start;drawing.classList.toggle('measure',tape);
  el('tape').setAttribute('aria-pressed',String(tape));
  el('tape').textContent=tape?'退出量距':'两点量距';
  ends=[];hover=null;updateTape();
}
drawing.onclick=e=>{
  if(!tape)return;
  if(ends.length===2)ends=[];
  ends.push(convert(e));hover=null;updateTape();
};
drawing.onpointermove=e=>{
  if(!tape||ends.length!==1||e.pointerType==='touch')return;
  hover=convert(e);updateTape();
};
drawing.onpointerleave=()=>{hover=null;updateTape()};
el('tape').onclick=()=>measure(!tape);
el('clear').onclick=()=>measure(true);
const frame=drawing.parentElement;
function zoom(on){
  const old=drawing.getBoundingClientRect();
  const cx=(frame.scrollLeft+frame.clientWidth/2)/old.width;
  const cy=(frame.scrollTop+frame.clientHeight/2)/old.height;
  frame.classList.toggle('zoomed',on);
  el('zoom').setAttribute('aria-pressed',String(on));
  el('zoom').textContent=on?'还原':'放大';
  const size=drawing.getBoundingClientRect();
  frame.scrollLeft=size.width*cx-frame.clientWidth/2;
  frame.scrollTop=size.height*cy-frame.clientHeight/2;
}
el('zoom').onclick=()=>zoom(!frame.classList.contains('zoomed'));
el('go').onclick=()=>window.print();
window.addEventListener('keydown',e=>{if(e.key==='Escape'){if(tape)measure(false);else zoom(false)}});
for(const x of document.querySelectorAll('input'))x.onchange=redraw;
for(const b of document.querySelectorAll('[data-map]'))b.onclick=()=>{
  zoom(false);page=b.dataset.map;ends=[];hover=null;describe();redraw();
};
describe();redraw();
