const fs=require('node:fs'), vm=require('node:vm'), z=require('node:zlib'), assert=require('node:assert');
const src=fs.readFileSync('web/loader.js','utf8');
const [inflate,Pack,WalkLayer]=vm.runInThisContext(src+'\n[inflate,Pack,WalkLayer]');
for(const f of ['walk','campus','grove','leaves']){
 const zip=fs.readFileSync('work/pack/'+f+'.pack'), orig=z.gunzipSync(zip),js=inflate(zip);
 assert(Buffer.from(js).equals(orig),f+' decompressor');console.log('unpack',f,orig.length,'ok');
}
const layer=new WalkLayer(new Pack(inflate(fs.readFileSync('work/pack/walk.pack'))));
for(const [start,target,expect] of [
 [[-80,-120],[-111,-120],true],
 [[169.98,-66.4],[169.2166,-40.3902],true],
 [[-33.32,-65.4],[-34.1605,-41.85],true],
 [[164.5,-175.2],[164.5,-187.67],true],
 [[-26.44,-180.67],[-26.44,-193.67],true],
 [[169.98,-66.4],[169.2,-20],false],
 [[73.7,-156],[73.7,-308],true],
 [[712,-118],[659,-118],true],
 [[20,-119],[-61,-119],false],
 [[20,-112],[-61,-112],true],
 [[704,-105],[667,-105],false],
 [[500,-109],[368,-109],false],
 [[-87,-120],[-162,-120],false]
]){
 const [x,y]=start,[a,b]=target;
 const path=layer.slide(x,y,a-x,b-y);
 const end=Math.hypot(path[0]-a,path[1]-b);
 console.log(start,'→',target,'stop',path.map(q=>q.toFixed(2)),end.toFixed(3),layer.floor(...path).toFixed(3));
 assert((end<1.8)===expect);
}
