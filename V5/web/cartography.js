// North is up in both maps. Navigation destinations are outdoor standing points, not building centroids.
class CampusMap{
  constructor(guide,avatar,arrive){
    this.guide=guide;this.places=guide.places;this.avatar=avatar;
    this.walking=this.lenses=false;this.arrive=i=>arrive(i,this.walking,this.lenses);
    this.list=$('results');this.canvas=$('mapCanvas');this.radar=$('radar');
    this.panel=$('mapDialog');this.active=-1;this.home=0;this.marks=[];this.pointers=new Map();
    this.area=$('mapArea');this.track=this.places.map((_,i)=>i);this.view=[-209,-37];
    this.plan=null;this.pendingPlan=this.preferred=-1;
    this.build();
    this.panel.addEventListener('close',()=>this.dropPlan());
  }
  async load(){
    const url=URL.createObjectURL(new Blob([await bytesOf('guide.webp')],{type:'image/webp'}));
    const image=this.image=new Image();image.src=url;await image.decode();URL.revokeObjectURL(url);
    this.mini();
  }
  build(){
    const canvas=this.canvas;
    const offset=e=>{const r=canvas.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top]};
    $('mapInstant').onclick=()=>this.travelMode(false);
    $('mapWalk').onclick=()=>this.travelMode(true);
    $('mapViews').onclick=()=>this.travelMode(false,true);
    $('shotFilter').onclick=e=>{
      const which=e.target.closest('button')?.dataset.kind;
      if(!which)return;
      this.filterShots(which);this.filter();this.list.scrollTop=0;
    };
    $('query').oninput=()=>this.filter();
    $('query').onkeydown=e=>{
      if(e.key==='Enter'&&!e.isComposing&&this.track.length)this.arrive(this.track[0]);
      if(e.key==='ArrowDown')this.list.querySelector('button')?.focus();
    };
    $('zoomIn').onclick=()=>this.zoom(1.47);
    $('zoomOut').onclick=()=>this.zoom(.675);
    $('myPosition').onclick=()=>{
      this.view=[this.avatar.x,this.avatar.y];this.scale=Math.max(this.minimum()*2.74,.94);this.draw();
    };
    canvas.onwheel=e=>{e.preventDefault();this.zoom(Math.exp(-e.deltaY*.0019),...offset(e));};
    canvas.onpointerdown=e=>{
      canvas.setPointerCapture(e.pointerId);const [x,y]=offset(e);
      this.pointers.set(e.pointerId,[x,y]);
      this.start=[x,y];this.travel=this.pointers.size>1;this.was=null;
    };
    canvas.onpointermove=e=>{
      const [x,y]=offset(e);
      const prev=this.pointers.get(e.pointerId);
      if(!prev){
        const hit=this.hit(x,y);
        canvas.style.cursor=hit>=0?'pointer':'grab';
        if(this.active!==hit){this.active=hit;this.draw();}
        return;
      }
      this.pointers.set(e.pointerId,[x,y]);
      if(this.pointers.size===2){
        const [a,b]=[...this.pointers.values()],d=len(a[0]-b[0],a[1]-b[1]);
        if(this.was)this.zoom(d/this.was,(a[0]+b[0])/2,(a[1]+b[1])/2);
        this.was=d;this.travel=true;return;
      }
      const dx=x-prev[0],dy=y-prev[1];
      this.view[0]-=dx/this.scale;this.view[1]+=dy/this.scale;
      if(len(x-this.start[0],y-this.start[1])>6)this.travel=true;
      this.active=-1;this.draw();
    };
    canvas.onlostpointercapture=canvas.onpointercancel=e=>{this.pointers.delete(e.pointerId);this.was=null;};
    canvas.onpointerup=e=>{
      if(!this.pointers.has(e.pointerId))return;
      this.pointers.delete(e.pointerId);this.was=null;
      if(!this.travel&&this.pointers.size===0){
        const id=this.hit(...offset(e));if(id>=0)this.arrive(id);
      }
    };
    new ResizeObserver(()=>{
      if(this.panel.open){this.scale=Math.max(this.scale||0,this.minimum());this.fitPlan();this.draw();}
    }).observe(canvas);
  }
  minimum(){return Math.min(this.canvas.clientWidth/3180,this.canvas.clientHeight/1180);}
  get entries(){return this.lenses?this.guide.views:this.places;}
  filterShots(type){
    this.shotKind=type;
    for(const b of $('shotFilter').children)b.setAttribute('aria-pressed',String(b.dataset.kind===type));
  }
  travelMode(walking,lenses=false){
    this.dropPlan();this.walking=walking;this.lenses=lenses;
    $('mapWalk').setAttribute('aria-pressed',String(walking));
    $('mapInstant').setAttribute('aria-pressed',String(!walking&&!lenses));
    $('mapViews').setAttribute('aria-pressed',String(lenses));
    $('shotFilter').hidden=!lenses;
    this.filterShots('all');
    $('query').placeholder=lenses?'搜「雪后」、楼名或镜号':'搜索地点，如「昆仑堂」';
    this.filter();this.list.scrollTop=0;
  }
  open(){
    this.panel.showModal();
    $('query').value='';this.view=[-51,-28];this.scale=this.minimum()*1.42;
    this.active=-1;
    this.travelMode(false);
  }
  dropPlan(){
    clearTimeout(this.timer);this.pendingPlan=-1;this.plan=null;
    $('pathInfo').hidden=true;
  }
  // Sample the actual route, including intermediate dips that never show
  // up in its start/end height difference. Keep those endpoints unchanged.
  static profile(nav,path){
    const at=[0];
    for(let i=1;i<path.length;i++){
      const a=path[i-1],b=path[i];
      at.push(at[i-1]+len(b[0]-a[0],b[1]-a[1]));
    }
    const distance=at[at.length-1];
    const stride=Math.max(1,Math.ceil(distance/(64*.4))),n=64*stride;
    const raw=new Float64Array(n+1),levels=[];
    for(let i=0,j=1;i<=n;i++){
      const d=distance*(i/n);
      while(j<path.length-1&&at[j]<=d)j++;
      const a=path[j-1],b=path[j],f=(d-at[j-1])/Math.max(.000001,at[j]-at[j-1]);
      raw[i]=nav.floor(mix(a[0],b[0],f),mix(a[1],b[1],f));
    }
    // A short symmetric filter suppresses centimetre-scale quantization
    // between paved tiles while preserving the rise of stairs and ramps.
    let climb=0,descent=0,prev=raw[0];
    for(let i=0;i<=n;i++){
      const h=i===0||i===n?raw[i]:(raw[Math.max(0,i-2)]+4*raw[i-1]+6*raw[i]+4*raw[i+1]+raw[Math.min(n,i+2)])/16;
      if(h>=prev)climb+=h-prev;else descent+=prev-h;
      if(i%stride===0)levels.push(h);
      prev=h;
    }
    return {distance,levels,rise:raw[n]-raw[0],climb,descent};
  }
  fitPlan(){
    if(!this.plan||this.preferred!==this.plan.id)return;
    const c=this.canvas,w=c.clientWidth,h=c.clientHeight;
    if(!w||!h)return;
    const {x,y,way}=this.plan;
    let left=x,right=x,bottom=y,top=y;
    for(const [a,b] of way){
      left=Math.min(left,a);right=Math.max(right,a);
      bottom=Math.min(bottom,b);top=Math.max(top,b);
    }
    const info=$('pathInfo');
    info.classList.toggle('slim',w<451);
    // The zoom buttons sit at the bottom on phones, and on the right
    // on desktop. Leave enough room for the start marker in both cases.
    const zoom=this.area.querySelector('.zoomControls'),row=zoom.offsetWidth>zoom.offsetHeight;
    const above=Math.min(.49*h,info.offsetTop+info.offsetHeight+16);
    const below=Math.min(.37*h,row?h-zoom.offsetTop+15:62);
    const west=Math.min(50,.14*w),east=row?west:w-zoom.offsetLeft+18;
    const sx=(w-west-east)/Math.max(1,right-left);
    const sy=(h-above-below)/Math.max(1,top-bottom);
    this.scale=clamp(Math.min(sx,sy),this.minimum()*.33,3.4);
    this.view=[(left+right)/2+(east-west)*.5/this.scale,(bottom+top)/2+(above-below)*.5/this.scale];
  }
  preview(id){
    if(!this.walking||id<0){if(this.pendingPlan!==-1)this.dropPlan();return;}
    if(this.pendingPlan===id)return;
    this.dropPlan();
    this.pendingPlan=id;
    // A* can be expensive on older phones. Coalesce pointer events and reuse
    // the result on departure if the starting position is still identical.
    this.timer=setTimeout(()=>{
      if(!this.panel.open||!this.walking||this.pendingPlan!==id)return;
      const p=this.avatar,goal=this.places[id];
      const [x,y]=p.mode==='walk'?[p.x,p.y]:p.landing();
      if(len(x-goal.pose[0],y-goal.pose[1])<.5)return;
      const way=p.route.campus([x,y],goal.pose);
      if(!way.length)return;
      const path=[[x,y],...way],profile=CampusMap.profile(p.nav,path);
      const {distance,levels,rise,climb,descent}=profile;
      this.plan={id,x,y,way,...profile};
      const min=Math.min(...levels),max=Math.max(...levels);
      const points=levels.map((n,i)=>(2+i*1.75).toFixed(1)+' '+(17.5-(n-(min+max)*.5)*28/Math.max(1,max-min)).toFixed(1));
      const mark='M'+points.join(' L');
      $('pathLine').setAttribute('d',mark);
      $('pathArea').setAttribute('d',mark+' V34 H2 Z');
      $('pathTitle').textContent='步行至'+goal.name;
      // Round the displayed totals together so that up minus down equals net.
      const net=Math.round(Math.abs(rise)*10)*Math.sign(rise);
      const up=Math.round((10*(climb+descent)+net)/2),down=up-net;
      $('pathStats').textContent=Math.ceil(distance)+' m　·　'+(net===0?'基本等高':(net>0?'净上升 ':'净下降 ')+(Math.abs(net)/10).toFixed(1)+' m');
      $('pathTotals').textContent='爬升 '+(up/10).toFixed(1)+' m　下降 '+(down/10).toFixed(1)+' m';
      $('pathInfo').hidden=false;
      this.fitPlan();
      this.draw();
    },this.preferred===id?65:175);
  }
  filter(){
    this.dropPlan();
    const clean=text=>text.trim().toLowerCase().replace(/[·・\s]/g,'');
    const q=clean($('query').value);
    this.track=this.entries.map((s,i)=>{
      if(this.lenses&&this.shotKind!=='all'&&Boolean(s.field)!==(this.shotKind==='field'))return -1;
      return !(s.fly&&this.walking)&&clean(s.name+s.alias).includes(q)?i:-1;
    }).filter(i=>i>=0);
    // On touch screens, an exact search such as 东门 should give a route
    // even when aliases of other places also include that word.
    this.preferred=this.track.length===1?this.track[0]:-1;
    if(q&&this.walking&&this.track.length>1){
      const k=this.track.findIndex(i=>clean(this.entries[i].name)===q);
      if(k>=0){
        this.preferred=this.track[k];
        if(k>0)this.track.unshift(this.track.splice(k,1)[0]);
      }
    }
    this.list.replaceChildren();
    $('placeCount').textContent=this.track.length+(this.lenses?' 个机位':' 处地点');
    if(!this.track.length){
      const p=document.createElement('p');p.textContent=this.lenses?'试试搜「雪后」「东门」或「173139」。':this.walking?'没有匹配的步行地点。切到「直接到达」可以查看空中视角。':'没有找到这个地点。试试「食堂」或「山」。';this.list.append(p);
    }
    for(const i of this.track){
      const s=this.entries[i],a=document.createElement('button');
      a.type='button';a.title=s.note;a.setAttribute('aria-label','前往'+s.name+(s.take?' '+s.take:''));
      const d=Math.round(len(s.pose[0]-this.avatar.x,s.pose[1]-this.avatar.y));
      const far=d>999?(d/1000).toFixed(1)+' 公里':d+' 米';
      a.innerHTML=`<img alt="" loading="lazy" src="${s.image}"><span class="listCopy"><strong>${s.name}</strong><small>${this.walking?'直线距离':s.fly?'空中视角':'地面视角'} · ${d<3?'当前位置':far}</small></span>${icon('right')}`;
      if(s.take){
        a.dataset.take=s.take;if(s.field)a.classList.add("fieldShot");
        a.querySelector('strong').textContent=s.name;
        a.querySelector('small').textContent=s.field?'雪后 '+s.take.slice(-2)+'  ·  步行机位 '+s.slot:s.slot+' 号  ·  '+s.take;
      }
      a.onclick=()=>this.arrive(i);
      a.onmouseenter=a.onfocus=()=>{this.active=i;this.draw();};
      a.onmouseleave=()=>{this.active=-1;this.draw();};
      this.list.append(a);
    }
    this.active=this.preferred;
    if(this.active>=0){
      const spot=this.entries[this.active],p=this.active===9?spot.pose:spot.p;
      this.view=p.slice(0,2);
    }else if(!q){this.view=[-51,-28];this.scale=this.minimum()*1.42;}
    this.draw();
  }
  zoom(k,px=this.canvas.clientWidth/2,py=this.canvas.clientHeight/2){
    const old=this.scale,next=clamp(k*old,this.minimum()*(this.plan ? .33 : .94),4.8);
    this.scale=next;
    this.view[0]+=(px-this.canvas.clientWidth/2)*(1/old-1/next);
    this.view[1]-=(py-this.canvas.clientHeight/2)*(1/old-1/next);
    this.draw();
  }
  background(ctx,w,h,x,y,s){
    const [x0,y0,x1,y1]=this.guide.bounds;
    ctx.fillStyle='#dbe6ce';ctx.fillRect(0,0,w,h);
    const xw=w/2+(x0-x)*s,yt=h/2+(y-y1)*s;
    if(this.image?.complete)ctx.drawImage(this.image,xw,yt,(x1-x0)*s,(y1-y0)*s);
    return (a,b)=>[w/2+(a-x)*s,h/2+(y-b)*s];
  }
  marker(ctx,a,b,ratio=1){
    const p=this.avatar;
    ctx.save();ctx.translate(a,b);ctx.scale(ratio,ratio);ctx.rotate(-Math.PI/2-p.yaw);
    const cone=ctx.createRadialGradient(0,0,3,0,0,65);
    cone.addColorStop(0,'rgba(18,88,70,.36)');cone.addColorStop(1,'rgba(18,88,70,.02)');
    ctx.fillStyle=cone;ctx.beginPath();ctx.moveTo(0,0);ctx.arc(0,0,65,-Math.PI/2-.63,-Math.PI/2+.63);ctx.closePath();ctx.fill();
    ctx.fillStyle='#12634f';ctx.lineWidth=2.1;ctx.strokeStyle='#fffef6';ctx.lineJoin='round';
    ctx.shadowColor='#152e287a';ctx.shadowBlur=5;
    ctx.beginPath();ctx.moveTo(0,-13);ctx.lineTo(9,9);ctx.lineTo(0,5);ctx.lineTo(-9,9);ctx.closePath();ctx.fill();ctx.stroke();
    ctx.restore();
  }
  mini(){
    const avatar=this.avatar;
    const h=avatar.z-avatar.nav.floor(avatar.x,avatar.y);
    $('heightWrap').hidden=false;
    if(avatar.mode==='fly'||avatar.mode==='tour'){
      $('heightName').textContent='离地';
      $('heightM').textContent=h<10?h.toFixed(1):Math.round(h);
    }else{
      const dz=avatar.nav.floor(avatar.x,avatar.y)-this.guide.gateHeight;
      $('heightName').textContent='相对东门';
      $('heightM').textContent=Math.abs(dz)<.05?'0.0':(dz>0?'+':'')+dz.toFixed(1);
    }
    if(this.radar.offsetWidth>0&&avatar.options.minimap){
      const c=this.radar.getContext('2d'),w=this.radar.width;
      const path=this.street?.active?this.street.trail:null;
      const s=path?clamp(w*.42/path.length,1.17,4.8):clamp(1.17-((h-5)/240),.38,1.17);
      const map=this.background(c,w,w,avatar.x,avatar.y,s);
      if(path){
        const line=path.line,forward=this.street.forward;
        const leg=(a,color,stroke)=>{
          c.beginPath();a.forEach(xy=>c.lineTo(...map(...xy)));
          c.strokeStyle=color;c.lineWidth=stroke;c.stroke();
        };
        c.save();c.lineCap=c.lineJoin='round';
        leg(line,'#fffff4',9);leg(line,'#608678',5);
        leg([[avatar.x,avatar.y],...path.targets(this.street.station,forward)],'#c26526',6);
        c.beginPath();c.arc(...map(...line[forward?line.length-1:0]),8,0,Math.PI*2);
        c.fillStyle='#c26526';c.fill();c.strokeStyle='#fffef4';c.lineWidth=3;c.stroke();
        c.restore();
      }else if(avatar.way.length){
        c.beginPath();c.moveTo(w/2,w/2);
        for(let [x,y] of avatar.way)c.lineTo(w/2+(x-avatar.x)*s,w/2-(y-avatar.y)*s);
        c.lineCap='round';c.strokeStyle='#cf7745';c.lineWidth=4;c.stroke();
      }
      this.marker(c,w/2,w/2,2.14);
    }
    let index=this.home,dmin=Infinity;
    for(let j=0;j<this.places.length;j++){
      const spot=this.places[j];
      const d=len(spot.pose[0]-avatar.x,spot.pose[1]-avatar.y,spot.pose[2]-avatar.z);
      let r=len(spot.p[0]-avatar.x,spot.p[1]-avatar.y);
      if(spot.fly&&h<20)r=Infinity;
      const value=Math.min(d*1.23,r)-(j===this.home?6:0);
      if(value<dmin){dmin=value;index=j;}
    }
    if(avatar.x<-786&&h<96&&dmin>70)index=8;
    this.current=index;
    let title=dmin<166||avatar.x<-780?this.places[index].name:'榆中校区';
    if(avatar.mode==='tour')title=this.chapter||title;
    if(this.shot)title=this.shot.name+' · 机位 '+this.shot.slot;
    $('placeName').textContent=title;
    if(this.onUpdate)this.onUpdate();
  }
  hit(x,y){
    for(let j=this.marks.length-1;j>=0;j--){
      const [i,left,top,w,h]=this.marks[j];
      if(x>=left&&x<=left+w&&y>=top&&y<=top+h)return i;
    }
    return -1;
  }
  draw(){
    if(!this.panel.open)return;
    const c=this.canvas,ctx=c.getContext('2d'),dpr=Math.min(2,devicePixelRatio);
    const w=c.clientWidth,h=c.clientHeight,s=this.scale;
    if(!(w>0&&h>0&&s>0))return;
    if(c.width!==Math.round(w*dpr)||c.height!==Math.round(h*dpr)){c.width=Math.round(w*dpr);c.height=Math.round(h*dpr);}
    ctx.setTransform(dpr,0,0,dpr,0,0);
    this.view[0]=clamp(this.view[0],-1330,1510);this.view[1]=clamp(this.view[1],-491,460);
    const map=this.background(ctx,w,h,...this.view,s);
    const span=s*100>140?20:s*100>77?50:s*100<36?200:100;
    $('scaleLabel').style.width=Math.round(span*s)+'px';$('scaleLabel').textContent=span+' m';
    const p=this.avatar,selected=this.active>=0?this.active:this.preferred;
    this.preview(selected);
    const trace=this.plan||p;
    if(trace.way.length){
      ctx.beginPath();ctx.moveTo(...map(trace.x,trace.y));
      for(const a of trace.way)ctx.lineTo(...map(...a));
      ctx.lineJoin='round';ctx.lineCap='round';
      ctx.strokeStyle='#fffdf3';ctx.lineWidth=6;ctx.stroke();
      ctx.strokeStyle='#b45a29';ctx.lineWidth=3.5;ctx.stroke();
    }
    const small=w<490||h<330;
    const positions=[],seen=[],pins=[];
    const blocks=[this.area.querySelector('.zoomControls'),$('myPosition'),$('scaleLabel'),this.area.querySelector('.navStamp')].map(el=>[el.offsetLeft,el.offsetTop,el.offsetWidth,el.offsetHeight]);
    if(!$('pathInfo').hidden){
      $('pathInfo').classList.toggle('slim',w<451);
      const box=$('pathInfo').getBoundingClientRect(),rect=c.getBoundingClientRect();
      blocks.push([box.left-rect.left,box.top-rect.top,box.width,box.height]);
    }
    const size=small?11:13;
    ctx.font=`600 ${size}px -apple-system, "Microsoft YaHei","Noto Sans CJK SC",sans-serif`;
    ctx.textAlign='center';ctx.textBaseline='middle';ctx.lineJoin='round';
    this.marks=[];
    for(const idx of this.track){
      const spot=this.entries[idx],anchor=this.walking||idx===9?spot.pose:spot.p;
      const [x,y]=map(...anchor);
      if(x<-12||y<-12||x>w+12||y>h+12)continue;
      if(this.lenses&&(selected<0||selected===idx)){
        const [a,b]=map(...spot.target),dir=Math.atan2(b-y,a-x),f=spot.fov*Math.PI/360;
        const r=selected===idx?clamp(Math.hypot(b-y,a-x),48,220):28;
        ctx.save();ctx.translate(x,y);ctx.beginPath();ctx.moveTo(0,0);
        ctx.arc(0,0,r,dir-f,dir+f);ctx.closePath();
        ctx.fillStyle=selected===idx?'#df8f3159':'#16575444';ctx.fill();
        ctx.lineWidth=1;ctx.strokeStyle=selected===idx?'#b56826':'#16575488';ctx.stroke();ctx.restore();
      }
      positions.push({idx,x,y,name:spot.name});
    }
    positions.sort((a,b)=>(a.idx===selected?-1:b.idx===selected?1:0));
    for(const {idx,x,y,name} of positions){
      const active=idx===selected;
      const bw=ctx.measureText(name).width+14,bh=small?20:24;
      let chosen;
      const options=[[x,y-19],[x,y+19],[x+bw/2+8,y],[x-bw/2-8,y],[x+bw/2+3,y-22],[x-bw/2-3,y+22]];
      for(let [mx,my] of options){
        if(mx-bw/2<4||mx+bw/2>w-4||my-bh/2<4||my+bh/2>h-4)continue;
        if(blocks.some(([l,t,w,h])=>mx+bw*.5>=l-4&&mx-bw*.5<=l+w+4&&my+bh*.5>=t-4&&my-bh*.5<=t+h+4))continue;
        if(!active&&seen.some(([a,b,r])=>Math.abs(mx-a)<(bw+r)/2+2&&Math.abs(my-b)<bh+2))continue;
        if(!active&&positions.some(q=>q.idx!==idx&&Math.abs(mx-q.x)<bw/2+5&&Math.abs(my-q.y)<bh/2+5))continue;
        chosen=[mx,my,bw];seen.push(chosen);break;
      }
      if(chosen)pins.push({idx,x,y,name,mx:chosen[0],my:chosen[1],bw,bh});
      ctx.fillStyle=active?'#c07127':'#264e41';ctx.strokeStyle='#fffef1';ctx.lineWidth=1.9;
      ctx.beginPath();ctx.arc(x,y,active?6.5:4.5,0,TAU);ctx.fill();ctx.stroke();
      this.marks.push([idx,x-9,y-9,18,18]);
    }
    for(const {idx,x,y,name,mx,my,bw,bh} of pins.reverse()){
      const active=idx===selected;
      ctx.fillStyle=active?'#1a493e':'rgba(255,254,245,.94)';
      ctx.shadowColor='#23351827';ctx.shadowBlur=6;ctx.shadowOffsetY=2;
      ctx.beginPath();
      if(ctx.roundRect)ctx.roundRect(mx-bw/2,my-bh/2,bw,bh,bh*.45);
      else ctx.rect(mx-bw/2,my-bh/2,bw,bh);
      ctx.fill();ctx.shadowBlur=ctx.shadowOffsetY=0;ctx.shadowColor='transparent';
      ctx.fillStyle=active?'#fffdf1':'#24493f';ctx.fillText(name,mx,my+.5);
      this.marks.push([idx,mx-bw/2,my-bh/2,bw,bh]);
    }
    this.marker(ctx,...map(trace.x,trace.y),small?.74:.9);
  }
}
