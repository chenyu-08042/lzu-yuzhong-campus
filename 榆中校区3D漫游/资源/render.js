'use strict';
/* 榆中 · Native WebGL2 viewer. All meshes are prebuilt; no network, framework or plug-in. */
(() => {
const vertex=`#version 300 es
precision highp float;
layout (location=0) in vec3 P;
layout (location=1) in vec4 Col;
uniform vec3 eye, fwd, rightDir, upDir;
uniform vec4 lens;
out vec3 rel;
flat out vec4 tint;
void main(){
    rel=P-eye;
    float depth=dot(rel,fwd);
    gl_Position=vec4(dot(rel,rightDir)*lens.x, dot(rel,upDir)*lens.y,depth*lens.z-lens.w, depth);
    tint=Col;
}`;
const skyV=`#version 300 es
uniform vec3 fwd,rightDir,upDir;
uniform vec4 lens;
out vec3 world;
void main(){
    vec2 t=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.;
    gl_Position=vec4(t,1.,1.);
    world=fwd+t.x/lens.x*rightDir+t.y/lens.y*upDir;
}`;
const shared=`
const vec3 sun=vec3(.39344,-.52206,.75664);
const vec3 horizon=vec3(.888,.903,.896);
float hash(vec2 p){ vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z);}
float n2(vec2 p){ vec2 i=floor(p);vec2 t=fract(p);t=t*t*(3.-2.*t);return mix(mix(hash(i),hash(i+vec2(1,0)),t.x),mix(hash(i+vec2(0,1)),hash(i+1.),t.x),t.y);}
vec3 atmosphere(vec3 d){
    float z=max(0.,d.z);
    vec3 base=mix(horizon,vec3(.188,.405,.698),1.-exp(-3.55*pow(z,.85)));
    float a=max(0.,dot(sun,d));
    return base+vec3(1.,.834,.594)*(.125*pow(a,5.)+.205*pow(a,55.));
}
`;
const skyF=`#version 300 es
precision highp float;
in vec3 world;
out vec4 frag;
`+shared+`
void main(){
    vec3 d=normalize(world);
    float z=max(.035,d.z);
    vec2 uv=vec2(d.x*1.83,d.y*1.14)/(z+.105)+vec2(53.7,4.63);
    vec2 w=uv;
    float cum=.56*n2(w);w=mat2(1.65,-1.02,1.02,1.65)*w+1.52;
    cum+=.26*n2(w);w=mat2(1.37,1.69,-1.69,1.37)*w-23.2;
    cum+=.13*n2(w)+.057*n2(2.01*w);
    float m=smoothstep(.445,.735,cum)*smoothstep(.012,.189,d.z);
    vec3 col=mix(atmosphere(d),vec3(.992,.974,.941),.83*m);
    col+=vec3(1.,.846,.642)*pow(max(0.,dot(d,sun)),2300.);
    frag=vec4(col,1.);
}`;
const fragment=`#version 300 es
precision highp float;
precision highp int;
precision highp usampler2D;
in vec3 rel;
flat in vec4 tint;
out vec4 frag;
uniform usampler2D land;
uniform vec3 eye;
uniform int quality, pick;
`+shared+`
float seen(ivec2 i,float z){
   float h=float(texelFetch(land,i,0).r)*.01-20.;
   return 1.-smoothstep(z,z+.13,h);
}
float litAt(vec3 p,vec3 n){
    vec2 idx=(p.xy-p.z*vec2(.52,-.69)+vec2(885.,602.))/.38;
    if(any(lessThan(idx,vec2(1.)))||any(greaterThanEqual(idx,vec2(textureSize(land,0)-2))))return 1.;
    float bias=.064+.232*(1.-max(0.,dot(n,sun)));
    ivec2 i=ivec2(floor(idx));vec2 u=fract(idx);
    if(quality==0)return seen(ivec2(round(idx)),p.z+bias+.07);
    float z=p.z+bias;
    return mix(mix(seen(i,z),seen(i+ivec2(1,0),z),u.x),mix(seen(i+ivec2(0,1),z),seen(i+ivec2(1,1),z),u.x),u.y);
}
float seam(float u,float width,float aa){
    float a=abs(fract(u+.5)-.5);
    return (1.-smoothstep(width*.5,width+aa,a))*(1.-smoothstep(.11,.41,aa));
}
void main(){
    vec3 p=eye+rel;
    vec3 g=cross(dFdx(rel),dFdy(rel));
    float q=max(1e-24,dot(g,g));
    vec3 n=g*inversesqrt(q);
    vec3 d=normalize(rel);
    float z=length(rel);
    if(pick>0){
        uint qz=uint(round(1000.*z));
        frag=vec4(vec3(uvec3(qz&255u,(qz>>8)&255u,(qz>>16)&255u))/255.,1.);
        return;
    }
    if(dot(d,n)>0.) n=-n;
    int mat=int(tint.a*255.+.5);
    float up=n.z*.5+.5;
    float ndl=max(0.,dot(n,sun));
    float sunlit=ndl>.005?litAt(p,n):0.;
    vec3 base=tint.rgb;
    float raw=hash(gl_FragCoord.xy)-.5;
    float face=1.-abs(dot(d,n));
    float fres=face*face;fres*=fres;
    vec3 amb=mix(vec3(.534,.545,.583),vec3(.727,.780,.885),up);
    vec3 direct=vec3(.478,.419,.338)*sunlit*ndl;
    vec3 illum=amb+direct;
    vec2 plane=(abs(n.z)>.70?p.xy:(abs(n.x)>.65?p.yz:p.xz));
    vec2 footprint=fwidth(plane);
    float grad=max(footprint.x,footprint.y);
    if(mat==0){
      if(z<150.&&quality==1&&abs(n.z)<.62){
        vec2 u=plane*vec2(1.14,1.86);
        float f=max(seam(u.x,.009,footprint.x),seam(u.y,.017,1.78*footprint.y));
        base*=1.-.067*f;
        base+=.017*(n2(plane*1.2)-.5);
      }
    } else if(mat==3||mat==4){
       float tone=n2(.224*p.xy+.086*p.z);
       if(mat==3){
          illum=mix(illum,vec3(.690,.756,.713)+vec3(.391,.330,.25)*sunlit*max(.23,ndl),.60);
          base*=.963+tone*.078;
          if(z<100.&&quality==1){float t=n2(3.38*plane+p.z);base+=.047*(t-.51)*(1.-smoothstep(.11,.38,grad));}
          illum+=.078*fres;
       }else{
          base*=.919+.153*tone;
          if(z<115.&&quality==1)base+=.038*(n2(4.4*plane)-.5)*(1.-smoothstep(.11,.39,grad));
       }
    }else if(mat==6&&z<90.&&quality==1){
        base+=.026*(n2(6.4*plane)-.5)*(1.-smoothstep(.16,.39,grad));
        if(base.r>.57&&base.b>.49&&n.z>.78){
           vec2 u=plane*vec2(1.27,1.27);
           base*=1.-.133*max(seam(u.x,.008,footprint.x),seam(u.y,.008,footprint.y));
        }
    }
    vec3 col=base*illum;
    if(mat==1||mat==2){
        vec3 rr=reflect(d,n);
        vec3 env=mix(vec3(.14,.229,.280),atmosphere(rr),smoothstep(-.18,.17,rr.z));
        col=mix(col,env,mat==1?.131+.315*fres:.418);
        col+=vec3(.23,.181,.124)*sunlit*pow(max(dot(sun,rr),.0),32.);
    } else if(mat==7)col+=vec3(.129,.146,.125)*fres;
    else if(mat==8)col=mix(col,base,.60);
    else if(mat==5)col=max(col,base*.98);
    float aerial=smoothstep(70.,510.,eye.z);
    float fog=1.-exp(-z*mix(.000284,.000168,aerial));
    col=mix(col,horizon,fog);
    col=col*(1.037-.065*length(col-vec3(.44)))+.007;
    frag=vec4(col+raw*.00335,1.);
}`;
// A driver that identifies itself as a software rasterizer still runs WebGL2,
// not a separate CPU renderer. Keep the fallback shader compact; no network or recompilation.
const liteFragment=`#version 300 es
precision highp float;
precision highp int;
precision highp usampler2D;
in vec3 rel;
flat in vec4 tint;
out vec4 frag;
uniform usampler2D land;
uniform vec3 eye;
uniform int quality,pick;
void main(){
 float z=length(rel);
 if(pick>0){
   uint b=uint(round(1000.*z));
   frag=vec4(vec3(uvec3(b&255u,(b>>8)&255u,(b>>16)&255u))/255.,1.);
   return;
 }
 vec3 p=eye+rel,g=cross(dFdx(rel),dFdy(rel));
 vec3 n=g*inversesqrt(max(1e-20,dot(g,g)));
 if(dot(rel,n)>0.)n=-n;
 vec2 idx=(p.xy-p.z*vec2(.52,-.69)+vec2(885.,602.))/.38;
 float level=float(texelFetch(land,clamp(ivec2(round(idx)),ivec2(0),textureSize(land,0)-1),0).r)*.01-20.;
 float sun=1.-smoothstep(p.z+.125,p.z+.315,level);
 vec3 light=vec3(.629,.66,.727)+vec3(.095,.117,.155)*n.z + vec3(.481,.44,.36)*sun*max(0.,dot(n,vec3(.39344,-.52206,.75664)));
 float mat=tint.a*255.;
 if(abs(mat-3.)<.25)light=.62*light+vec3(.29,.30,.28);
 vec3 col=tint.rgb*light;
 if(abs(mat-8.)<.25)col=mix(col,tint.rgb,.66);
 if(abs(mat-1.)<.25)col=mix(col,vec3(.295,.453,.578),.15);
 float fog=1.-exp(-z*mix(.000284,.000168,smoothstep(70.,510.,eye.z)));
 frag=vec4(mix(col,vec3(.888,.903,.896),fog),1.);
}`;
function hasSoftware(){
 let probe,gl;
 try{
   probe=document.createElement('canvas');probe.width=1;probe.height=1;
   gl=probe.getContext('webgl2',{powerPreference:'high-performance'});
   if(!gl)return false;
   const debug=gl.getExtension('WEBGL_debug_renderer_info');
   return !!debug&&/swiftshader|llvmpipe|software rasterizer|softpipe/i.test(gl.getParameter(debug.UNMASKED_RENDERER_WEBGL));
 }catch(_){return false;}finally{
   if(gl){const ext=gl.getExtension('WEBGL_lose_context');if(ext)ext.loseContext();}
 }
}
function program(gl,vert,frag){
   const pr=gl.createProgram();
   for(const [kind,src] of [[gl.VERTEX_SHADER,vert],[gl.FRAGMENT_SHADER,frag]]){
     const s=gl.createShader(kind);gl.shaderSource(s,src);gl.compileShader(s);
     if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error('显卡着色器编译失败：'+gl.getShaderInfoLog(s));
     gl.attachShader(pr,s);gl.deleteShader(s);
   }
   gl.linkProgram(pr);
   if(!gl.getProgramParameter(pr,gl.LINK_STATUS))throw Error('图形程序链接失败：'+gl.getProgramInfoLog(pr));
   const loc={};for(const key of ['eye','fwd','rightDir','upDir','lens','land','quality','pick'])loc[key]=gl.getUniformLocation(pr,key);
   return {pr,loc};
}
function yieldUI(){return new Promise(fn=>setTimeout(fn,0));}
function isVisible(b,planes,eye){
   const x=b[3]-eye[0],y=b[4]-eye[1],z=b[5]-eye[2];
   for(const p of planes){if(x*p[0]+y*p[1]+z*p[2]<-b[6]*p[3]-b[7]*p[4]-b[8]*p[5])return false;}
   return true;
}
class Reader{
  constructor(canvas){
    this.canvas=canvas;this.compat=hasSoftware();
    const gl=this.gl=canvas.getContext('webgl2',{alpha:false,antialias:!this.compat,depth:true,preserveDrawingBuffer:false,powerPreference:'high-performance',failIfMajorPerformanceCaveat:false});
    if(!gl)throw Error('未能启用 WebGL 2。请打开 Edge 或 Chrome 的「使用图形加速」选项，重启浏览器再打开本页。首次启动时也可换用独显尝试。');
    this.largeTex=gl.getParameter(gl.MAX_TEXTURE_SIZE)>=4608;
    if(!this.largeTex)throw Error('显卡纹理限制低于 4608 像素，请切换到独立显卡再打开。');
    this.sky=program(gl,skyV,skyF);this.terrain=program(gl,vertex,this.compat?liteFragment:fragment);
    const debug=gl.getExtension('WEBGL_debug_renderer_info');
    this.compat=debug? /swiftshader|llvmpipe|software rasterizer|softpipe/i.test(gl.getParameter(debug.UNMASKED_RENDERER_WEBGL)):false;
    this.last=0;
  }
  async upload(model,pos,indices,rgba,sun,update){
     const gl=this.gl;
     const texture=gl.createTexture();
     gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,texture);
     gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
     gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
     gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
     gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
     gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);
     gl.texImage2D(gl.TEXTURE_2D,0,gl.R16UI,model.shadow[0],model.shadow[1],0,gl.RED_INTEGER,gl.UNSIGNED_SHORT,sun);
     const packed=new Uint32Array(model.nv*3),un=new Uint8Array(packed.buffer);
     for(let k=0;k<12;k++){
        for(let j=0,n=k*model.nv;j<model.nv;j++)un[j*12+k]=pos[n+j];
     }
     this.vao=gl.createVertexArray(); gl.bindVertexArray(this.vao);
     this.buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,this.buf);
     gl.bufferData(gl.ARRAY_BUFFER,model.nf*48,gl.STATIC_DRAW);
     const B=122880;
     const v=new Uint32Array(B*12),nt=model.nf,n=nt*3;
     let last=0;
     for(let i=0;i<nt;i+=B){
        const end=Math.min(i+B,nt);let j=0;
        for(let t=i;t<end;t++){
          const c=rgba[t]|(rgba[t+nt]<<8)|(rgba[t+nt*2]<<16)|(rgba[t+nt*3]<<24);
          for(let s=t*3;s<t*3+3;s++){
             const d=indices[s]|(indices[s+n]<<8)|((indices[s+n*2]<<24)>>8); last+=d;
             if(last<0||last>=model.nv)throw Error('三角网索引不完整。请重新解压原始压缩包。');
             v[j++]=packed[last*3];v[j++]=packed[last*3+1];v[j++]=packed[last*3+2];v[j++]=c;
          }
        }
        gl.bufferSubData(gl.ARRAY_BUFFER,i*48,v,0,j);
        update(end/nt);if(i%(3*B)===0)await yieldUI();
     }
     gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,16,0);
     gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,4,gl.UNSIGNED_BYTE,true,16,12);
     gl.bindVertexArray(null);
     gl.disable(gl.CULL_FACE);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);
     const error=gl.getError();if(error!==gl.NO_ERROR)throw Error('显卡内存不足或 WebGL 上传失败（'+error+'）。请关闭较大的网页或应用后重试。');
     this.batches=model.zones;
  }
  ready(){
    if(!this.sync)return true;
    const gl=this.gl,s=gl.clientWaitSync(this.sync,0,0);
    if(s===gl.TIMEOUT_EXPIRED)return false;
    gl.deleteSync(this.sync);this.sync=null;return true;
  }
  draw(cam,fast,scale,pick=null){
    const gl=this.gl,c=this.canvas;
    if(gl.isContextLost())return 0;
    const maxPx=fast?(this.compat?183000:1470000):(this.compat?710000:3340000);
    const px=Math.min(window.devicePixelRatio||1.0,1.8);
    const factor=Math.min(px*scale,Math.sqrt(maxPx/(c.clientWidth*c.clientHeight||1)));
    const w=Math.max(2,Math.round(c.clientWidth*factor)),h=Math.max(2,Math.round(c.clientHeight*factor));
    if(c.width!==w||c.height!==h){c.width=w;c.height=h;}
    gl.viewport(0,0,w,h);if(pick){gl.enable(gl.SCISSOR_TEST);gl.scissor(Math.floor(pick[0]*w),Math.floor((1-pick[1])*h),1,1);gl.disable(gl.DITHER);}
    const ar=w/h,v=Math.tan(cam.fov*Math.PI/360)/Math.min(2,Math.max(1.25,ar)),u=v*ar;
    const sy=Math.sin(cam.yaw),cy=Math.cos(cam.yaw),sp=Math.sin(cam.pitch),cp=Math.cos(cam.pitch);
    const f=[cy*cp,sy*cp,sp],r=[sy,-cy,0],up=[-cy*sp,-sy*sp,cp];
    const eye=[cam.x,cam.y,cam.z];
    const near=Math.max(.119,Math.min(12.,cam.alt*.027)),far=9630.;
    const lens=[1/u,1/v,(far+near)/(far-near),2*far*near/(far-near)];
    function uniforms(prog){
        gl.useProgram(prog.pr);
        gl.uniform3fv(prog.loc.fwd,f);gl.uniform3fv(prog.loc.rightDir,r);gl.uniform3fv(prog.loc.upDir,up);gl.uniform4fv(prog.loc.lens,lens);
    }
    gl.clear(gl.DEPTH_BUFFER_BIT|gl.COLOR_BUFFER_BIT);
    uniforms(this.terrain);gl.bindVertexArray(this.vao);
    gl.uniform3fv(this.terrain.loc.eye,eye);gl.uniform1i(this.terrain.loc.land,0);gl.uniform1i(this.terrain.loc.quality,fast?0:1);gl.uniform1i(this.terrain.loc.pick,pick?1:0);
    const planes=[];
    for(const [axis,factor] of [[r,u],[up,v]])for(const sign of [1,-1]){
      const p=f.map((a,i)=>a*factor+sign*axis[i]);
      planes.push([...p,...p.map(Math.abs)]);
    }
    let faces=0,selected=[];
    for(const tile of this.batches){
       if(!isVisible(tile,planes,eye))continue;
       const x=tile[3]-eye[0],y=tile[4]-eye[1],z=tile[5]-eye[2];
       const distance=Math.max(0,Math.abs(x)-tile[6])**2+Math.max(0,Math.abs(y)-tile[7])**2+Math.max(0,Math.abs(z)-tile[8])**2;
       // Frustum-only visibility. Motion may reduce shading cost, never drop a terrain or building tile.
       selected.push([distance,tile]);
    }
    selected.sort((a,b)=>a[0]-b[0]);
    for(const [,tile]of selected){gl.drawArrays(gl.TRIANGLES,tile[0],tile[1]);faces+=tile[1]/3;}
    gl.bindVertexArray(null);
    if(pick){
      const result=new Uint8Array(4);gl.readPixels(Math.floor(pick[0]*w),Math.floor((1-pick[1])*h),1,1,gl.RGBA,gl.UNSIGNED_BYTE,result);
      gl.disable(gl.SCISSOR_TEST);gl.enable(gl.DITHER);
      const distance=(result[0]+result[1]*256+result[2]*65536)*.001;
      if(!distance||distance>3900)return null;
      const a=(pick[0]*2-1)*u,b=(1-pick[1]*2)*v,dist=distance/Math.hypot(a,b,1);
      return [eye.map((val,i)=>val+dist*(f[i]+r[i]*a+up[i]*b)),distance];
    }
    uniforms(this.sky);gl.drawArrays(gl.TRIANGLES,0,3);
    this.last=faces;
    if(this.compat&&fast){if(this.sync)gl.deleteSync(this.sync);this.sync=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0);gl.flush();}
    return faces;
  }
}
window.YZRenderer=Reader;
})();
