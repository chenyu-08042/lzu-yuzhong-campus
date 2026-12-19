function basis(yaw,pitch,roll=0){
  const c=Math.cos(yaw),s=Math.sin(yaw),v=Math.cos(pitch),k=Math.sin(pitch);
  const f=[-c*v,-s*v,k],r=[-s,c,0],up=cross(r,f);
  const right=r.map((v,i)=>v*Math.cos(roll)+up[i]*Math.sin(roll));
  return {f,right,up:cross(right,f)};
}
function camera(eye,yaw,pitch,roll,fov,aspect){
  const {f,right:r,up}=basis(yaw,pitch,roll);
  const tx=Math.tan(fov*RAD/2)*Math.max(1,aspect/2.26)*Math.min(1,aspect*1.018);
  const sx=1/tx,sy=sx*aspect;
  const l=eye[2]>66?.68:eye[2]>34?.32:.147,h=5520;
  const k=(h+l)/(h-l),d=-2*h*l/(h-l);
  const vp=new Float32Array(16);
  for(let i=0;i<3;i++){
    vp[i*4]=r[i]*sx;vp[i*4+1]=up[i]*sy;vp[i*4+2]=f[i]*k;vp[i*4+3]=f[i];
  }
  vp[12]=-dot(r,eye)*sx;vp[13]=-dot(up,eye)*sy;
  vp[14]=d-dot(f,eye)*k;vp[15]=-dot(f,eye);
  return {eye,f,r,up,vp,sx,sy,aspect,ortho:false};
}
function ortho(center,radius,sun){
  const f=sun.map(x=>-x),r=unit(cross(f,[0,0,1])),up=cross(r,f);
  const vp=new Float32Array(16),reach=radius*1.44+137;
  for(let i=0;i<3;i++){
    vp[i*4]=r[i]/radius;vp[i*4+1]=up[i]/radius;vp[i*4+2]=f[i]/reach;
  }
  vp[12]=-dot(center,r)/radius;vp[13]=-dot(center,up)/radius;vp[14]=-dot(center,f)/reach;vp[15]=1;
  return {eye:center,f,r,up,vp,radius,reach,ortho:true};
}
function planes(vp){
  const out=[];
  for(let i=0;i<3;i++)for(let k of [-1,1]){
    const p=[vp[3]+k*vp[i],vp[7]+k*vp[4+i],vp[11]+k*vp[8+i],vp[15]+k*vp[12+i]];
    const d=Math.hypot(...p.slice(0,3));
    out.push(p.map(q=>q/d));
  }
  return out;
}
function inView(p,x,y,z,r){
  for(let j=0;j<6;j++){const a=p[j];if(a[0]*x+a[1]*y+a[2]*z+a[3]<-r)return false}
  return true;
}
function visible(p,b){
  for(let j=0;j<6;j++){
    const a=p[j];
    if(a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]+Math.abs(a[0])*b[3]+Math.abs(a[1])*b[4]+Math.abs(a[2])*b[5]<0)return false;
  }
  return true;
}
function distanceToBox(e,b){
  const u=Math.max(0,Math.abs(e[0]-b[0])-b[3]);
  const v=Math.max(0,Math.abs(e[1]-b[1])-b[4]);
  const w=Math.max(0,Math.abs(e[2]-b[2])-b[5]);
  return Math.sqrt(u*u+v*v+w*w);
}
function seasonWeights(phase){
  const q=phase-Math.floor(phase/4)*4;
  const id=Math.floor(q),t=q-id;
  const w=[0,0,0,0];w[id]=1-t;w[(id+1)%4]=t;
  return w;
}
class Viewport{
  constructor(canvas){
    this.canvas=canvas;
    const gl=this.gl=canvas.getContext('webgl2',{alpha:false,antialias:true,preserveDrawingBuffer:false,
      powerPreference:'high-performance',depth:true,stencil:false});
    if(!gl)throw Error('需要支持 WebGL 2 的浏览器，请启用图形加速或换用新版 Chrome、Edge、Safari。');
    const ext=gl.getExtension('WEBGL_debug_renderer_info');
    this.device=ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):'';
    this.software=/swiftshader|llvmpipe|software|lavapipe/i.test(this.device);
    this.touch=matchMedia('(pointer:coarse)').matches;
    this.level=this.software?0:this.touch?1:2;
    this.userQuality='auto';
    this.pixelFactor=1;
    this.sun=unit([.717,-.554,.723]);
    this.links={};this.day=0;
    this.info={};this.invalid=true;
    this.aniso=gl.getExtension('EXT_texture_filter_anisotropic');
    this.compile();
    this.setupLight();
    gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);
  }
  link(vs,fs,flags=''){
    const gl=this.gl;
    const pre='#version 300 es\nprecision highp float;\nprecision highp int;\nprecision highp sampler2D;\n';
    const defs=flags.split(' ').filter(Boolean).map(f=>'#define '+f+'\n').join('');
    const compile=(type,src)=>{
      const s=gl.createShader(type);gl.shaderSource(s,pre+defs+src);gl.compileShader(s);
      if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)){
        const log=gl.getShaderInfoLog(s);
        throw Error('着色器编译失败 '+flags+' '+log);
      }
      return s;
    };
    const vert=compile(gl.VERTEX_SHADER,vs),frag=compile(gl.FRAGMENT_SHADER,fs);
    const program=gl.createProgram();gl.attachShader(program,vert);gl.attachShader(program,frag);gl.linkProgram(program);
    if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error('显卡程序初始化失败 '+gl.getProgramInfoLog(program));
    gl.deleteShader(vert);gl.deleteShader(frag);
    const loc={};
    gl.useProgram(program);
    for(let i=0;i<gl.getProgramParameter(program,gl.ACTIVE_UNIFORMS);i++){
      const name=gl.getActiveUniform(program,i).name;loc[name]=gl.getUniformLocation(program,name);
    }
    for(const [key,tex] of Object.entries({uFoliage:0,uNoise:1,uSky:2,uShadeFar:3,uShadeNear:4}))
      if(loc[key])gl.uniform1i(loc[key],tex);
    return {program,loc};
  }
  compile(){
    this.skyProgram=this.link(SKY_VS,SKY_FS);
    this.ambientProgram=this.link(FLAKES_VS,FLAKES_FS);
    for(let kind of ['world','plant','sprite'])for(let cast of [false,true]){
      let flags=kind==='world'?'':kind==='plant'?'BOTANY':'BOTANY SPRITE';
      if(cast)flags+=' SHADOW';
      if(this.software)flags+=' SIMPLE';
      this.links[kind+(cast?1:0)]=this.link(DRAW_VS,DRAW_FS,flags);
    }
  }
  common(kind,view,cast){
    const gl=this.gl;
    const {program,loc:u}=typeof kind==='string'?this.links[kind+(cast?1:0)]:kind;
    gl.useProgram(program);
    if(u.uVp)gl.uniformMatrix4fv(u.uVp,false,view.vp);
    if(u.uEye)gl.uniform3fv(u.uEye,view.eye);
    if(u.uSun)gl.uniform3fv(u.uSun,this.sun);
    if(u.uTime)gl.uniform1f(u.uTime,this.time);
    if(u.uSeason)gl.uniform4fv(u.uSeason,this.w);
    if(u.uWeather)gl.uniform4fv(u.uWeather,this.weather);
    if(cast)return u;
    if(u.uAmbient)gl.uniform3fv(u.uAmbient,this.light.sky);
    if(u.uBounce)gl.uniform3fv(u.uBounce,this.light.bounce);
    if(u.uDirect)gl.uniform3fv(u.uDirect,this.light.direct);
    if(u.uHaze)gl.uniform3fv(u.uHaze,this.light.haze);
    if(u.uMist)gl.uniform1f(u.uMist,this.light.mist);
    if(u.uSkyrow){
      const id=((Math.floor(this.day)%4)+4)%4;
      gl.uniform2f(u.uSkyrow,id*.25,((id+1)%4)*.25);
      gl.uniform1f(u.uBlend,this.day-Math.floor(this.day));
    }
    if(u.uShadow){
      gl.uniform4f(u.uShadow,this.shadow[0].step,this.shadow[1].step,this.level>=2?1/this.shadow[1].width:0,0);
      gl.uniformMatrix4fv(u.uNearVP,false,this.shadow[1].vp);
      gl.uniformMatrix4fv(u.uFarVP,false,this.shadow[0].vp);
    }
    return u;
  }
  buffer(t,arr,usage){
    const gl=this.gl,buf=gl.createBuffer();gl.bindBuffer(t,buf);gl.bufferData(t,arr,usage||gl.STATIC_DRAW);return buf;
  }
  attr(i,n,type,norm,stride,off,instanced=0){
    const gl=this.gl;
    gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,type,norm,stride,off);gl.vertexAttribDivisor(i,instanced);
  }
  tex(slot,t){
    const gl=this.gl;
    gl.activeTexture(gl.TEXTURE0+slot);gl.bindTexture(gl.TEXTURE_2D,t);
  }
  colorTex(data,w,h,slot,n=4,mask=false){
    const gl=this.gl,t=gl.createTexture();
    this.tex(slot,t);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
    gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);
    const f=n===4?gl.RGBA:n===3?gl.RGB:gl.RG;
    if(w)gl.texImage2D(gl.TEXTURE_2D,0,n===2?gl.RG8:f,w,h,0,f,gl.UNSIGNED_BYTE,data);
    else gl.texImage2D(gl.TEXTURE_2D,0,f,f,gl.UNSIGNED_BYTE,data);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    if(mask){
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
      if(this.aniso&&!this.software)gl.texParameterf(gl.TEXTURE_2D,this.aniso.TEXTURE_MAX_ANISOTROPY_EXT,2);
    }
    return t;
  }
  async images(){
    const data=await unpack('leaves');
    const tex=(shape,n)=>{
      const count=shape[0]*shape[1],a=data.read(Uint8Array,count*n);
      const out=new Uint8Array(count*n);
      for(let j=0;j<n;j++)for(let i=0;i<count;i++)out[i*n+j]=a[i+j*count];
      return [out,shape[1],shape[0],0,n,true];
    };
    const leaf=tex(data.info.leaf,2),sprite=tex(data.info.canopy,4);
    data.check();
    let k=379947;
    const rand=()=>{k^=k<<13;k^=k>>>17;k^=k<<5;return k>>>24;};
    const noise=new Uint8Array(256*256*2);
    for(let i=0;i<noise.length;i++)noise[i]=rand();

    const url=URL.createObjectURL(new Blob([await bytesOf('horizon.jpg')],{type:'image/jpeg'}));
    const img=new Image();img.src=url;await img.decode();
    URL.revokeObjectURL(url);
    this.landscape(leaf,sprite,noise,img);
  }
  landscape(leaf,sprite,noise,img){
    const gl=this.gl;
    this.leaf=this.colorTex(...leaf);this.sprite=this.colorTex(...sprite);
    this.noise=this.colorTex(noise,256,256,1,2);
    this.sky=this.colorTex(img,0,0,2,3);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  }
  async buildings(){
    const gl=this.gl,p=await unpack('campus');
    const {v,i,clusters}=p.info;
    const xyz=p.read(Int32Array,3*v),color=p.read(Uint8Array,4*v),misc=p.read(Uint8Array,4*v);
    const faces=p.read(Uint32Array,i);
    p.check();
    for(let j=1;j<i;j++)faces[j]+=faces[j-1];
    const mem=new ArrayBuffer(v*20),cols=new Uint8Array(mem),pos=new Float32Array(mem);
    for(let j=0;j<3;j++){
      let sum=0;
      for(let k=0;k<v;k++){sum+=xyz[k+j*v];pos[k*5+j]=sum/1024;}
    }
    for(let j=0;j<4;j++)for(let k=0;k<v;k++){
      cols[k*20+12+j]=color[j*v+k];cols[k*20+16+j]=misc[j*v+k];
    }
    this.clusters=clusters;this.staticIndexCount=i;
    this.geometry(cols,faces,clusters);
  }
  geometry(cols,faces){
    const gl=this.gl;
    this.static=gl.createVertexArray();gl.bindVertexArray(this.static);
    this.buffer(gl.ARRAY_BUFFER,cols);this.attr(0,3,gl.FLOAT,false,20,0);
    this.attr(1,4,gl.UNSIGNED_BYTE,true,20,12);this.attr(2,4,gl.UNSIGNED_BYTE,true,20,16);
    this.buffer(gl.ELEMENT_ARRAY_BUFFER,faces);
    gl.bindVertexArray(null);
  }
  async grove(){
    const gl=this.gl,p=await unpack('grove');
    const {plants,protos,sizes,shape}=p.info;
    const inst=p.read(Float32Array,plants*9),pal=p.read(Uint8Array,plants*12);
    this.shapes=shape;this.kinds=protos.length;
    this.sizes=sizes;
    this.buf=new ArrayBuffer(48*plants);
    const u=new Uint8Array(this.buf),q=new Float32Array(this.buf);
    this.records=new Uint32Array(this.buf);this.local=q;this.population=plants;
    this.species=new Uint8Array(plants);this.variation=new Uint8Array(plants);
    for(let i=0;i<plants;i++){
      const b=i*12,k=i*9;
      q[b]=inst[k];q[b+1]=inst[k+1];q[b+2]=inst[k+2];q[b+3]=Math.sin(inst[k+6]);
      q[b+4]=inst[k+3];q[b+5]=inst[k+4];q[b+6]=inst[k+5];q[b+7]=Math.cos(inst[k+6]);
      for(let j=0;j<4;j++){
        const t=i*48+32+j*4;
        for(let g=0;g<3;g++)u[t+g]=pal[i*12+j*3+g];
        u[t+3]=j===0?inst[k+8]:(i*143+j*177)%251;
      }
      this.species[i]=inst[k+8];this.variation[i]=inst[k+7];
    }
    const models=[];
    for(const [nv,nf] of sizes)models.push([p.read(Int16Array,nv*3),p.read(Uint16Array,nv*2),
      p.read(Int8Array,nv*4),p.read(Uint8Array,nv*4),p.read(Uint16Array,nf)]);
    p.check();this.garden(models);
  }
  garden(models){
    const gl=this.gl;
    this.batchWords=new Uint32Array(this.records.length);
    this.instanceBuffer=this.buffer(gl.ARRAY_BUFFER,this.buf.byteLength,gl.DYNAMIC_DRAW);
    this.groups=Array.from({length:this.kinds*4},()=>[]);
    this.models=[];this.woodCounts=[];this.budCounts=[];
    for(const [pos,uv,normal,col,indices] of models){
      const vao=gl.createVertexArray();gl.bindVertexArray(vao);
      this.buffer(gl.ARRAY_BUFFER,pos);this.attr(0,3,gl.SHORT,false,0,0);
      this.buffer(gl.ARRAY_BUFFER,uv);this.attr(3,2,gl.UNSIGNED_SHORT,true,0,0);
      this.buffer(gl.ARRAY_BUFFER,normal);this.attr(2,4,gl.BYTE,true,0,0);
      this.buffer(gl.ARRAY_BUFFER,col);this.attr(1,4,gl.UNSIGNED_BYTE,true,0,0);
      // Place bare wood first, then spring blossom, then deciduous leaves.
      // In winter issue only the prefix and keep one GPU buffer for all seasons.
      const rank=m=>m===31?2:m===34?1:0;
      const sizes=[0,0,0];
      for(let i=0;i<indices.length;i+=3)sizes[rank(col[indices[i]*4+3])]+=3;
      this.woodCounts.push(sizes[0]);
      this.budCounts.push(sizes[0]+sizes[1]);
      let sorted=indices;
      if(sizes[1]+sizes[2]){
        sorted=new Uint16Array(indices.length);
        const cursor=[0,sizes[0],sizes[0]+sizes[1]];
        for(let i=0;i<indices.length;i+=3){
          const set=rank(col[indices[i]*4+3]),j=cursor[set];
          sorted[j]=indices[i];sorted[j+1]=indices[i+1];sorted[j+2]=indices[i+2];cursor[set]+=3;
        }
      }
      this.buffer(gl.ELEMENT_ARRAY_BUFFER,sorted);
      this.models.push(vao);
    }
    this.quad=gl.createVertexArray();gl.bindVertexArray(this.quad);
    this.buffer(gl.ARRAY_BUFFER,new Float32Array([-.5,0,-.5,.5,0,-.5,-.5,0,.5,.5,0,.5]));
    this.attr(0,3,gl.FLOAT,false,0,0);
    gl.bindVertexArray(null);
  }
  setupLight(){
    const gl=this.gl;
    if(this.shadow)for(const sh of this.shadow){gl.deleteFramebuffer(sh.fb);gl.deleteTexture(sh.tex);}
    const limit=Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE),gl.getParameter(gl.MAX_RENDERBUFFER_SIZE));
    const depth=(size,span)=>{
      size=Math.min(limit,size);
      const t=gl.createTexture();this.tex(0,t);
      gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,size,size,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null);
      for(const key of [gl.TEXTURE_MAG_FILTER,gl.TEXTURE_MIN_FILTER])gl.texParameteri(gl.TEXTURE_2D,key,gl.LINEAR);
      for(const key of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,key,gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);
      gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL);
      const fb=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,fb);
      gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,t,0);
      gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);
      const ok=gl.checkFramebufferStatus(gl.FRAMEBUFFER)===gl.FRAMEBUFFER_COMPLETE;
      if(!ok)throw Error('浏览器未能创建深度贴图');
      gl.bindFramebuffer(gl.FRAMEBUFFER,null);
      return {tex:t,fb,width:size,radius:span,step:2*span/size,vp:new Float32Array(16)};
    };
    this.shadow=[depth([1536,2048,3072,4096][this.level],1090),depth([768,1024,2048,3072][this.level],this.level>1?137:107)];
    this.invalid=true;
  }
  setQuality(q){
    this.userQuality=q;this.pixelFactor=1;
    const level=q==='auto'?(this.software?0:this.touch?1:2):q==='low'?0:q==='high'?3:1;
    if(level!==this.level){this.level=level;this.setupLight()}
    this.invalid=true;
  }
  palette(t){
    this.day=t;
    const s=this.w=seasonWeights(t),[summer,autumn,winter,spring]=s;
    this.weather=[1-ramp(.03,autumn>0?.612:.728,winter),ramp(autumn>0?.468:.17,.978,winter),1-ramp(0,.48,winter),
       ramp(.28,.78,autumn)*(1-ramp(.38,.88,winter))];
    const choose=(a,b,c,d)=>a.map((q,j)=>q*summer+b[j]*autumn+c[j]*winter+d[j]*spring);
    this.light={
      sky:choose([.37,.478,.609],[.335,.417,.566],[.46,.562,.71],[.396,.514,.687]),
      bounce:choose([.212,.225,.184],[.267,.205,.156],[.304,.349,.412],[.244,.244,.198]),
      direct:choose([1.244,1.133,.953],[1.431,1.093,.704],[.801,.84,.911],[1.307,1.145,1.019]),
      haze:choose([.656,.736,.811],[.817,.684,.571],[.695,.735,.805],[.727,.736,.749]),
      mist:.000331*summer+.000301*autumn+.00041*winter+.000291*spring
    };
  }

  drawStatic(view,p,cast=false,distant=false){
    const gl=this.gl;
    this.common('world',view,cast);
    gl.bindVertexArray(this.static);
    let calls=0,size=0;
    const speed=[.65,.86,1,1.48][this.level];
    const limit=this.level>0?4740:3070;
    // Static clusters are grouped by distance from their nearest face, not by the cluster centre.
    for(let j=0;j<this.clusters.length;j++){
      const b=this.clusters[j];
      if(!visible(p,b))continue;
      const d=distanceToBox(view.eye,b);
      if(d>limit)continue;
      let id=cast?(distant?0:2):d<64*speed?3:d<157*speed?2:d<388*speed?1:0;
      if(b[11]===3)continue;
      if(b[11]===1||b[11]===2){
        const hi=!cast&&d<Math.max(38,56*speed);
        if((b[11]===1)!==hi)continue;
        id=3;
      }
      const count=b[id+7];
      if(count===0)continue;
      gl.drawElements(gl.TRIANGLES,count,gl.UNSIGNED_INT,b[6]*4);calls++;size+=count;
    }
    if(!cast){this.info.staticCalls=calls;this.info.staticTris=size/3;}
  }
  drawPlants(view,p,cast=false,distant=false){
    const gl=this.gl,n=this.population,K=this.kinds*3,g=this.groups;
    const q=this.local,eye=view.eye;
    const quality=[.493,.759,1,1.47][this.level];
    for(let k=0;k<g.length;k++)g[k].length=0;
    const tile=this.variation;
    const [leaf,snow,flowers,fall]=this.weather;
    const subset=leaf<.001?(this.w[3]>.09?this.budCounts:this.woodCounts):null;
    const limit2=(cast?1850:this.level>0?1650:1060)**2;
    const close=cast?this.level>1?59:27:28;
    const bushes=cast?distant?201:315:Math.min(850,457*quality+100);
    for(let i=0;i<n;i++){
      const b=i*12,sp=this.species[i];
      if(sp>=11&&(cast||flowers<.001))continue;
      if(sp===14&&fall<.001)continue;
      const x=q[b],y=q[b+1],H=q[b+6],z=q[b+2]+.5*H;
      const a=eye[0]-x,c=eye[1]-y,e=eye[2]-z,dd=a*a+c*c+e*e;
      if(dd>limit2)continue;
      if(sp>=8&&dd>bushes*bushes)continue;
      if(sp>=11&&dd>228*228)continue;
      if(!inView(p,x,y,z,sp===14?2:Math.max(H*.872,q[b+4]*.925)))continue;
      const d=Math.sqrt(dd),w=tile[i],near=d/quality;
      let level;
      if(sp===15||sp===14){
        if(d>(sp===15?28:41)*quality+4)continue;
        level=near<9?0:near<19?1:2;
      }else if(sp>=11){
        if(near>170)continue;
        level=near<17?0:near<55?1:2;
      }else if(sp>=8){
        level=cast?distant?3:2:near<23?0:near<68?1:near<138?2:3;
      }else if(cast){
        level=!distant&&d<close?2:3;
      }else{
        const t=near/Math.min(1.35,.51+.045*H);
        // In the snow the intermediate mesh includes branches connecting
        // the twigs to their stems. Omitting leaves offsets its extra cost.
        const radius=sp<6?54+61*snow:54;
        level=t<20?0:t<radius?1:t<115?2:3;
      }
      g[level<3?w*3+level:K+w].push(b);
    }
    const inbuf=this.records,batch=this.batchWords;
    let end=0;
    for(const group of g)for(let j=0;j<group.length;j++){
      const o=group[j];
      for(let k=0;k<12;k++)batch[end++]=inbuf[o+k];
    }
    if(!end)return;
    gl.bindBuffer(gl.ARRAY_BUFFER,this.instanceBuffer);
    gl.bufferSubData(gl.ARRAY_BUFFER,0,batch,0,end);
    let offset=0,calls=0,size=0;
    for(let pass=0;pass<2;pass++){
      const u=this.common(pass?'sprite':'plant',view,cast);
      this.tex(0,pass?this.sprite:this.leaf);
      for(let j=pass?K:0;j<(pass?g.length:K);j++){
        const count=g[j].length;
        if(!count)continue;
        gl.bindVertexArray(pass?this.quad:this.models[j]);
        this.attr(4,4,gl.FLOAT,false,48,offset,1);this.attr(5,4,gl.FLOAT,false,48,offset+16,1);
        for(let k=0;k<4;k++)this.attr(6+k,4,gl.UNSIGNED_BYTE,true,48,offset+32+k*4,1);
        if(pass){
          const id=j-K,a=this.shapes[id];
          gl.uniform4f(u.uSprite,a[0],a[1],a[2],id);
          gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,count);size+=6*count;
        }else{
          const nIndices=subset?subset[j]:this.sizes[j][1];
          gl.drawElementsInstanced(gl.TRIANGLES,nIndices,gl.UNSIGNED_SHORT,0,count);
          size+=nIndices*count;
        }
        calls++;offset+=48*count;
      }
    }
    if(!cast){this.info.greenCalls=calls;this.info.greenTris=size/3;this.info.plants=end/12;}
    gl.bindVertexArray(null);
  }
  drawShadows(view){
    const gl=this.gl;
    const winter=this.weather[0]<.54;
    const update=this.invalid||winter!==this.cold;
    const far=this.shadow[0],near=this.shadow[1];
    const [x,y,z]=view.eye;
    const high=z>147;
    if(!update&&near.center&&len(x-near.center[0],y-near.center[1],z-near.center[2])<(this.level>=2?47:39)&&!high)return;
    if(!update&&high&&near.step===0)return;
    this.tex(3,null);this.tex(4,null);
    gl.colorMask(false,false,false,false);
    gl.enable(gl.DEPTH_TEST);
    const draw=(sh,center,outer)=>{
      const light=ortho(center,sh.radius,this.sun),p=planes(light.vp);
      sh.center=center;sh.vp=light.vp;sh.step=sh.radius*2/sh.width;
      gl.bindFramebuffer(gl.FRAMEBUFFER,sh.fb);
      gl.viewport(0,0,sh.width,sh.width);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      this.drawStatic(light,p,true,outer);this.drawPlants(light,p,true,outer);
    };
    if(update)draw(far,[-122,-52,39],true);
    if(!high)draw(near,[x+view.f[0]*13,y+view.f[1]*13,z+4.7],false);
    else{near.step=0;near.center=null;}
    this.tex(3,far.tex);this.tex(4,near.tex);
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.colorMask(true,true,true,true);
    this.invalid=false;this.cold=winter;
  }
  resize(aspect,moving=false,photo=false){
    const dpr=Math.min(devicePixelRatio,2);
    const w=this.canvas.clientWidth,h=this.canvas.clientHeight;
    const soft=this.software&&this.userQuality==='auto';
    const cap=photo?5200000:soft?(moving?161000:1120000):
      [750000,1390000,2590000,4650000][this.level]*this.pixelFactor**2;
    const m=Math.min(Math.sqrt(cap/(w*h)),photo?Math.max(dpr,2100/w):dpr);
    const width=Math.max(1,Math.round(w*m)),height=Math.max(1,Math.round(h*m));
    if(width!==this.canvas.width||height!==this.canvas.height){
      this.canvas.width=width;this.canvas.height=height;
    }
  }
  render(view,t,day,particles=true){
    const gl=this.gl,canvas=this.canvas;
    this.time=t;this.palette(day);
    this.drawShadows(view);
    gl.viewport(0,0,canvas.width,canvas.height);
    gl.clear(gl.DEPTH_BUFFER_BIT);
    gl.disable(gl.DEPTH_TEST);gl.bindVertexArray(null);
    const u=this.common(this.skyProgram,view,false);
    gl.uniform3fv(u.uFace,view.f);
    gl.uniform3fv(u.uRight,view.r.map(x=>x/view.sx));
    gl.uniform3fv(u.uUp,view.up.map(x=>x/view.sy));
    gl.drawArrays(gl.TRIANGLES,0,3);
    gl.enable(gl.DEPTH_TEST);
    const p=planes(view.vp);
    this.drawStatic(view,p);this.drawPlants(view,p);
    if(particles&&(this.w[1]>.36||this.w[2]>.2)&&view.eye[2]<69){
      gl.bindVertexArray(null);
      const loc=this.common(this.ambientProgram,view,false);
      gl.uniform1f(loc.uPixels,canvas.height*view.sy*.92);
      gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
      gl.depthMask(false);gl.drawArrays(gl.POINTS,0,this.w[2]>this.w[1]?2980:237);
      gl.depthMask(true);gl.disable(gl.BLEND);
    }
    gl.bindVertexArray(null);
  }
}
