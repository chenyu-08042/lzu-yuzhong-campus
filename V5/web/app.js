const LABEL=['夏','秋','冬','春'];
const DEFAULTS={sense:1,speed:1,fov:75,quality:'auto',particles:!matchMedia('(prefers-reduced-motion: reduce)').matches,
  clickWalk:true,minimap:true,reverse:false};
const optionID='cuiying.walk.v5.preferences';
const icon=name=>`<svg class="ico" aria-hidden="true"><use href="#i-${name}"/></svg>`;
const clockLabel=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
const precision=t=>t.toFixed(2).replace(/0$/,'')+'×';
class Campus{
  constructor(){
    this.opt={...DEFAULTS};
    try{
      const o=JSON.parse(localStorage.getItem(optionID)||'{}');
      for(let key in DEFAULTS)if(typeof o[key]===typeof DEFAULTS[key])this.opt[key]=o[key];
      this.opt.fov=clamp(this.opt.fov,48,96);this.opt.sense=clamp(this.opt.sense,.3,2.3);this.opt.speed=clamp(this.opt.speed,.55,2);
      if(!['auto','medium','low','high'].includes(this.opt.quality))this.opt.quality='auto';
    }catch{}
    this.season=0;this.phase=0;this.weights=seasonWeights(0);this.transition=null;
    this.audio=new GardenSound();
    this.openPanel=null;this.touring=false;this.at=0;this.rate=1;
    this.playing=false;this.scrub=false;this.fixed=false;this.leveling=null;
    this.shooting=false;this.travel=0;this.pending=false;
    this.ready=false;this.failedState=false;
    this.elapsed=15;this.clock=performance.now();this.lastMap=-1;this.dirty=true;
    this.lastFrame=-1;this.redraw=-1;this.sharp=false;this.force=false;this.since=0;
    this.cost=0;this.count=0;this.framed=0;
    this.tick=this.tick.bind(this);
  }
  async init(){
    const state=(v,msg)=>{$('progress').style.width=v+'%';$('status').textContent=msg;};
    state(9,'正在准备漫游视角');
    const start=performance.now();
    await frame();
    this.r=await createViewport($('view'));
    const r=this.r;
    let completed=0;
    const part=(n)=>{completed+=n;state(13+completed,completed<41?'正在载入校舍与道路':completed<71?'正在铺设四季林荫':'正在准备地图');};
    state(13,'正在载入校舍与道路');
    let layer;
    const jobs=[r.buildings().then(()=>part(31)),r.grove().then(()=>part(22)),r.images().then(()=>part(13)),
      unpack('walk').then(pack=>{layer=new WalkLayer(pack);part(11);})];
    await Promise.all(jobs);
    this.p=new Pilot(layer,this.opt);
    this.p.place(GUIDE.places[0]);
    const season=/^#season=([0-3])$/.exec(location.hash);
    const snowWalk=/^#trail=(?:winter|juyuan),[0-9.]+$/.test(location.hash);
    if(season||snowWalk){
      this.phase=snowWalk?2:Number(season[1]);this.weights=seasonWeights(this.phase);
      this.paintSeason(this.phase);
    }
    this.map=new CampusMap(GUIDE,this.p,(id,walk,lens)=>walk?this.walkTo(id):this.arrive(id,lens));
    this.map.onUpdate=()=>this.walkOptions();
    $('viewBefore').onclick=()=>this.nextView(-1);
    $('viewAfter').onclick=()=>this.nextView(1);
    $('viewReset').onclick=()=>this.nextView(0);
    $('viewExit').onclick=()=>this.leaveView(true);
    this.input=new Controls(this);
    referencePanel(this);
    this.street=new WalkProfiles(this,GUIDE.itineraries||[]);
    this.labels=new Labels(this);
    this.applySettings(false);
    this.updateMode();
    this.fullStatus();
    $('duration').textContent=clockLabel(FLIGHT.duration);
    $('timebar').max=String(FLIGHT.duration);
    this.progressBar();
    r.onframe=(motion,ms)=>{if(motion)this.adapt(ms);this.framed++;};
    const loadMap=this.map.load();
    await frame();
    state(95,'正在照亮至公楼');
    await Promise.all([loadMap,this.draw(this.view(),false)]);
    if(r.gl&&r.gl.getError()!==r.gl.NO_ERROR)throw Error('图形驱动无法绘制完整场景。请刷新页面。');
    this.ready=true;
    this.startup=performance.now()-start;
    this.sharp=true;
    this.dirty=false;
    this.lastMap=this.elapsed;
    this.clock=performance.now();
    this.lastFrame=this.clock;this.redraw=this.clock;
    state(100,'');
    document.body.classList.remove('boot');
    $('intro').classList.add('fade');
    setTimeout(()=>$('intro').hidden=true,490);
    $('view').focus({preventScroll:true});
    requestAnimationFrame(this.tick);
    const requested=GUIDE.views.findIndex(a=>location.hash==='#view='+a.take);
    if(requested>=0)await this.arrive(requested,true);
    else this.street.link(location.hash);
  }
  failed(err){
    this.failedState=true;this.ready=false;
    $('intro').hidden=false;$('intro').classList.remove('fade');
    $('meter').hidden=true;$('retry').hidden=false;
    $('retry').onclick=()=>location.reload();
    $('status').textContent=String(err?.message||err).slice(0,260);
    console.error(err);
  }
  blocked(){return !this.ready||!!this.openPanel||this.shooting||document.hidden;}
  note(text,ms=2380){
    clearTimeout(this.toastTime);const el=$('tip');el.textContent=text;el.classList.add('on');
    this.toastTime=setTimeout(()=>el.classList.remove('on'),ms);
  }
  open(name){
    this.openPanel?.close();this.input.release(true);this.input.unlock();
    this.openPanel=$(name+'Dialog');
    if(name==='map')this.map.open();else this.openPanel.showModal();
  }
  showHud(on){
    this.openPanel?.close();
    document.body.classList.toggle('clean',!on);
    $('restore').hidden=on;
    if(!on)this.note('界面已隐藏，按 H 或点右上角可恢复',2200);
  }
  applySettings(save=true){
    const o=this.opt;
    if(save){try{localStorage.setItem(optionID,JSON.stringify(o));}catch{}}
    for(let k of ['fov','speed','sense']){
      $(k).value=o[k];$(k+'Value').textContent=k==='fov'?o[k]+'°':precision(o[k]);
    }
    for(let k of ['particles','clickWalk','minimap','reverse'])$(k).checked=o[k];
    document.body.classList.toggle('minimized',!o.minimap);
    for(let b of document.querySelectorAll('[data-quality]'))b.setAttribute('aria-pressed',String(o.quality===b.dataset.quality));
    if(this.r.userQuality!==o.quality)this.r.setQuality(o.quality);
    $('qualityHint').textContent=this.r.cpu?'正在使用轻量绘制。行走时降低分辨率，停步后恢复细节。':'正在使用 WebGL 2。自动模式会根据绘制速度调整分辨率。';
    this.dirty=true;this.lastMap=-1;
  }
  reset(){
    Object.assign(this.opt,DEFAULTS);if(!this.touring)this.p.fov=this.opt.fov;
    this.applySettings();
  }
  async sound(){
    try{
      const on=await this.audio.toggle();$('sound').innerHTML=icon(on?'audio':'mute');
      $('sound').setAttribute('aria-pressed',String(on));$('sound').title=on?'关闭环境声':'开启环境声';
      $('sound').setAttribute('aria-label',$('sound').title);
      this.note(on?'环境声已开启':'环境声已关闭',1270);
    }catch{this.note('这台设备当前无法播放声音');}
  }
  fullStatus(){
    const full=!!document.fullscreenElement;
    $('full').innerHTML=icon(full?'shrink':'expand');
    $('full').title=(full?'退出全屏':'全屏')+' · F';
    $('full').setAttribute('aria-label',full?'退出全屏':'全屏');
    if(!document.fullscreenEnabled)$('full').hidden=true;
    this.dirty=true;
  }
  async fullscreen(){
    try{
      if(document.fullscreenElement)await document.exitFullscreen();
      else if(document.fullscreenEnabled)await document.documentElement.requestFullscreen();
      else this.showHud(false);
    }catch{this.note('浏览器限制了全屏，可按 H 隐藏界面');}
  }
  async photo(){
    if(this.blocked())return;
    const r=this.r;this.shooting=true;
    this.input.release();
    try{
      const view=this.view();
      const ok=this.draw(view,false,true);
      if(ok?.then)await ok;
      const file=await new Promise(resolve=>r.canvas.toBlob(resolve,'image/jpeg',.965));
      if(!file)throw Error('无法保存照片');
      const a=document.createElement('a');
      a.href=URL.createObjectURL(file);
      const here=this.map.shot?.take||GUIDE.places[this.map.current??0]?.name||'榆中校区';
      a.download='萃英山下-'+here+'-'+LABEL[this.season]+'-'+Date.now()+'.jpg';
      document.body.append(a);a.click();a.remove();
      setTimeout(()=>URL.revokeObjectURL(a.href),30000);
      $('flash').classList.remove('expose');void $('flash').offsetWidth;$('flash').classList.add('expose');
      this.note('已生成照片  ·  '+r.canvas.width+' × '+r.canvas.height);
    }catch{this.note('请在浏览器中允许下载照片');}
    finally{this.shooting=false;this.clock=performance.now();this.dirty=true;this.force=true;}
  }
  trees(){
    if(this.touring)this.togglePlay(false);
    const a=this.labels;a.active=!a.active;
    $('inspect').setAttribute('aria-pressed',String(a.active));$('observation').hidden=!a.active;
    a.time=-1;
    if(a.active)this.note('靠近树木查看模型树种，按 I 关闭标注');
    this.dirty=true;
  }
  zoom(delta){
    if(this.touring)return;
    this.p.fov=clamp(this.p.fov+delta*(this.map.shot?Math.min(1,this.p.fov/55):1),this.map.shot?5:40,98);this.touch();
  }
  touch(){this.lastFrame=performance.now();this.dirty=true;}
  paintSeason(day){
    const current=((Math.round(day)%4)+4)%4;
    if(current===this.season)return;
    this.season=current;document.body.dataset.season=String(current);
    for(let a of document.querySelectorAll('#seasonBar button'))a.setAttribute('aria-pressed',String(+a.dataset.season===current));
  }
  choose(id){
    if(this.touring){
      this.fixed=true;$('sync').hidden=false;
    }
    this.paintSeason(id);
    const d=id-this.phase,delta=d-4*Math.round(d/4);
    this.transition={a:this.phase,b:this.phase+delta,elapsed:0,duration:matchMedia('(prefers-reduced-motion: reduce)').matches?.001:1.09+.37*Math.abs(delta)};
    this.dirty=true;this.lastMap=-1;
  }
  sync(){
    if(!this.touring)return;
    const a=this.phase;
    this.fixed=false;this.transition=null;$('sync').hidden=true;
    this.applyTrack();
    const b=this.phase,offset=4*Math.round((a-b)/4);
    if(Math.abs(b+offset-a)>.0001&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
      this.transition={a,b,offset,track:true,elapsed:0,duration:1.04+.35*Math.abs(b+offset-a)};
      this.phase=a;this.paintSeason(a);
    }
    this.dirty=true;
  }
  updateMode(){
    const mode=this.touring?'tour':this.p.mode;
    document.body.dataset.mode=mode;
    $('walk').setAttribute('aria-pressed',String(mode==='walk'));
    $('fly').setAttribute('aria-pressed',String(mode==='fly'));
    $('moreHint').textContent=mode==='fly'?'E / Q 升降':this.opt.clickWalk?'点地面步行':'Shift 加速';
    $('modeBar').hidden=$('hints').hidden=this.touring;
    $('tourBar').hidden=!this.touring;$('sync').hidden=!this.touring||!this.fixed;
    this.lastMap=-1;this.dirty=true;
  }
  changeMode(mode){
    this.street?.leave();
    this.leaveView();
    if(this.touring)this.take();
    if(this.p.mode===mode)return;
    this.finishLevel();
    this.input.release();
    if(mode==='walk'){
      this.p.land();this.note('已落在附近可步行的位置',1570);
    }else{
      this.p.fly();this.note(this.r.touch?'拖动左摇杆前进，右侧箭头升降':'沿视线飞行，E 升高，Q 降低，Shift 加速');
    }
    this.updateMode();this.force=true;
  }
  walkTo(i){
    const site=GUIDE.places[i];
    if(!site||site.fly||!this.ready)return;
    this.street?.leave();
    this.leaveView();
    this.openPanel?.close();this.openPanel=null;this.input.unlock();this.input.release();
    if(this.touring)this.finish(false);
    if(this.p.mode==='fly'){this.p.land();this.updateMode();}
    const p=this.p;
    if(len(p.x-site.pose[0],p.y-site.pose[1])<.5){this.note('已在'+site.name+'附近');return;}
    const cached=this.map.plan;
    const way=cached?.id===i&&len(cached.x-p.x,cached.y-p.y)<.002?
      cached.way:p.route.campus([p.x,p.y],site.pose);
    if(!p.follow(way,site.name)){this.note('当前地形不易通行，可从路面再出发');return;}
    this.map.home=i;this.lastMap=-1;this.touch();
    this.note('沿路前往'+site.name+' · 移动可接管',1800);
  }
  approach(walk,back){
    const p=this.p;
    this.input.release();
    const line=back?[...walk.line].reverse():walk.line;
    const path=p.approach(line);
    if(!path.length){this.note('请靠近入口，再选择路线');return;}
    if(!p.follow(path,back?'原路返回':walk.name))return;
    this.lastMap=-1;this.touch();
  }
  walkOptions(){
    const bar=$('approach'),p=this.p;
    if(this.street?.active||this.map?.shot){bar.hidden=true;this.approachID=null;return;}
    const visible=p.mode==='walk'&&!this.touring;
    let choice=null,reverse=false;
    if(visible&&!p.way.length){
      let best=5.2;
      for(const s of GUIDE.places){
        if(!s.walks?.length)continue;
        const d=len(s.pose[0]-p.x,s.pose[1]-p.y);
        if(d<best){best=d;choice=s;reverse=false;}
        for(const q of s.walks){
          const [a,b]=q.line[q.line.length-1];
          const e=len(a-p.x,b-p.y);
          if(e<Math.min(2.65,best)&&(q.name==='走台阶'||q.name==='走坡道')){best=e;choice=s;reverse=true;}
        }
      }
    }
    const underway=visible&&p.way.length>0;
    const id=underway?'walking/'+p.walkName:choice?choice.name+String(reverse):'';
    if(this.approachID!==id){
      this.approachID=id;bar.replaceChildren();bar.hidden=!id;
      const add=(title,action,symbol='walk')=>{
        const b=document.createElement('button');b.type='button';b.innerHTML=icon(symbol);
        const span=document.createElement('span');span.textContent=title;b.append(span);
        b.onclick=action;bar.append(b);return b;
      };
      if(underway){
        const b=add(p.walkName||'步行中',()=>{this.input.release();this.walkOptions();this.touch();},'stop');
        b.title='停止步行';b.setAttribute('aria-label','停止步行');
        const m=document.createElement('span');m.className='remaining';b.append(m);
        const t=document.createElement('span');t.textContent='· 停止';b.append(t);
      }else if(choice){
        for(const q of choice.walks){
          if(reverse&&!['走台阶','走坡道'].includes(q.name))continue;
          const title=reverse?q.name.replace('走','下'):q.name;
          add(title,()=>this.approach(q,reverse));
        }
      }
    }
    if(underway)bar.querySelector('.remaining').textContent=Math.ceil(p.distanceLeft())+' m';
  }
  nextView(step){
    if(!this.map.shot)return;
    const n=GUIDE.views.length;
    return this.arrive((this.viewIndex+step+n)%n,true);
  }
  leaveView(smooth=false){
    if(!this.map?.shot)return;
    const {roll,fov}=this.p;
    this.map.shot=null;this.viewIndex=-1;
    document.body.classList.remove('sightline','fieldView');$('viewStrip').hidden=true;
    if(smooth&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
      this.leveling={roll,fov,last:fov,zoom:true,elapsed:0,duration:.44+.005*Math.abs(fov-this.opt.fov)};
    }else{
      this.p.roll=0;this.p.fov=this.opt.fov;this.leveling=null;
    }
    this.lastMap=-1;this.force=true;this.touch();
  }
  async arrive(i,lens=false){
    if(!this.ready||this.shooting)return;
    this.street?.leave();
    const spot=(lens?GUIDE.views:GUIDE.places)[i];if(!spot)return;
    this.openPanel?.close();this.openPanel=null;this.input.unlock();this.input.release();
    const seq=++this.travel;
    if(this.touring)this.finish(false);
    this.leveling=null;
    if(!lens){this.leaveView();this.map.home=i;}
    this.p.place(spot);
    if(lens){
      this.map.shot=spot;this.viewIndex=i;
      this.p.fov=spot.fov;this.p.roll=spot.roll*RAD;
      this.phase=spot.phase;this.paintSeason(this.phase);this.transition=null;
      this.weights=seasonWeights(this.phase);
      $('viewNumber').textContent=spot.field?'雪后 '+spot.take.slice(-2):spot.take;
      document.body.classList.toggle('fieldView',Boolean(spot.field));
      $('viewExit').title=spot.field?'从这里继续步行 · Esc':'从这里继续飞行 · Esc';
      $('viewExit').innerHTML=icon(spot.field?'walk':'fly')+'接管';
      $('viewStrip').hidden=false;document.body.classList.add('sightline');
    }
    this.updateMode();this.map.mini();
    document.body.classList.add('travel');
    this.labels.time=-1;this.dirty=false;this.sharp=true;
    this.clock=performance.now();this.redraw=this.clock;
    const wait=this.draw(this.view(),false);
    if(wait?.then)await wait;else await frame();
    if(this.travel!==seq)return;
    document.body.classList.remove('travel');
    this.note(spot.name+'  ·  '+(lens?'实景估算机位 '+spot.slot:spot.fly?'空中视角':'步行视角'),1670);
    this.dirty=true;
  }
  tour(){
    this.street?.leave();this.leaveView();
    this.finishLevel();
    this.input.release();this.input.unlock();
    this.previous={pose:this.p.snapshot(),season:this.season};
    this.touring=true;this.p.mode='tour';this.transition=null;this.fixed=false;this.rate=1;this.at=0;
    $('pace').textContent='1×';this.updateMode();this.applyTrack();this.togglePlay(true);this.touch();
    this.note('由东门飞向萃英山，沿途自动换季',2000);
  }
  applyTrack(){
    const day=ride(this.p,FLIGHT,this.at);
    if(this.transition?.track)this.transition.b=day;
    else if(!this.fixed){this.phase=day;this.paintSeason(day);}
    this.progressBar();
  }
  progressBar(){
    $('timebar').value=this.at;$('clock').textContent=clockLabel(this.at);
    for(const [t,title] of FLIGHT.stops)if(this.at>=t)this.map.chapter=title;
  }
  togglePlay(state=!this.playing){
    if(!this.touring)return;
    if(state&&this.at>=FLIGHT.duration)this.seek(0);
    this.playing=state;this.clock=performance.now();
    const name=state?'暂停':this.at>=FLIGHT.duration?'重播':'继续播放';
    $('play').innerHTML=icon(state?'stop':this.at>=FLIGHT.duration?'replay':'play');
    $('play').setAttribute('aria-label',name);$('play').title=name+' · 空格';
    this.dirty=true;
  }
  seek(t){
    if(!this.touring)return;
    if(this.transition?.track)this.transition=null;
    this.at=clamp(t,0,FLIGHT.duration);this.applyTrack();this.touch();
    if(!this.playing)this.togglePlay(false);
  }
  pace(){
    const a=[1,1.5,2,.5,.75];this.rate=a[(a.indexOf(this.rate)+1)%a.length];
    $('pace').textContent=this.rate+'×';
  }
  finish(back){
    this.touring=this.playing=this.scrub=false;this.fixed=false;this.transition=null;
    if(back){
      this.p.restore(this.previous.pose);this.phase=this.previous.season;this.paintSeason(this.phase);
    }else{
      this.p.fly();this.p.fov=this.opt.fov;this.phase=this.season;
    }
    this.force=true;this.updateMode();
  }
  end(){this.finish(true);this.note('已回到出发位置',1500);}
  take(){
    if(!this.touring)return;
    const {roll,fov}=this.p,phase=this.phase,blend=this.transition;
    this.finish(false);
    // Preserve the movie pose on the first interactive frame. Only ease the
    // horizon and lens, so steering, pitch and all movement respond immediately.
    if(!matchMedia('(prefers-reduced-motion: reduce)').matches){
      this.p.roll=roll;this.p.fov=fov;this.phase=phase;
      this.leveling={roll,fov,last:fov,zoom:true,elapsed:0,
        duration:.42+.32*Math.abs(roll)+.006*Math.abs(fov-this.opt.fov)};
      if(blend&&!blend.track)this.transition=blend;
      else if(Math.abs(this.phase-this.season)>.00001)this.choose(this.season);
    }
    this.clock=performance.now();this.force=false;this.touch();
    this.note('已接管飞行，可自由转向和升降',1920);
  }
  finishLevel(){
    const u=this.leveling;
    if(!u)return;
    this.p.roll=0;
    if(u.zoom&&this.p.fov===u.last)this.p.fov=this.opt.fov;
    this.leveling=null;
  }

