// Run in V5 after web packaging. Exercise the real packed plant indices and
// draw logic, recording WebGL submissions without requiring a display.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const src=['web/loader.js','web/engine.js'].map(x=>fs.readFileSync(x,'utf8')).join('\n');
const make=vm.runInThisContext('(INLINE)=>{const self={},requestAnimationFrame=f=>f();\n'+src+'\nreturn [Viewport,camera,planes]}');
async function run(){
  const [Renderer,view,planes]=make({'grove.pack':fs.readFileSync('work/pack/grove.pack').toString('base64')});
  const uploads=[];
  let active,original,asked=0,actual=0;
  const empty=()=>{};
  const sim=Object.create(Renderer.prototype);
  sim.gl={
    ARRAY_BUFFER:0,ELEMENT_ARRAY_BUFFER:1,createVertexArray:()=>uploads.length,
    bindVertexArray:x=>{active=x},bindBuffer:empty,bufferSubData:empty,uniform4f:empty,
    drawArraysInstanced(_,base,n,amount){actual+=2*amount;asked+=2*amount},
    drawElementsInstanced(_,n,t,start,amount){
      const full=uploads[active].length;
      assert(n<=full&&n>0&&n%3===0);
      assert.equal(start,0);
      const [leaves]=sim.weather;
      const count=leaves>=.001?full:sim.w[3]>.09?sim.budCounts[active]:sim.woodCounts[active];
      assert.equal(n,count);
      actual+=amount*n/3;asked+=amount*full/3;
    }
  };
  Object.assign(sim,{tex:empty,attr:empty,info:{},common:()=>({}),level:2,
    buffer(target,data){if(target===1)uploads.push(data)},
    garden(models){original=models;Renderer.prototype.garden.call(this,models)}
  });
  await sim.grove();
  assert.equal(sim.population,29695);
  assert.equal(uploads.length,sim.kinds*3);
  for(const [i,[,,,colour,indices]] of original.entries()){
    const bare=[],bud=[],leaf=[];
    for(let j=0;j<indices.length;j+=3){
      const material=k=>colour[4*indices[k]+3];
      const a=material(j);
      assert.equal(a,material(j+1));assert.equal(a,material(j+2));
      (a===31?leaf:a===34?bud:bare).push(indices[j],indices[j+1],indices[j+2]);
    }
    assert.equal(sim.woodCounts[i],bare.length);
    assert.equal(sim.budCounts[i],bare.length+bud.length);
    assert.deepEqual(uploads[i],new Uint16Array([...bare,...bud,...leaf]));
  }
  console.log('Verified triangle membership and order for',uploads.length,'plant meshes.');
  const places=JSON.parse(fs.readFileSync('work/guide.json')).places;
  let seen=0;
  for(const season of [0,1,1.43,1.79,2,2.19,2.54,3]){
    sim.palette(season);
    let old=0,used=0;
    for(const place of places){
      const [x,y,z]=place.pose,[u,v,w]=place.target;
      const c=view(place.pose,Math.atan2(y-v,x-u),Math.atan2(w-z,Math.hypot(x-u,y-v)),0,75,16/9);
      const frustum=planes(c.vp);
      asked=actual=0;sim.drawPlants(c,frustum);
      assert.equal(sim.info.greenTris,actual);
      assert(actual>0);
      old+=asked;used+=actual;seen++;
      sim.drawPlants(c,frustum,true,false);
      sim.drawPlants(c,frustum,true,true);
    }
    if(sim.weather[0]<.001)assert(used<old);
    else assert.equal(used,old);
    console.log('Phase',season,used,'of',old,'plant triangles in the same visible groups.');
  }
  console.log('PASS',seen,'camera/season pairs plus two shadow passes each.');
}
run().catch(e=>{console.error(e);process.exitCode=1});
