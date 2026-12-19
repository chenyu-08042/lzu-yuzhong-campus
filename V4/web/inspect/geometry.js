/* Reader and lossless part export for the GLB 2.0 files produced by model/kits.py.
 * Only the campus' embedded, non-sparse, non-interleaved buffers are needed.
 * The original binary vertex, index and image payloads are copied byte for byte. */
const PartModel=(()=>{
  const unpack=new TextDecoder(),enc=new TextEncoder();
  const sizes={SCALAR:1,VEC2:2,VEC3:3,VEC4:4};
  const types={5123:Uint16Array,5125:Uint32Array,5126:Float32Array};
  const add=(a,b)=>a.map((v,k)=>v+b[k]);
  const sub=(a,b)=>a.map((v,k)=>v-b[k]);
  const mul=(a,b)=>a.map((v,k)=>v*b[k]);
  const origin=[0,0,0],one=[1,1,1];
  const align=n=>(n+3)&~3;
  function extent(lo,hi){
    const mid=lo.map((v,k)=>(v+hi[k])/2);
    return {lo,hi,mid,size:sub(hi,lo),floor:[mid[0],lo[1],mid[2]]};
  }
  function union(boxes){
    return extent(origin.map((_,k)=>Math.min(...boxes.map(b=>b.lo[k]))),
                  origin.map((_,k)=>Math.max(...boxes.map(b=>b.hi[k]))));
  }
  function encodeGLB(doc,items,n){
    const info=enc.encode(JSON.stringify(doc)),l=align(info.length),size=28+l+align(n);
    const bytes=new Uint8Array(size),header=new DataView(bytes.buffer);
    const word=(q,x)=>header.setUint32(q,x,true);
    word(0,0x46546c67);word(4,2);word(8,size);word(12,l);word(16,0x4e4f534a);
    bytes.fill(32,20,20+l);bytes.set(info,20);
    word(20+l,align(n));word(24+l,0x004e4942);
    for(const [offset,payload] of items)bytes.set(payload,28+l+offset);
    return bytes;
  }
  function parse(input){
    const bytes=input instanceof Uint8Array?input:new Uint8Array(input);
    const data=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
    const word=i=>data.getUint32(i,true);
    if(word(0)!==0x46546c67||word(4)!==2||word(8)!==bytes.length||word(16)!==0x4e4f534a)
      throw Error('无法读取组件数据');
    const end=20+word(12);
    if(word(end+4)!==0x004e4942||word(end)+end+8!==bytes.length)throw Error('组件长度有误');
    const doc=JSON.parse(unpack.decode(bytes.subarray(20,end)));
    const buffer=bytes.subarray(end+8);
    function slice(i){
      const item=doc.bufferViews[i],p=item.byteOffset||0;
      return buffer.subarray(p,p+item.byteLength);
    }
    function values(i){
      const a=doc.accessors[i],piece=slice(a.bufferView);
      return new types[a.componentType](piece.buffer,piece.byteOffset+(a.byteOffset||0),a.count*sizes[a.type]);
    }
    const nodes=[];
    for(let i=0;i<doc.nodes.length;i++){
      const node=doc.nodes[i];
      if(node.mesh===undefined)continue;
      if(node.rotation||node.matrix||node.children)throw Error('预期为本工程的独立节点');
      const prim=doc.meshes[node.mesh].primitives;
      const translation=node.translation||origin,scale=node.scale||one;
      const bounds=union(prim.map(p=>{
        const a=doc.accessors[p.attributes.POSITION];
        return extent(add(mul(a.min,scale),translation),add(mul(a.max,scale),translation));
      }));
      const count=prim.reduce((sum,p)=>sum+doc.accessors[p.indices].count/3,0);
      nodes.push({i,node,prim,bounds,translation,scale,count});
    }
    // The model exporter stores all instances in flat scene space. Moving the
    // pivot to an isolated object's base must preserve both scale and placement.
    function separate(item){
      const {node,translation,bounds}=item;
      const plant=node.extras?.species!==undefined;
      const source=doc.scenes[doc.scene].extras||{};
      const pivot=plant?translation:bounds.floor;
      const shift=sub(translation,pivot);
      const ref={season:source.season,units:'m',axes:source.axes,note:source.note,
                 moduleOffsetGLTF:pivot,triangles:item.count};
      if(source.placementGLTF){
        ref.placementGLTF=add(source.placementGLTF,pivot);
        const [x,y,z]=ref.placementGLTF;ref.placementENU=[x,-z,y];
      }
      const dest={asset:doc.asset,scene:0,scenes:[{name:node.name,nodes:[0],extras:ref}],
                  nodes:[{...node,translation:shift,mesh:0}],meshes:[],buffers:[],bufferViews:[],
                  accessors:[],materials:[]};
      const records=[],ids={};let offset=0;
      function put(key,index,map){
        const tab=ids[key]||(ids[key]=new Map());
        if(tab.has(index))return tab.get(index);
        const next=map(doc[key][index]);
        const arr=dest[key]||(dest[key]=[]);
        const j=arr.length;arr.push(next);tab.set(index,j);return j;
      }
      const buf=id=>put('bufferViews',id,original=>{
        const data=slice(id),pos=offset;records.push([pos,data]);
        offset+=align(data.byteLength);
        return {...original,buffer:0,byteOffset:pos};
      });
      const acc=id=>put('accessors',id,a=>({...a,bufferView:buf(a.bufferView)}));
      const tex=id=>put('textures',id,t=>{
        const v={...t,source:put('images',t.source,i=>({...i,bufferView:buf(i.bufferView)}))};
        if(t.sampler!==undefined)v.sampler=put('samplers',t.sampler,s=>s);
        return v;
      });
      const mat=id=>put('materials',id,m=>{
        const copy=JSON.parse(JSON.stringify(m));
        const p=copy.pbrMetallicRoughness;
        if(p?.baseColorTexture)p.baseColorTexture.index=tex(p.baseColorTexture.index);
        return copy;
      });
      const mesh=doc.meshes[node.mesh];
      dest.meshes.push({...mesh,primitives:mesh.primitives.map(p=>{
        const attributes={};
        for(const [k,i] of Object.entries(p.attributes))attributes[k]=acc(i);
        return {...p,attributes,indices:acc(p.indices),material:mat(p.material)};
      })});
      dest.buffers=[{byteLength:offset}];
      return encodeGLB(dest,records,offset);
    }
    return {doc,bytes,slice,values,nodes,separate,bounds:union(nodes.map(n=>n.bounds))};
  }
  return {parse,union,extent};
})();
if(typeof module==='object'&&module.exports)module.exports=PartModel;
