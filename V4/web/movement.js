// The pilot always lives in east, north, up metres. Positive heading turns left from west.
const EYE=1.685;
const movementKeys=['KeyW','KeyA','KeyS','KeyD','ArrowRight','ArrowLeft','ArrowUp','ArrowDown',
  'PageUp','PageDown','ShiftLeft','ShiftRight','Space','ControlLeft','KeyQ','KeyE'];
const shortest=(a,b)=>Math.atan2(Math.sin(b-a),Math.cos(b-a));
class Route{
  constructor(nav){this.nav=nav;}
  clear(a,b){
    const n=Math.ceil(len(a[0]-b[0],a[1]-b[1])/.179);
    for(let i=1;i<=n;i++){
      if(this.nav.radius(mix(a[0],b[0],i/n),mix(a[1],b[1],i/n))<.54)return false;
    }
    return true;
  }
  to(start,goal){
    const target=this.nav.safe(goal[0],goal[1],.652);
    if(len(target[0]-goal[0],target[1]-goal[1])>3.15)return [];
    if(this.clear(start,target))return [target];
    // Local A* search. Only return a route after checking every shortcut against the same body radius.
    const scale=.66;
    const x0=Math.min(start[0],target[0])-22,y0=Math.min(start[1],target[1])-22;
    const w=Math.ceil((Math.max(start[0],target[0])-x0+22)/scale);
    const h=Math.ceil((Math.max(start[1],target[1])-y0+22)/scale);
    const dist=new Float32Array(w*h).fill(Infinity),from=new Int32Array(w*h).fill(-1),closed=new Uint8Array(w*h);
    const pt=i=>[x0+(i%w)*scale,y0+Math.floor(i/w)*scale];
    const first=Math.round((start[0]-x0)/scale)+w*Math.round((start[1]-y0)/scale);
    const queue=[];
    const push=(id,value)=>{
      let i=queue.length;while(i){
        let j=(i-1)>>1;if(queue[j][1]<=value)break;
        queue[i]=queue[j];i=j;
      }
      queue[i]=[id,value];
    };
    const pop=()=>{
      let item=queue[0][0],p=queue.pop(),i=0;
      if(!queue.length)return item;
      while(2*i+1<queue.length){
        let j=i*2+1;if(j+1<queue.length&&queue[j+1][1]<queue[j][1])j++;
        if(queue[j][1]>=p[1])break;
        queue[i]=queue[j];i=j;
      }
      queue[i]=p;return item;
    };
    push(first,0);dist[first]=0;
    for(let iter=0;queue.length&&iter<15800;iter++){
      const i=pop();if(closed[i])continue;closed[i]=1;
      const a=i===first?start:pt(i),x=i%w,y=(i/w)|0;
      if(len(a[0]-target[0],a[1]-target[1])<1.16&&this.clear(a,target)){
        const path=[target];let k=i;
        while(k!==first&&k>=0){path.push(pt(k));k=from[k];}
        path.push(start);path.reverse();
        const clean=[];
        for(let j=0;j<path.length-1;){
          let end=path.length-1;
          while(end>j+1&&!this.clear(path[j],path[end]))end--;
          clean.push(path[end]);j=end;
        }
        return clean;
      }
      if(x<1||y<1||x>=w-1||y>=h-1)continue;
      for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){
        const k=i+dx+w*dy;if(closed[k])continue;
        const b=pt(k),r=this.nav.radius(...b);
        if(r<.57)continue;
        const t=dist[i]+(dx&&dy?1.414214:1)+Math.max(0,1.03-r)*.77;
        if(t>=dist[k]||!this.clear(a,b))continue;
        dist[k]=t;from[k]=i;
        push(k,t+len(b[0]-target[0],b[1]-target[1])/scale);
      }
    }
    return [];
  }
  ground(view,u,v){
    const at=view.eye,d=unit(view.f.map((q,j)=>q+u*view.r[j]/view.sx+v*view.up[j]/view.sy));
    let last=0;
    for(let t=.4;t<96;t+=.225){
      const x=at[0]+t*d[0],y=at[1]+t*d[1],z=at[2]+t*d[2];
      if(x>789||x<-1384||y>488||y<-529)return null;
      const ground=this.nav.floor(x,y);
      if(z<ground+.021){
        if(t<.83)return null;
        return [x,y];
      }
      if(t>1.05){
        const [roof,ceil]=this.nav.height(x,y);
        if(roof>0&&z-ground<roof&&((ceil>31.78||z-ground>ceil)||this.nav.radius(x,y)<.11)){
          return last>1.13?[at[0]+(last-.55)*d[0],at[1]+(last-.55)*d[1]]:null;
        }
      }
      last=t;
    }
    return null;
  }
}
class Pilot{
  constructor(nav,options){
    this.nav=nav;this.options=options;this.route=new Route(nav);
    this.keys=new Set();this.pointer=[0,0];this.lift=0;this.boost=false;
    this.mode='walk';this.fov=options.fov;
    this.yaw=this.pitch=this.roll=0;this.way=[];this.still=0;
    this.x=this.y=this.z=this.vx=this.vy=this.vz=0;
  }
  get eye(){return [this.x,this.y,this.z];}
  clear(){
    this.keys.clear();this.pointer=[0,0];this.lift=0;this.boost=false;
    this.vx=this.vy=this.vz=0;this.way=[];this.still=0;
  }
  place(site){
    this.clear();
    const [x,y,z]=site.pose,[a,b,c]=site.target;
    this.x=x;this.y=y;this.z=z;
    this.mode=site.fly?'fly':'walk';
    this.yaw=Math.atan2(y-b,x-a);
    this.pitch=Math.atan2(c-z,len(x-a,y-b));this.roll=0;
    this.fov=this.options.fov;
  }
  fly(){
    this.clear();this.mode='fly';this.roll=0;
  }
  land(){
    this.clear();
    [this.x,this.y]=this.nav.safe(clamp(this.x,-1384,789),clamp(this.y,-529,488),.632,
      (x,y)=>this.flightSafe(x,y,this.nav.floor(x,y)+EYE));
    this.z=this.nav.floor(this.x,this.y)+EYE;
    this.mode='walk';this.roll=0;
    this.pitch=clamp(this.pitch,-.189,.53);
  }
  turn(dx,dy){
    this.yaw-=dx;
    this.pitch=clamp(this.pitch-dy,-1.501,1.501);
  }
  snapshot(){
    return [this.x,this.y,this.z,this.yaw,this.pitch,this.roll,this.fov,this.mode];
  }
  restore(a){
    this.clear();[this.x,this.y,this.z,this.yaw,this.pitch,this.roll,this.fov,this.mode]=a;
  }
  go(goal){
    if(!goal)return false;
    this.way=this.route.to([this.x,this.y],goal);
    this.still=0;
    return this.way.length>0;
  }
  flightSafe(x,y,z){
    const n=this.nav,g=n.floor(x,y);
    if(z<g+.657)return false;
    const y0=z-g;
    if(y0>64.3)return true;
    for(const [a,b] of [[x,y],[x+.24,y],[x-.24,y],[x,y+.24],[x,y-.24]]){
      const [roof,ceil]=n.height(a,b);
      if(roof>.01&&y0<roof+.38&&(ceil>31.78||y0>ceil-.46))return false;
      if(y0<1.88&&n.radius(a,b)<.288)return false;
    }
    return true;
  }
  moveSky(dx,dy,dz){
    // Sweep short intervals even if a tab was late drawing. On contact the other axes remain free.
    const count=Math.max(1,Math.ceil(len(dx,dy,dz)/.212));
    for(let i=0;i<count;i++){
      let x=clamp(this.x+dx/count,-1394,795),y=clamp(this.y+dy/count,-533,492);
      const minZ=this.nav.floor(this.x,this.y)+.707;
      const z=clamp(this.z+dz/count,minZ,511);
      if(this.flightSafe(this.x,this.y,z))this.z=z;
      let aim=Math.max(this.z,this.nav.floor(x,y)+.707);
      if(aim-this.z<.338&&this.flightSafe(x,y,aim)){
        this.x=x;this.y=y;this.z=aim;
      }else{
        if(this.flightSafe(x,this.y,this.z))this.x=x;
        if(this.flightSafe(this.x,y,this.z))this.y=y;
      }
    }
  }
  step(dt){
    const key=k=>+this.keys.has(k);
    const [dx,dy]=this.pointer;
    const turn=key('ArrowRight')-key('ArrowLeft'),tilt=key('PageDown')-key('PageUp');
    this.turn(turn*dt*1.865,tilt*dt*1.27);
    let forward=key('KeyW')+key('ArrowUp')-key('KeyS')-key('ArrowDown')-dy;
    let across=key('KeyD')-key('KeyA')+dx;
    let rise=key('KeyE')+key('Space')-key('KeyQ')-key('ControlLeft')+this.lift;
    const fast=this.boost||key('ShiftLeft')||key('ShiftRight');
    const air=this.mode==='fly';
    const speed=(air?(fast?35.6:11.4):(fast?6.58:2.76))*this.options.speed;
    if(forward||across||air)this.way=[];
    let vx=0,vy=0,vz=0;
    if(this.way.length){
      const [a,b]=this.way[0];
      const d=len(a-this.x,b-this.y);
      if(d<(this.way.length===1?.145:.347)){
        this.way.shift();this.still=0;
      }else{
        const s=Math.min(speed,d*6.8)/d;vx=(a-this.x)*s;vy=(b-this.y)*s;
      }
    }else{
      let factor=speed/Math.max(1,len(forward,across));
      forward*=factor;across*=factor;
      const c=Math.cos(this.yaw),s=Math.sin(this.yaw);
      if(air){
        vz=Math.sin(this.pitch)*forward+clamp(rise,-1,1)*speed*.838;
        forward*=Math.cos(this.pitch);
      }
      vx=-c*forward-s*across;vy=-s*forward+c*across;
      if(air){
        const k=Math.min(1,speed/(len(vx,vy,vz)||1));
        vx*=k;vy*=k;vz*=k;
      }
    }
    const moving=Math.abs(vx)+Math.abs(vy)+Math.abs(vz)>.002;
    const k=1-Math.exp(-dt*(moving?(air?11.6:17.4):(air?21.7:31.8)));
    this.vx=mix(this.vx,vx,k);this.vy=mix(this.vy,vy,k);this.vz=mix(this.vz,vz,k);
    if(!moving&&len(this.vx,this.vy,this.vz)<.011)this.vx=this.vy=this.vz=0;
    if(air){
      if(this.vx||this.vy||this.vz)this.moveSky(this.vx*dt,this.vy*dt,this.vz*dt);
    }else{
      const x=this.x,y=this.y;
      if(this.vx||this.vy)[this.x,this.y]=this.nav.slide(x,y,this.vx*dt,this.vy*dt);
      const h=this.nav.floor(this.x,this.y)+EYE;
      this.z=mix(this.z,h,1-Math.exp(-dt*19.7));
      this.z=clamp(this.z,h-.179,h+.215);
      if(this.way.length){
        if(len(this.x-x,this.y-y)<.04*dt)this.still+=dt;else this.still=0;
        if(this.still>.342)this.way=[];
      }
    }
    return !!(turn||tilt||moving||this.vx||this.vy||this.vz||this.way.length);
  }
  advance(dt){
    let active=false;
    const n=Math.max(1,Math.ceil(dt*100));
    for(let j=0;j<n;j++)if(this.step(dt/n))active=true;
    return active;
  }
}
function ride(pilot,track,t){
  const a=clamp(t*track.hz,0,track.poses.length-1),lo=Math.floor(a),hi=Math.min(track.poses.length-1,lo+1);
  const v=track.poses[lo],w=track.poses[hi],sample=v.map((q,i)=>mix(q,w[i],a-lo));
  [pilot.x,pilot.y,pilot.z,pilot.yaw,pilot.pitch,pilot.roll,pilot.fov]=sample;
  pilot.yaw*=RAD;pilot.pitch*=RAD;pilot.roll*=RAD;
  return sample[7];
}

