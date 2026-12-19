// Slow driver / software / WebGL-disabled path. Use the same scene packs and camera mathematics.
class SoftwareView{
  constructor(canvas,backend){
    this.core=backend;
    this.canvas=canvas;
    this.ctx=canvas.getContext('2d',{alpha:false,desynchronized:true});
    if(!this.ctx)throw Error('无法创建二维画布。');
    this.device='WebAssembly';this.software=true;this.cpu=true;
    this.touch=matchMedia('(pointer:coarse)').matches;
    this.userQuality='auto';this.level=1;this.pixelFactor=1;
    this.sun=unit([.717,-.554,.723]);this.info={};
  }
  copy(arr){
    const ptr=this.core.reserve(arr.byteLength);
    new Uint8Array(this.core.memory.buffer,ptr,arr.byteLength).set(new Uint8Array(arr.buffer,arr.byteOffset,arr.byteLength));
    return ptr;
  }
  landscape(leaf,sprite,noise,img){
    const c=document.createElement('canvas');
    c.width=img.width;c.height=img.height;
    const ctx=c.getContext('2d');ctx.drawImage(img,0,0);
    this.core.texture(this.copy(leaf[0]),this.copy(sprite[0]),this.copy(noise),this.copy(ctx.getImageData(0,0,c.width,c.height).data));
  }
  geometry(cols,faces,clusters){
    this.core.scene(this.copy(cols),cols.length/20,this.copy(faces),faces.length,this.copy(new Float32Array(clusters.flat())),clusters.length);
  }
  garden(models){
    this.core.plants(this.copy(this.records),this.population,this.copy(this.variation),this.copy(new Float32Array(this.shapes.flat())));
    for(let i=0;i<models.length;i++){
      const p=models[i];
      this.core.kit(i,...p.map(a=>this.copy(a)),p[0].length/3,p[4].length);
    }
  }
  setQuality(q){
    this.userQuality=q;this.pixelFactor=1;
    this.level=q==='low'?0:q==='high'?3:q==='auto'?1:2;
  }
  resize(aspect,moving,photo=false){
    const l=this.level;
    this.moving=moving&&!photo;
    this.scale=photo?1.35:moving?[.33,.462,.56,.898][l]:[.574,.851,1.09,1.361][l];
    const w=this.canvas.clientWidth,h=this.canvas.clientHeight;
    const max=photo?3650000:moving?[67000,123000,207000,456000][l]*this.pixelFactor**2:[440000,1070000,1580000,2430000][l];
    const s=Math.min(Math.sqrt(max/(w*h)),photo?Math.max(devicePixelRatio,1900/w):devicePixelRatio,4500/w,4500/h);
    const width=Math.max(1,Math.round(w*s)),height=Math.max(1,Math.round(h*s));
    this.width=width;this.height=height;
    if(!this.worker&&(width!==this.canvas.width||height!==this.canvas.height)){
      this.canvas.width=width;this.canvas.height=height;
    }
  }
  command(view,t,season){
    this.palette(season);
    const l=this.light;
    return [
      ...view.eye,...view.f,...view.r,...view.up,view.sx,t,((season%4)+4)%4,
      ...this.sun,...l.sky,...l.direct,...l.bounce,...l.haze,l.mist,...this.weather,...this.w];
  }
  render(view,t,season,particles=true){
    const c=this.core,W=this.canvas.width,H=this.canvas.height;
    new Float32Array(c.memory.buffer,c.params(),64).set(this.command(view,t,season));
    const at=c.draw(W,H,+this.moving,this.scale,+particles);
    const a=new Uint8ClampedArray(c.memory.buffer,at,W*H*4);
    this.ctx.putImageData(new ImageData(a,W,H),0,0);
    const [calls,tris,hidden,plants,billboards,packets,,,,,emptyDown]=new Int32Array(c.memory.buffer,c.stats(),11);
    this.info={staticCalls:calls,staticTris:tris,hidden,plants,billboards,packets,emptyDown};
  }
}
for(const key of ['images','buildings','grove','palette'])SoftwareView.prototype[key]=Viewport.prototype[key];
async function software(canvas){
  const {instance}=await WebAssembly.instantiate(await bytesOf('fast.wasm'));
  return new SoftwareView(canvas,instance.exports);
}
async function createViewport(canvas){
  const test=document.createElement('canvas'),gl=test.getContext('webgl2');
  let gpu=false;
  if(gl){
    const ext=gl.getExtension('WEBGL_debug_renderer_info');
    const name=ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):'';
    gpu=!/swiftshader|llvmpipe|software|lavapipe/i.test(name);
    gl.getExtension('WEBGL_lose_context')?.loseContext();
  }
  if(!gpu&&'WebAssembly' in self){
    try{return await startSoftware(canvas)}catch(e){if(!gl)throw e;}
  }
  return new Viewport(canvas);
}


