// Walk the same nav field and A* that ship inside the tour. Horizontal
// distances are measured on each polyline, including its last partial segment.
// V4 samples use its original bilinear correction and V4 collision clearance.
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),crypto=require('node:crypto');
process.chdir(path.resolve(__dirname,'..'));
const code=['loader','engine','movement'].map(k=>fs.readFileSync('web/'+k+'.js','utf8')).join('\n');
const [decode,Packet,Layer,Driver]=vm.runInThisContext(code+'\n[inflate,Pack,WalkLayer,Pilot]');
function reference(){
  const candidates=[process.env.V4_WALK,'baseline/v4-walk.pack','../V4/work/pack/walk.pack'];
  for(const f of candidates)if(f&&fs.existsSync(f))return fs.readFileSync(f);
  const old='../V4/榆中漫游.html';
  if(fs.existsSync(old)){
    const src=fs.readFileSync(old,'utf8'),m=src.match(/"walk\.pack":"([a-zA-Z0-9+/=]+)"/);
    if(m)return Buffer.from(m[1],'base64');
  }
  throw Error('V4_WALK should point to the preserved V4 work/pack/walk.pack.');
}
const archive=reference(),play=fs.readFileSync('work/pack/walk.pack');
const previous=new Layer(new Packet(decode(archive))),nav=new Layer(new Packet(decode(play)));
if(previous.planes!==4||!nav.graph)throw Error('Expected V4 plus V5.');
const read=f=>JSON.parse(fs.readFileSync(f,'utf8'));
const guide=read('work/guide.json'),places=guide.places,roads=read('work/road_network.json').segments;
const pilot=new Driver(nav,{fov:74,speed:1});
const q=(x,d=3)=>+x.toFixed(d),dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const map=r=>[q(r[0],4),q(r[1],4)];
const sha=data=>crypto.createHash('sha256').update(data).digest('hex');
const gate=guide.gateHeight;
function oldHeight(x,y){
  const v=previous;
  if(x<v.x||y<v.y||x>v.x+(v.w-1)/v.r||y>v.y+(v.h-1)/v.r||v.radius(x,y)<.465)return null;
  return q(v.terrain(x,y)+v.value(x,y,0)/42-gate);
}
const data=[];
function add(kind,id,name,desc,path,stops=[],width=0){
  const line=path.map(map).filter((pt,j)=>!j||dist(pt,path[j-1])>.0002);
  let stations=[0];
  for(let i=1;i<line.length;i++)stations.push(stations[i-1]+dist(line[i-1],line[i]));
  const length=stations.at(-1),stride=Math.max(.042,length/1380);
  const n=Math.max(1,Math.min(1380,Math.ceil(length/stride))),samples=[];
  if(length<.5||!Number.isFinite(length))throw Error(id+' invalid line');
  let a=0,minimum=Infinity,maximum=-Infinity,missing=0,minClearance=1e6;
  for(let i=0;i<=n;i++){
    const t=i/n*length;
    while(a<line.length-2&&stations[a+1]<t)a++;
    const first=line[a],last=line[a+1],distance=stations[a+1]-stations[a];
    const vx=(last[0]-first[0])/distance,vy=(last[1]-first[1])/distance;
    const x=first[0]+vx*(t-stations[a]),y=first[1]+vy*(t-stations[a]);
    const h=nav.floor(x,y)-gate;
    const prior=oldHeight(x,y);
    minClearance=Math.min(minClearance,nav.radius(x,y));
    minimum=Math.min(minimum,h);maximum=Math.max(maximum,h);
    if(prior===null)missing++;
    const pt=[q(x),q(y),q(h),prior];
    if(width){
      // 9 samples across the driveable width, positive offsets to the left.
      // Widths and crossfall are from the model, not surveyed road levels.
      for(let k=-4;k<=4;k++){
        const offset=k*width/8,px=x-vy*offset,py=y+vx*offset;
        pt.push(q(nav.floor(px,py)-gate));
      }
    }
    samples.push(pt);
  }
  if(kind!=='主干道'&&minClearance<.464)throw Error(id+' intersects an obstacle');
  const marks=stops.map(([j,label])=>[q(stations[j]/length,6),label]);
  data.push({kind,id,name,desc,length:q(length),min:q(minimum),max:q(maximum),
     change:q(samples.at(-1)[2]-samples[0][2]),width,marks,samples});
  console.log(id,name,kind,q(length,2),'m',q(minimum,2),'…',q(maximum,2),'clear',q(minClearance,2),'V4 masked',q(100*missing/(n+1),1)+'%');
}
require('../web/itineraries.cjs')(guide,roads,pilot,add);
const bundle={routes:data,bounds:guide.bounds,gate,checksums:{V4:sha(archive),V5:sha(play)},
              pins:places.map(p=>[p.name,...p.p])};
fs.writeFileSync('work/profile-data.json',JSON.stringify(bundle)+'\n');
