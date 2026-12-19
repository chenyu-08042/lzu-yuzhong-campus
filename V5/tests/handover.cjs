// Evaluate the published camera code, including the exact lower-frequency track sent to the browser.
// Match the player clock to a deterministic frame step. The DOM nodes are not needed for the math.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('榆中漫游.html','utf8');
const flight=JSON.parse(html.slice(html.indexOf(',FLIGHT=')+8,html.indexOf(',INLINE=')));
const pieces=['loader','engine','movement','app'].map(x=>fs.readFileSync('web/'+x+'.js','utf8'));
for(const p of pieces)assert(html.includes(p),'Stale JS in HTML');
const dom={setAttribute(){},dataset:{}};
let clock=0;
const scope={FLIGHT:flight,performance:{now:()=>clock},matchMedia:()=>({matches:false}),
  document:{querySelectorAll(){return []},body:dom,getElementById(){return dom}},
  GardenSound:class {update(){}}};
const [Game,Pilot,weights]=vm.runInNewContext(pieces.join('\n').split('const campus=new Campus();')[0]+'\n[Campus,Pilot,seasonWeights]',scope);
const game=new Game();
game.ready=true;
game.p=new Pilot({floor:()=>-8,height:()=>[0,0],radius:()=>8},game.opt);
game.map={};game.note=()=>{};
const p=game.p;
function step(at){clock=at;return game.pump(at);}
function shot(t){
  clock=0;
  game.at=t;game.touring=true;game.fixed=game.playing=false;
  p.clear();p.mode='tour';game.transition=game.leveling=null;
  game.applyTrack();game.clock=0;
}
function maxGap(a,b){
  return Math.max(...a.map((x,i)=>Math.abs(x-b[i])));
}
function near(a,b,eps=1e-7){
  assert(Math.abs(a-b)<eps,a+' vs '+b);
}
const frames=Math.round(flight.duration*60);
const story=JSON.parse(fs.readFileSync(__dirname+'/../film/story.json'));
assert.equal(frames,story.frames);
for(const [[t],i] of story.captions.map((a,i)=>[a,i])){
  shot(t);assert.equal(game.map.chapter,story.labels[i]);
}
let bank=0,widest=0,largest={[0]:0,[1]:0,[2]:0,[3]:0};
for(let i=0;i<frames;i++){
  shot(i/60);
  const before=p.snapshot().slice(0,7),old=weights(game.phase);
  const a=game.phase,b=game.season;
  game.take();
  assert.equal(p.mode,'fly');
  const pose=p.snapshot().slice(0,7);
  near(maxGap(before,pose),0);near(maxGap(old,weights(game.phase)),0);
  step(1000/60);
  const after=p.snapshot().slice(0,7);
  near(maxGap(pose.slice(0,5),after.slice(0,5)),0);
  bank=Math.max(bank,Math.abs(pose[5]-after[5])*180/Math.PI);
  widest=Math.max(widest,Math.abs(pose[6]-after[6]));
  largest[b]=Math.max(largest[b],Math.abs(game.phase-a));
  if(i%12)continue;
  let prev=Math.abs(p.roll);
  for(let j=2;j<=100;j++){
    step(j*1000/60);
    assert(Math.abs(p.roll)<=prev+.000001);
    prev=Math.abs(p.roll);
    assert(Math.abs(game.phase-b)<=Math.abs(a-b)+1e-6);
  }
  near(p.roll,0);near(p.fov,game.opt.fov);near(game.phase,b);
  assert(!game.transition&&!game.leveling);
}
assert(bank<.06&&widest<.05&&Math.max(...Object.values(largest))<.001);
console.log('Seamless handover at',frames,'positions; max change on next 60 Hz frame (roll, FOV, phase)',bank,widest,Math.max(...Object.values(largest)));
// Direct control must override the automatic lens. Never normalize heading or position during leveling.
for(const t of [21.28,42.36,64.74,85.14]){
  shot(t);game.take();
  const start=p.eye;p.turn(.146,.04);
  const yaw=p.yaw;
  game.zoom(-2.75);
  const lens=p.fov;p.keys.add('KeyW');
  for(let i=1;i<=90;i++)step(i*1000/60);
  near(p.fov,lens);near(p.roll,0);near(p.yaw,yaw);
  assert(maxGap(p.eye,start)>6);
}
// Restore a moving target after choosing a season manually. Cover winter-to-summer wrap-around.
let syncStep=0;
for(const t of [1,20.2,22,41,52,63.6,65,72.4,81.5,85.7]){
  for(const id of [0,1,2,3]){
    shot(t);game.playing=true;game.rate=1.5;game.choose(id);
    for(let i=1;i<=111;i++)step(i*20);
    near(game.phase,id);
    let previous=weights(game.phase);game.sync();
    near(maxGap(previous,weights(game.phase)),0);
    for(let i=112;i<=225;i++){
      step(i*20);
      const w=weights(game.phase);syncStep=Math.max(syncStep,maxGap(previous,w));previous=w;
    }
    assert(!game.transition&&!game.fixed);
    const at=game.at;const phase=game.phase;
    shot(at);near(game.phase,phase);
  }
}
assert(syncStep<.065);
console.log('Input override and 40 moving-season syncs passed. Max 20 ms phase change',syncStep);
