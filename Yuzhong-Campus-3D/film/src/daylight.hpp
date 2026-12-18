#pragma once
#include "raster.hpp"
inline float noise(float x,float y){
 int a=int(floorf(x)),b=int(floorf(y));unsigned h=(unsigned)a+7129u*b;
 x-=a;y-=b;x=x*x*(3-2*x);y=y*y*(3-2*y);
 return mix(mix(rnd(h),rnd(h+1),x),mix(rnd(h+7129),rnd(h+7130),x),y);
}
const V sun=norm({.669f,-.721f,.698f});
inline V sky(V d){
 float elevation=ss(-.067f,.82f,d.z),rim=sat(dot(d,sun)),e=pow5(rim);
 V lower=lerp(V{.80f,.93f,.99f},V{1.32f,1.12f,.873f},e);
 V c=lerp(lower,V{.058f,.211f,.475f},sqrtf(sqrtf(elevation)));
 if(d.z>.003f){
    float x=d.x*2.24f/(.19f+d.z)+543.f,y=d.y*3.8f/(.187f+d.z)+97.f;
    float f=.58f*noise(x,y)+.252f*noise(2.148f*x,2.260f*y)+.115f*noise(5.81f*x,5.221f*y)+.053f*noise(13.2f*x,10.1f*y);
    V cl=lerp(V{.64f,.692f,.731f},V{1.27f,1.25f,1.205f},ss(.54f,.80f,f));
    c=lerp(c,cl,ss(.495f,.752f,f)*ss(.018f,.143f,d.z)*.677f);
 }
 return c+V{.77f,.61f,.47f}*(.19f*e*e+.0038f/(1.00086f-rim));
}
struct Sunmap{
  Cam cam;
  int w;
  vector<float> depth;
  Sunmap(const Mesh&m,V aim,float span,int size):
   cam(aim+sun*1700.f,aim,size,size,span,1,true),w(size),depth(size_t(w)*w){
    TileDraw draw(m,w,w,1);Buffer z(w,w,1);draw.draw(z,cam);
    #pragma omp parallel for schedule(static)
    for(int i=0;i<w*w;i++)depth[i]=z.a[i].z;
  }
  inline float visibility(V p,V n,float k)const{
   if(k<=0)return 0.f;
   V q=cam.ndc(cam.proj(p+n*((.93f-.38f*k)/cam.fx)));
   float x=q.x-.5f,y=q.y-.5f;
   int i=int(x),j=int(y);
   if(i<1||i>w-3||j<1||j>w-3)return 1.f;
   float z=q.z+.295f/cam.fx;
   auto a=depth.data()+j*w+i;
   float v=mix(mix(float(a[0]<z),float(a[1]<z),x-i),mix(float(a[w]<z),float(a[w+1]<z),x-i),y-j);
   float fade=ss(0.f,w*.077f,min(min(x,y),min(w-x,w-y)));
   return mix(1.f,v,fade);
  }
};
struct Daylight {
 const Mesh&m;
 int w,h,n;
 vector<uint8_t> frame,caption;
 TileDraw draw;
 Buffer g;
 Daylight(const Mesh&m,int w,int h,int n):m(m),w(w),h(h),n(n),frame(w*h*3),draw(m,w,h,n),g(w,h,n){}
 // Blend true leaf mesh normals, plus world-pinned branching across the
 // crowns. Distances gate each frequency so the smallest flecks do not
 // strobe from frame to frame.
 inline V foliage(int idx,V p,V flat,float vz,float px,V &albedo)const{
   if(vz>157.f)return flat;
   const auto &f=m.f[idx];
   V e1=m.p[f.b]-m.p[f.a],e2=m.p[f.c]-m.p[f.a],l=p-m.p[f.a];
   V g=cross(e1,e2);
   float A=1.f/max(1e-9f,dot(g,g));
   float wb=sat(dot(cross(l,e2),g)*A),wc=sat(dot(cross(e1,l),g)*A);
   V smooth=norm(m.foliageN[f.a]*max(0.f,1-wb-wc)+m.foliageN[f.b]*wb+m.foliageN[f.c]*wc);
   if(dot(smooth,flat)<0)smooth=-smooth;
   float farFade=ss(157.f,87.f,vz);
   float s=p.x*.858f-p.y*.496f+p.z*.42f, t=p.z*.867f+.644f*p.y+.352f*p.x;
   float t0=ss(1.05f,.13f,px)*(noise(s*1.91f,t*2.21f)-.5f);
   float t1=ss(.39f,.05f,px)*(noise(5.87f*t-1.74f*s,7.11f*s+3.01f*t)-.5f);
   float t2=ss(.14f,.019f,px)*(noise(17.56f*s+9.43f*t,26.94f*t-4.72f*s)-.5f);
   float canopy=ss(-.11f,.18f,t0+.51f*t1+.37f*t2);
   float shade=.817f+.379f*canopy+.31f*t1+.25f*t2;
   albedo=albedo*lerp(W,V{shade+.068f*t0,shade,shade*.957f},farFade);
   V norm1=norm(smooth+V{t0+.14f*t2,t1+t2,.18f*t1}*.39f);
   return norm(lerp(flat,norm1,.546f*farFade));
 }
 static float seam(float x,float step,float cut,float px){
   float d=fabsf(frac(x/step+.5f)-.5f)*step;
   float fw=max(.0004f,px*.754f);
   return (1-ss(max(0.f,cut-fw),cut+fw,d))*sat(cut/fw)*ss(step*.5f,step*.166f,px);
 }
 inline V light(const Cam&cam,const Sunmap&sh,V p,V d,float vz,const Mat&material,float fog,int idx)const{
   int mat=material.id;V c=material.col;
   V n=material.n;if(dot(d,n)>0.f)n=-n;
   float px=vz/cam.fx;
   V geometric=n;
   if(mat==TREE)n=foliage(idx,p,n,vz,px,c);
   float k=dot(n,sun);
   float skyFill=sat(.57f+.43f*n.z),edge=pow5(sat(1.f+dot(d,n)));
   float live=sh.visibility(p,geometric,dot(geometric,sun));
   V env=lerp(V{.286,.249,.201},V{.318,.413,.549},skyFill);
   env+=V{.04f,.047f,.08f}*sat(-n.x+.28f*n.y);
   V direct={1.375f,1.238f,1.061f};
   V half=norm(sun-d);float spec=pow5(sat(dot(n,half)));
   if(mat==STONE||mat==GRASS||mat==ROAD||mat==SPORT){
     float value=.948f+.100f*noise(.31f*p.x+.107f*p.z,.28f*p.y+.17f*p.z)+.040f*noise(1.57f*p.x+.62f*p.y,1.68f*p.y+.88f*p.z);
     if(mat==GRASS){
       value*=.937f+.12f*noise(.104f*p.x,.139f*p.y)+.112f*(noise(3.7f*p.x,4.33f*p.y)-.46f)*ss(50.f,8.f,vz);
     }
     if(vz<44.f&&mat!=GRASS){
       float q=18.7f*p.x+33.6f*p.y,r=.51f*p.x-37.4f*p.y+38.f*p.z;
       value+=(noise(q,r)-.52f)*.090f*ss(44.f,3.f,vz);
     }
     if(mat==ROAD && lum(c)>.37f && n.z>.87f && vz<112.f) {
       // Pale stone apron with a restrained expansion seam and block joints.
       float pitch=px/max(.1f,fabsf(dot(d,n)));
       float ix=px+fabsf(d.x)*(pitch-px),iy=px+fabsf(d.y)*(pitch-px);
       float grout=seam(p.x,1.25f,.0092f,ix)+seam(p.y,1.25f,.0092f,iy);
       float band=seam(p.x,6.25f,.018f,ix)+seam(p.y,6.25f,.018f,iy);
       float grain=(rnd(uint32_t(int(floorf(p.x*.8f)))+7919u*uint32_t(int(floorf(p.y*.8f))))-.5f)*.04f;
       value*=1.f+ss(112.f,62.f,vz)*(grain-.398f*grout-.228f*band);
     }
     if(mat==STONE && lum(c)>.265f && fabsf(n.z)<.04f && vz<107.f){
       float w=px/max(.24f,fabsf(dot(d,n)));
       float u=abs(n.x)>abs(n.y)?p.y:p.x;
       float g=seam(u,1.218f,.014f,w)+seam(p.z,.714f,.013f,w);
       value*=1.f-.36f*ss(107.f,53.f,vz)*g;
     }
     c*=value;
   }
   if(mat==TREE)c*=.943f;
   V lit=c*(env+direct*(sat(k)*live));
   if(mat==TREE){
     lit+=c*V{.658f,.579f,.289f}*(.46f*sat(-k)+.16f*edge+.038f);
   }else if(mat==GLASS||mat==WATER){
     V rr=d-n*(2.f*dot(d,n));
     float ref=.105f+.386f*edge;
     V sheen=lerp(V{.043f,.075f,.094f},sky(rr)*V{.57f,.779f,.995f},ss(-.12f,.12f,rr.z));
     lit=lerp(lit,sheen,mat==WATER?.43f:ref)+direct*(sq(sq(sq(sq(spec))))*.142f*live);
   }else if(mat==METAL||mat==LETTER){
     lit+=env*(.073f*edge)+direct*(.196f*sq(sq(sq(spec)))*live);
   }else if(mat==LIGHT)lit+=c*.48f;
   float rim=pow5(sat(dot(d,sun)));
   float depth=1.f-expf(-vz*fog);
   return lerp(lit,lerp(V{.686f,.789f,.913f},V{1.063f,.953f,.795f},rim),depth)+V{.047f,.027f,.014f}*(rim*rim);
 }
 inline float contact(int x,int y,const Cam&cam,V d,V normal,float vz)const{
   if(vz>470.f)return 1.f;
   float radius=clamp(cam.fx*3.4f/vz,4.f,float(w*.049f));
   float gain=0;
   const float a[]={.13f,-.187f,.10f,.386f,-.462f,.332f,-.619f,.008f,.81f,-.947f};
   const float b[]={.016f,.081f,-.242f,.19f,-.165f,-.463f,.399f,.79f,-.267f,-.25f};
   float scale=1.f/(cam.fx*g.get(x,y)->z);
   float nx=dot(cam.r,normal),ny=-dot(cam.u,normal),nz=dot(d,normal);
   for(int j=0;j<10;j++){
     int u=lrintf(radius*a[j]),v=lrintf(radius*b[j]);
     if(unsigned(x+u)>=w||unsigned(y+v)>=h)continue;
     auto z=g.get(x+u,y+v)->z;if(z<=.00001f)continue;
     float dz=1.f/z-vz;
     float len2=(u*u+v*v)*scale*scale+dz*dz;
     if(len2>22.f||len2<.0002f)continue;
     float r=sqrtf(len2);
     gain+=sat(((nx*u+ny*v)*scale+nz*dz-.011f)/r-.095f)*sat(1.f-.25f*r);
   }
   return max(.63f,1.f-.085f*gain*ss(470.f,305.f,vz));
 }
 static inline float curve(float v){
   v=max(0.f,v);
   // Pushed midtones, highlight shoulder; permit dark lettering to remain crisp.
   v=v*(1.135f+.209f*v)/(.911f+.446f*v+.151f*v*v);
   return sqrtf(sat(v*.866f+.0011f));
 }
 void loadCaption(const string&file){
   if(file=="-"){caption.clear();return;}
   ifstream stream(file,ios::binary);if(!stream)throw runtime_error("Missing caption "+file);
   caption.resize(w*(h/4)*4);
   stream.read((char*)caption.data(),caption.size());if(stream.gcount()!=caption.size())throw runtime_error("Caption size");
 }
 void render(const Cam&cam,const Sunmap&sh,float exp,float fog,float alpha){
   draw.draw(g,cam);
   #pragma omp parallel for schedule(dynamic,4)
   for(int j=0;j<h;j++)for(int i=0;i<w;i++){
     const Hit* hit=g.get(i,j);
     V d=cam.ray(i+.5f,j+.5f),v=norm(d),c{};
     int mask=0;V csum{};
     for(int k=0;k<n;k++){
       if((1<<k)&mask)continue;
       int id=hit[k].id,count=1;
       for(int r=k+1;r<n;r++)if(hit[r].id==id){mask|=1<<r;count++;}
       if(id<0){csum+=sky(v)*float(count);continue;}
       const Mat &mt=m.m[id];
       float vz=1.f/hit[k].z;
       V p=cam.o+cam.ray(i+(n==1?.5f:TileDraw::XX[k]),j+(n==1?.5f:TileDraw::YY[k]))*vz;
       V color=light(cam,sh,p,v,vz,mt,fog,id);
       csum+=color*float(count);
     }
     float shadow=1.f;
     if(hit[0].id>=0){
       V normal=m.m[hit[0].id].n;
       if(dot(normal,d)>0.f)normal=-normal;
       shadow=contact(i,j,cam,d,normal,1.f/hit[0].z);
     }
     float u=(i+.5f)/w-.5f,q=(j+.5f)/h-.5f;
     c=csum*(exp*shadow*(1.047f-.264f*(u*u+q*q))/n);
     c=lerp(c,gray(lum(c)),.017f);
     V out{curve(c.x),curve(c.y),curve(c.z)};
     if(j>=h-h/4&&!caption.empty()&&alpha>.0001f){
       const uint8_t *f=&caption[((j-h+h/4)*w+i)*4];
       if(f[3])out=lerp(out,V{float(f[0]),float(f[1]),float(f[2])}/255.f,alpha*f[3]/255.f);
     }
     float dither=(rnd(i+w*j)-.5f)*1.41f;
     int o=(w*j+i)*3;
     frame[o]=clamp(int(out.x*255+.5f+dither),0,255);
     frame[o+1]=clamp(int(out.y*255+.5f+dither),0,255);
     frame[o+2]=clamp(int(out.z*255+.5f+dither),0,255);
   }
 }
};

