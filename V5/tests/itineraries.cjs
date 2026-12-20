// Compare every station in the terrain atlas against the live viewer's compressed geometry.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const src=['loader','engine','movement','itinerary'].map(n=>fs.readFileSync('web/'+n+'.js','utf8')).join('\n');
const [decode,Packet,Nav,Driver,Line,eye]=vm.runInThisContext(src+'\n[inflate,Pack,WalkLayer,Pilot,StreetLine,EYE]');
const nav=new Nav(new Packet(decode(fs.readFileSync('work/pack/walk.pack'))));
const doc=fs.readFileSync(process.argv[2]||'榆中漫游.html','utf8');
const begin=doc.indexOf('const GUIDE=')+'const GUIDE='.length,end=doc.indexOf(',FLIGHT=',begin);
const guide=JSON.parse(doc.slice(begin,end)),atlas=JSON.parse(fs.readFileSync('work/profile-data.json'));
const lines=guide.itineraries.map(r=>new Line(r));
assert.equal(lines.length,atlas.routes.length);assert.equal(lines.length,47);
let frames=0,count=0,minRadius=100,peakZ=0,peakXY=0;
const failed=[];
const position=(p,v)=>Math.hypot(p.x-v[0],p.y-v[1]);
for(const [i,line] of lines.entries()){
  const r=atlas.routes[i];
  assert.equal(r.id,line.record.id);
  assert(Math.abs(line.length-r.length)<.001);
  for(let j=0;j<r.samples.length;j++){
    const point=r.samples[j];
    const s=+(j/(r.samples.length-1)*r.length).toFixed(3);
    for(const dir of [true,false]){
      const p=line.pose(nav,s,dir);
      assert(Object.values(p).every(Number.isFinite));
      const dz=Math.abs(p.z-eye-atlas.gate-point[2]),d=position(p,point);
      peakZ=Math.max(peakZ,dz);peakXY=Math.max(peakXY,d);
      minRadius=Math.min(minRadius,nav.radius(p.x,p.y));
      assert(d<.002&&dz<.0025&&minRadius>.461,r.id+' '+j);
    }
    count++;
  }
  // Run both full-length approaches from the same pilot used in the web page.
  for(const dir of [true,false]){
    const p=new Driver(nav,{speed:1,fov:75}),s=dir?0:line.length;
    Object.assign(p,line.pose(nav,s,dir));
    const way=line.targets(s,dir),target=way.at(-1);
    p.follow(way,r.name);
    let k=0,t=0,last=0;
    while(p.way.length&&t<line.length/2.28+10){
      const dt=[1/60,.068,.093,1/30,.036][k++%5];p.advance(dt);t+=dt;frames++;
      const radius=nav.radius(p.x,p.y);
      minRadius=Math.min(minRadius,radius);
      if(radius<.457){failed.push([r.id,dir,'clearance',radius]);break;}
      const pos=line.length-p.distanceLeft();
      if(pos<last-.2){failed.push([r.id,dir,'backtrack',pos-last]);break;}
      last=pos;
    }
    if(p.way.length||position(p,target)>.24)failed.push([r.id,dir,'remaining',position(p,target)]);
  }
}
console.log({lines:lines.length,stations:count,frames,minRadius,peakXY,peakZ,failed});
assert.equal(failed.length,0);
