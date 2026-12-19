// Requires gltf-validator via npm. Review the Khronos report and then assert the campus semantics.
const fs=require('fs'), path=require('path'), validator=require('gltf-validator'), assert=require('assert/strict');
const manifest=JSON.parse(fs.readFileSync('work/finishes/index.json'));
assert(manifest.staticTriangles>1_850_000&&manifest.groups.length>=229);
assert.equal(manifest.groups.reduce((n,r)=>n+r.triangles,0),manifest.staticTriangles);
async function check(file){
  const name=path.basename(file),buf=fs.readFileSync(file);
  assert.equal(buf.toString('ascii',0,4),'glTF');assert.equal(buf.readUInt32LE(4),2);
  assert.equal(buf.readUInt32LE(8),buf.length);
  const end=buf.readUInt32LE(12)+20;
  const a=JSON.parse(buf.toString('utf8',20,end));
  assert.equal(a.buffers[0].byteLength,buf.length-end-8);
  assert.equal(a.images[0].mimeType,'image/png');
  assert.equal(a.images[0].uri,undefined);
  assert.equal(a.buffers[0].uri,undefined);
  assert.equal(a.cameras.length,manifest.cameras.length+1);assert.equal(a.animations.length,1);
  const matches=a.nodes.filter(n=>n.camera!==undefined&&n.extras?.take);
  assert.equal(matches.length,25);
  assert.equal(new Set(matches.map(e=>e.extras.take)).size,25);
  for (const cam of matches) {
    const d=manifest.cameras.find(v=>v.take===cam.extras.take);
    assert(d && cam.name===d.name && d.seconds===cam.extras.seconds && d.phase===cam.extras.phase);
    assert(Math.abs(2*Math.atan(Math.tan(d.fov*Math.PI/360)*9/16)-a.cameras[cam.camera].perspective.yfov)<1e-6);
  }
  assert.equal(a.accessors[a.animations[0].samplers[0].input].count,5760);
  const gpu=(a.extensionsRequired||[]).includes('EXT_mesh_gpu_instancing');
  const season=a.scenes[a.scene].extras.season;
  assert('夏秋冬春'.includes(season));
  assert.equal(a.scenes[0].extras.staticTriangles,manifest.staticTriangles);
  const counts={};
  for(const node of a.nodes){
    if(node.mesh===undefined)continue;
    let quantity=gpu&&node.extensions?.EXT_mesh_gpu_instancing?a.accessors[node.extensions.EXT_mesh_gpu_instancing.attributes.TRANSLATION].count:1;
    for(const p of a.meshes[node.mesh].primitives){
      const mat=Number(a.materials[p.material].name.slice(0,2));
      const n=a.accessors[p.attributes.POSITION].count;
      assert.equal(n,a.accessors[p.attributes.NORMAL].count);
      assert.equal(n,a.accessors[p.attributes.COLOR_0].count);
      if(a.materials[p.material].alphaMode==='MASK')assert.equal(n,a.accessors[p.attributes.TEXCOORD_0].count);
      counts[mat]=(counts[mat]||0)+quantity*a.accessors[p.indices].count/3;
    }
  }
  const staticTris=Object.entries(counts).filter(([i])=>+i<30).reduce((a,[,b])=>a+b,0);
  const greenery=Object.entries(counts).filter(([i])=>+i>=30).reduce((a,[,b])=>a+b,0);
  assert.equal(staticTris,manifest.staticTriangles);assert.equal(greenery,a.scenes[0].extras.plantTriangles);
  assert.equal(!!counts[31],season!=='冬');
  assert.equal(!!counts[32],true);
  assert.equal(!!counts[34],season==='春');
  assert.equal(!!counts[36],season==='秋');
  assert.equal(!!counts[37],season!=='冬');
  assert.equal(!!counts[40],season!=='冬');
  assert(a.nodes.filter(n=>n.name?.includes('18c · 群雕人物')).length===8);
  const result=await validator.validateBytes(new Uint8Array(buf),{uri:name,maxIssues:1000,writeTimestamp:false});
  const issues=result.issues;
  const summary={name,gpu,season,staticTris,greenery,instances:a.scenes[0].extras.plantInstances,
      errors:issues.numErrors,warnings:issues.numWarnings,info:issues.numInfos,counts:{}};
  for(const m of issues.messages)summary.counts[m.code]=(summary.counts[m.code]||0)+1;
  fs.mkdirSync('work/audit',{recursive:true});
  fs.writeFileSync('work/audit/'+(gpu?'gpu-':'')+season+'.json',JSON.stringify({summary,result},null,1));
  console.log(summary);
  if(issues.numWarnings+issues.numErrors)console.log(issues.messages.filter(i=>i.severity<2).slice(0,6));
  assert.equal(issues.numErrors,0);assert.equal(issues.numWarnings,0);
}
(async()=>{for(const file of process.argv.slice(2))await check(file)})().catch(err=>{console.error(err);process.exitCode=1});
