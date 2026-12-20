// Sample the actual viewer's outgoing pedestrian paths at no more than 10 cm.
// Run at V5 root, after building the viewer and original (unquantised) scene.
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const src = ['loader','engine','movement','itinerary'].map(n=>fs.readFileSync('web/'+n+'.js','utf8')).join('\n');
const [decode,Packet,Nav,Line,eye,Driver] = vm.runInThisContext(src+'\n[inflate,Pack,WalkLayer,StreetLine,EYE,Pilot]');
const nav = new Nav(new Packet(decode(fs.readFileSync('work/pack/walk.pack'))));
const doc = fs.readFileSync('榆中漫游.html','utf8');
const begin=doc.indexOf('const GUIDE=')+'const GUIDE='.length;
const guide=JSON.parse(doc.slice(begin,doc.indexOf(',FLIGHT=',begin)));
assert.equal(guide.itineraries.length,47);
const matrix=process.argv.includes('--matrix');
const out=fs.openSync(matrix?'work/corridors.dat':'work/footpaths.dat','w');
let points=0;
function emit(id,d,location){
    const n=Math.ceil(d/.10);
    if(n===0)return;
    let data=id+' '+(n+1)+' '+d.toFixed(6)+'\n';
    for(let i=0;i<=n;i++){
        const [x,y,z]=location(i/n);
        data+=x.toFixed(5)+' '+y.toFixed(5)+' '+z.toFixed(5)+'\n';
    }
    points+=n+1;
    fs.writeSync(out,data);
}
if(matrix){
    const seen=new Set(),p=new Driver(nav,{speed:1,fov:75});
    let combinations=0,length=0;
    for(const [i,s] of guide.places.entries()){
        p.place(s);
        if(p.mode==='fly')p.land();
        for(const [j,t] of guide.places.entries()){
            if(s===t||t.fly)continue;
            const a=[p.x,p.y];
            const way=p.route.campus(a,t.pose);
            assert(way.length && Math.hypot(way.at(-1)[0]-t.pose[0],way.at(-1)[1]-t.pose[1])<.29);
            combinations++;
            // A repeated graph segment (also if reversed) has exactly the
            // same geometry and sampling stations. Test it only once.
            for(const [k,b] of way.entries()){
                const [x,y]=k===0?a:way[k-1];
                const dx=b[0]-x,dy=b[1]-y,d=Math.hypot(dx,dy);
                const key=[[x,y].join(','),b.slice(0,2).join(',')].sort().join('/');
                if(seen.has(key)||d<1.e-7)continue;
                seen.add(key);length+=d;
                emit([i+1,j+1,k].join('-'),d,u=>[x+dx*u,y+dy*u,nav.floor(x+dx*u,y+dy*u)]);
            }
        }
    }
    console.log({combinations,uniqueSegments:seen.size,length,points});
    assert.equal(combinations,2695);
    fs.writeSync(out,'END '+combinations+' '+seen.size+'\n');
}else
for(const r of guide.itineraries){
    const line = new Line(r);
    emit(r.id,line.length,u=>{
        const p=line.pose(nav,line.length*u,true);
        return [p.x,p.y,p.z-eye];
    });
}
fs.closeSync(out);