  pump(now){
    const dt=clamp((now-this.clock)/1000,0,.185);
    this.clock=now;
    if(this.blocked())return false;
    this.elapsed+=dt;
    let moving=false;
    if(this.touring){
      if(this.playing&&!this.scrub){
        this.at=Math.min(FLIGHT.duration,this.at+dt*this.rate);
        this.applyTrack();moving=true;
        if(this.at>=FLIGHT.duration)this.togglePlay(false);
      }
    }else{
      moving=this.p.advance(dt,!!this.map?.shot);
      if(this.street?.active)moving=this.street.tick(dt)||moving;
      if(moving&&this.map?.shot)this.leaveView(true);
    }
    if(this.leveling){
      const u=this.leveling;u.elapsed+=dt;
      const t=ease(clamp(u.elapsed/u.duration,0,1));
      this.p.roll=u.roll*(1-t);
      if(this.p.fov!==u.last)u.zoom=false;
      if(u.zoom)u.last=this.p.fov=mix(u.fov,this.opt.fov,t);
      if(u.elapsed>=u.duration)this.finishLevel();
      moving=true;
    }
    if(this.transition){
      const u=this.transition;u.elapsed+=dt;
      this.phase=mix(u.a,u.b+(u.offset||0),ease(clamp(u.elapsed/u.duration,0,1)));
      if(u.track)this.paintSeason(this.phase);
      if(u.elapsed>=u.duration){this.phase=u.track?u.b:this.season;this.transition=null;}
      moving=true;
    }
    this.weights=seasonWeights(this.phase);
    this.audio.update(this.p,this.weights,dt);
    if(moving){this.lastFrame=now;this.dirty=true;}
    return moving;
  }
  view(){
    const p=this.p,screen=this.r.canvas;
    return camera(p.eye,p.yaw,p.pitch,p.roll,p.fov,screen.clientWidth/Math.max(1,screen.clientHeight));
  }
  adapt(ms){
    const r=this.r;
    if(r.userQuality!=='auto'||ms>170)return;
    this.cost+=ms;this.count++;
    if(this.count<18)return;
    const v=this.cost/this.count;
    this.cost=this.count=0;
    const old=r.pixelFactor,hi=r.cpu?45:26,lo=r.cpu?26:18;
    if(v>hi)r.pixelFactor=Math.max(r.cpu?.74:.57,old*.881);
    if(v<lo)r.pixelFactor=Math.min(1,old*1.073);
  }
  draw(view,moving,photo=false){
    const r=this.r;
    r.resize(view.aspect,moving,photo);
    const result=r.render(view,this.elapsed,this.phase,this.opt.particles&&(!r.cpu||photo));
    if(!r.worker)this.framed++;
    return result;
  }
  tick(now){
    if(this.failedState)return;
    try{
      const dt=now-this.clock;
      const motion=this.pump(now);
      if(!this.blocked()){
        const moving=motion||now-this.lastFrame<163;
        const view=this.view(),r=this.r,change=this.dirty;
        const must=this.force||this.dirty||!moving&&!this.sharp||!r.software&&
          !matchMedia('(prefers-reduced-motion: reduce)').matches&&now-this.redraw>38;
        if(moving&&!r.cpu)this.adapt(dt);
        if(must){
          const result=this.draw(view,moving&&!this.force);
          if(result?.catch)result.catch(e=>this.failed(e));
          this.sharp=!moving||this.force;
          this.dirty=this.force=false;this.redraw=now;
        }
        if(change||this.labels.active||this.p.way.length||!$('destination').hidden)this.labels.update(view,this.elapsed);
        if(now-this.since>35){this.labels.weather(view,this.elapsed);this.since=now;}
        if(this.elapsed-this.lastMap>(moving?.054:.486)){
          this.map.mini();this.lastMap=this.elapsed;
        }
      }
    }catch(e){this.failed(e);return;}
    requestAnimationFrame(this.tick);
  }
}
const campus=new Campus();
campus.init().catch(e=>campus.failed(e));
