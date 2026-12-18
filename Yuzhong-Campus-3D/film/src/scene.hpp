// 榆中 · 建筑与道路 | east / north / up, metres.
#pragma once
#include <bits/stdc++.h>
#include <omp.h>

using namespace std;
constexpr float PI=3.14159265359f,TAU=2*PI, DEG=PI/180;
inline float sq(float x){return x*x;}
inline float sat(float x){return clamp(x,0.f,1.f);}
inline float frac(float x){return x-floorf(x);}
inline float mix(float a,float b,float u){return a+(b-a)*u;}
inline float ss(float a,float b,float x){x=sat((x-a)/(b-a));return x*x*(3.f-2.f*x);}
inline float ramp(float a,float b,float x){return sat((x-a)/(b-a));}
inline float tri(float a,float b,float c,float t){return ss(a,b,t)*ss(c,b,t);}
inline float pow5(float x){return sq(sq(x))*x;}
inline uint32_t rng(uint32_t a){a+=0x9e3779b9;a=(a^(a>>16))*0x7feb352d;a=(a^(a>>15))*0x846ca68b;return a^(a>>16);}
inline float rnd(uint32_t a){return (rng(a)>>8)*(1.f/16777216.f);}
struct V{
 float x=0,y=0,z=0;
 inline V operator-()const{return {-x,-y,-z};}
 inline V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 inline V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 inline V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
 inline V operator*(float f)const{return {x*f,y*f,z*f};}
 inline V operator/(float f)const{return (*this)*(1/f);}
 inline V& operator+=(V b){x+=b.x;y+=b.y;z+=b.z;return *this;}
 inline V& operator-=(V b){x-=b.x;y-=b.y;z-=b.z;return *this;}
 inline V& operator*=(float f){x*=f;y*=f;z*=f;return *this;}
};
constexpr V X{1,0,0},Y{0,1,0},Z{0,0,1},W{1,1,1},O{};
inline V operator*(float f,V a){return a*f;}
inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float len(V a){return sqrtf(dot(a,a));}
inline V norm(V a){return a*(1.f/sqrtf(max(dot(a,a),1e-21f)));}
inline V lerp(V a,V b,float f){return a+(b-a)*f;}
inline V had(V a,V b){return {a.x/b.x,a.y/b.y,a.z/b.z};}
inline V spin(V v,V r,float a){float c=cosf(a),s=sinf(a);return v*c+cross(r,v)*s+r*(dot(r,v)*(1-c));}
inline V hor(float a){return {cosf(a),sinf(a),0};}
inline float lum(V c){return dot(c,{.247,.67,.083});}
inline V gray(float x){return {x,x,x};}
inline V rgb(int n){return V{float((n>>16)&255),float((n>>8)&255),float(n&255)}*(1.f/255);}
inline V linear(int n){auto c=rgb(n);return c*c;}
inline V linear(V c){return c*c;}

enum {STONE,GLASS,WATER,TREE,GRASS,LIGHT,ROAD,METAL,LETTER,SPORT};
struct Face {unsigned a,b,c;};
struct Mat {V col,n; unsigned id;};
struct Mesh{
 vector<V> p;
 vector<V> foliageN;
 vector<Face> f;
 vector<Mat> m;
 void load(const string&file){
   FILE*s=fopen(file.c_str(),"rb");if(!s)throw runtime_error("Cannot open "+file);
   uint32_t count[2]; if(fread(count,4,2,s)!=2)throw runtime_error("Missing mesh header");
   p.resize(count[0]);f.resize(count[1]);m.resize(count[1]);
   vector<array<uint8_t,4>> c(f.size());
   if(fread(p.data(),sizeof(V),p.size(),s)!=p.size()||fread(f.data(),sizeof(Face),f.size(),s)!=f.size()||
      fread(c.data(),sizeof(c[0]),c.size(),s)!=f.size())throw runtime_error("Truncated mesh");
   fclose(s);foliageN.resize(p.size());
   for(size_t i=0;i<f.size();i++){
     auto&a=f[i];
     V n=norm(cross(p[a.b]-p[a.a],p[a.c]-p[a.a]));
     V albedo=rgb((c[i][0]<<16)|(c[i][1]<<8)|c[i][2]);
     m[i]={albedo*albedo,n,c[i][3]};
     if(c[i][3]==TREE){foliageN[a.a]+=n;foliageN[a.b]+=n;foliageN[a.c]+=n;}
   }
   for(V& normal:foliageN) if(dot(normal,normal)>.0001f)normal=norm(normal);
   fprintf(stderr,"Mesh · %s · %zu vertices · %zu triangles\n",file.c_str(),p.size(),f.size());
 }
};
struct Cam {
 V o,r,u,d; float fx,hw,hh;
 int w,h; bool ortho;
 Cam(V eye,V at,int width,int height,float degrees,float inclination,bool planar=false):
 o(eye),w(width),h(height),ortho(planar){
  V dir=norm(at-eye);
  d=norm({dir.x,dir.y,dir.z*inclination});r=norm(cross(d,Z));u=cross(r,d);
  fx=.5f*w/(planar?degrees:tanf(.5f*DEG*degrees));
  hw=.5f*w;hh=.5f*h+(planar?0:fx*dot(dir,u)/max(.015f,dot(d,dir)));
 }
 V ray(float x,float y)const{return d+r*((x-hw)/fx)+u*((hh-y)/fx);}
 V proj(V p)const{V a=p-o;return {dot(r,a),-dot(u,a),dot(d,a)};}
 V ndc(V q)const{
   if(ortho)return {hw+fx*q.x,hh+fx*q.y,4000.f-q.z};
   auto k=1.f/q.z;return {hw+fx*q.x*k,hh+fx*q.y*k,k};
 }
};
struct Hit{float z;int id;};
struct Buffer{
 int w,h,n;vector<Hit> a;
 Buffer(int w,int h,int n):w(w),h(h),n(n),a(size_t(w)*h*n){}
 Hit* get(int x,int y){return a.data()+n*(y*w+x);}
 const Hit* get(int x,int y)const{return a.data()+n*(y*w+x);}
};

