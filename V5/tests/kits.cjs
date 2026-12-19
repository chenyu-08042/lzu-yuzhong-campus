// Verify all independent glTF files, including exact static vertex data after local re-centring.
const fs=require('node:fs'),path=require('node:path'),validator=require('gltf-validator'),assert=require('node:assert/strict');
function load(file){
  const bytes=fs.readFileSync(file),end=bytes.readUInt32LE(12)+20;
  assert.equal(bytes.toString('ascii',0,4),'glTF');
  assert.equal(bytes.readUInt32LE(8),bytes.length);
  const doc=JSON.parse(bytes.toString('utf8',20,end)),bin=bytes.subarray(end+8);
  function data(a){
    const ac=doc.accessors[a],view=doc.bufferViews[ac.bufferView];
    return bin.subarray(view.byteOffset||0,(view.byteOffset||0)+view.byteLength);
  }
  return {doc,bytes,data};
}
async function all(){
  const dir='work/components';
  const files=fs.readdirSync(dir).filter(f=>f.endsWith('.glb')).sort();
  const master=load('assets/榆中校区-夏.glb');
  const base=master.doc.nodes.filter(n=>n.extras?.component!==undefined);
  const meta=JSON.parse(fs.readFileSync('work/finishes/index.json'));
  const rows=fs.readFileSync(dir+'/组件装配表.csv','utf8').trim().split(/\r?\n/).length-1;
  assert.equal(base.length,meta.groups.length);
  const done=new Set(),seasonal=new Set(),report=[];
  let worst=0,plants=0,tris=0;
  for(const f of files){
    const part=load(path.join(dir,f)),d=part.doc,meta=d.scenes[0].extras;
    let meshes=0,nt=0;
    for(const node of d.nodes.filter(n=>n.mesh!==undefined)){
      meshes+=1;
      const prim=d.meshes[node.mesh].primitives;
      for(const p of prim)nt+=d.accessors[p.indices].count/3;
      if(meta.components){
        const id=node.extras.component;
        assert(meta.components.includes(id));
        assert(!done.has(id));done.add(id);
        const original=base.find(x=>x.extras.component===id);
        assert.equal(original.name,node.name);
        node.translation.forEach((x,i)=>{
          const delta=Math.abs(x+meta.placementGLTF[i]-original.translation[i]);
          worst=Math.max(worst,delta);assert(delta<.0011);
        });
        const fields=master.doc.meshes[original.mesh].primitives;
        assert.equal(prim.length,fields.length);
        prim.forEach((p,k)=>{
          const q=fields[k];
          assert.equal(d.materials[p.material].name,master.doc.materials[q.material].name);
          assert(part.data(p.indices).equals(master.data(q.indices)));
          assert.deepEqual(Object.keys(p.attributes),Object.keys(q.attributes));
          for(const name of Object.keys(q.attributes)){
            assert(part.data(p.attributes[name]).equals(master.data(q.attributes[name])),name);
          }
        });
      }else{
        plants++;assert.equal(node.extras.season,meta.season);
        assert(d.images[0].bufferView!==undefined);
        const types=prim.map(p=>+d.materials[p.material].name.slice(0,2));
        if(meta.season==='冬')assert(types.every(t=>![31,34,36,37,38,40].includes(t)));
        if(meta.season!=='秋')assert(!types.includes(36));
        if(meta.season!=='春')assert(!types.includes(34));
        if(types.includes(32))seasonal.add(meta.season);
      }
    }
    if(meta.components){assert.equal(nt,meta.staticTriangles);tris+=nt;}
    else assert.equal(nt,meta.plantTriangles);
    const {issues}=await validator.validateBytes(new Uint8Array(part.bytes),{uri:f,writeTimestamp:false,maxIssues:120});
    report.push({file:f,meshes,triangles:nt,errors:issues.numErrors,warnings:issues.numWarnings,info:issues.numInfos});
    if(issues.numErrors+issues.numWarnings)console.log(f,issues.messages.slice(0,4));
    assert.equal(issues.numErrors+issues.numWarnings,0);
  }
  assert.equal(files.length,rows+4);assert.equal(done.size,meta.groups.length);assert.equal(tris,meta.staticTriangles);
  assert.equal(plants,fs.readFileSync(dir+'/植物样本表.csv','utf8').trim().split(/\r?\n/).length-1);assert(plants>=122);assert.equal(seasonal.size,4);
  const summary={files:files.length,groups:done.size,staticTriangles:tris,plants,worstAssemblyError:worst};
  fs.mkdirSync('work/audit',{recursive:true});
  fs.writeFileSync('work/audit/modules.json',JSON.stringify({summary,report},null,1));
  console.log(summary);
}
all().catch(e=>{console.error(e);process.exitCode=1;});
