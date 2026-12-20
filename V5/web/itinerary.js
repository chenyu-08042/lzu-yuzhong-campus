// One piecewise-linear route shared by the terrain chart, walking and the
// minimap. A deep link contains only a route ID and horizontal station in metres.
class StreetLine{
  constructor(record){
    this.record=record;this.line=record.line;
    this.s=[0];
    for(let i=1;i<this.line.length;i++){
      const [a,b]=this.line[i-1],[x,y]=this.line[i];
      this.s.push(this.s[i-1]+Math.hypot(x-a,y-b));
    }
    this.length=this.s[this.s.length-1];
  }
  point(d){
    d=clamp(d,0,this.length);
    let i=0,j=this.s.length-1;
    while(i<j-1){const k=(i+j)>>1;if(this.s[k]<=d)i=k;else j=k;}
    const t=(d-this.s[i])/(this.s[j]-this.s[i]),[x,y]=this.line[i],[a,b]=this.line[j];
    return [mix(x,a,t),mix(y,b,t)];
  }
  pose(nav,d,forward){
    const [x,y]=this.point(d);
    const span=Math.min(1.97,this.length*.13);
    const a=this.point(d-(d+span>this.length?span:.12)),b=this.point(d+(d<span?span:Math.min(span,this.length-d)));
    const h=nav.floor(x,y),rise=nav.floor(...b)-nav.floor(...a);
    const g=forward?1:-1;
    const slope=Math.atan2(g*rise,Math.hypot(a[0]-b[0],a[1]-b[1]));
    return {x,y,z:h+EYE,yaw:Math.atan2(g*(a[1]-b[1]),g*(a[0]-b[0])),pitch:clamp(slope*.57-.175,-.42,.08)};
  }
  nearest(x,y){
    let pos=0,error=Infinity;
    for(let i=1;i<this.line.length;i++){
      const [a,b]=this.line[i-1],[u,v]=this.line[i],dx=u-a,dy=v-b;
      const t=clamp(((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy),0,1);
      const gap=Math.hypot(x-a-t*dx,y-b-t*dy);
      if(gap<error){pos=mix(this.s[i-1],this.s[i],t);error=gap;}
    }
    return [pos,error];
  }
  targets(s,forward){
    const result=[];
    for(let j=0;j<this.line.length;j++){
      const i=forward?j:this.line.length-1-j;
      if((this.s[i]-s)*(forward?1:-1)>.028)result.push(this.line[i]);
    }
    return result;
  }
}
class WalkProfiles{
  constructor(game,paths){
    this.game=game;this.p=game.p;this.active=false;game.map.street=this;
    this.trails=paths.map(p=>new StreetLine(p));
    const selector=$('trailList'),groups=new Map();
    for(const route of this.trails){
      const r=route.record;
      if(!groups.has(r.kind)){
        const group=document.createElement('optgroup');group.label=r.kind;
        groups.set(r.kind,group);selector.append(group);
      }
      const option=document.createElement('option');
      option.value=r.id;option.textContent=r.name;groups.get(r.kind).append(option);
    }
    $('trailMap').onclick=()=>this.open();
    $('trailOut').onclick=()=>this.leave();
    $('trailPlay').onclick=()=>this.toggle();
    $('trailReverse').onclick=()=>this.flip();
    $('trailSlide').oninput=e=>{
      this.pause();this.set(+e.target.value/10000*this.trail.length);
    };
    $('trailSlide').onchange=()=>$('view').focus({preventScroll:true});
    selector.onchange=()=>this.open(selector.value,0);
    for(const key of ['trailPlay','trailReverse'])$(key).onpointerup=e=>e.currentTarget.blur();
    window.addEventListener('blur',()=>{if(this.active)this.pause();});
  }
  suggested(){
    const {x,y}=this.p;
    for(const [i,r] of GUIDE.places.entries()){
      if(r.walks?.length&&Math.hypot(x-r.pose[0],y-r.pose[1])<4.5){
        const found=this.trails.find(t=>t.record.id==='walk-'+(i+1)+'-1');
        if(found)return [found,0];
      }
    }
    let pos=0,error=Infinity,chosen;
    for(const route of this.trails){
      const [u,gap]=route.nearest(x,y);
      if(gap<error-.001){chosen=route;error=gap;pos=u;}
    }
    return [chosen,pos];
  }
  link(fragment){
    const match=/^#trail=([a-z0-9-]{1,24}),(\d{1,5}(?:\.\d{1,5})?)$/.exec(fragment);
    if(match)this.open(match[1],+match[2]);
  }
  open(id=null,station=0){
    const g=this.game;
    const [trail,d]=id?[this.trails.find(q=>q.record.id===id),station]:this.suggested();
    if(!trail||!Number.isFinite(d))return;
    g.openPanel?.close();g.openPanel=null;g.input.unlock();
    if(g.touring)g.finish(false);
    g.showHud(true);g.leaveView();g.finishLevel();g.input.release();
    this.clearStop();this.active=true;this.running=false;this.turn=null;
    this.trail=trail;this.forward=d<trail.length-.18;
    this.p.mode='walk';this.p.roll=0;this.p.fov=g.opt.fov;
    $('trailList').value=trail.record.id;
    document.body.classList.add('ontrail');$('trailPanel').hidden=false;
    this.views();this.plot();this.set(d);
    g.updateMode();g.map.mini();g.force=true;
    $('view').focus({preventScroll:true});
  }
  leave(){
    if(!this.active)return;
    if(this.running)this.p.clear();
    this.clearStop();this.running=this.active=false;this.turn=null;
    $('trailPanel').hidden=true;document.body.classList.remove('ontrail');
    this.game.approachID=null;this.game.lastMap=-1;this.game.touch();
  }
  // Viewing stops are opt-in. A stop keeps the character on the actual
  // pavement, even when the reference photographer stood in the road.
  views(){
    const holder=$('trailStops');
    holder.replaceChildren();
    const trail=this.trail;
    const stops=trail.record.id==='juyuan'
      ?[['菊园','FIELD-01'],['教工楼','FIELD-02'],['路口','FIELD-03'],['六柱门廊','FIELD-04']]
      :trail.record.id==='winter'
      ?[['羽网',55],['闻欣',17],['贺兰',26],['展翅',28],['天山',5],['秦岭',25],['砖拱',7]]:[];
    for(const [text,key] of stops){
      const sight=Number.isInteger(key)?GUIDE.places[key-1]:GUIDE.views.find(q=>q.take===key);
      if(!sight)continue;
      const [nearest,gap]=trail.nearest(...sight.pose);
      if(gap>9)continue;
      // Look up from under the willow: its summer canopy covers the rooftop
      // sign at the nearest station. This offset follows the same graded path.
      const hall=key===17,d=hall?Math.max(0,nearest-7.4):nearest;
      const button=document.createElement('button');
      button.type='button';button.textContent=text;
      button.title='停下看'+sight.name+' · '+Math.round(d)+' 米';
      button.setAttribute('aria-label',button.title);
      button.onclick=()=>{
        this.pause();
        if(d<.17||d>trail.length-.17)this.forward=d<trail.length*.5;
        this.set(d);
        const p=this.p,[x,y,z]=sight.target;
        p.yaw=Math.atan2(p.y-y,p.x-x);
        p.pitch=Math.atan2((hall?20.4:z)-p.z,Math.hypot(p.x-x,p.y-y));
        if(hall&&p.fov<96){
          this.stopLens={before:p.fov,start:96,last:96};p.fov=96;
        }
        this.stopButton=button;button.setAttribute('aria-current','location');
        this.game.force=true;this.game.lastMap=-1;this.game.touch();
        $('view').focus({preventScroll:true});
      };
      holder.append(button);
    }
    holder.hidden=!holder.childElementCount;
  }
  clearStop(turning=false){
    this.stopButton?.removeAttribute('aria-current');
    this.stopButton=null;
    // Respect a manual zoom. Otherwise ease out of the wide-angle stop
    // with the turn, or restore the previous lens on a direct jump.
    const lens=this.stopLens;
    if(!lens)return;
    if(this.p.fov===lens.last){
      if(turning){lens.start=lens.last;return;}
      this.p.fov=lens.before;
    }
    this.stopLens=null;
  }
  align(resume){
    this.clearStop(true);
    const pose=this.trail.pose(this.p.nav,this.station,this.forward);
    const {yaw,pitch}=this.p;
    this.turn={target:yaw+shortest(yaw,pose.yaw),end:pose.pitch,yaw,pitch,t:0,resume};
    if(matchMedia('(prefers-reduced-motion: reduce)').matches)this.turn.t=1;
    this.update();this.game.touch();
  }
  plot(){
    const profile=this.trail,nav=this.p.nav;
    const data=Array.from({length:241},(_,j)=>nav.floor(...profile.point(profile.length*j/240)));
    const min=Math.min(...data),gain=Math.max(.42,Math.max(...data)-min);
    this.y=h=>clamp(30-26*(h-min)/gain,2,32);
    const curve=data.map((h,i)=>(i?'L':'M')+(i*1.5)+' '+this.y(h).toFixed(2)).join(' ');
    $('trailLine').setAttribute('d',curve);
    $('trailArea').setAttribute('d',curve+'L360 34 L0 34Z');
  }
  update(){
    const d=this.station,l=this.trail.length,h=this.p.nav.floor(this.p.x,this.p.y),r=h-GUIDE.gateHeight;
    const u=clamp(d/l,0,1),distance=x=>x.toFixed(l>=100?0:1);
    const tick=distance(d)+' / '+distance(l)+' m';
    const height=(r>=.05?'+':'')+(Math.abs(r)<.05?0:r).toFixed(1)+' m';
    $('trailReading').textContent=tick;
    $('trailLevel').textContent=height;
    $('trailSlide').value=Math.round(10000*u);
    $('trailSlide').setAttribute('aria-valuetext',tick+'，相对东门 '+height);
    $('trailPin').setAttribute('transform','translate('+(u*360).toFixed(2)+' 0)');
    $('trailDot').setAttribute('cy',this.y(h).toFixed(2));
    const state=(this.running||this.turn?.resume)?'stop':(this.forward?l-d:d)<.13?'replay':'play';
    if(state!==this.state){
      this.state=state;
      $('trailPlay').innerHTML=icon(state);
      const text=state==='play'?'开始步行':state==='replay'?'从头再走':'暂停步行';
      $('trailPlay').title=text+' · 空格';
      $('trailPlay').setAttribute('aria-label',text);
    }
    $('trailReverse').classList.toggle('reverse',!this.forward);
    $('trailReverse').title=this.forward?'当前走向终点，点此反向':'当前走向起点，点此反向';
  }
  set(d){
    this.clearStop();this.station=clamp(d,0,this.trail.length);
    this.turn=null;this.p.clear();
    Object.assign(this.p,this.trail.pose(this.p.nav,this.station,this.forward));
    this.game.lastMap=-1;this.game.touch();this.update();
  }
  pause(){
    if(this.turn?.resume){this.turn.resume=false;this.update();}
    if(!this.running)return;
    this.p.clear();this.running=false;this.update();this.game.touch();
  }
  play(){
    if(this.turn){this.turn.resume=true;this.update();return;}
    const l=this.trail.length;
    if((this.forward?l-this.station:this.station)<.13)this.set(this.forward?0:l);
    if(this.stopButton){
      this.align(true);return;
    }
    const way=this.trail.targets(this.station,this.forward);
    this.running=this.p.follow(way,this.trail.record.name);
    this.game.lastMap=-1;this.game.touch();this.update();
  }
  toggle(){if(this.running||this.turn?.resume)this.pause();else this.play();}
  flip(){
    const moving=this.running||!!this.turn?.resume;
    this.pause();this.forward=!this.forward;this.game.lastMap=-1;
    this.align(moving);
  }
  tick(dt){
    if(!this.active)return false;
    const p=this.p;
    if(p.mode!=='walk'||Math.hypot(...p.pointer)>.01){
      this.leave();return false;
    }
    if(this.turn){
      const r=this.turn;
      r.t=clamp(r.t+dt/1.14,0,1);
      const a=r.t*r.t*(3-2*r.t);
      p.yaw=mix(r.yaw,r.target,a);p.pitch=mix(r.pitch,r.end,a);
      const lens=this.stopLens;
      if(lens&&p.fov===lens.last)lens.last=p.fov=mix(lens.start,lens.before,a);
      else this.stopLens=null;
      if(r.t>=1){this.turn=this.stopLens=null;if(r.resume)this.play();}
      return true;
    }
    if(!this.running)return false;
    const left=p.distanceLeft(),l=this.trail.length;
    if(!p.way.length){
      this.running=false;
      const pos=this.trail.nearest(p.x,p.y)[0],goal=this.forward?l:0;
      if(Math.abs(pos-goal)<.25)this.station=goal;
      else{this.station=pos;this.game.note('已停在当前路线位置');}
    }else this.station=clamp(this.forward?l-left:left,0,l);
    this.update();return true;
  }
}
