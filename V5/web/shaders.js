// All texture coordinates, foliage tints and positions are sourced from the same meshes as the film.
const SKY_VS=`
out vec2 vScreen;
void main(){
  vec2 c=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.0-1.0;
  vScreen=c;gl_Position=vec4(c,1.,1.);
}`;
const SKY_FN=`
uniform sampler2D uSky;
uniform vec2 uSkyrow;
uniform float uBlend;
vec3 skyColour(vec3 d){
  float u=atan(d.y,d.x)*.1591549431+.5;
  float v=clamp(asin(clamp(d.z,0.,1.))*.63661977,.001,.999)*.25;
  // The polar seam has a UV jump of one full turn. Avoid mixing sky rows via automatic MIP.
  vec3 a=textureLod(uSky,vec2(u,v+uSkyrow.x),0.).rgb;
  vec3 b=textureLod(uSky,vec2(u,v+uSkyrow.y),0.).rgb;
  return mix(a*a,b*b,uBlend)*1.9207;
}`;
const GRADE=`
vec3 finish(vec3 c){
  c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,1.043);
  c=max(c-.0021,vec3(.0));
  vec3 l=max(c-.59,vec3(0.));
  c=min(c,vec3(.59))+.426*(1.0-exp(-l*2.38));
  return clamp(sqrt(c)*1.024-vec3(.011,.007,.001),0.,1.);
}`;
const SKY_FS=SKY_FN+GRADE+`
in vec2 vScreen;
uniform vec3 uFace,uRight,uUp;
out vec4 pixel;
void main(){
  vec3 d=normalize(uFace+uRight*vScreen.x+uUp*vScreen.y);
  pixel=vec4(finish(skyColour(d)),1.);
}`;
const DRAW_VS=`
layout(location=0) in vec3 aPosition;
layout(location=1) in vec4 aColor;
layout(location=2) in vec4 aMisc;
uniform vec3 uEye;
uniform mat4 uVp;
uniform vec4 uWeather; // deciduous, snow, flowers, fall
uniform vec4 uSeason;
uniform float uTime;
#ifndef SHADOW
out vec3 vWorld;
out vec3 vTint;
out vec3 vFace;
out float vAO;
#endif
flat out int vMat;
#ifdef BOTANY
layout(location=3) in vec2 aTex;
layout(location=4) in vec4 aBase;
layout(location=5) in vec4 aSize;
layout(location=6) in vec4 aSummer;
layout(location=7) in vec4 aAutumn;
layout(location=8) in vec4 aWinter;
layout(location=9) in vec4 aSpring;
uniform vec4 uSprite;
uniform vec3 uSun;
out vec2 vUv;
flat out float vSort;
flat out int vSpecies;
out float vH;
#endif
void main(){
#ifdef BOTANY
  vec3 P=aBase.xyz;
  float s=aBase.w,c=aSize.w;
  int spec=int(aSummer.w*255.+.5);
  vSpecies=spec;
  vSort=aAutumn.w;
  vec3 tint=aSummer.rgb*uSeason.x+aAutumn.rgb*uSeason.y+aWinter.rgb*uSeason.z+aSpring.rgb*uSeason.w;
  #ifdef SPRITE
    vMat=41;
    int idx=int(uSprite.w);
    vUv=(vec2(float(idx%8),float(idx/8))+vec2(aPosition.x+.5,.5-aPosition.z))*.999998*vec2(.125,.25);
    vH=aPosition.z+.5;
    float w=uSprite.x*aSize.x;
    float h=uSprite.y*aSize.z;
    vec3 middle=P+vec3(0,0,aSize.z*uSprite.z);
    #ifdef SHADOW
      vec3 face=uSun;
    #else
      vec3 face=normalize(uEye-middle);
    #endif
    vec3 right=normalize(vec3(-face.y,face.x,0)+vec3(.0001,0.,0.));
    vec3 up=cross(face,right);
    #ifndef SHADOW
      float k=abs(face.z);
      up=normalize(mix(vec3(0.,0.,1.),up,smoothstep(.16,.86,k)));
    #endif
    P=middle+right*(w*aPosition.x)+up*(aPosition.z*mix(h,w,face.z*face.z));
    #ifndef SHADOW
      vFace=normalize(vec3(0.,0.,.613)+right*(aPosition.x*.72));
      vAO=.94;vTint=tint;
    #endif
  #else
    int mat=int(aColor.a*255.+.5);vMat=mat;vUv=aTex;
    vec3 q=aPosition*(1./8192.);
    vec3 k=q*aSize.xyz;
    mat2 rot=mat2(c,s,-s,c);
    P+=vec3(rot*k.xy,k.z);
    vH=clamp(q.z,0.,1.);
    #ifndef SHADOW
      if(mat==31||mat==32||mat==34||mat==37||mat==38||mat==40){
        float phase=dot(P.xy,vec2(.881,.628))+.45*P.z;
        float r=.018+.006*min(11.,aSize.z)*vH;
        P.xy+=vec2(sin(uTime*1.61+phase)+.47*cos(phase*1.233+uTime*.52),
                   cos(uTime*1.42+phase*.371)) * (r*(1.-smoothstep(23.,63.,length(uEye-P))));
      }
      if(mat==30){
        vec3 n=aMisc.xyz/aSize.xyz;
        vFace=vec3(rot*n.xy,n.z);
        vTint=aColor.rgb;vAO=.78+.22*smoothstep(0.,.131,vH);
      }else{
        vec3 n=aMisc.xyz;
        vec3 leaf=vec3(rot*n.xy,n.z);
        vec3 radial=normalize(vec3(rot*q.xy,q.z-.555)+vec3(.0001));
        vFace=mat==40?vec3(0,0,1):normalize(leaf*.247+radial*.462+vec3(0,0,.674));
        if(mat==33)tint=vec3(.361,.284,.224);
        if(mat==34)tint=vec3(1.,.83,.794);
        if(mat==36)tint=aAutumn.rgb;
        if(mat==38)tint=vec3(.334,.49,.17);
        vTint=tint*aColor.r;
        vAO=(mat==37||mat==34)?.975:.696+.304*vH;
      }
    #endif
  #endif
#else
  int mat=int(aColor.a*255.+.5);
  vMat=mat;vec3 P=aPosition;
  #ifndef SHADOW
    vTint=aColor.rgb;
    vAO=aMisc.w;
    vFace=aMisc.xyz*2.007874-1.;
  #endif
#endif
#ifndef SHADOW
  vWorld=P;
#endif
  gl_Position=uVp*vec4(P,1.);
}`;
const DRAW_FS=SKY_FN+GRADE+`
uniform vec4 uWeather,uSeason;
uniform vec3 uEye,uSun;
uniform float uTime;
flat in int vMat;
#ifdef BOTANY
  uniform sampler2D uFoliage;
  in vec2 vUv;
  in float vH;
  flat in int vSpecies;
  flat in float vSort;
#endif
#ifndef SHADOW
  uniform vec3 uAmbient,uBounce,uDirect,uHaze;
  uniform sampler2D uNoise;
  uniform highp sampler2DShadow uShadeFar;
  uniform highp sampler2DShadow uShadeNear;
  uniform mat4 uNearVP,uFarVP;
  uniform vec4 uShadow;
  uniform float uMist;
  in vec3 vWorld,vTint,vFace;
  in float vAO;
  out vec4 pixel;
  float spot(vec2 p){return texture(uNoise,p*.00390625).r;}
  float sweptAsphalt(float x,float y,float wear){
    float asphalt=.084+.125*wear;
    float d=0., fromX=0., toX=0., halfW=4.10, base=.12;
    if(y>46.&&y<68.&&x> -336.&&x<88.){
        d=y-51.37-(x+336.28)*0.026182779;fromX=-336.;toX=88.;halfW=3.90;
    }
    else if(y> -190.&&y< -166.&&x> -110.&&x<254.){
        d=y+177.70-(x-75.93)*(x<75.93?.02900486:.02806315);
        fromX=-110.;toX=254.;base=.26;
    }else if(y> -62.&&y< -44.&&x> -63.&&x<216.){
        d=y-(x>150.?(-51.50+(x-150.)*.02303805):(-53.35+(x-73.96)*(x<73.96?.0225138:.02432930)));
        fromX=-63.;toX=216.;base=.125;
    }else return asphalt;
    if(abs(d)>halfW+.45)return asphalt;
    float v=abs(d+.20*(spot(vec2(x*.119,d*.76))-.5));
    float tyres=1.-smoothstep(.05,.53,abs(abs(v-1.94)-.76));
    float rough=spot(vec2(x*1.17,d*3.22));
    float edge=smoothstep(halfW-1.25,halfW+.08,v+.37*(rough-.5));
    float q=base+.215*(wear-.35)+.23*(rough-.5)+.709*edge-.225*tyres;
    float fade=smoothstep(0.,5.,min(x-fromX,toX-x))*(1.-smoothstep(halfW+.04,halfW+.45,v));
    return asphalt+fade*(clamp(q,.028,.954)-asphalt);
  }
  float fb(vec2 p){
    return .517*spot(p)+.291*spot(p*2.31+97.2)+.192*spot(p*5.167-9.13);
  }
  float rayShadow(vec3 p,vec3 n){
    float offset=1.-abs(dot(n,uSun));
    float bias=.641+offset*.533;
    vec3 f=(uFarVP*vec4(p+(n*bias+uSun*.613)*uShadow.x,1)).xyz*.5+.5;
    float outer=1.;
    if(uShadow.x>0.&&max(abs(f.x-.5),abs(f.y-.5))<.498)
      outer=texture(uShadeFar,f);
    if(uShadow.y<=0.)return outer;
    vec3 q=(uNearVP*vec4(p+(n*bias+uSun*.629)*uShadow.y,1)).xyz*.5+.5;
    float b=max(abs(q.x-.5),abs(q.y-.5));
    if(b>=.498||q.z<=0.||q.z>=.99998)return outer;
    float v=texture(uShadeNear,q);
    #ifndef SIMPLE
    if(uShadow.z>.0){
      float s=uShadow.z;
      v=v*.294+ .1765*(
        texture(uShadeNear,q+vec3(.823*s,.283*s,0.))+
        texture(uShadeNear,q+vec3(-.283*s,.823*s,0.))+
        texture(uShadeNear,q+vec3(-.823*s,-.283*s,0.))+
        texture(uShadeNear,q+vec3(.283*s,-.823*s,0.)));
    }
    #endif
    return mix(v,outer,smoothstep(.365,.495,b));
  }
  float panel(vec2 uv,vec2 seams,float stagger){
    vec2 footprint=max(fwidth(uv),vec2(.0005));
    uv.x+=mod(floor(uv.y),2.)*stagger;
    vec2 edge=abs(fract(uv+.5)-.5);
    vec2 gap=(1.-smoothstep(seams*.26-footprint*.5,seams+footprint*.5,edge))*min(vec2(1.),seams*1.5/footprint);
    return 1.-.178*max(gap.x,gap.y)+.076*(spot(floor(uv)*.77)-.5)*(1.-smoothstep(.3,1.4,footprint.y));
  }
#endif
void main(){
  int m=vMat;float snow=uWeather.y;
  #ifdef BOTANY
    #ifdef SPRITE
      // The G channel records the true winter branch mask. Keep the gaps
      // between the twigs when mipmaps combine several branches into one pixel.
      float growth=vSpecies<6?uWeather.x:1.;
      float bare=1.-growth;
      vec4 lut=texture(uFoliage,vUv,-.22-.56*bare);
      float alpha=mix(lut.g,lut.a,growth);
      if(alpha<.276+.175*bare)discard;
    #else
      vec2 leaf=texture(uFoliage,vUv,-.317).rg;
      float cut=1.;
      if(m==31)cut=uWeather.x;
      if(m==34)cut=smoothstep(.09,.83,uSeason.w);
      if(m==36)cut=uWeather.w;
      if(m==37||m==38||m==40)cut=1.-smoothstep(.01,.52,uSeason.z);
      if(m!=30&&m!=39){
        float threshold=m==33?.143+.109*(1.-uWeather.x):m==40?.253:.377;
        if(cut<.001||leaf.g<threshold||cut<.999&&fract(vSort*19.43+floor(vUv.x*34.)*.136+floor(vUv.y*39.)*.317)>cut)discard;
      }
    #endif
  #endif
  #ifndef SHADOW
  vec3 p=vWorld,view=p-uEye;
  float dist=length(view);
  view/=max(.001,dist);
  float late=uSeason.y;
  float spring=uSeason.w;
  vec3 albedo=vTint;
  float ao=vAO;
  float shine=0.,emit=0.,through=0.;
  vec3 N;
  #ifdef BOTANY
    N=normalize(vFace);
    float sealDust=abs(p.x-730.)<11.&&abs(p.y+104.)<11.?.31:1.;
    #ifdef SPRITE
      albedo=mix(albedo,vec3(.38,.293,.242),max(bare,lut.b));
      albedo*=mix(.75,lut.r*1.181,growth);
      // Frost settles on the high, fine forks, leaving the straight trunk dark.
      if(bare*snow>.001){
        float tips=smoothstep(.22,.62,vH)*(.74+.26*(1.-lut.b));
        float cover=clamp(.41+.48*(1.-lut.g)+.19*vH-.12*vSort,.16,.81);
        albedo=mix(albedo,vec3(.916,.943,.988),bare*snow*tips*cover*.64);
      }
      if(vSpecies>=6&&vSpecies<=10)albedo=mix(albedo,vec3(.91,.949,.983),.67*snow*(vSpecies>=8?sealDust:1.)*smoothstep(.51,1.12,lut.r+.24*vH));
      ao=.816+.172*vH;
      through=.414;
    #else
      if(m==30){
        if(dot(N,view)>0.)N=-N;
        albedo*=.89+.21*spot(p.xy*33.+vec2(-4,19)*p.z);
        albedo=mix(albedo,vec3(.89,.908,.97),snow*smoothstep(.42,.97,N.z));
      }else{
        float value=m==39?.969:leaf.r*1.17;
        albedo*=value;
        through=m==33||m==39?.115:m==36?.039:.523;
        if(m==33){
          float frost=smoothstep(.25,.78,vH)*(.218+.177*(1.-leaf.g)+.084*N.z);
          albedo=mix(albedo,vec3(.89,.92,.968),snow*frost);
        }
        if(m==32||m==35||m==39){
          float dust=smoothstep(.487,1.01,.38*vH+.38*value+.158*N.z+.21*spot(p.xy*2.33+p.z));
          if(m!=32)dust*=smoothstep(.278,.84,vH)*sealDust;
          albedo=mix(albedo,vec3(.934,.946,.977),snow*dust);
        }
        if(m==37||m==34){albedo*=1.105;through=.67;}
      }
    #endif
  #else
    vec3 nn=cross(dFdx(p),dFdy(p));
    N=nn*inversesqrt(max(1.e-25,dot(nn,nn)));
    if(m==12||m==4||m==23)N=normalize(vFace+.008*N);
    if(dot(N,view)>0.)N=-N;
    float up=smoothstep(.487,.888,N.z);
    float frost=snow*up;
    vec2 surface=abs(N.z)>.6?p.xy:vec2(dot(p.xy,vec2(N.y,-N.x)),p.z);
    float grain=spot(surface*10.33);
    if(m==4||m==17){
      float light=fb(p.xy*.09347);
      float tuft=fb(p.xy*2.83);
      float detail=texture(uNoise,p.xy*.211).g;
      albedo*=vec3(.909,.969,.935)+vec3(.257,-.031,.105)*late+vec3(.101,.073,.038)*spring;
      albedo*=.986+.277*(light-.5)+.229*(tuft-.5)+.047*sin(p.x*.886-p.y*.022)+.286*(detail-.5);
      if(frost>0.){
        float drift=smoothstep(-.167,.108,.092+.33*(light-.5)+.17*(spot(p.xy*.339)-.5)+.405*(tuft-.46)+.427*(grain-.5));
        float depth=smoothstep(.074,.89,frost*(1.+1.38*(light-.5)+.67*(tuft-.5)))*(.207+.748*drift);
        albedo=mix(albedo,vec3(.648,.521,.307),snow);
        albedo=mix(albedo,vec3(.915,.932,.967)*(.934+.125*tuft),depth);
      }
      frost=0.;
    }else if(m==23){
      float t=fb(p.xy*.092+p.z*.061);
      float s=spot(p.xy*.67+p.z*.51);
      float strata=spot(vec2(p.z*.493,p.x*.176+p.y*.097));
      float v=clamp(.35+t*.67-(albedo.r-albedo.g)*3.+.55*(s-.5),0.,1.);
      albedo=mix(albedo,mix(vec3(.214,.383,.186),vec3(.36,.55,.253),spring),v*(.67-.62*late));
      albedo*=.676+t*.417+.188*strata+.25*(s-.5);
      frost=snow*smoothstep(.13,.782,N.z*.823+.92*(t-.57)+.74*(s-.524)+.381*(strata-.555));
    }else if(m==1||m==2){
      shine=.57;
      albedo*=.819;
      if(m==2)albedo=mix(albedo,vec3(.621,.808,.867),snow);
      else albedo*=.864+.246*spot(floor(surface*vec2(.616,.257))*.916);
      frost*=.72;
    }else if(m==6||m==9){
      if(m==6&&albedo.r<.52){
        float wear=spot(p.xy*.27);
        albedo*=.809+.16*wear+.185*(texture(uNoise,p.xy*.48).g-.5);
        if(frost>0.)frost*=sweptAsphalt(p.x,p.y,wear);
        shine=.047+.169*frost;
      }else if(m==9){
        bool swept=p.x>-103.&&p.x< -77.&&p.y>77.&&p.y<127.;
        frost*=swept?.045+.115*spot(p.xy*.27):.71;
      }else frost*=.38;
    }else if(m==15){
      float start=albedo.r;
      if(start>.76)albedo*=panel(p.xy*vec2(1.4,1.65),vec2(.011,.012),0.);
      else albedo*=panel(vec2(p.x+p.y,p.x-p.y)*2.18,vec2(.022),0.);
      if(frost>0.){
        float slush=smoothstep(.295,.736,.59*spot(p.xy*.46)+.41*(spot(p.xy*2.86)+.72*(grain-.5)));
        bool west=p.x> -176.&&p.x< -145.&&p.y>78.&&p.y<132.;
        frost*=west?.523+.45*slush:.115+.738*slush;
        albedo*=1.-.118*snow*(1.-slush);
      }
    }else if(m==12){
      float h=fb(surface*14.816);
      albedo=mix(albedo,vec3(.21,.351,.291),smoothstep(.452,.832,h)*.593);
      shine=.62;frost*=.65;
    }else if(m==24){
      albedo*=.84+.291*grain;frost=0.;
    }else if(m==5||m==16){
      emit=m==5?.83:.42;frost=0.;
    }else if(m==8){
      emit=albedo.r>.87&&albedo.g<.58?.82:.099;frost=0.;
    }else if(m==7||m==21){
      shine=m==7?.279:.012;frost*=.77;
    }else{
      albedo*=.946+.077*spot(surface*.63)+.052*(grain-.5);
      if(m==10)albedo*=panel(surface*vec2(3.75,10.81),vec2(.02,.065),.5);
      else if(m==11)albedo*=panel(surface*vec2(.943,1.42),vec2(.013,.019),.0);
      else if(m==0&&albedo.r>.56)albedo*=panel(surface*vec2(.735,1.342),vec2(.009,.015),.0);
      if(p.z<23.)frost*=.817;
      if(m==22)frost*=.887+.091*spot(p.xy*.22);
    }
    albedo=mix(albedo,vec3(.916,.948,.99)*(.929+.114*spot(p.xy*.491)),frost);
  #endif
  float sunlight=rayShadow(p,N);
  float cosine=dot(N,uSun);
  float diffuse=mix(max(.0,cosine),.631+.246*abs(cosine),through);
  vec3 hemi=mix(uBounce,uAmbient,clamp(.552+.489*N.z,0.,1.));
  vec3 rgb=albedo*albedo*(hemi*ao*ao+diffuse*sunlight*uDirect+vec3(emit));
  #ifdef BOTANY
    rgb+=albedo*albedo*vec3(.92,.72,.31)*through*(.27+.731*sunlight)*(.331+1.24*pow(max(0.,dot(view,uSun)),5.));
  #else
    if(shine>.024){
      vec3 reflected=reflect(view,N);
      float fresnel=pow(clamp(1.+dot(view,N),0.,1.),5.);
      if(m==1||m==2){
        vec3 sky=skyColour(reflected)*.815;
        float blend=smoothstep(-.111,.134,reflected.z);
        vec3 ground=mix(vec3(.083,.135,.076),vec3(.441,.493,.542),snow);
        ground*=.751+.46*spot(p.xy*.171+p.z*.048);
        vec3 env=mix(ground,sky,blend);
        rgb=rgb*.784+env*vec3(.73,.87,1.03)*(.276+.479*fresnel);
      }else if(m==12)rgb+=vec3(.895,.704,.451)*(.256*fresnel+.013);
      float power=m==1?762.:m==12?44.:137.;
      rgb+=uDirect*sunlight*shine*exp((min(1.,dot(uSun,reflected))-1.)*power);
    }
  #endif
  float scatter=1.-exp(-uMist*dist*(1.-.29*clamp((p.z-29.)/325.,0.,1.)));
  rgb=mix(rgb,mix(uHaze,vec3(1.13,.997,.847),.56*pow(max(0.,dot(view,uSun)),5.)),scatter);
  pixel=vec4(finish(rgb),1.);
  #endif
}`;


