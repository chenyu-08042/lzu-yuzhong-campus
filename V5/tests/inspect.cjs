// Test exactly the code used by the offline model viewer to export selected GLBs.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),
      {createHash}=require('node:crypto'),validator=require('gltf-validator'),
      {parse}=require('../web/inspect/geometry.js');
const folder='work/components',out='work/inspect',report=[],logFile=out+'/export-report.json';
fs.mkdirSync(out,{recursive:true});
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
const numbers=(x,y)=>{assert.equal(x.length,y.length);x.forEach((v,i)=>assert.ok(Math.abs(v-y[i])<1e-6));};
function verify(a,node,b){
  assert.equal(b.nodes.length,1);
  const c=b.nodes[0];
  assert.equal(c.count,node.count);assert.equal(c.node.name,node.node.name);
  assert.deepEqual(c.node.extras,node.node.extras);assert.deepEqual(c.scale,node.scale);
  const old=a.doc.scenes[a.doc.scene].extras,newInfo=b.doc.scenes[0].extras;
  numbers(c.bounds.size,node.bounds.size);
  if(newInfo.placementGLTF){
    numbers(c.bounds.floor,[0,0,0]);
    numbers(c.translation.map((v,i)=>v+newInfo.placementGLTF[i]),node.translation.map((v,i)=>v+old.placementGLTF[i]));
  }else numbers(c.translation,[0,0,0]);
  for(const [j,p] of node.prim.entries()){
    const q=c.prim[j];
    for(const [key,id] of Object.entries(p.attributes))assert.equal(sha(a.values(id)),sha(b.values(q.attributes[key])));
    assert.equal(sha(a.values(p.indices)),sha(b.values(q.indices)));
    const x=a.doc.materials[p.material],y=b.doc.materials[q.material];
    assert.equal(x.name,y.name);
    if(x.pbrMetallicRoughness.baseColorTexture){
      function png(g,mat){
        const sampler=g.doc.textures[mat.pbrMetallicRoughness.baseColorTexture.index];
        return g.slice(g.doc.images[sampler.source].bufferView);
      }
      assert.equal(sha(png(a,x)),sha(png(b,y)));
    }
  }
}
async function run(){
  let plants=0,fixed=0,marked=0,bundle=0;
  const list=fs.readdirSync(folder).filter(n=>n.endsWith('.glb')).sort();
  for(const file of list){
    const model=parse(fs.readFileSync(path.join(folder,file)));
    const entry={file,sha:sha(model.bytes),parts:[]};
    for(const node of model.nodes){
      const payload=model.separate(node),one=parse(payload);
      verify(model,node,one);
      const audit=await validator.validateBytes(payload,{maxIssues:16});
      const r=audit.issues;
      if(r.numErrors+r.numWarnings){console.error(file,node.i,r);throw Error('Invalid GLB');}
      if(node.node.extras.species!==undefined)plants++;else fixed++;
      marked+=r.numInfos;
      entry.parts.push({node:node.i,title:node.node.name,bytes:payload.byteLength,sha:sha(payload),
                  triangles:node.count,warnings:r.numWarnings,errors:r.numErrors,info:r.numInfos});
    }
    report.push(entry);
    if(++bundle%8===0)console.log(bundle,'files,',fixed+plants,'individual GLBs checked');
  }
  const meta=JSON.parse(fs.readFileSync('work/finishes/index.json'));
  const rows=fs.readFileSync(folder+'/组件装配表.csv','utf8').trim().split(/\r?\n/).length-1;
  assert.equal(fixed,meta.groups.length);assert.equal(plants,fs.readFileSync(folder+'/植物样本表.csv','utf8').trim().split(/\r?\n/).length-1);assert.equal(bundle,rows+4);
  fs.writeFileSync(logFile,JSON.stringify({fixed,plants,bundle,info:marked,validator:validator.version(),report},null,1));
  console.log('Passed',fixed,'static and',plants,'plant GLBs,',marked,'information messages, zero warnings and errors.');
}
run().catch(e=>{console.error(e);process.exitCode=1;});
