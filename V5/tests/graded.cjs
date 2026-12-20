// Run with node (no browser emulation). Use the same packed geometry, slope
// interpolation, A* search, steering and wall slide as the distributed page.
const fs=require('node:fs'),vm=require('node:vm');
const src=['loader','engine','movement','cartography'].map(x=>fs.readFileSync('web/'+x+'.js','utf8')).join('\n');
const [decode,Packet,Nav,Driver,MapView]=vm.runInThisContext(src+'\n[inflate,Pack,WalkLayer,Pilot,CampusMap]');
const nav=new Nav(new Packet(decode(fs.readFileSync('work/pack/walk.pack'))));
const {places}=JSON.parse(fs.readFileSync('work/guide.json'));
const p=new Driver(nav,{fov:74,speed:1});
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const fmt=a=>a.slice(0,3).map(e=>+e.toFixed(2)).join(',');
const failures=[],findings=[];
const matrix=process.argv.includes('--matrix');
const verbose=process.argv.includes('--verbose'),full=matrix||process.argv.includes('--full');
const err=(...args)=>failures.push(args.join(' '));
let samples=0,moving=0,local=0,campus=0,slow=0,total=0;
function inspect(line,tag,spacing=.06){
  let rmin=100,maxtread=0,pos,bad,h0,last,peak=0,distSum=0,climb=0,fall=0,loss=0;
  for(let i=0;i<line.length-1;i++){
    const [x,y]=line[i],[a,b]=line[i+1];
    let l=dist(line[i],line[i+1]);distSum+=l;
    const n=Math.max(1,Math.ceil(l/spacing));
    for(let j=0;j<=n;j++){
      const u=x+j/n*(a-x),v=y+j/n*(b-y);
      const r=nav.radius(u,v),h=nav.floor(u,v);
      if(r<rmin){rmin=r;pos=[u,v,h];}
      if(h0==null)h0=h;
      if(last!=null){
        if(Math.abs(h-last)>maxtread){maxtread=Math.abs(h-last);bad=[u,v,h];}
        climb+=Math.max(0,h-last);fall+=Math.max(0,last-h);
      }
      last=h;samples++;
      if(!Number.isFinite(h))err(tag,'bad terrain',u,v);
    }
  }
  if(rmin<.464)err(tag,'clearance',rmin.toFixed(2),'at',fmt(pos));
  if(maxtread>spacing*1.04+.014)err(tag,'jump',maxtread.toFixed(3),'at',fmt(bad));
  return {tag,distance:+distSum.toFixed(2),clearance:+rmin.toFixed(3),heightFrom:+h0.toFixed(2),
          heightTo:+last.toFixed(2),gain:+(last-h0).toFixed(2),rise:+climb.toFixed(2),fall:+fall.toFixed(2)};
}
function run(line,tag,dt,fast){
  const goal=line.at(-1);
  if(!p.follow(line,tag))return err(tag,'empty line');
  if(fast)p.keys.add('ShiftLeft');
  const max=p.distanceLeft()/(fast?5.85:2.5)+line.length*.295+2;
  let time=0,index=0,rmin=5;
  while(p.way.length&&time<max){
    const d=Array.isArray(dt)?dt[(index++)%dt.length]:dt;
    p.advance(d);time+=d;
    const g=nav.floor(p.x,p.y),r=nav.radius(p.x,p.y);rmin=Math.min(rmin,r);
    if(p.z-g<1.49||p.z-g>1.92){err(tag,'eye',fmt(p.eye),'ground',g);break;}
    if(r<.46){err(tag,'wall',fmt(p.eye),r);break;}
    moving++;
  }
  p.advance(.27);p.keys.clear();
  if(p.way.length||dist(p.eye,goal)>.24)err(tag,'did not arrive',fmt(p.eye),'to',fmt(goal),time.toFixed(2));
}
for(const site of places){
  p.place(site);
  if(!p.flightSafe(...p.eye))err(site.name,'spawn',fmt(p.eye));
  p.land();
  if(nav.radius(p.x,p.y)<.6||!p.flightSafe(...p.eye))err(site.name,'land',fmt(p.eye));
  for(const walk of site.walks){
    const label=site.name+'/'+walk.name;
    const report=inspect(walk.line,label);
    findings.push(report);
    if(verbose)console.log(label,report.distance,report.gain,report.clearance);
    if(walk.name==='走台阶'&&report.gain<.19)err(label,'no stairs');
    if(walk.name==='走坡道'&&Math.abs(report.heightTo-nav.floor(...site.walks[0].line.at(-1)))>.05)err(label,'different landings');
    for(let pass=0;pass<(full?4:2);pass++){
      const back=pass>=2;
      p.place(site);
      if(back){[p.x,p.y]=walk.line.at(-1);p.z=nav.floor(p.x,p.y)+1.685;}
      const way=p.approach(back?walk.line.slice().reverse():walk.line);
      const tag=label+' #'+pass;
      if(!way.length){err(tag,'connector failed');break;}
      if(!pass)inspect([p.eye,...way],label+' approach');
      run(way,tag,pass%2?[.125,.061,.026,.042]:1/60,pass%2);
    }
    local++;
  }
}
let colocated=0;
function pair(a,b){
  p.place(a);
  if(p.mode==='fly')p.land();
  if(dist(p.eye,b.pose)<.5){colocated++;return;}
  const before=performance.now();
  const way=p.route.campus([p.x,p.y],b.pose);
  slow=Math.max(slow,performance.now()-before);
  const label=a.name+' → '+b.name;
  if(!way.length||dist(way.at(-1),b.pose)>.29)return err(label,'routing failed');
  const facts=inspect([p.eye,...way],label,.16);
  const slope=MapView.profile(nav,[p.eye,...way]);
  if(Math.abs(slope.distance-facts.distance)>.006||Math.abs(slope.rise-facts.gain)>.006||
     Math.abs(slope.climb-slope.descent-slope.rise)>.000001||slope.levels.length!==65||
     slope.climb<0||slope.descent<0||!slope.levels.every(Number.isFinite))err(label,'map profile');
  total+=facts.distance;campus++;
  if(full||['闻欣堂东匹克球场','闻欣堂西羽毛球架','菊园3–4号公寓','夏官营街市','昆仑堂','天山堂','西区坡道','东门','山脊步道'].includes(b.name)){
    run(way,label,[.082,.126,.060,.044,.033],true);
    if(verbose)console.log(label,facts.distance,facts.gain,facts.clearance);
  }
}
if(matrix){
  // Walk from every map marker, landing first for aerial views, just as in walkTo().
  const goals=places.filter(s=>!s.fly);
  for(const [i,s] of places.entries()){
    for(const t of goals)if(s!==t)pair(s,t);
    if((i+1)%6===0)console.log('Origins',i+1,'/',places.length,'completed',campus,'failures',failures.length);
  }
  if(campus+colocated!==(places.length-1)*goals.length)err('Some pairs could not be reached');
  if(colocated)console.log('Already within half a metre',colocated);
}else{
  for(const s of places.slice(1))if(!s.fly)pair(places[0],s);
  for(const [a,b] of [[1,3],[3,35],[1,34],[4,24],[25,26],[34,47],[44,45],[19,1],[37,22],[24,41]])pair(places[a],places[b]);
  if(full){
    const walking=places.filter(s=>!s.fly);
    for(let i=0;i<walking.length;i++)pair(walking[i],walking[(i+13)%walking.length]);
  }
}
console.log(places.length,'places,',local,'walks,',campus,'routes,',Math.round(total),'m,',samples,'samples,',moving,'moving frames, slowest query',Math.round(slow),'ms');
if(failures.length){
 console.log([...new Set(failures)].join('\n'));process.exitCode=1;
}else{
 fs.writeFileSync('work/graded.json',JSON.stringify(findings,null,2)+'\n');
 console.log('PASS');
}
