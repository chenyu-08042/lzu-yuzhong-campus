#pragma once
#include "scene.hpp"
#if defined(__SSE4_1__)
#include <immintrin.h>
#endif
// Static-triangle renderer: perspective-correct depth, near clipping and fixed rotated-grid coverage.
struct TileDraw{
 const Mesh &world;
 static constexpr int TW=40,TH=24;
 const int w,h,n,nx,ny;
 const float NEAR=.110f;
 struct Point{V p;uint8_t code;};
 struct P{
    float x0,y0,dx1,dy1,dx2,dy2,z0,z1,z2;
    int id;
    int16_t lo,ro,top,bot;
 };
 vector<vector<unsigned>> bins;
 vector<P> tris;vector<Point> clip;
 static constexpr float XX[8]={.125f,.625f,.375f,.875f,.050f,.946f,.729f,.271f};
 static constexpr float YY[8]={.375f,.125f,.875f,.625f,.091f,.909f,.732f,.268f};
 TileDraw(const Mesh&m,int W,int H,int N):world(m),w(W),h(H),n(N),nx((w+TW-1)/TW),ny((h+TH-1)/TH),bins(nx*ny),clip(m.p.size()){tris.reserve(m.f.size()/3);}
 void tri(V a,V b,V c,int id){
   float lo=min(a.x,min(b.x,c.x)),top=min(a.y,min(b.y,c.y)),ro=max(a.x,max(b.x,c.x)),bot=max(a.y,max(b.y,c.y));
   if(ro<0||lo>=w||bot<0||top>=h)return;
   int i=std::max(0,int(lo)),j=std::max(0,int(top)),r=std::min(w-1,int(ro)),s=std::min(h-1,int(bot));
   float ax=b.x-a.x,ay=b.y-a.y,bx=c.x-a.x,by=c.y-a.y,det=ax*by-ay*bx;
   if(abs(det)<.0000021f)return;
   float band=n==1?.5f:n==4?.125f:.049f;
   if((i==r&&(lo>r+1-band||ro<i+band))||(j==s&&(top>s+1-band||bot<j+band)))return;
   float q=1.f/det;
   unsigned slot=tris.size();
   tris.push_back({a.x,a.y,by*q,-bx*q,-ay*q,ax*q,a.z,b.z-a.z,c.z-a.z,id,short(i),short(r),short(j),short(s)});
   for(int v=j/TH;v<=s/TH;v++)for(int u=i/TW;u<=r/TW;u++)bins[v*nx+u].push_back(slot);
 }
 // Homogeneous guard-band clipping. Never divide a near-plane crossing
 // directly to a giant screen-space triangle: thin roads can suffer depth
 // cancellation and show slivers of the underlying terrain at road level.
 void clipped(int k,const Face&f,const Cam&cam) {
   struct D{double x,y,z;};
   D tempA[14],tempB[14]; D *a=tempA,*b=tempB;
   auto point=[&](unsigned id){V t=cam.proj(world.p[id]);return D{t.x,t.y,t.z};};
   a[0]=point(f.a);a[1]=point(f.b);a[2]=point(f.c);
   int nvis=3;
   for(int j=0;j<5;j++) {
     auto side=[&](D p){
      if(j==0)return p.z-double(NEAR);
      if(j==1)return p.z*(cam.hw+1.)+cam.fx*p.x;
      if(j==2)return p.z*(w-cam.hw+1.)-cam.fx*p.x;
      if(j==3)return p.z*(cam.hh+1.)+cam.fx*p.y;
      return p.z*(h-cam.hh+1.)-cam.fx*p.y;
     };
     int count=0;
     for(int i=0;i<nvis;i++){
       D s=a[i],e=a[i+1<nvis?i+1:0];
       double u=side(s),v=side(e);
       if(u>=0.)b[count++]=s;
       if((u>=0.)!=(v>=0.)){
         double r=1./(u-v);
         b[count++]={(u*e.x-v*s.x)*r,(u*e.y-v*s.y)*r,(u*e.z-v*s.z)*r};
       }
     }
     if(count<3)return;
     nvis=count;swap(a,b);
   }
   V pro[14];
   for(int i=0;i<nvis;i++){
    auto p=a[i];
    pro[i]={float(cam.hw+cam.fx*p.x/p.z),float(cam.hh+cam.fx*p.y/p.z),float(1./p.z)};
   }
   for(int i=1;i+1<nvis;i++)tri(pro[0],pro[i],pro[i+1],k);
 }
 template<int N> void drawtile(Buffer&g,int slot){
   const int x0=slot%nx*TW,x1=min(x0+TW,w)-1,y0=slot/nx*TH,y1=min(y0+TH,h)-1;
   for(int j=y0;j<=y1;j++)fill_n(g.get(x0,j),(x1-x0+1)*N,Hit{0.f,-1});
   for(unsigned k:bins[slot]){
     const auto&p=tris[k];
     const int ya=max(y0,int(p.top)),yb=min(y1,int(p.bot)),xa=max(x0,int(p.lo)),xb=min(x1,int(p.ro));
     // A triangle straddling the near plane may project to many empty tiles.
     if((yb-ya)*(xb-xa)>50) {
        float dx=(xa+xb+1)*.5f-p.x0,dy=(ya+yb+1)*.5f-p.y0;
        float sx=(xb+1-xa)*.5f,sy=(yb+1-ya)*.5f;
        float a=dx*p.dx1+dy*p.dy1,b=dx*p.dx2+dy*p.dy2;
        float r=fabsf(p.dx1)*sx+fabsf(p.dy1)*sy,q=fabsf(p.dx2)*sx+fabsf(p.dy2)*sy;
        if(a+r<-.0001f||b+q<-.0001f||a+b-fabsf(p.dx1+p.dx2)*sx-fabsf(p.dy1+p.dy2)*sy>1.0001f)continue;
     }
     for(int y=ya;y<=yb;y++){
      Hit* line=g.get(xa,y);
      float dy=y-p.y0;
      for(int x=xa;x<=xb;x++,line+=N){
       float dx=x-p.x0;
       #if defined(__SSE4_1__)
       if constexpr(N==4){
         __m128 u=_mm_add_ps(_mm_loadu_ps(XX),_mm_set1_ps(dx)),v=_mm_add_ps(_mm_loadu_ps(YY),_mm_set1_ps(dy));
         auto edge=[&] (float x,float y){return _mm_add_ps(_mm_mul_ps(u,_mm_set1_ps(x)),_mm_mul_ps(v,_mm_set1_ps(y)));};
         __m128 a=edge(p.dx1,p.dy1),b=edge(p.dx2,p.dy2);
         __m128 visible=_mm_and_ps(_mm_cmpge_ps(_mm_min_ps(a,b),_mm_set1_ps(-.000001f)),_mm_cmple_ps(_mm_add_ps(a,b),_mm_set1_ps(1.000001f)));
         if(!_mm_movemask_ps(visible))continue;
         __m128 z=_mm_add_ps(_mm_set1_ps(p.z0),_mm_add_ps(_mm_mul_ps(a,_mm_set1_ps(p.z1)),_mm_mul_ps(b,_mm_set1_ps(p.z2))));
         __m128 left=_mm_castsi128_ps(_mm_loadu_si128((const __m128i*)line));
         __m128 right=_mm_castsi128_ps(_mm_loadu_si128((const __m128i*)(line+2)));
         __m128 old=_mm_shuffle_ps(left,right,_MM_SHUFFLE(2,0,2,0));
         visible=_mm_and_ps(visible,_mm_cmpgt_ps(z,old));
         if(!_mm_movemask_ps(visible))continue;
         __m128 id=_mm_castsi128_ps(_mm_set1_epi32(p.id));
         left=_mm_blendv_ps(left,_mm_unpacklo_ps(z,id),_mm_unpacklo_ps(visible,visible));
         right=_mm_blendv_ps(right,_mm_unpackhi_ps(z,id),_mm_unpackhi_ps(visible,visible));
         _mm_storeu_si128((__m128i*)line,_mm_castps_si128(left));
         _mm_storeu_si128((__m128i*)(line+2),_mm_castps_si128(right));continue;
       }
       #endif
       for(int j=0;j<N;j++){
         float u=dx+(N==1?.5f:XX[j]),v=dy+(N==1?.5f:YY[j]);
         float a=u*p.dx1+v*p.dy1,b=u*p.dx2+v*p.dy2;
         if(a>=-1e-6f&&b>=-1e-6f&&a+b<=1.000001f){
          float z=p.z0+a*p.z1+b*p.z2;
          if(z>line[j].z)line[j]={z,p.id};
         }
       }
      }
     }
   }
 }
 void draw(Buffer&g,const Cam&cam){
   for(auto&b:bins)b.clear();tris.clear();
   #pragma omp parallel for schedule(static)
   for(size_t i=0;i<world.p.size();i++){
     V q=cam.proj(world.p[i]);Point a;
     if(!cam.ortho&&q.z<NEAR){a={q,16};}
     else {a.p=cam.ndc(q);a.code=(a.p.x<0)+2*(a.p.x>=w)+4*(a.p.y<0)+8*(a.p.y>=h);}
     clip[i]=a;
   }
   for(size_t i=0;i<world.f.size();i++){
     auto&f=world.f[i];auto&a=clip[f.a],&b=clip[f.b],&c=clip[f.c];
     if(a.code&b.code&c.code)continue;
     if(!cam.ortho&&(a.code|b.code|c.code)){clipped(i,f,cam);continue;}
     tri(a.p,b.p,c.p,i);
   }
   #pragma omp parallel for schedule(dynamic,3)
   for(int i=0;i<nx*ny;i++){
      if(n==1)drawtile<1>(g,i);else if(n==4)drawtile<4>(g,i);else drawtile<8>(g,i);
   }
 }
};

