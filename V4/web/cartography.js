// North is up in both maps. Navigation destinations are outdoor standing points, not building centroids.
class CampusMap{
  constructor(guide,avatar,arrive){
    this.guide=guide;this.places=guide.places;this.avatar=avatar;this.arrive=arrive;
    this.list=$('results');this.canvas=$('mapCanvas');this.radar=$('radar');
    this.panel=$('mapDialog');this.active=-1;this.home=0;this.marks=[];this.pointers=new Map();
    this.area=$('mapArea');this.track=this.places.map((_,i)=>i);this.view=[-209,-37];
    this.build();
  }
  async load(){
    const url=URL.createObjectURL(new Blob([await bytesOf('guide.webp')],{type:'image/webp'}));
    const image=this.image=new Image();image.src=url;await image.decode();URL.revokeObjectURL(url);
    this.mini();
  }
  build(){
    const canvas=this.canvas;
    const offset=e=>{const r=canvas.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top]};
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
      if(this.panel.open){this.scale=Math.max(this.scale||0,this.minimum());this.draw();}
    }).observe(canvas);
  }
  minimum(){return Math.min(this.canvas.clientWidth/2160,this.canvas.clientHeight/1160);}
  open(){
    this.panel.showModal();
    $('query').value='';this.view=[-203,-27];this.scale=this.minimum()*1.085;
    this.active=-1;
    this.filter();this.list.scrollTop=0;
  }
  filter(){
    const q=$('query').value.trim().toLowerCase().replace(/[·・\s]/g,'');
    this.track=this.places.map((s,i)=>(s.name+s.alias).toLowerCase().replace(/[·・\s]/g,'').includes(q)?i:-1).filter(i=>i>=0);
    this.list.replaceChildren();
    $('placeCount').textContent=this.track.length+' 处地点';
    if(!this.track.length){
      const p=document.createElement('p');p.textContent='没有找到这个地点。试试「食堂」或「山」。';this.list.append(p);
    }
    for(const i of this.track){
      const s=this.places[i],a=document.createElement('button');
      a.type='button';a.title=s.note;a.setAttribute('aria-label','前往'+s.name);
      const d=Math.round(len(s.pose[0]-this.avatar.x,s.pose[1]-this.avatar.y));
      const far=d>999?(d/1000).toFixed(1)+' 公里':d+' 米';
      a.innerHTML=`<img alt="" loading="lazy" src="${s.image}"><span class="listCopy"><strong>${s.name}</strong><small>${s.fly?'空中视角':'地面视角'} · ${d<3?'当前位置':far}</small></span>${icon('right')}`;
      a.onclick=()=>this.arrive(i);
      a.onmouseenter=a.onfocus=()=>{this.active=i;this.draw();};
      a.onmouseleave=()=>{this.active=-1;this.draw();};
      this.list.append(a);
    }
    this.active=this.track.length===1?this.track[0]:-1;
    if(this.active>=0){
      const spot=this.places[this.active],p=this.active===9?spot.pose:spot.p;
      this.view=p.slice(0,2);
    }else if(!q){this.view=[-203,-27];this.scale=this.minimum()*1.085;}
    this.draw();
  }
  zoom(k,px=this.canvas.clientWidth/2,py=this.canvas.clientHeight/2){
    const old=this.scale,next=clamp(k*old,this.minimum()*.94,4.8);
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
    if(avatar.mode==='fly'||avatar.mode==='tour'){
      $('heightWrap').hidden=false;$('heightM').textContent=h<10?h.toFixed(1):Math.round(h);
    }else $('heightWrap').hidden=true;
    if(this.radar.offsetWidth>0&&avatar.options.minimap){
      const c=this.radar.getContext('2d'),w=this.radar.width;
      const s=clamp(1.17-((h-5)/240),.38,1.17);
      this.background(c,w,w,avatar.x,avatar.y,s);
      if(avatar.way.length){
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
    if(avatar.x<-786&&h<96&&index!==19)index=8;
    this.current=index;
    let title=dmin<166||avatar.x<-780?this.places[index].name:'榆中校区';
    if(avatar.mode==='tour')title=this.chapter||title;
    $('placeName').textContent=title;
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
    this.view[0]=clamp(this.view[0],-1330,798);this.view[1]=clamp(this.view[1],-491,460);
    const map=this.background(ctx,w,h,...this.view,s);
    const span=s*100>140?20:s*100>77?50:s*100<36?200:100;
    $('scaleLabel').style.width=Math.round(span*s)+'px';$('scaleLabel').textContent=span+' m';
    const p=this.avatar,selected=this.active;
    const small=w<490||h<330;
    const positions=[],seen=[],pins=[];
    const blocks=[this.area.querySelector('.zoomControls'),$('myPosition'),$('scaleLabel'),this.area.querySelector('.navStamp')].map(el=>[el.offsetLeft,el.offsetTop,el.offsetWidth,el.offsetHeight]);
    const size=small?11:13;
    ctx.font=`600 ${size}px -apple-system, "Microsoft YaHei","Noto Sans CJK SC",sans-serif`;
    ctx.textAlign='center';ctx.textBaseline='middle';ctx.lineJoin='round';
    this.marks=[];
    for(const idx of this.track){
      const spot=this.places[idx],anchor=idx===9?spot.pose:spot.p;
      const [x,y]=map(...anchor);
      if(x<-12||y<-12||x>w+12||y>h+12)continue;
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
    this.marker(ctx,...map(p.x,p.y),small?.74:.9);
  }
}

