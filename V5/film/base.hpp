#pragma once
#include <embree4/rtcore.h>
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstring>
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <fstream>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>
#include <omp.h>
using namespace std;
constexpr float PI=3.141592653589793f, RAD=PI/180.f;
inline float sat(float x){return min(1.f,max(0.f,x));}
template<typename T> inline T mix(T a,T b,float u){return a+(b-a)*u;}
inline float ss(float t){t=sat(t);return t*t*(3-2*t);}
inline float smooth(float a,float b,float v){return ss((v-a)/(b-a));}
inline float sqr(float x){return x*x;}
inline float frac(float a){return a-floorf(a);}
inline float pow5(float f){float v=f*f;return v*v*f;}
struct V {
    float x,y,z;
    V():x(0),y(0),z(0){}
    V(float a,float b,float c):x(a),y(b),z(c){}
    explicit V(float a):x(a),y(a),z(a){}
    V operator+(V v)const{return V(x+v.x,y+v.y,z+v.z);}
    V operator-(V v)const{return V(x-v.x,y-v.y,z-v.z);}
    V operator-()const{return V(-x,-y,-z);}
    V operator*(V v)const{return V(x*v.x,y*v.y,z*v.z);}
    V operator*(float f)const{return V(x*f,y*f,z*f);}
    V operator/(float f)const{return *this*(1.f/f);}
    V operator/(V v)const{return V(x/v.x,y/v.y,z/v.z);}
    V& operator+=(V v){x+=v.x;y+=v.y;z+=v.z;return *this;}
    V& operator*=(float x){*this=*this*x;return *this;}
};
inline V operator*(float f,V v){return v*f;}
inline float dot(V p,V q){return p.x*q.x+p.y*q.y+p.z*q.z;}
inline V cross(V a,V b){return V(a.y*b.z-b.y*a.z,a.z*b.x-b.z*a.x,a.x*b.y-b.x*a.y);}
inline float length(V a){return sqrtf(dot(a,a));}
inline V unit(V a){return a*(1.f/sqrtf(max(1.e-19f,dot(a,a))));}
inline float luma(V a){return .2126f*a.x+.7152f*a.y+.0722f*a.z;}
inline V low(V a,V b){return V(min(a.x,b.x),min(a.y,b.y),min(a.z,b.z));}
inline V high(V a,V b){return V(max(a.x,b.x),max(a.y,b.y),max(a.z,b.z));}
inline V clampv(V a,V lo=V(0),V hi=V(1)){return low(hi,high(lo,a));}
inline V reflect(V d,V n){return d-n*(2*dot(d,n));}
inline V lin(V c){return c*c;}
inline V sqrt3(V c){return V(sqrtf(c.x),sqrtf(c.y),sqrtf(c.z));}
inline istream&operator>>(istream& i,V& v){return i>>v.x>>v.y>>v.z;}
inline uint32_t scramble(uint32_t n){
    n^=n>>16;n*=0x7feb352d;n^=n>>15;n*=0x846ca68b;n^=n>>16;return n;
}
inline float rand01(uint32_t n){return (scramble(n)>>8)*(1.f/16777216.f);}
inline float h2(int x,int y){return rand01(uint32_t(x)*2246822519u+uint32_t(y)*3266489917u);}
inline float noise(float x,float y){
    int a=int(floorf(x)),b=int(floorf(y));
    float u=ss(x-a),v=ss(y-b);
    return mix(mix(h2(a,b),h2(a+1,b),u),mix(h2(a,b+1),h2(a+1,b+1),u),v);
}
inline float fbm(float x,float y,int n=5){
    float r=0.f,w=.524f;
    for(int i=0;i<n;++i){
        r+=w*noise(x,y);w*=.498f;
        float t=x*1.88f-y*.873f+.21f;
        y=x*.873f+y*1.88f+.31f;x=t;
    }
    return r;
}
struct Camera {
    V eye,f,r,up;
    float fx,cx,cy;
    Camera()=default;
    Camera(int w,int h,V p,V q,float hfov,float roll):eye(p),cx(w*.5f),cy(h*.5f){
        f=unit(q-p); r=unit(cross(f,V(0,0,1)));up=cross(r,f);
        r=r*cosf(roll*RAD)+up*sinf(roll*RAD);
        up=cross(r,f);fx=cx/tanf(hfov*RAD*.5f);
    }
    V dir(float x,float y)const{return unit(f*fx+r*(x-cx)+up*(cy-y));}
    V project(V p)const{
        V d=p-eye;float z=dot(d,f);
        float s=fx/max(.01f,z);
        return V(cx+dot(d,r)*s,cy-dot(d,up)*s,z);
    }
};
struct Season {
    float w[4],mist,leaf,ever,petals,snow,litter,bloom,phase;
    float vegetation(float a,float b,float c,float d)const{return a*w[0]+b*w[1]+c*w[2]+d*w[3];}
    V sun,sky,sunlight,ground,horizon,zenith;
    V blend(V a,V b,V c,V d)const{return a*w[0]+b*w[1]+c*w[2]+d*w[3];}
    explicit Season(float s=0){set(s);}
    void set(float s){
        phase=s;int index=int(floorf(s+4))%4;
        for(auto&v:w)v=0;
        float u=frac(s);w[index]=1-u;w[(index+1)%4]=u;
        // Most broadleaved trees are bare before the first persistent snow.
        // Spring follows its own thaw curve. Both meet at a pure winter state.
        snow=smooth(index==1?.468f:.17f,.978f,w[2]);
        leaf=1-smooth(.03f,index==1?.612f:.728f,w[2]);ever=1;
        litter=smooth(.28f,.78f,w[1])*(1-smooth(.38f,.88f,w[2]));
        bloom=smooth(.04f,.83f,w[3]);petals=(1-smooth(.0f,.48f,w[2]));
        mist=vegetation(.000327f,.000291f,.000419f,.000277f);
        sun=unit(blend(V(.67,-.55,.839),V(.78,-.48,.523),V(.83,-.64,.489),V(.67,-.53,.75)));
        sunlight=blend(V(1.26,1.15,.962),V(1.39,1.101,.768),V(.778,.816,.889),V(1.336,1.17,1.005));
        sky=blend(V(.338,.446,.568),V(.309,.397,.533),V(.419,.508,.647),V(.369,.478,.62));
        ground=blend(V(.184,.188,.142),V(.239,.177,.123),V(.275,.321,.377),V(.211,.201,.158));
        zenith=blend(V(.033,.205,.497),V(.074,.219,.501),V(.175,.341,.592),V(.048,.269,.555));
        horizon=blend(V(.758,.867,.936),V(.97,.812,.661),V(.81,.868,.94),V(.857,.858,.887));
    }
};
inline Season season;
enum Surface:int {
    MASON=0,GLASS,WATER,LEAF,TERRAIN,LIGHT,ROAD,METAL,TYPE,SPORT,BRICK,CLAD,BRONZE,TIMBER,
    SOIL,PATH,SCREEN,TURF,ROCK,SNOWCAP,LITTER,FLAG,TILE,RIDGE,PLANTING,
    WOOD=30,DECIDUOUS,NEEDLE,FINE,SPRING,HEDGE,FALL,FLOWER,HERB,CORE,SWARD
};
struct RGB {uint8_t r,g,b;V col()const{return V(r,g,b)*(1.f/255.f);}};
struct Tint {uint8_t r,g,b,m;V col()const{return V(r,g,b)*(1.f/255.f);}};
struct UV {float x,y;};
struct Index {uint32_t a,b,c;};
template<typename T>inline void read(istream&fp,vector<T>&dst,size_t n){
    dst.resize(n);fp.read((char*)dst.data(),n*sizeof(T));if(!fp)throw runtime_error("Truncated scene");
}
struct Pixel{uint8_t color,coverage;};
struct Atlas {
    int width=0;
    vector<Pixel> pix;
    inline Pixel at(float u,float v)const{
        unsigned x=min(unsigned(u*width),unsigned(width-1));
        unsigned y=min(unsigned(v*width),unsigned(width-1));return pix[x+width*y];
    }
};
inline Atlas atlas;
struct Instance{
    V p,s;float a,k,t;
    float cs,sn;
    RGB color[4];
    V normal(V n)const{
        n=n/s;return unit({cs*n.x-sn*n.y,sn*n.x+cs*n.y,n.z});
    }
};
inline vector<Instance> plant;
struct Mesh {
    vector<V> p;vector<Index> f;vector<Tint> col;vector<UV> uv;
    vector<V> vertexNormal;
    void smoothNormals(){
        vertexNormal.resize(p.size());
        for(unsigned i=0;i<f.size();++i){
            int m=col[i].m;
            if(m!=WOOD&&m!=BRONZE&&m!=RIDGE&&m!=TERRAIN)continue;
            auto q=f[i];
            V n=unit(cross(p[q.b]-p[q.a],p[q.c]-p[q.a]));
            vertexNormal[q.a]+=n;vertexNormal[q.b]+=n;vertexNormal[q.c]+=n;
        }
        for(auto& v:vertexNormal)v=unit(v);
    }
    V normal(const RTCHit&hit,V n,int m)const{
        auto&ix=f[hit.primID];
        V nn=vertexNormal[ix.a]*(1-hit.u-hit.v)+vertexNormal[ix.b]*hit.u+vertexNormal[ix.c]*hit.v;
        n=unit(n);if(dot(nn,n)<0)nn=-nn;
        return unit(mix(n,nn,m==RIDGE?.65f:m==BRONZE?.824f:.903f));
    }
    void load(istream&in,bool vegetation){
        uint32_t a[2];in.read((char*)a,8);
        read(in,p,a[0]);read(in,f,a[1]);read(in,col,a[1]);
        if(vegetation)read(in,uv,a[0]);
        smoothNormals();p.push_back(V(0)); // Embree shared vertex buffers need a full SIMD load at the last vertex.
    }
    inline Pixel sample(int id,float u,float v)const{
        const auto& q=f[id];const auto a=uv[q.a],b=uv[q.b],c=uv[q.c];
        return atlas.at(a.x+(b.x-a.x)*u+(c.x-a.x)*v,a.y+(b.y-a.y)*u+(c.y-a.y)*v);
    }
};
inline void filterPlant(const RTCFilterFunctionNArguments* args){
    // Only single-ray queries are used. Rejected hits let rays pass between leaflets.
    auto& h=*reinterpret_cast<RTCHit*>(args->hit);
    auto* mesh=(const Mesh*)args->geometryUserPtr;
    uint32_t id=h.primID;
    int kind=mesh->col[id].m;
    if(kind==WOOD||kind==CORE)return;
    float gate=1;
    if(kind==DECIDUOUS)gate=season.leaf;
    if(kind==SPRING)gate=season.bloom;
    if(kind==FALL)gate=season.litter;
    if(kind==FLOWER||kind==HERB||kind==SWARD)gate=season.petals;
    if(gate<1.f && (gate<.00001f||rand01(((id>>1)*1291487u)^h.instID[0])>gate)){
        args->valid[0]=0;return;
    }
    auto p=mesh->sample(id,h.u,h.v);
    if (p.coverage<(kind==FINE?48:105))args->valid[0]=0;
}
struct World {
    RTCDevice dev;
    RTCScene scene,summer,winter;
    int offset=0,kinds=0;
    vector<Mesh> models;
    vector<RTCScene> prototypes;
    void attach(Mesh& mesh,RTCScene sc,bool leaves) {
        auto geo=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);
        rtcSetSharedGeometryBuffer(geo,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,mesh.p.data(),0,12,mesh.p.size()-1);
        rtcSetSharedGeometryBuffer(geo,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,mesh.f.data(),0,12,mesh.f.size());
        if(leaves){
            rtcSetGeometryUserData(geo,&mesh);
            rtcSetGeometryIntersectFilterFunction(geo,filterPlant);
            rtcSetGeometryOccludedFilterFunction(geo,filterPlant);
        }
        rtcSetGeometryBuildQuality(geo,RTC_BUILD_QUALITY_HIGH);
        rtcCommitGeometry(geo);
        rtcAttachGeometryByID(sc,geo,0);
        rtcReleaseGeometry(geo);
    }
    void changeSeason(){
        bool bare=season.leaf<1.e-5f&&season.bloom<1.e-5f&&season.litter<1.e-5f&&season.petals<1.e-5f;
        scene=bare?winter:summer;offset=bare?kinds:0;
    }
    void load(string path,int threads){
        double t=omp_get_wtime();
        dev=rtcNewDevice(("threads="+to_string(threads)).c_str());
        if(!dev)throw runtime_error("Unable to create Embree device");
        rtcSetDeviceErrorFunction(dev,[](void*,RTCError code,const char*message){
            fprintf(stderr,"Embree %d: %s\n",int(code),message);abort();
        },nullptr);
        scene=summer=rtcNewScene(dev);
        winter=rtcNewScene(dev);
        rtcSetSceneBuildQuality(winter,RTC_BUILD_QUALITY_HIGH);
        rtcSetSceneBuildQuality(scene,RTC_BUILD_QUALITY_HIGH);
        ifstream fp(path,ios::binary);if(!fp)throw runtime_error("Cannot open "+path);
        uint32_t ids[4];fp.read((char*)ids,16);
        if(ids[0]!=0x49525934)throw runtime_error("Unknown scene");
        kinds=ids[1];
        models.resize(2*kinds+1);prototypes.resize(2*kinds);plant.resize(ids[2]);
        models[0].load(fp,false);attach(models[0],scene,false);
        rtcAttachGeometryByID(winter,rtcGetGeometry(scene,0),0);
        for(size_t i=0;i<ids[1];++i){
            auto& geo=models[i+1];geo.load(fp,true);
            auto sc=rtcNewScene(dev);
            rtcSetSceneBuildQuality(sc,RTC_BUILD_QUALITY_HIGH);
            attach(geo,sc,true);
            rtcCommitScene(sc);prototypes[i]=sc;
            auto& dry=models[i+1+kinds];dry.p=geo.p;dry.uv=geo.uv;dry.vertexNormal=geo.vertexNormal;
            for(size_t j=0;j<geo.f.size();j++){
                int m=geo.col[j].m;
                if(m==DECIDUOUS||m==FALL||m==SPRING||m==HERB||m==FLOWER||m==SWARD)continue;
                dry.f.push_back(geo.f[j]);dry.col.push_back(geo.col[j]);
            }
            if(!dry.f.empty()){
                auto wc=rtcNewScene(dev);
                rtcSetSceneBuildQuality(wc,RTC_BUILD_QUALITY_HIGH);
                attach(dry,wc,true);rtcCommitScene(wc);prototypes[i+kinds]=wc;
            }
        }
        uint32_t counter=0;
        for(auto& it:plant){
            fp.read((char*)&it,36);it.cs=cosf(it.a);it.sn=sinf(it.a);
            ++counter;
            for(int d=0;d<2;d++){
            auto prototype=prototypes.at(size_t(it.k)+kinds*d);
            if(!prototype)continue;
            auto g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_INSTANCE);
            rtcSetGeometryInstancedScene(g,prototype);
            float m[]={it.s.x*it.cs,it.s.x*it.sn,0.f,-it.s.y*it.sn,it.s.y*it.cs,0.f,0.f,0.f,it.s.z,it.p.x,it.p.y,it.p.z};
            rtcSetGeometryTransform(g,0,RTC_FORMAT_FLOAT3X4_COLUMN_MAJOR,m);
            rtcCommitGeometry(g);rtcAttachGeometryByID(d?winter:summer,g,counter);rtcReleaseGeometry(g);
            }
        }
        for(auto& it:plant)fp.read((char*)&it.color,12);
        atlas.width=ids[3];read(fp,atlas.pix,ids[3]*ids[3]);
        rtcCommitScene(scene);rtcCommitScene(winter);
        fprintf(stderr,"Scene %zu fixed triangles + %zu plant instances in %.2fs\n",models[0].f.size(),plant.size(),omp_get_wtime()-t);
    }
    ~World(){
        rtcReleaseScene(summer);rtcReleaseScene(winter);
        for(auto sc:prototypes)if(sc)rtcReleaseScene(sc);
        rtcReleaseDevice(dev);
    }
    inline bool trace(V p,V d,RTCRayHit&h,float far=10000.f,float close=.048f)const {
        h.ray={p.x,p.y,p.z,close,d.x,d.y,d.z,0,far,0xffffffff,0,0};
        h.hit.geomID=RTC_INVALID_GEOMETRY_ID;h.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;
        rtcIntersect1(scene,&h);
        return h.hit.geomID!=RTC_INVALID_GEOMETRY_ID;
    }
    inline bool hidden(V p,V d,float far,float near=.012f)const {
        RTCRay ray{p.x,p.y,p.z,near,d.x,d.y,d.z,0,far,0xffffffff,0,0};
        rtcOccluded1(scene,&ray);return ray.tfar<0.f;
    }
    inline const Mesh& get(const RTCHit& hit)const{
        return models[hit.instID[0]==RTC_INVALID_GEOMETRY_ID?0:(int(plant[hit.instID[0]-1].k)+1+offset)];
    }
};
