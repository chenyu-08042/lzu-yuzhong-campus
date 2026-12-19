const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const src=['loader','engine','movement'].map(x=>fs.readFileSync('web/'+x+'.js','utf8')).join('\n');
const [decode,Packet,Nav,Driver,lens,axes,planner]=vm.runInThisContext(src+'\n[inflate,Pack,WalkLayer,Pilot,camera,basis,Route]');
const nav=new Nav(new Packet(decode(fs.readFileSync('work/pack/walk.pack'))));
const guide=JSON.parse(fs.readFileSync('work/guide.json'));
const n=new Driver(nav,{fov:75,speed:1});
let count=0;function test(pass,name){assert(pass,name);count++;}
for(const item of guide.places){
  n.place(item);const p=n.eye;
  test(n.flightSafe(...n.eye),'Safe arrival '+item.name);
  test(Math.abs(n.pitch)<.7,item.name+' pitch');
  n.land();
  test(nav.radius(n.x,n.y)>.48,item.name+' safe drop');
  test(n.flightSafe(...n.eye),item.name+' drop and take off');
}
const walk=(fps,keys,seconds,idx=5)=>{
  n.place(guide.places[idx]);n.yaw=n.pitch=0;
  for(const k of keys)n.keys.add(k);
  for(let i=0;i<Math.round(seconds*fps);i++)n.advance(1/fps);
  n.keys.clear();
  for(let i=0;i<Math.round(fps*.5);i++)n.advance(1/fps);
  return n.eye;
};
const ref=walk(120,['KeyW'],2);
for(const fps of [8,14,24,30,50,60,75,100,144,165]){
 const result=walk(fps,['KeyW'],2);test(Math.abs(ref[0]-result[0])<.046,'framerate '+fps);
}
const distance=p=>Math.hypot(p[0]-35.16,p[1]+179.3);
const moved=distance(ref);
test(Math.abs(distance(walk(60,['KeyW','KeyD'],2))-moved)<.035,'no diagonal speed boost');
test(moved>5.2&&moved<5.7,'walk velocity');
test(distance(walk(60,['KeyW','ShiftLeft'],2))>12.5,'run velocity');
test(walk(60,['KeyD'],.5)[1]>-179.3,'right strafe from west is north');
test(walk(60,['KeyA'],.5)[1]<-179.3,'left strafe from west is south');
n.yaw=n.pitch=0;n.turn(Math.PI/2,12);test(Math.abs(n.yaw+Math.PI/2)<.0001,'positive mouse delta looks right');
test(Math.abs(n.pitch)<Math.PI/2&&n.pitch<0,'pitch clamp');
n.pitch=0;test(axes(n.yaw,0).f[1]>.99,'looks to north');
n.place(guide.places[5]);n.fly();n.keys.add('KeyE');n.advance(.75);test(n.z>19,'fly up');
n.keys.delete('KeyE');n.keys.add('KeyQ');n.advance(2);
test(n.z-nav.floor(n.x,n.y)>.67,'ground clearance');
for(const source of [[-161,-118],[380,-107],[-140,126],[150,-23],[332,-391],[-657,88]]){
 n.x=source[0];n.y=source[1];n.z=103;n.land();
 test(nav.radius(n.x,n.y)>.598&&n.flightSafe(...n.eye),'interior drop '+source);
}
const paths=[
 [[712,-105],[662,-105]],
 [[74,-211],[74,-267]],
 [[-86,-120],[-112,-120]],
 [[35,-179],[-31,-180]],
 [[169.98,-66.4],[169.2166,-40.3902]],
 [[-136,152],[-136,189]],
 [[500,-111],[452,-110]]
];
for(const [p,t] of paths){
  [n.x,n.y]=p;n.land();
  const start=performance.now(),ok=n.go(t);
  console.log('path',p,'to',t,Math.round((performance.now()-start)*10)/10+'ms',n.way.length);
  test(ok,'route '+p);
  n.keys.add('ShiftLeft');
  for(let i=0;i<38*23&&n.way.length;i++)n.advance(1/23);
  test(Math.hypot(n.x-t[0],n.y-t[1])<1.15,'arrival '+p+' ended '+n.eye);
}
n.place(guide.places[5]);
const v=lens(n.eye,n.yaw,n.pitch,0,n.fov,16/9);
let target=n.route.ground(v,0,-.42);
test(target&&target[0]<n.x-3,'ground picking');
test(!n.route.ground(v,0,.91),'sky ignored');
test(n.go(target),'go to pick');
n.keys.add('KeyS');n.advance(.01);test(!n.way.length,'manual priority');
console.log(count,'movement checks passed');
