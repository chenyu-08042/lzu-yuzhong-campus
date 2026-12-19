// Simulate handover at every 60 Hz frame using the coarser, shipped 20 Hz browser track.
// Then walk an adversarial mix of normal, fast and irregular frames and test free flight.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const data=fs.readFileSync('榆中漫游.html','utf8');
const at=data.indexOf(',FLIGHT=')+8,end=data.indexOf(',INLINE=',at);
assert(at>7&&end>at);
const track=JSON.parse(data.slice(at,end));
const views=JSON.parse(fs.readFileSync('work/guide.json')).places;
const src=['loader','engine','movement'].map(x=>fs.readFileSync('web/'+x+'.js','utf8')).join('\n');
const [decode,Packet,Nav,Driver,air]=vm.runInThisContext(src+'\n[inflate,Pack,WalkLayer,Pilot,ride]');
const nav=new Nav(new Packet(decode(fs.readFileSync('work/pack/walk.pack'))));
const n=new Driver(nav,{fov:75,speed:1});
const count=Math.round(track.duration*60);
assert.equal(count,5760);assert.equal(track.hz,20);
let last=null,maxGap=0,maxDelta=0,lastVelocity=null,maxLand=0,landed=0;
for(let i=0;i<count;i++){
  n.fly();
  air(n,track,i/60);
  const from=n.eye;
  assert(n.flightSafe(...from),'Invalid take-over frame '+i);
  if(last){
    const vel=from.map((x,j)=>x-last[j]);
    maxGap=Math.max(maxGap,Math.hypot(...vel));
    if(lastVelocity)maxDelta=Math.max(maxDelta,Math.hypot(...vel.map((x,k)=>x-lastVelocity[k])));
    lastVelocity=vel;
  }
  last=from;
  if(i%12===0){
    n.land();
    const shift=Math.hypot(n.x-from[0],n.y-from[1]);
    assert(nav.radius(n.x,n.y)>=.48 && n.flightSafe(...n.eye),'Illegal landing at '+i);
    maxLand=Math.max(shift,maxLand);landed++;
  }
}
// The 96 s FPV master peaks at 76.81 m/s. Bound absolute travel AND
// abrupt changes of velocity across 20 Hz knots in the browser track.
assert(maxGap<77/60,'Excess speed '+maxGap*60);
assert(maxDelta<.058,'Discontinuous velocity '+maxDelta);
console.log('Largest 60 Hz change in displacement',maxDelta);
console.log('Flight',count,'safe frames and',landed,'safe landings. Max 1/60 s gap',maxGap,'max landing adjustment',maxLand);
const sets=[['KeyW'],['KeyW','ShiftLeft'],['KeyA','KeyW','ShiftLeft'],['KeyS','KeyD','ShiftLeft'],['ArrowRight','KeyW'],['KeyD','ArrowLeft']];
let walkCount=0,minWall=10,airCount=0,minGround=Infinity;
for(const site of views){
  for(const [j,keys] of sets.entries()){
    n.place(site);n.land();
    n.options.speed=(j===3?2:1);
    for(const key of keys)n.keys.add(key);
    for(let step=0;step<104;step++){
      const dt=[1/30,.113,1/7,1/60,1/9,.182][step%6];
      const pos=n.eye;
      n.advance(dt);
      assert(n.eye.every(Number.isFinite));
      const d=nav.radius(n.x,n.y);
      const z=n.z-nav.floor(n.x,n.y);
      assert(d>.45,'Wall penetration '+site.name+' '+n.eye+' '+d);
      assert(z>=1.49&&z<1.91,'Walk height '+site.name+' '+z);
      assert(Math.hypot(n.x-pos[0],n.y-pos[1])<(dt*14.2+.12),'Walk jump');
      minWall=Math.min(minWall,d);walkCount++;
    }
    n.fly();
    n.keys.add(j%2?'KeyQ':'KeyE');n.keys.add('ShiftLeft');n.keys.add('KeyW');
    for(let step=0;step<54;step++){
      n.turn(.01,.007);
      n.advance(.123);
      const z=n.z-nav.floor(n.x,n.y);
      assert(z>.64,'Air ground '+site.name+' '+n.eye);
      minGround=Math.min(minGround,z);airCount++;
    }
  }
}
console.log('Walk frames',walkCount,'minimum distance field',minWall);
console.log('Fly frames',airCount,'minimum ground clearance',minGround);