// Keep the keyboard, map, look control, and joystick on the main thread during rasterisation.
function rasterWorker(){
  let c;
  function copy(a){
    const ptr=c.reserve(a.byteLength);
    new Uint8Array(c.memory.buffer,ptr,a.byteLength).set(new Uint8Array(a.buffer,a.byteOffset,a.byteLength));
    return ptr;
  }
  self.onmessage=e=>{
    const [op,...data]=e.data;
    if(op==='module'){
      c=new WebAssembly.Instance(data[0]).exports;
      postMessage(['ready']);return;
    }
    if(op==='landscape')c.texture(...data.map(copy));
    if(op==='geometry'){
      const [columns,indices,clusters]=data;
      c.scene(copy(columns),columns.length/20,copy(indices),indices.length,copy(clusters),clusters.length/12);
    }
    if(op==='green'){
      const [records,ids,shape,models]=data;
      c.plants(copy(records),ids.length,copy(ids),copy(shape));
      models.forEach((model,i)=>c.kit(i,...model.map(copy),model[0].length/3,model[4].length));
    }
    if(op==='frame'){
      const [a,w,h,moving,quality,effects]=data;
      new Float32Array(c.memory.buffer,c.params(),64).set(a);
      const start=performance.now(),ptr=c.draw(w,h,+moving,quality,+effects);
      const rgba=new Uint8ClampedArray(c.memory.buffer,ptr,w*h*4).slice();
      const [staticCalls,staticTris,hidden,plants,billboards,packets,,,,,emptyDown]=new Int32Array(c.memory.buffer,c.stats(),11);
      postMessage(['frame',rgba,w,h,{staticCalls,staticTris,hidden,plants,billboards,packets,emptyDown,milliseconds:performance.now()-start}],[rgba.buffer]);
    }
  };
}
class ThreadView extends SoftwareView{
  constructor(canvas,worker){
    super(canvas,null);this.worker=worker;this.device='WebAssembly · Worker';
    this.busy=false;this.pending=null;this.error=null;
    worker.onmessage=e=>{
      const [type,rgba,w,h,info]=e.data;if(type!=='frame')return;
      const last=this.sent;
      this.info=info;
      if(w!==canvas.width||h!==canvas.height){canvas.width=w;canvas.height=h;}
      this.ctx.putImageData(new ImageData(rgba,w,h),0,0);
      this.busy=false;this.previous=last;
      this.reframe(this.latest);
      last.resolve(true);
      if(this.onframe)this.onframe(last.moving,info.milliseconds);
      if(this.pending){const next=this.pending;this.pending=null;this.dispatch(next);}
    };
    worker.onerror=e=>{
      this.error=Error(e.message||'浏览器已暂停绘制');
      if(this.sent)this.sent.reject(this.error);
      if(this.pending)this.pending.reject(this.error);
    };
  }
  landscape(a,b,noise,img){
    const c=document.createElement('canvas');c.width=img.width;c.height=img.height;
    const ct=c.getContext('2d');ct.drawImage(img,0,0);
    const sky=ct.getImageData(0,0,c.width,c.height).data;
    this.worker.postMessage(['landscape',a[0],b[0],noise,sky],[a[0].buffer,b[0].buffer,noise.buffer,sky.buffer]);
  }
  geometry(cols,faces,clusters){
    this.worker.postMessage(['geometry',cols,faces,new Float32Array(clusters.flat())],[cols.buffer,faces.buffer]);
  }
  garden(models){
    const buffers=[...new Set(models.flat().map(a=>a.buffer))];
    this.worker.postMessage(['green',this.records,this.variation,new Float32Array(this.shapes.flat()),models],buffers);
  }
  dispatch(task){
    this.sent=task;this.busy=true;
    this.worker.postMessage(['frame',task.cmd,task.w,task.h,task.moving,task.scale,task.particles]);
  }
  // A pure rotation of a pinhole camera is a projective transform. Reproject only while the next
  // perspective frame is in flight, stopping at the overscan margin. Translation always uses new geometry.
  reframe(view){
    const old=this.previous;
    if(!old||!view)return;
    const el=this.canvas,prev=old.view;
    if(old.pad===1){el.style.transform='none';return;}
    if(prev===view){el.style.transform='scale('+old.pad+')';return;}
    const f=el.clientWidth*.5*prev.sx/old.pad,g=el.clientWidth*.5*view.sx;
    const anchor=prev.f,base=prev.r,vert=prev.up;
    const sx=dot(anchor,view.r),sy=dot(anchor,view.up);
    const roll=Math.abs(dot(prev.r,view.up)),factor=dot(anchor,view.f);
    const spill=len(sx,sy)*Math.max(view.sx,view.sy)*1.82+roll*2.45;
    const t=factor<.78?0:clamp((old.pad-.008-1)/Math.max(.00001,spill),0,1);
    const gain=clamp(g/f,old.pad,old.pad+.09);
    const m=[mix(old.pad,dot(base,view.r)*gain,t),-dot(base,view.up)*gain*t,0,dot(base,view.f)/f*t,
      -dot(vert,view.r)*gain*t,mix(old.pad,dot(vert,view.up)*gain,t),0,-dot(vert,view.f)/f*t,
      0,0,1,0,g*sx*t,-g*sy*t,0,mix(1,factor,t)];
    el.style.transform='matrix3d('+m.join(',')+')';
  }
  render(view,t,season,particles=true){
    if(this.error)throw this.error;
    this.latest=view;this.reframe(view);
    const cmd=this.command(view,t,season),pad=this.moving?1.113:1;
    cmd[12]/=pad;
    return new Promise((resolve,reject)=>{
      const task={view,pad,cmd,moving:this.moving,w:this.width,h:this.height,scale:this.scale,particles,resolve,reject};
      if(!this.busy)this.dispatch(task);
      else{
        if(this.pending)this.pending.resolve(false);
        this.pending=task;
      }
    });
  }
}
async function startSoftware(canvas){
  const mod=await WebAssembly.compile(await bytesOf('fast.wasm'));
  if('Worker' in self){
    const url=URL.createObjectURL(new Blob(['('+rasterWorker.toString()+')()'],{type:'text/javascript'}));
    let thread;
    try{
      thread=new Worker(url);
      await new Promise((resolve,reject)=>{
        const timer=setTimeout(()=>reject(Error('绘制线程超时')),4100);
        thread.onmessage=()=>{clearTimeout(timer);resolve();};
        thread.onerror=e=>{e.preventDefault();clearTimeout(timer);reject(e);};
        thread.postMessage(['module',mod]);
      });
      return new ThreadView(canvas,thread);
    }catch(e){thread?.terminate();}finally{URL.revokeObjectURL(url);}
  }
  return new SoftwareView(canvas,new WebAssembly.Instance(mod).exports);
}
