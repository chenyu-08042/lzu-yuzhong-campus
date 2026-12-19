// Small studio lighting rig. Coordinates and colours stay in the source GLB's Y-up and linear RGB.
const lampSetup=(()=>{
  const vert='#version 300 es\n'+String.raw`precision highp float;
layout(location=0) in vec3 at;
layout(location=1) in vec3 normal;
layout(location=2) in vec4 tint;
layout(location=3) in vec2 coords;
uniform vec3 moveBy,scaleBy,side,top,back;
uniform vec4 lens;
uniform vec2 pan;
uniform float eye,dotSize;
uniform bool lampPass;
out vec2 tex;
out vec3 position,axis;
out vec4 pigment;
void main(){
  gl_PointSize=max(dotSize,1.);
  position=at*scaleBy+moveBy;
  axis=normal/scaleBy;
  tex=coords;pigment=tint;
  vec2 q=vec2(dot(position,side),dot(position,top));
  float z=eye-dot(position,back);
  gl_Position=lampPass?vec4(q/lens.xy,z*lens.z,1.0):
      vec4((q+pan)/lens.xy,z*lens.z-lens.w,z);
}
`;
  const leaf=String.raw`in vec2 tex;
in vec4 pigment;
uniform sampler2D atlas;
uniform bool painted;
uniform float cutoff;
vec3 surface(){
  vec4 c=pigment;
  if(painted)c*=texture(atlas,tex);
  if(c.a<cutoff)discard;
  return c.rgb;
}
`;
  const shade='#version 300 es\nprecision highp float;\n'+leaf+String.raw`
void main(){surface();}
`;
  const colour='#version 300 es\nprecision highp float;\n'+leaf+String.raw`
precision highp sampler2DShadow;
uniform sampler2DShadow shadow;
uniform vec3 sun,ex,ey,viewpoint,settings,mat,glow,background,ink;
uniform vec2 footprint;
uniform float dotSize;
uniform bool floorPass,clay,wire,coarse;
in vec3 axis,position;
out vec4 frag;
float shadeAmount(vec3 n){
  vec3 s=position+n*settings.z;
  vec3 q=vec3(dot(s,ex),dot(s,ey),-dot(s,sun)*.31)*.5+.5;
  if(any(lessThan(q.xy,vec2(.0)))||any(greaterThan(q.xy,vec2(1.))))return 1.;
  q.z-=.000052+(.00012*(1.-max(dot(n,sun),0.)));
  if(coarse)return texture(shadow,q);
  float total=0.;
  float w=settings.x*(floorPass?1.62:1.10);
  for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)
    total+=texture(shadow,q+vec3(float(i)*w,float(j)*w,0.));
  return total/9.;
}
vec3 display(vec3 v){
  return pow(max(vec3(0.),v)/(1.+.21*v),vec3(1./2.19));
}
void main(){
  if(dotSize>0.){
    if(length(gl_PointCoord-.5)>.5)discard;
    frag=vec4(ink,1.);return;
  }
  vec3 v=normalize(viewpoint-position);
  if(floorPass){
    float shadow=1.-shadeAmount(vec3(0,1,0));
    float scale=length(position.xz/(footprint+.19));
    float contact=exp(-1.5*scale*scale);
    float fade=1.-smoothstep(2.,6.,length(position.xz));
    vec3 c=background*(1.-fade*(.13*contact+.19*shadow+.055*contact*shadow));
    frag=vec4(c,1.);return;
  }
  vec3 base=surface();
  if(wire){
    frag=vec4(ink,.69);return;
  }
  float metal=clay?0.:mat.x,rough=clay?.65:mat.y;
  vec3 n=normalize(axis);
  if(dot(n,v)<0.)n=-n;
  float hemi=clamp(.5+.5*n.y,0.,1.);
  vec3 env=mix(vec3(.33,.292,.245),vec3(.615,.702,.81),hemi);
  if(clay)base=vec3(.64,.54,.414);
  float visible=shadeAmount(n);
  float direct=max(dot(n,sun),0.);
  if(painted)direct=mix(direct,.36+.64*abs(dot(n,sun)),.6);
  vec3 diffuse=base*(env+vec3(1.026,.964,.85)*visible*direct);
  vec3 h=normalize(sun+v);
  float nv=max(dot(n,v),0.);
  vec3 f0=mix(vec3(.042),base,metal);
  vec3 reflection=reflect(-v,n);
  float fresnel=pow(1.-nv,4.5);
  float sharpness=mix(10.,222.,(1.-rough)*(1.-rough));
  float highlight=pow(max(dot(n,h),0.),sharpness)*visible;
  float rim=pow(max(dot(n,normalize(vec3(-sun.x,.72,-sun.z))),0.),2.);
  vec3 sky=mix(vec3(.22,.2,.17),vec3(.47,.69,.92),smoothstep(-.14,.37,reflection.y));
  vec3 spec=(f0+.28*(1.-f0)*fresnel)*sky*(1.-.76*rough);
  spec+=f0*highlight*(1.+sharpness*.079);
  spec+=f0*(.12+.63*metal)*rim;
  vec3 result=diffuse*(1.-metal*.29)+spec*(painted?.15:1.)+(clay?vec3(0.):glow*.12);
  if(metal>.4)result+=base*vec3(.24,.18,.125);
  frag=vec4(display(result),1.);
}
`;
  const flat=String.raw`#version 300 es
precision highp float;
out vec2 uv;
void main(){
  uv=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
  gl_Position=vec4(uv*2.-1.,0.,1.);
}
`;
  const finish=String.raw`#version 300 es
precision highp float;
in vec2 uv;
uniform sampler2D rgb;
uniform highp sampler2D depths;
uniform vec4 lens;
uniform vec2 texel,sampleStep;
uniform bool coarse;
out vec4 frag;
vec3 point(vec2 coord){
  float z=lens.w/max(.000001,lens.z-2.*texture(depths,coord).r+1.);
  return vec3((coord*2.-1.)*lens.xy,-1.)*z;
}
void main(){
  vec3 c=texture(rgb,uv).rgb;
  float depth=texture(depths,uv).r;
  vec3 p=point(uv);
  vec3 dir=cross(dFdx(p),dFdy(p));
  if(!coarse&&depth<.99999&&dot(dir,dir)>1e-21){
    vec3 n=normalize(dir);
    vec2 r=vec2(.47,.88);
    float sum=0.;
    const mat2 spin=mat2(-.737369,.67549,-.67549,-.737369);
    for(int i=0;i<12;i++){
      r=spin*r;
      vec3 t=point(uv+r*sampleStep*(.08+float(i)*.079))-p;
      float d=length(t);
      sum+=max(0.,dot(n,t)/max(d,.00001)-.135)*(1.-smoothstep(.01,.095,d));
    }
    c*=1.-min(.38,sum*.074);
    // Small cross filter tames directional undersampling at window frames and branch tips.
    vec3 a=texture(rgb,uv+vec2(texel.x,0.)).rgb,b=texture(rgb,uv-vec2(texel.x,0.)).rgb;
    vec3 e=texture(rgb,uv+vec2(0.,texel.y)).rgb,f=texture(rgb,uv-vec2(0.,texel.y)).rgb;
    vec3 s=(a+b+e+f)*.25;
    c=mix(c,s,clamp(length(c-s)*.5,0.,.29));
  }
  float vignette=1.+.011*sin(uv.y*3.14159);
  frag=vec4(c*vignette,1.);
}
`;
  return {vert,shade,colour,flat,finish};
})();