// World-anchored flutter in a repeating cell around the visitor. Test against the same depth as scenery.
const FLAKES_VS=`
uniform mat4 uVp;
uniform vec3 uEye;
uniform vec4 uSeason;
uniform float uTime;
uniform float uPixels;
out vec4 vTint;
out vec2 vSpin;
out float vLeaf;
float hash(float p){
  vec3 r=fract(vec3(p)*vec3(.1031,.103,.0973));
  r+=dot(r,r.yzx+33.33);
  return fract((r.x+r.y)*r.z);
}
void main(){
  float k=float(gl_VertexID),a=hash(k+23.61),b=hash(k+43.51),d=hash(k+.731);
  bool leaf=uSeason.y>uSeason.z;
  float f=leaf?1.:0.,n=hash(k+271.16),v=hash(k+2.319);
  vec3 cell=vec3(29.,29.,15.);
  vec3 delta=vec3(a,b,d)*cell+vec3(-.483,.228,-.68-.53*v)*uTime;
  float h=uTime*(.734+n*1.187)+a*18.;
  delta.xy+=vec2(cos(h)+.2*sin(3.*h),sin(h*.854+d*8.))*(.097+.424*f);
  vec3 q=mod(delta-uEye+.5*cell,cell)-.5*cell;
  gl_Position=uVp*vec4(uEye+q,1.);
  float radius=mix(.010+.013*n,.061+.047*n,f);
  gl_PointSize=clamp(radius*uPixels/max(gl_Position.w,.83),1.,31.);
  vLeaf=f;
  vSpin=vec2(cos(1.87*h),sin(1.87*h));
  float opacity=(1.-smoothstep(9.3,14.,length(q)))*(1.-smoothstep(6.,7.48,abs(q.z)))*smoothstep(.4,1.88,length(q));
  if(leaf)vTint=vec4(mix(vec3(.74,.25,.046),vec3(1.,.794,.136),v),opacity*smoothstep(.36,.9,uSeason.y)*.924);
  else vTint=vec4(.972,.977,1.,opacity*smoothstep(.2,.73,uSeason.z)*(.29+.49*b));
}`;
const FLAKES_FS=`
in vec4 vTint;
in vec2 vSpin;
in float vLeaf;
out vec4 pixel;
void main(){
  vec2 uv=gl_PointCoord*2.-1.;
  uv=mat2(vSpin.x,vSpin.y,-vSpin.y,vSpin.x)*uv;
  uv.y*=1.+1.56*vLeaf;
  float a=length(uv);
  float alpha=1.-smoothstep(.16+vLeaf*.43,1.,a);
  pixel=vec4(vTint.rgb,alpha*vTint.a);
}`;
