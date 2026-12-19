const Interval=(q,min,max)=>Math.min(max,Math.max(min,q));
const studioMath=(()=>{
  const sin=Math.sin,cos=Math.cos;
  function basis(yaw,pitch){
    const s=sin(yaw),c=cos(yaw),u=sin(pitch),v=cos(pitch);
    return [[c,0,-s],[-s*u,v,-c*u],[s*v,u,c*v]];
  }
  const diff=(a,b)=>a.map((v,k)=>v-b[k]);
  const times=(a,k)=>a.map(v=>v*k);
  const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
  function corners(size){
    const points=[];
    for(let i=0;i<8;i++)points.push(size.map((v,k)=>v*((i>>k)&1?-.5:.5)));
    return points;
  }
  return {basis,diff,times,dot,corners};
})();
class Studio {
  constructor(canvas){
    const g=this.g=canvas.getContext('webgl2',{alpha:false,antialias:false,depth:true,
      powerPreference:'high-performance',preserveDrawingBuffer:true});
    if(!g)throw Error('此设备无法启用 WebGL 2。可以继续选择和下载模型。');
    this.canvas=canvas;
    const ext=g.getExtension('WEBGL_debug_renderer_info');
    this.soft=ext&&/SwiftShader|llvmpipe|Software Renderer/i.test(g.getParameter(ext.UNMASKED_RENDERER_WEBGL));
    this.shadowSize=Math.min(g.getParameter(g.MAX_TEXTURE_SIZE),this.soft?1536:matchMedia('(pointer:coarse)').matches?2048:3072);
    this.shadow=this.shader(lampSetup.vert,lampSetup.shade);
    this.paint=this.shader(lampSetup.vert,lampSetup.colour);
    this.tone=this.shader(lampSetup.flat,lampSetup.finish);
    this.plane=g.createVertexArray();
    g.bindVertexArray(this.plane);
    const b=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,b);
    g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,0,-1,1,0,-1,-1,0,1,1,0,1]),g.STATIC_DRAW);
    g.vertexAttribPointer(0,3,g.FLOAT,false,0,0);g.enableVertexAttribArray(0);
    g.bindVertexArray(null);
    this.blank=this.tex(g.RGBA8,1,1);
    g.texSubImage2D(g.TEXTURE_2D,0,0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array([255,255,255,255]));
    this.sunMap=this.buffer(this.shadowSize,this.shadowSize,true);
    this.model=null;this.spin=false;this.dark=false;this.light=0;
    this.clay=false;this.wire=false;this.framePending=false;this.moving=false;this.rebuild=true;
    this.obj=[];this.buffers=[];this.arrays=[];this.images=[];this.pan=[0,0];this.zoom=1;
    this.drawCount=0;this.rendered=false;
    this.onmessage=()=>{};
    this.interact();
    new ResizeObserver(()=>this.schedule()).observe(canvas);
    document.addEventListener('visibilitychange',()=>{this.clock=performance.now();if(!document.hidden)this.schedule();});
    canvas.addEventListener('webglcontextlost',e=>{
      e.preventDefault();this.lost=true;this.onmessage('图形设备已暂停。保存模型后可刷新页面恢复。');
    });
  }
  shader(a,b){
    const g=this.g,p=g.createProgram();
    const part=(kind,src)=>{
      const s=g.createShader(kind);g.shaderSource(s,src);g.compileShader(s);
      if(!g.getShaderParameter(s,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(s));
      g.attachShader(p,s);g.deleteShader(s);
    };
    part(g.VERTEX_SHADER,a);part(g.FRAGMENT_SHADER,b);g.linkProgram(p);
    if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p));
    const u={};
    for(let i=0;i<g.getProgramParameter(p,g.ACTIVE_UNIFORMS);i++){
      const name=g.getActiveUniform(p,i).name;u[name]=g.getUniformLocation(p,name);
    }
    return {p,u};
  }
  tex(type,w,h){
    const g=this.g,t=g.createTexture(),linear=type===g.RGBA8;
    g.bindTexture(g.TEXTURE_2D,t);
    g.texStorage2D(g.TEXTURE_2D,1,type,w,h);
    for(const id of [g.TEXTURE_MIN_FILTER,g.TEXTURE_MAG_FILTER])g.texParameteri(g.TEXTURE_2D,id,linear?g.LINEAR:g.NEAREST);
    for(const id of [g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T])g.texParameteri(g.TEXTURE_2D,id,g.CLAMP_TO_EDGE);
    return t;
  }
  buffer(w,h,depthOnly=false){
    const g=this.g,f=g.createFramebuffer();
    g.bindFramebuffer(g.FRAMEBUFFER,f);
    const z=this.tex(g.DEPTH_COMPONENT24,w,h);
    let c;
    g.framebufferTexture2D(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.TEXTURE_2D,z,0);
    if(depthOnly){
      g.texParameteri(g.TEXTURE_2D,g.TEXTURE_COMPARE_MODE,g.COMPARE_REF_TO_TEXTURE);
      g.texParameteri(g.TEXTURE_2D,g.TEXTURE_COMPARE_FUNC,g.LEQUAL);
      for(const id of [g.TEXTURE_MIN_FILTER,g.TEXTURE_MAG_FILTER])g.texParameteri(g.TEXTURE_2D,id,g.LINEAR);
      g.drawBuffers([g.NONE]);g.readBuffer(g.NONE);
    }else{
      c=this.tex(g.RGBA8,w,h);
      g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,c,0);
    }
    if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error('图形缓冲区不可用');
    g.bindFramebuffer(g.FRAMEBUFFER,null);g.bindTexture(g.TEXTURE_2D,null);
    return {f,z,c,w,h};
  }
  bind(i,t){
    const g=this.g;g.activeTexture(g.TEXTURE0+i);g.bindTexture(g.TEXTURE_2D,t);
  }
  resize(){
    const c=this.canvas,g=this.g,coarse=this.moving||this.spin;
    const cap=this.soft?(coarse?.24:1.65):coarse?1.68:3.8;
    const w=Math.max(2,c.clientWidth),h=Math.max(2,c.clientHeight);
    this.ratio=w/h;
    if(this.focusGroup){
      if(this.ratio>=1.24){this.pan=[.078,.679];this.zoom=1.84;}
      else if(this.ratio>=1){this.pan=[.09,.615];this.zoom=1.64;}
      else{this.pan=[.085,.509];this.zoom=1.37;}
    }
    const pixel=Math.min(coarse?1.4:2.4,coarse?devicePixelRatio:Math.max(1.54,devicePixelRatio),Math.sqrt(cap*1e6/(w*h)));
    const width=Math.max(2,Math.round(w*pixel)),height=Math.max(2,Math.round(h*pixel));
    if(this.pass&&width===c.width&&height===c.height)return;
    c.width=width;c.height=height;
    if(this.pass){
      g.deleteFramebuffer(this.pass.f);
      g.deleteTexture(this.pass.z);g.deleteTexture(this.pass.c);
    }
    this.pass=this.buffer(width,height);
  }
  forget(){
    const g=this.g;
    if(this.model){
      for(const x of this.arrays)g.deleteVertexArray(x);
      for(const x of this.buffers)g.deleteBuffer(x);
      for(const x of this.images)g.deleteTexture(x);
      this.obj=[];this.buffers=[];this.arrays=[];this.images=[];
    }
    this.model=null;
  }
  upload(model,pictures){
    if(model===this.model)return;
    this.forget();
    const g=this.g;
    this.model=model;
    for(const pic of pictures){
      const t=g.createTexture();
      this.images.push(t);
      this.bind(0,t);
      g.texImage2D(g.TEXTURE_2D,0,g.SRGB8_ALPHA8,g.RGBA,g.UNSIGNED_BYTE,pic);
      for(const id of [g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T])g.texParameteri(g.TEXTURE_2D,id,g.CLAMP_TO_EDGE);
      g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR_MIPMAP_LINEAR);
      g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR);g.generateMipmap(g.TEXTURE_2D);
    }
    this.prims=new Map();
  }
  mesh(prim){
    if(this.prims.has(prim))return this.prims.get(prim);
    const g=this.g,m=this.model,d=m.doc;
    const vao=g.createVertexArray();this.arrays.push(vao);g.bindVertexArray(vao);
    const channels=[['POSITION',3],['NORMAL',3],['COLOR_0',4],['TEXCOORD_0',2]];
    function attribute(index,i,len){
      const a=d.accessors[index];
      g.vertexAttribPointer(i,len,a.componentType,!!a.normalized,0,0);
      g.enableVertexAttribArray(i);
    }
    for(let i=0;i<channels.length;i++){
      const [key,len]=channels[i],index=prim.attributes[key];
      if(index===undefined)continue;
      this.allocate(g.ARRAY_BUFFER,m.values(index));attribute(index,i,len);
    }
    const indices=m.values(prim.indices),elements=this.allocate(g.ELEMENT_ARRAY_BUFFER,indices);
    const material=d.materials[prim.material],spec=material.pbrMetallicRoughness;
    const tex=spec.baseColorTexture;
    const entry={vao,elements,indices,vertices:d.accessors[prim.attributes.POSITION].count,info:[spec.metallicFactor||0,spec.roughnessFactor||.75,0],
      cutoff:material.alphaMode==='MASK'?material.alphaCutoff??.5:0,
      tex:tex?this.images[d.textures[tex.index].source]:null,emission:material.emissiveFactor||[0,0,0],
      type:d.accessors[prim.indices].componentType};
    this.prims.set(prim,entry);
    g.bindVertexArray(null);
    return entry;
  }
  allocate(target,data){
    const g=this.g,b=g.createBuffer();this.buffers.push(b);
    g.bindBuffer(target,b);g.bufferData(target,data,g.STATIC_DRAW);return b;
  }
  lines(entry){
    const g=this.g;
    if(!entry.lines){
      const a=entry.indices,edges=new a.constructor(a.length*2);
      for(let i=0,j=0;i<a.length;i+=3){
        edges[j++]=a[i];edges[j++]=a[i+1];edges[j++]=a[i+1];edges[j++]=a[i+2];
        edges[j++]=a[i+2];edges[j++]=a[i];
      }
      entry.lines=this.allocate(g.ELEMENT_ARRAY_BUFFER,edges);
    }else g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,entry.lines);
    g.drawElements(g.LINES,entry.indices.length*2,entry.type,0);
    g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,entry.elements);
  }
  set(model,pictures,nodes,angle,retain=false,targetBounds=null){
    this.upload(model,pictures);
    const bounds=targetBounds||PartModel.union(nodes.map(n=>n.bounds));
    const scale=this.scale=2/Math.max(.0001,...bounds.size);
    const {times,diff,corners}=studioMath;
    this.size=times(bounds.size,scale);this.shape=corners(this.size);
    this.obj=nodes.map(node=>({node,move:times(diff(node.translation,bounds.mid),scale),
             scale:times(node.scale,scale),prim:node.prim.map(p=>this.mesh(p))}));
    this.start=angle.map(q=>q*Math.PI/180);
    this.rendered=false;
    if(!retain)this.reset();
    else{this.rebuild=true;this.schedule();}
  }
  reset(){
    if(!this.start)return;
    this.focusGroup=false;
    [this.yaw,this.pitch]=this.start;this.fitAngle=this.start;this.pan=[0,0];this.zoom=1;
    this.light=0;this.rebuild=true;this.schedule();
  }
  setLight(){
    this.light=(this.light+1)%4;this.rebuild=true;this.schedule();return this.light;
  }
  lookUp(){
    this.focusGroup=false;
    this.yaw=0;this.pitch=1.5707;this.fitAngle=[this.yaw,this.pitch];this.pan=[0,0];this.zoom=1.03;this.schedule();
  }
  sun(){
    const {basis,times,dot}=studioMath,g=this.g,pass=this.sunMap;
    const [side,top,back]=basis(this.start[0]+[-.87,.97,2.38,-2.37][this.light],[.885,.73,.62,.97][this.light]);
    const span=a=>Math.max(.11,1.065*Math.max(...this.shape.map(q=>Math.abs(dot(q,a)))));
    const x=span(side),y=span(top);
    this.beam={back,ex:times(side,1/x),ey:times(top,1/y)};
    this.bind(1,null);
    g.bindFramebuffer(g.FRAMEBUFFER,pass.f);g.viewport(0,0,pass.w,pass.h);
    g.clear(g.DEPTH_BUFFER_BIT);
    g.useProgram(this.shadow.p);
    const u=this.shadow.u;
    g.uniform3fv(u.side,side);g.uniform3fv(u.top,top);g.uniform3fv(u.back,back);
    g.uniform4f(u.lens,x,y,.31,0);g.uniform1f(u.eye,0);
    g.uniform1i(u.lampPass,1);g.uniform1i(u.atlas,0);
    g.uniform2f(u.pan,0,0);
    this.objects(u,true);
    this.rebuild=false;
  }
  objects(u,depth,wire=false,dots=false){
    const g=this.g;
    for(const part of this.obj){
      g.uniform3fv(u.moveBy,part.move);g.uniform3fv(u.scaleBy,part.scale);
      for(const p of part.prim){
        this.bind(0,p.tex||this.blank);
        g.bindVertexArray(p.vao);
        g.uniform1i(u.painted,!!p.tex);g.uniform1f(u.cutoff,p.cutoff);
        if(!depth){
          g.uniform3fv(u.mat,p.info);g.uniform3fv(u.glow,p.emission);
        }
        if(dots)g.drawArrays(g.POINTS,0,p.vertices);
        else if(wire)this.lines(p);
        else g.drawElements(g.TRIANGLES,p.indices.length,p.type,0);
      }
    }
    g.bindVertexArray(null);
  }
  render(){
    if(this.lost||!this.obj.length||document.hidden)return;
    this.resize();
    const {basis,times,dot,diff}=studioMath;
    const g=this.g,pass=this.pass,coarse=this.moving||this.spin;
    g.enable(g.DEPTH_TEST);g.depthFunc(g.LEQUAL);g.disable(g.CULL_FACE);g.disable(g.BLEND);
    g.depthMask(true);
    if(this.rebuild)this.sun();
    const [side,top,back]=basis(this.yaw,this.pitch);
    const sy=.333*Math.max(1,1/this.ratio),sx=sy*this.ratio;
    const [right0,up0,back0]=basis(...this.fitAngle);
    const dist=Math.max(...this.shape.map(q=>dot(back0,q)+1.14*Math.max(Math.abs(dot(right0,q))/sx,Math.abs(dot(up0,q))/sy)));
    const distance=Math.max(.065,dist/this.zoom);
    const near=Math.max(.009,distance-2.35),far=distance+18;
    const lens=[sx,sy,(far+near)/(far-near),2*far*near/(far-near)];
    this.factor=2*sy*distance/this.canvas.clientHeight;
    const viewpoint=diff(diff(times(back,distance),times(side,this.pan[0])),times(top,this.pan[1]));
    this.ray={side,top,back,viewpoint,sx,sy,near};
    const bg=this.dark?[.093,.156,.151]:[.925,.929,.905];
    this.bind(0,this.blank);this.bind(1,this.sunMap.z);
    g.bindFramebuffer(g.FRAMEBUFFER,pass.f);g.viewport(0,0,pass.w,pass.h);
    g.clearColor(...bg,1);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
    g.useProgram(this.paint.p);
    const u=this.paint.u,beam=this.beam;
    g.uniform3fv(u.side,side);g.uniform3fv(u.top,top);g.uniform3fv(u.back,back);
    g.uniform4fv(u.lens,lens);g.uniform1f(u.eye,distance);g.uniform2fv(u.pan,this.pan);
    g.uniform1i(u.lampPass,0);g.uniform1i(u.atlas,0);g.uniform1i(u.shadow,1);
    g.uniform3fv(u.sun,beam.back);g.uniform3fv(u.ex,beam.ex);g.uniform3fv(u.ey,beam.ey);
    g.uniform3fv(u.viewpoint,viewpoint);g.uniform3fv(u.background,bg);
    g.uniform3f(u.settings,1/this.shadowSize,0,.72/this.shadowSize);
    g.uniform2f(u.footprint,this.size[0]*.49,this.size[2]*.49);
    g.uniform3fv(u.ink,this.dark?[.76,.892,.752]:[.037,.135,.128]);
    g.uniform1i(u.coarse,coarse);g.uniform1i(u.clay,this.clay);
    g.uniform1i(u.wire,0);g.uniform1f(u.dotSize,0);
    // The neutral studio floor only receives shadows. It is never exported.
    g.bindVertexArray(this.plane);
    g.uniform1i(u.floorPass,1);g.uniform1i(u.painted,0);
    g.uniform3f(u.moveBy,0,-.5*this.size[1]-.002,0);g.uniform3f(u.scaleBy,9,1,9);
    if(this.pitch>.012&&!this.noFloor)g.drawArrays(g.TRIANGLE_STRIP,0,4);
    g.uniform1i(u.floorPass,0);
    if(this.wire){g.enable(g.POLYGON_OFFSET_FILL);g.polygonOffset(1,1);}
    this.objects(u,false);
    if(this.wire){
      g.disable(g.POLYGON_OFFSET_FILL);g.depthMask(false);g.enable(g.BLEND);
      g.blendFunc(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA);g.uniform1i(u.wire,1);
      this.objects(u,false,true);
      g.depthMask(true);g.disable(g.BLEND);
    }
    // In a kilometre-wide view, a lamp post can be much thinner than a pixel.
    // Keep the original projected positions legible. Never change exported data.
    if(this.markers&&this.zoom<4){
      const radius=Math.max(1,2.55*(pass.w/this.canvas.clientWidth)*Math.min(1,4-this.zoom));
      g.uniform1f(u.dotSize,radius);g.depthMask(false);
      this.objects(u,false,false,true);
      g.uniform1f(u.dotSize,0);g.depthMask(true);
    }
    g.bindFramebuffer(g.FRAMEBUFFER,null);g.disable(g.DEPTH_TEST);g.useProgram(this.tone.p);
    const t=this.tone.u;
    this.bind(0,pass.c);this.bind(1,pass.z);
    g.uniform1i(t.rgb,0);g.uniform1i(t.depths,1);g.uniform4fv(t.lens,lens);
    g.uniform2f(t.texel,1/pass.w,1/pass.h);
    const r=Interval(.044*pass.h/(sy*distance),4,26);
    g.uniform2f(t.sampleStep,r/pass.w,r/pass.h);g.uniform1i(t.coarse,coarse);
    g.drawArrays(g.TRIANGLES,0,3);g.depthMask(true);
    this.rendered=true;this.drawCount++;this.onDraw?.(this.factor/this.scale);
  }
  schedule(moving=false){
    if(moving){
      this.moving=true;clearTimeout(this.timer);
      this.timer=setTimeout(()=>{this.moving=false;this.schedule();},153);
    }
    if(this.lost||this.framePending||document.hidden)return;
    this.framePending=true;
    requestAnimationFrame(t=>{
      this.framePending=false;
      if(this.spin)this.yaw+=Math.min(75,t-(this.clock||t))*.0003;
      this.clock=t;this.render();
      if(this.spin)this.schedule();
    });
  }
  rotate(dx,dy){
    this.focusGroup=false;
    this.yaw-=dx*.0084;this.pitch=Interval(this.pitch+dy*.0072,-.49,1.5707);
    this.schedule(true);
  }
  shift(x,y){
    this.focusGroup=false;
    if(!this.factor)return;
    this.pan[0]+=x*this.factor;this.pan[1]-=y*this.factor;this.schedule(true);
  }
  magnify(k,x=0,y=0){
    this.focusGroup=false;
    const z=this.zoom;
    this.zoom=Interval(z*k,.32,54);
    if(this.factor){
      const c=this.factor*(z/this.zoom-1.);
      this.pan[0]+=x*c;this.pan[1]-=y*c;
    }
    this.schedule(true);
  }
  interact(){
    const c=this.canvas,pointers=new Map(),at=e=>[e.clientX,e.clientY];
    const relative=p=>{
      const r=c.getBoundingClientRect();
      return [p[0]-r.left-r.width/2,p[1]-r.top-r.height/2];
    };
    const two=()=>{
      const [p,q]=[...pointers.values()];
      return [Math.max(5,Math.hypot(p[0]-q[0],p[1]-q[1])),[(p[0]+q[0])/2,(p[1]+q[1])/2]];
    };
    c.addEventListener('contextmenu',e=>e.preventDefault());
    let pressPoint=null,clickTimer=0;
    const drop=()=>{clearTimeout(clickTimer);clickTimer=0;pressPoint=null;};
    c.addEventListener('pointerdown',e=>{
      pressPoint=pointers.size===0&&e.button===0&&!this.spin&&!e.shiftKey?[e.clientX,e.clientY,performance.now()]:null;
      c.focus({preventScroll:true});pointers.set(e.pointerId,at(e));c.setPointerCapture(e.pointerId);
      c.classList.add('moving');
      if(this.spin){this.spin=false;this.onPause?.();}
    });
    c.addEventListener('pointermove',e=>{
      const p=pointers.get(e.pointerId);
      if(!p||!this.start||pointers.size>2)return;
      const q=at(e);
      if(pressPoint&&Math.hypot(pressPoint[0]-q[0],pressPoint[1]-q[1])>5)pressPoint=null;
      if(pointers.size===2){
        const [l,a]=two();pointers.set(e.pointerId,q);
        const [m,b]=two();
        this.magnify(m/l,...relative(a));this.shift(b[0]-a[0],b[1]-a[1]);
      }else{
        pointers.set(e.pointerId,q);
        const dx=q[0]-p[0],dy=q[1]-p[1];
        if(e.buttons&6||e.shiftKey)this.shift(dx,dy);
        else this.rotate(dx,dy);
      }
    });
    c.addEventListener('pointerup',e=>{
      if(!pressPoint||performance.now()-pressPoint[2]>540)return;
      pressPoint=null;
      if(clickTimer){drop();this.reset();return;}
      const point=at(e),parts=this.obj;
      clickTimer=setTimeout(()=>{
        clickTimer=0;
        if(parts!==this.obj||this.spin||this.moving)return;
        const id=visiblePart(this,...point);
        if(id>=0)this.onPart?.(id);
      },259);
    });
    c.addEventListener('pointercancel',drop);
    for(const k of ['pointerup','pointercancel','lostpointercapture'])c.addEventListener(k,e=>{
      pointers.delete(e.pointerId);if(!pointers.size)c.classList.remove('moving');
    });
    c.addEventListener('wheel',e=>{
      e.preventDefault();
      const d=e.deltaY*(e.deltaMode===1?18:e.deltaMode===2?240:1);
      this.magnify(Math.exp(-Interval(d,-380,380)*.00134),...relative(at(e)));
    },{passive:false});
    c.addEventListener('dblclick',()=>{drop();this.reset();});
    window.addEventListener('blur',()=>{pointers.clear();c.classList.remove('moving');});
  }
}
