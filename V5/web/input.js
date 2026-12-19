class Controls{
  constructor(game){
    this.game=game;this.p=game.p;this.canvas=$('view');this.grab=new Map();
    this.keys();this.mouse();this.touch();this.actions();
    window.addEventListener('blur',()=>this.release());
    document.addEventListener('visibilitychange',()=>{
      this.release();game.audio.updateMuted();game.clock=performance.now();game.dirty=true;
    });
    window.addEventListener('resize',()=>{game.dirty=true;});
    this.canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();game.failed(Error('图形上下文丢失，请重新载入校园。'));});
  }
  release(keepRoute=false){
    if(!keepRoute&&this.game.street?.active)this.game.street.pause();
    this.p.clear(keepRoute);this.grab.clear();this.joy=null;this.lifts={};
    $('stick').classList.remove('fromTrail');
    $('knob').style.transform='none';$('destination').hidden=true;
  }
  keys(){
    const game=this.game,p=this.p;
    window.addEventListener('keydown',e=>{
      if(e.altKey||e.metaKey||e.ctrlKey&&e.code!=='ControlLeft'||e.isComposing)return;
      if(game.blocked())return;
      const k=e.code;
      if(game.street?.active){
        if(e.target===document.getElementById('trailList')&&k!=='Escape')return;
        if(e.target===document.getElementById('trailSlide')&&/^(Arrow|Home|End|Page)/.test(k))return;
        if(k==='Space'&&!(e.target.tagName==='BUTTON'&&e.target.matches(':focus-visible'))){
          e.preventDefault();if(!e.repeat)game.street.toggle();return;
        }
        if(k==='KeyB'){e.preventDefault();if(!e.repeat)game.street.flip();return;}
        if(/^Key[WASD]$|^Arrow(Up|Down)$/.test(k))game.street.leave();
      }
      if(k==='Escape'){
        this.unlock();
        if(document.body.classList.contains('clean'))game.showHud(true);
        else if(game.street?.active)game.street.leave();
        else if(game.touring)game.end();
        else if(game.map.shot)game.leaveView(true);
        else this.release();
        return;
      }
      if(k==='Space'&&e.target.tagName==='BUTTON'&&e.target.matches(':focus-visible'))return;
      if(movementKeys.includes(k)){
        e.preventDefault();if(e.repeat)return;
        if(game.touring){
          if(k==='Space')game.togglePlay();
          else if(k==='ArrowLeft'||k==='ArrowRight')game.seek(game.at+(k==='ArrowLeft'?-5:5));
          else if(/^Key[WASDQE]$/.test(k)){game.take();p.keys.add(k);}
          return;
        }
        game.pump(performance.now());p.keys.add(k);return;
      }
      if(e.repeat)return;
      const digit=k.match(/^(?:Digit|Numpad)([1234])$/);
      if(digit){game.choose(([3,0,1,2])[+digit[1]-1]);return;}
      const actions={
        KeyJ:()=>game.street.active?game.street.leave():game.street.open(),
        KeyC:()=>{game.open('map');game.map.travelMode(false,true);},
        BracketLeft:()=>game.nextView(-1),BracketRight:()=>game.nextView(1),
        Home:()=>game.arrive(0),KeyM:()=>game.open('map'),KeyH:()=>game.showHud(document.body.classList.contains('clean')),
        KeyV:()=>game.changeMode(p.mode==='fly'?'walk':'fly'),KeyT:()=>game.touring?game.end():game.tour(),
        KeyL:()=>this.lock(),KeyI:()=>game.trees(),KeyF:()=>game.fullscreen(),KeyP:()=>game.photo(),
        Slash:()=>game.open('help'),F1:()=>game.open('help'),KeyR:()=>{if(game.map.shot)return game.nextView(0);p.pitch=0;p.fov=game.opt.fov;game.touch();},
        Equal:()=>game.zoom(-4),Minus:()=>game.zoom(4)
      };
      if(actions[k]){e.preventDefault();actions[k]();}
    });
    window.addEventListener('keyup',e=>{
      if(p.keys.has(e.code)){game.pump(performance.now());p.keys.delete(e.code);}
    });
    document.addEventListener('keydown',e=>{
      if(e.key==='Escape'&&game.openPanel){e.preventDefault();game.openPanel.close();}
    },true);
  }
  get locked(){return document.pointerLockElement===this.canvas;}
  unlock(){if(this.locked)document.exitPointerLock?.();}
  async lock(){
    if(this.locked){this.unlock();return;}
    if(this.game.touring)this.game.take();
    const fail=()=>this.game.note('当前浏览器不支持锁定鼠标，可以按住画面拖动转向');
    if(!this.canvas.requestPointerLock){fail();return;}
    try{await this.canvas.requestPointerLock();}catch{fail();}
  }
  mouse(){
    const c=this.canvas,game=this.game,p=this.p;
    const point=e=>[e.clientX,e.clientY];
    document.addEventListener('pointerlockchange',()=>{
      const locked=this.locked;
      this.grab.clear();
      if(!locked)p.clear(!!game.openPanel);
      $('capture').setAttribute('aria-pressed',String(locked));
      $('capture').title=locked?'松开鼠标 · Esc':'鼠标自由转向 · L';
      $('lockTip').hidden=$('aim').hidden=!locked;
      if(locked)c.focus({preventScroll:true});
    });
    document.addEventListener('pointerlockerror',()=>game.note('可按住画面拖动转向'));
    const rotate=(dx,dy,k)=>{
      if(game.touring||game.blocked())return;
      const f=game.opt.sense*clamp(p.fov/73,.54,1.3)*k;
      p.turn(dx*f,dy*f*(game.opt.reverse?-1:1));game.touch();
    };
    document.addEventListener('mousemove',e=>{
      if(!this.locked||Math.abs(e.movementX)>468||Math.abs(e.movementY)>468)return;
      rotate(e.movementX,e.movementY,.00234);
    });
    c.oncontextmenu=e=>e.preventDefault();
    c.onpointerdown=e=>{
      if(game.blocked())return;
      if(e.button===2&&e.pointerType==='mouse'){e.preventDefault();this.lock();return;}
      if(e.button!==0||this.locked)return;
      c.focus({preventScroll:true});e.preventDefault();
      c.setPointerCapture(e.pointerId);
      const [x,y]=point(e);this.grab.set(e.pointerId,{x,y,a:x,b:y,at:performance.now(),drag:false});
      this.pinch=0;
      if(this.grab.size>1)for(const q of this.grab.values())q.drag=true;
    };
    c.onpointermove=e=>{
      if(this.locked)return;
      const q=this.grab.get(e.pointerId);if(!q)return;
      const [x,y]=point(e);
      if(!q.drag&&len(q.a-x,q.b-y)>(e.pointerType==='touch'?6:3))q.drag=true;
      if(this.grab.size===2){
        q.x=x;q.y=y;
        const [a,b]=[...this.grab.values()],d=len(a.x-b.x,a.y-b.y);
        if(this.pinch)game.zoom(.17*(this.pinch-d));
        this.pinch=d;return;
      }
      if(q.drag){
        const k=e.pointerType==='touch'?2.04/clamp(Math.min(innerWidth,innerHeight),365,737):.00308;
        rotate(x-q.x,y-q.y,k);
        q.x=x;q.y=y;
      }
    };
    c.onpointercancel=c.onlostpointercapture=e=>{this.grab.delete(e.pointerId);this.pinch=0;};
    c.onpointerup=e=>{
      const q=this.grab.get(e.pointerId);
      if(!q||this.locked)return;
      this.grab.delete(e.pointerId);this.pinch=0;
      if(q.drag||performance.now()-q.at>456||game.blocked())return;
      if(game.touring){game.togglePlay();return;}
      if(p.mode==='walk'&&game.opt.clickWalk){
        const u=q.a/c.clientWidth*2-1,v=1-q.b/c.clientHeight*2;
        if(game.street?.active)game.street.leave();
        const goal=p.route.ground(game.view(),u,v);
        if(goal){
          if(!p.go(goal))game.note('这条路走不通，试试旁边的空地');
          else game.touch();
        }else if(p.way.length)p.way=[];
      }
    };
    c.onwheel=e=>{
      if(e.ctrlKey||game.blocked())return;e.preventDefault();
      game.zoom(clamp(e.deltaY*(e.deltaMode?1.9:.034),-6.8,6.8));
    };
  }
  touch(){
    const stick=$('stick'),p=this.p;this.joy=null;this.lifts={};
    const update=e=>{
      if(this.joy!==e.pointerId)return;
      const r=stick.getBoundingClientRect(),a=e.clientX-r.left-r.width*.5,b=e.clientY-r.top-r.height*.5;
      const distance=len(a,b),m=r.width*.316,t=clamp((distance/m-.087)/.918,0,1);
      const radius=Math.min(distance,m)/(distance||1);
      $('knob').style.transform=`translate(${a*radius}px,${b*radius}px)`;
      if(t>.01){
        // Retain the pad's origin until the finger actually lifts.
        if(this.game.street?.active){stick.classList.add('fromTrail');this.game.street.leave();}
        p.way=[];this.game.touch();
      }
      p.pointer=[a*t/(distance||1),b*t/(distance||1)];p.boost=distance>r.width*.622;
    };
    stick.onpointerdown=e=>{
      if(this.joy!==null)return;
      e.preventDefault();this.joy=e.pointerId;stick.setPointerCapture(e.pointerId);update(e);
    };
    stick.onpointermove=update;
    stick.onpointerup=stick.onpointercancel=stick.onlostpointercapture=e=>{
      if(e.pointerId!==this.joy)return;
      stick.classList.remove('fromTrail');this.joy=null;p.pointer=[0,0];p.boost=false;$('knob').style.transform='none';
    };
    for(let id of ['rise','fall']){
      const b=$(id),compute=()=>{p.lift=Object.values(this.lifts).reduce((a,b)=>a+b,0);};
      b.onpointerdown=e=>{e.preventDefault();b.setPointerCapture(e.pointerId);this.lifts[e.pointerId]=id==='rise'?1:-1;compute();};
      b.onpointerup=b.onpointercancel=b.onlostpointercapture=e=>{delete this.lifts[e.pointerId];compute();};
    }
  }
  actions(){
    const g=this.game,p=this.p;
    for(const link of document.querySelectorAll('#seasonBar button'))link.onclick=()=>g.choose(+link.dataset.season);
    const bind={
      sound:()=>g.sound(),picture:()=>g.photo(),settings:()=>g.open('settings'),full:()=>g.fullscreen(),
      home:()=>g.arrive(0),mini:()=>g.open('map'),walk:()=>g.changeMode('walk'),fly:()=>g.changeMode('fly'),
      tour:()=>g.tour(),play:()=>g.togglePlay(),sync:()=>g.sync(),pace:()=>g.pace(),take:()=>g.take(),endTour:()=>g.end(),
      inspect:()=>g.trees(),capture:()=>this.lock(),how:()=>g.open('help'),credits:()=>g.open('about'),
      restore:()=>g.showHud(true),hide:()=>g.showHud(false),defaults:()=>g.reset(),toSources:()=>g.open('about'),
      toSettings:()=>g.open('settings'),toHelp:()=>g.open('help')
    };
    for(let [id,fn] of Object.entries(bind)){
      $(id).onclick=e=>{
        fn();
        if(e.detail&&e.currentTarget===document.activeElement)e.currentTarget.blur();
      };
    }
    for(const dialog of document.querySelectorAll('.panel')){
      dialog.querySelector('.close').onclick=()=>dialog.close();
      dialog.onclose=()=>{
        if(g.openPanel===dialog){g.openPanel=null;g.clock=performance.now();g.dirty=true;this.canvas.focus({preventScroll:true});}
      };
      dialog.addEventListener('click',e=>{
        if(e.target!==dialog)return;
        const r=dialog.getBoundingClientRect();
        if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();
      });
    }
    $('timebar').oninput=e=>g.seek(+e.target.value);
    $('timebar').onpointerdown=()=>{g.scrub=true;};
    window.addEventListener('pointerup',()=>{g.scrub=false;});
    window.addEventListener('pointercancel',()=>{g.scrub=false;});
    document.addEventListener('fullscreenchange',()=>g.fullStatus());
    for(let field of ['fov','speed','sense','particles','clickWalk','minimap','reverse']){
      const el=$(field);
      el.oninput=()=>{
        g.opt[field]=el.type==='checkbox'?el.checked:+el.value;
        if(field==='fov'&&!g.touring)p.fov=g.opt.fov;
        if(field==='clickWalk')p.way=[];
        g.applySettings();
      };
    }
    for(let el of document.querySelectorAll('#qualities button'))el.onclick=()=>{g.opt.quality=el.dataset.quality;g.applySettings();};
  }
}
