#include "../film/winter_road.hpp"
// Self-contained CPU rasterizer for systems with WebGL disabled or emulated by software.
// Compiled to one small WebAssembly module. No workers, shared buffers or network access needed.
// Uses the very same array, atlas, camera, and season packets as the hardware renderer.
typedef unsigned int uint;
typedef unsigned char byte;
typedef unsigned short u16;
typedef signed char i8;
typedef signed short i16;
typedef __SIZE_TYPE__ usize;
#define OUT extern "C" __attribute__((visibility("default")))
extern "C" unsigned char __heap_base;
uint heap=0;
OUT uint reserve(uint n){
    if(!heap)heap=(uint)&__heap_base;
    uint at=heap;heap+=(n+15u)&~15u;
    uint cur=__builtin_wasm_memory_size(0),want=(heap+65535u)>>16;
    if(cur<want&&__builtin_wasm_memory_grow(0,want-cur)==usize(-1))__builtin_trap();
    return at;
}
extern "C" void* memset(void* dest,int v,usize n){
    byte* d=(byte*)dest;for(usize i=0;i<n;i++)d[i]=v;return dest;
}
extern "C" void* memcpy(void* dest,const void* src,usize n){
    byte* d=(byte*)dest;const byte* s=(const byte*)src;for(usize i=0;i<n;i++)d[i]=s[i];return dest;
}
template<class T>T* space(int n){return (T*)reserve(sizeof(T)*n);}
template<class T>T low(T a,T b){return a<b?a:b;}
template<class T>T high(T a,T b){return a>b?a:b;}
template<class T>T clip(T q,T a,T b){return low(b,high(q,a));}
template<class T>void swap(T&a,T&b){T t=a;a=b;b=t;}
inline float absf(float a){return __builtin_fabsf(a);}
inline float sqrtf(float a){return __builtin_sqrtf(a);}
inline float floorf(float a){return __builtin_floorf(a);}
inline float fract(float a){return a-floorf(a);}
inline float sat(float a){return clip(a,0.f,1.f);}
inline float sq(float a){return a*a;}
inline float step(float a,float b,float q){float t=sat((q-a)/(b-a));return t*t*(3-2*t);}
template<class T>T mix(T a,T b,float t){return a+(b-a)*t;}
struct V{
    float x,y,z;
    V()=default;
    V(float x,float y,float z):x(x),y(y),z(z){}
    explicit V(float v):x(v),y(v),z(v){}
    V operator+(V a)const{return {x+a.x,y+a.y,z+a.z};}
    V operator-(V a)const{return {x-a.x,y-a.y,z-a.z};}
    V operator*(V a)const{return {x*a.x,y*a.y,z*a.z};}
    V operator*(float s)const{return {x*s,y*s,z*s};}
    V operator-()const{return {-x,-y,-z};}
    V& operator*=(float s){x*=s;y*=s;z*=s;return *this;}
};
inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline float len2(V a){return dot(a,a);}
inline V unit(V a){return a*(1.f/sqrtf(high(1.e-24f,len2(a))));}
inline V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline V small(V a,V b){return {low(a.x,b.x),low(a.y,b.y),low(a.z,b.z)};}
inline V big(V a,V b){return {high(a.x,b.x),high(a.y,b.y),high(a.z,b.z)};}
inline V absolute(V a){return {absf(a.x),absf(a.y),absf(a.z)};}
inline V vec(float*v){return {v[0],v[1],v[2]};}
inline V rgb(uint c){return V((c&255),(c>>8)&255,(c>>16)&255);}
inline uint pack(V v){return uint(clip(v.x,0.f,255.f))|(uint(clip(v.y,0.f,255.f))<<8)|(uint(clip(v.z,0.f,255.f))<<16);}
inline V dir(uint n){return (rgb(n)-V(127.f))*(1.f/127.f);}
inline uint toDir(V n,uint oc=255){return pack(n*127.f+V(127.5f))|(oc<<24);}
inline float wave(float f){
    f=fract(f*.159154943+.5f)-.5f;
    float v=f*(8.f-16.f*absf(f));return v*(.775f+.225f*absf(v));
}
struct Node{V p;uint c,n;};
struct Plant{
    V p;float s;
    V scale;float c;
    uint tint[4];
    int species()const{return tint[0]>>24;}
};
struct Kit{
    i16*verts;u16*tex;i8*norm;uint*col;u16*fp;int nv,nf;
};
struct Point{
    float x,y,z;
};
struct Cache{Point pp;uint key;};
struct Screen{float x,y,z,u,v;};
struct Part{
    V mid,h;
    uint first,last;
    int lod,flag;
    float area;
};
struct Depth{
    float* d;
    V eye,r,v,s;
    float k,b;
    int n;bool valid;
    float block(V p,float offset,bool detail)const{
        p=p-eye;
        float u=dot(r,p)*k+b,vv=dot(v,p)*k+b;
        int i=int(u),j=int(vv);
        float z=2048.f+dot(s,p)+offset/k;
        if(u<0||vv<0||uint(i)>=uint(n-1)||uint(j)>=uint(n-1))return 1.f;
        const float*at=d+i+j*n;
        float a=u-i,b=vv-j;
        if(!detail)return at[int(a+.5f)+n*int(b+.5f)]>z?0.f:1.f;
        return mix(mix(float(at[0]<=z),float(at[1]<=z),a),mix(float(at[n]<=z),float(at[n+1]<=z),a),b);
    }
    void setup(int wide){n=wide;d=space<float>(n*n);valid=false;}
} remote,contact;
struct View{
    V eye,f,r,u,ex,ey;
    float k,bx,by,minz;
    int w,h;
    bool cast,far;
    uint stamp;
    V planes[4];
    V masks[4];
    inline Point apply(V p)const{
        V q=p-eye;
        return {dot(q,r),dot(q,u),dot(q,f)};
    }
    inline bool outside(V center,V half)const{
        V d=center-eye;
        for(int i=0;i<4;i++)if(dot(planes[i],d)+dot(masks[i],half)<0)return true;
        return false;
    }
    inline void start(V p,V front,V right,V up,int width,int height,float scale,bool shadow){
        w=width;h=height;eye=p;f=front;cast=shadow;
        bx=(w-1)*.5f;by=(h-1)*.5f;k=scale;
        ex=right*(1/k);ey=up*(-1/k);
        r=right*k;u=up*(-k);
        planes[0]=f*(w*.5f)+r;planes[1]=f*(w*.5f)-r;
        planes[2]=f*(h*.5f)+u;planes[3]=f*(h*.5f)-u;
        for(int i=0;i<4;i++)masks[i]=absolute(planes[i]);
        minz=.137f;stamp++;
    }
    inline bool box(V m,V half)const{
        if(!cast)return !outside(m,half);
        V p=m-eye;
        return absf(dot(r,p))<bx+dot(absolute(r),half)+1&&absf(dot(u,p))<by+dot(absolute(u),half)+1;
    }
    inline bool plant(V p,float rad)const{
        Point t=apply(p);float a=rad*k;
        return cast?(absf(t.x)<bx+a&&absf(t.y)<by+a):
          (t.z+rad>minz&&absf(t.x)<bx*(t.z+rad)+a&&absf(t.y)<by*(t.z+rad)+a);
    }
} eye;
struct Particle{uint c,n;};
struct Tex{
    byte* ptr[5];int w[5],h[5],n;
    void setup(byte* p,int width,int height,int parts){
        n=parts;w[0]=width;h[0]=height;ptr[0]=p;
        for(int l=1;l<5;l++){
            w[l]=w[l-1]/2;h[l]=h[l-1]/2;
            int W=w[l],H=h[l],step=W*2*parts;
            byte*prev=ptr[l-1];ptr[l]=space<byte>(W*H*parts);
            for(int y=0;y<H;y++)for(int x=0;x<W;x++){
                byte*q=prev+(y*W*2+x)*parts*2;
                for(int j=0;j<n;j++)ptr[l][(x+y*W)*n+j]=(q[j]+q[parts+j]+q[j+step]+q[j+step+parts]+2)>>2;
            }
        }
    }
} leaf,shape;
uint*sky;
byte*noise,*speciesID;
Node*world;uint*indices;
Part*parts;int count;
int *nextPart,head[64];
float*minArea;
Cache*cache;
Plant*green;int population;
V*sizeOf;
Kit kits[120];
uint*packedNormals;
float*area;
float*depth;
Particle*pixels;
float*mainDepth;
uint*result;
int maxPixels=0;
float settings[64];
int info[16];
#ifdef PROFILE
extern "C" __attribute__((import_module("env"),import_name("now"))) float clock();
static float before;
static void split(int n){float t=clock();info[n]=int((t-before)*100.f);before=t;}
#else
static inline void split(int){}
#endif
float weights[4];
float live,snow,flower,litter,timeNow,power,rate,air,phase;
V sun,skyLight,direct,bounce,haze;
bool moving,pretty,cold;
byte*templates;
OUT uint params(){return (uint)&settings[0];}
OUT uint stats(){return (uint)&info[0];}
OUT void texture(byte* leaves,byte* trees,byte* grain,uint* background){
    leaf.setup(leaves,1536,1536,2);shape.setup(trees,1536,768,4);
    sky=background;noise=grain;
}
OUT void plants(Plant* items,int n,byte* id,V* corners){
    green=items;population=n;templates=id;sizeOf=corners;
}
OUT void kit(int i,i16* pos,u16* uv,i8* normal,uint* color,u16* face,int n,int m){
    kits[i]={pos,uv,normal,color,face,n,m};
}
OUT void scene(Node* verts,int nv,uint* faces,int nf,float* boxes,int nc){
    world=verts;indices=faces;cache=space<Cache>(nv);
    packedNormals=space<uint>(nf/3);area=space<float>(nf/3);
    constexpr int limit=48;
    // Reserve from this scene's actual four LOD runs per cluster. V5 has
    // over 51,000 packets. A fixed V4 budget overwrote the nearby depth bins.
    int capacity=0;
    for(int i=0;i<nc;i++){
        const float*b=boxes+i*12;
        int prev=0;
        for(int lod=0;lod<4;lod++){
            int end=int(b[7+lod]);
            if(end<prev || (end-prev)%3!=0 || b[6]<0 || int(b[6])+end>nf)__builtin_trap();
            capacity+=(end-prev+3*limit-1)/(3*limit);
            prev=end;
        }
    }
    parts=space<Part>(capacity);count=0;
    for(int i=0;i<nc;i++){
        float*b=boxes+i*12;
        uint offset=uint(b[6]),first=offset;
        for(int lod=0;lod<4;lod++){
            uint end=offset+uint(b[7+lod]);
            for(;first<end;){
                auto&part=parts[count++];
                part.first=first;part.last=low(first+3*limit,end);
                part.lod=lod;part.flag=int(b[11]);part.area=0;
                V lo(1.e9f),hi(-1.e9f);
                for(uint j=first;j<part.last;j+=3){
                    auto&a=world[indices[j]];auto&b=world[indices[j+1]];auto&c=world[indices[j+2]];
                    V p=a.p,q=b.p,r=c.p;
                    lo=small(lo,small(p,small(q,r)));hi=big(hi,big(p,big(q,r)));
                    V n=cross(q-p,r-p);float sz=sqrtf(len2(n));
                    int mat=a.c>>24;
                    area[j/3]=(mat==4||mat==23||mat==15||mat==6||mat==8||(p.z>41.0f&&p.x>373&&p.x<386&&p.y<-104&&p.y>-118))?high(58.f,sz):sz;
                    part.area=high(part.area,area[j/3]);
                    if(mat==23||mat==4||mat==12)n=unit(dir(a.n)+dir(b.n)+dir(c.n)+unit(n)*.031f);
                    else n*=1.f/high(1.e-11f,sz);
                    uint ao=((a.n>>24)+(b.n>>24)+(c.n>>24)+1)/3;
                    packedNormals[j/3]=toDir(n,ao);
                }
                part.mid=(lo+hi)*.5f;part.h=(hi-lo)*.5f+V(.009f);
                first=part.last;
            }
        }
    }
    if(count!=capacity)__builtin_trap();
    nextPart=space<int>(count);
    minArea=space<float>(count);
    info[5]=count;
    remote.setup(1568);contact.setup(1464);
}
inline Point project(uint id){
    Cache& slot=cache[id];
    if(slot.key==eye.stamp)return slot.pp;
    slot.key=eye.stamp;
    return slot.pp=eye.apply(world[id].p);
}

struct Vertex{
    Point p;
    float u,v;
    inline Screen screen()const{
        if(eye.cast)return {p.x+eye.bx,p.y+eye.by,p.z+2048.f,u,v};
        float inv=1/p.z;
        return {p.x*inv+eye.bx,p.y*inv+eye.by,inv,u*inv,v*inv};
    }
    inline Vertex cut(Vertex b)const{
        float t=(eye.minz-p.z)/(b.p.z-p.z);
        return {{mix(p.x,b.p.x,t),mix(p.y,b.p.y,t),eye.minz},mix(u,b.u,t),mix(v,b.v,t)};
    }
};
struct Pattern{
    uint tint,n;
    int type;
    float density;
    int width,height,level;
    byte*img;
    int format;
    inline bool sample(float u,float v,Particle& dest)const{
        int px=clip(int(u),0,width-1),py=clip(int(v),0,height-1);
        const auto tex=img+(px+py*width)*format;
        float bright=1.f;
        uint c=tint;
        if(format==4){
            float opacity=mix(float(tex[1]),float(tex[3]),density);
            if(opacity<(density<.5f?109.f:74.f))return false;
            if(eye.cast)return true;
            if(density<.5f||tex[2]>142){
                c=0x1e3c4b5bu;bright=.88f;
            }else bright=tex[0]*(1.f/211.f);
        }else{
            if(tex[1]<(type==33?43:type==40?65:97))return false;
            if(eye.cast)return true;
            bright=tex[0]*(1.f/218.f);
        }
        dest={(c&0xff000000)|pack(rgb(c)*bright),n};return true;
    }
};
template<bool mapped>
inline void triangle(Screen a,Screen b,Screen c,Pattern mat){
    // Horizontal spans, clipped to the framebuffer. Interpolate reciprocal depth.
    if(low(a.x,low(b.x,c.x))>=eye.w||high(a.x,high(b.x,c.x))<0)return;
    if(a.y>b.y)swap(a,b);if(b.y>c.y)swap(b,c);if(a.y>b.y)swap(a,b);
    int top=clip(int(__builtin_ceilf(a.y)),0,eye.h),end=clip(int(__builtin_ceilf(c.y)),0,eye.h);
    if(top>=end)return;
    float x1=b.x-a.x,x2=c.x-a.x,y1=b.y-a.y,y2=c.y-a.y;
    float det=x1*y2-x2*y1;
    if(absf(det)<.000004f)return;
    float f=1.f/det;
    float dz1=b.z-a.z,dz2=c.z-a.z;
    float zx=(dz1*y2-dz2*y1)*f,zy=(dz2*x1-dz1*x2)*f;
    float ux=0,uy=0,vx=0,vy=0;
    if constexpr(mapped){
        auto &tex=mat.type==41?shape:leaf;
        float s=eye.cast?1.f:3.f/(a.z+b.z+c.z);
        float ua=a.u*s*tex.w[0],va=a.v*s*tex.h[0];
        float du1=b.u*s*tex.w[0]-ua,dv1=b.v*s*tex.h[0]-va;
        float du2=c.u*s*tex.w[0]-ua,dv2=c.v*s*tex.h[0]-va;
        float compression=absf(f*(du1*dv2-dv1*du2));
        int mip=compression>321?4:compression>81?3:compression>21?2:compression>5?1:0;
        mat.img=tex.ptr[mip];mat.width=tex.w[mip];mat.height=tex.h[mip];mat.format=tex.n;
        float f1=mat.width*f,f2=mat.height*f;
        ux=((b.u-a.u)*y2-(c.u-a.u)*y1)*f1;uy=((c.u-a.u)*x1-(b.u-a.u)*x2)*f1;
        vx=((b.v-a.v)*y2-(c.v-a.v)*y1)*f2;vy=((c.v-a.v)*x1-(b.v-a.v)*x2)*f2;
        a.u*=mat.width;a.v*=mat.height;
    }
    int mid=clip(int(__builtin_ceilf(b.y)),top,end);
    float common=x2/y2;
    for(int piece=0;piece<2;piece++){
        int base=piece?mid:top,stop=piece?end:mid;
        if(base>=stop)continue;
        float k=piece?(x2-x1)/(y2-y1):x1/y1;
        float bx=piece?b.x:a.x,by=piece?b.y:a.y;
        for(int y=base;y<stop;y++){
            float dy=y-a.y;
            float l=common*dy+a.x,r=k*(y-by)+bx;
            if(l>r)swap(l,r);
            int start=high(0,int(__builtin_ceilf(l-.00012f))),last=low(eye.w,int(__builtin_ceilf(r+.00012f)));
            if(start>=last)continue;
            int index=y*eye.w+start;
            float dx=start-a.x,d=a.z+zx*dx+zy*dy;
            if constexpr(mapped){
                float u=a.u+ux*dx+uy*dy,v=a.v+vx*dx+vy*dy;
                for(int x=start;x<last;x++,index++,d+=zx,u+=ux,v+=vx){
                    if(d<=depth[index])continue;
                    float z=eye.cast?1.f:1.f/d;
                    Particle hit;
                    if(mat.sample(u*z,v*z,hit)){
                        depth[index]=d;
                        if(!eye.cast)pixels[index]=hit;
                    }
                }
            }else if(eye.cast){
                for(int x=start;x<last;x++,index++,d+=zx)depth[index]=high(depth[index],d);
            }else{
                for(int x=start;x<last;x++,index++,d+=zx){
                    if(d>depth[index]){depth[index]=d;pixels[index]={mat.tint,mat.n};}
                }
            }
        }
    }
}
template<bool mapped>
inline void submit(Vertex a,Vertex b,Vertex c,Pattern mat){
    if(!eye.cast){
        int code=(a.p.z<eye.minz)+2*(b.p.z<eye.minz)+4*(c.p.z<eye.minz);
        if(code==7)return;
        if(code!=0){
            if(code==2||code==5)swap(a,b);
            if(code==4||code==3)swap(a,c);
            if(a.p.z<eye.minz){
                auto d=a.cut(b).screen(),e=a.cut(c).screen(),f=b.screen(),g=c.screen();
                triangle<mapped>(d,e,f,mat);triangle<mapped>(e,f,g,mat);
            }else triangle<mapped>(a.screen(),a.cut(b).screen(),a.cut(c).screen(),mat);
            return;
        }
    }
    triangle<mapped>(a.screen(),b.screen(),c.screen(),mat);
}
// A small hierarchy made from completed pixels. Empty sky never counts as an occluder.
struct Occ{
    static constexpr int maxX=600,maxY=600;
    float coarsest[maxX*maxY];
    int x,y;
    inline void refresh(){
        x=eye.w>>3;y=eye.h>>3;
        if(x>=maxX||y>=maxY){x=y=0;return;}
        for(int j=0;j<y;j++)for(int i=0;i<x;i++){
            float z=1.e7f;const float*d=depth+8*(i+eye.w*j);
            for(int v=0;v<8;v++,d+=eye.w){
                float a=low(low(d[0],d[1]),low(d[2],d[3]));
                float b=low(low(d[4],d[5]),low(d[6],d[7]));
                z=low(z,low(a,b));
            }
            coarsest[i+j*x]=z;
        }
    }
    bool blocked(V p,V h)const{
        if(!x)return false;
        const auto q=eye.apply(p);
        float rz=dot(absolute(eye.f),h),iv=q.z-rz;if(iv<1.f)return false;
        float inv=1.f/iv,last=1.f/(q.z+rz);
        float dx=dot(absolute(eye.r),h),dy=dot(absolute(eye.u),h);
        float l=q.x-dx,r=q.x+dx,a=q.y-dy,b=q.y+dy;
        int left=high(0,int(eye.bx+low(l*inv,l*last)-1))>>3;
        int right=low(eye.w-1,int(eye.bx+high(r*inv,r*last)+1))>>3;
        int top=high(0,int(eye.by+low(a*inv,a*last)-1))>>3;
        int bottom=low(eye.h-1,int(eye.by+high(b*inv,b*last)+1))>>3;
        if(right>=x||bottom>=y)return false;
        for(int v=top;v<=bottom;v++)for(int u=left;u<=right;u++)
            if(coarsest[u+x*v]<=inv)return false;
        return true;
    }
} occ;
void staticPass(){
    for(auto&h:head)h=-1;
    int clusters=0,faces=0,hidden=0;
    bool fastLand=(!eye.cast&&moving&&eye.eye.x>-654.f)||(eye.cast&&eye.far);
    for(int i=0;i<count;i++){
        const auto&b=parts[i];
        if(b.flag>=3&&fastLand!=(b.flag==3))continue;
        if(!eye.box(b.mid,b.h))continue;
        V delta=big(absolute(eye.eye-b.mid)-b.h,V(0));
        float d=sqrtf(len2(delta));
        if(b.flag==1||b.flag==2){
            // All figure meshes switch together. The full group and its proxy share the same centre.
            bool full=!eye.cast&&len2(eye.eye-V(611.f,-105.7f,11.76f))<sq(moving?5.7f:63.f);
            if((b.flag==1)!=full)continue;
        }else if(eye.cast){
            if(b.lod>(eye.far?0:2))continue;
        }else{
            if(d>3680)continue;
            float distance=d/rate;
            if(b.lod>(distance<55?3:distance<126?2:distance<347?1:0))continue;
        }
        float tiny=eye.cast?(eye.far?1.6f:.017f):sq(d/eye.k)*(moving?1.84f:.16f);
        if(!b.flag&&b.area<tiny)continue;
        minArea[i]=b.flag?0.f:tiny;
        int bin=low(63,int(d*.05f));
        nextPart[i]=head[bin];head[bin]=i;
    }
    occ.x=0;
    for(int k=0;k<64;k++){
        if(!eye.cast&&(k==3||k==9||(k==32&&eye.eye.z>64)))occ.refresh();
        for(int i=head[k];i>=0;i=nextPart[i]){
            auto&b=parts[i];
            if(!eye.cast&&occ.blocked(b.mid,b.h)){hidden++;continue;}
            ++clusters;
            for(uint j=b.first;j<b.last;j+=3){
                if(area[j/3]<minArea[i])continue;
                uint a=indices[j],c=indices[j+1],e=indices[j+2];
                auto p=project(a),q=project(c),r=project(e);
                if(!eye.cast&&high(p.z,high(q.z,r.z))<eye.minz)continue;
                ++faces;
                submit<false>({p,0,0},{q,0,0},{r,0,0},{world[a].c,packedNormals[j/3],0,1});
            }
        }
    }
    if(!eye.cast){info[0]=clusters;info[1]=faces;info[2]=hidden;}
}

inline V colorOf(const Plant&g){
    return rgb(g.tint[0])*weights[0]+rgb(g.tint[1])*weights[1]+rgb(g.tint[2])*weights[2]+rgb(g.tint[3])*weights[3];
}
inline void flatTree(const Plant&g,int kind,V tint){
    V corner=sizeOf[kind],middle=g.p+V(0,0,g.scale.z*corner.z);
    V n=eye.cast?sun:unit(eye.eye-middle),right=unit(V(-n.y,n.x+.00001f,0)),up=cross(n,right);
    if(!eye.cast)up=unit(mix(V(0,0,1),up,step(.16f,.86f,absf(n.z))));
    float width=corner.x*g.scale.x,height=corner.y*g.scale.z;
    if(g.species()>=8)width*=1.06f;
    right*=width*.5f;up*=mix(height,width,n.z*n.z)*.5f;
    int col=kind%8,row=kind/8;
    float x=col*.125f,y=row*.25f;
    Vertex a{eye.apply(middle-right-up),x,y+.25f},b{eye.apply(middle+right-up),x+.125f,y+.25f};
    Vertex c{eye.apply(middle-right+up),x,y},d{eye.apply(middle+right+up),x+.125f,y};
    uint mat=g.species()<6?31:g.species()<8?32:35;
    Pattern m={pack(tint)|(mat<<24),toDir(V(-.176f,.076f,.981f),223),41,mat==31?live:1.f};
    submit<true>(a,b,c,m);submit<true>(c,b,d,m);
}
constexpr int maxLocal=48000;
Vertex temp[maxLocal];
V offset[maxLocal];
inline void model(const Plant&g,int id,int level,V tint){
    auto &k=kits[id*3+level];
    if(k.nv>maxLocal)return;
    float shift=g.p.x*.887f+g.p.y*.513f+timeNow*1.77f;
    float bend=(moving||eye.cast)?0.f:wave(shift)*.008f;
    for(int j=0;j<k.nv;j++){
        V v=V(k.verts[3*j],k.verts[3*j+1],k.verts[3*j+2])*(1.f/8192),q=v*g.scale;
        int m=k.col[j]>>24;
        V vec(g.c*q.x-g.s*q.y,g.s*q.x+g.c*q.y,q.z);
        if(m!=30&&m!=33)vec.y+=bend*vec.z;
        offset[j]=vec;
        temp[j]={eye.apply(g.p+vec),k.tex[j*2]*(1.f/65534),k.tex[j*2+1]*(1.f/65534)};
    }
    for(int j=0;j<k.nf;j+=3){
        uint a=k.fp[j],b=k.fp[j+1],c=k.fp[j+2];
        uint color=k.col[a],m=color>>24;
        if(!eye.cast&&high(temp[a].p.z,high(temp[b].p.z,temp[c].p.z))<eye.minz)continue;
        if(m==30){
            V norm=unit(cross(offset[b]-offset[a],offset[c]-offset[a]));
            submit<false>(temp[a],temp[b],temp[c],{color,toDir(norm,237),30,1});
            continue;
        }
        float keep=m==31?live:m==34?step(.09f,.83f,weights[3]):m==36?litter:(m==37||m==38||m==40)?flower:1.f;
        if(keep<.001f||(keep<.999f&&fract(j*.26061f+g.s*27.5f)>keep))continue;
        V tint0=m==33?V(92,73,57):m==34?V(255,221,205):m==36?rgb(g.tint[1]):m==38?V(84,125,43):tint;
        tint0*=float(color&255)/255;
        float h=sat(offset[a].z/g.scale.z);
        V v=offset[a];v.z-=g.scale.z*.556f;
        V n=unit(unit(v)*.54f+V(0,0,.669f));
        if(m==40||m==36)n={0,0,1};
        uint oc=uint(m==34||m==37?248.f:182.f+h*73);
        Pattern mat={pack(tint0)|(m<<24),toDir(n,oc),int(m),1};
        if(m==39)submit<false>(temp[a],temp[b],temp[c],mat);
        else submit<true>(temp[a],temp[b],temp[c],mat);
    }
}
void plantPass(){
    int seen=0,sprites=0;
    if(!eye.cast)occ.refresh();
    for(int i=0;i<population;i++){
        const auto&g=green[i];
        int sp=g.species(),id=templates[i];
        if(sp>=11&&(eye.cast||flower<.001f||sp==14&&litter<.001f))continue;
        float h=g.scale.z;
        float r=sp==14?2:high(h*.85f,g.scale.x*.979f);
        V pos=g.p+V(0,0,.5f*h);
        float d2=len2(eye.eye-pos);
        if(!eye.cast&&d2>sq(sp>=14?64.f:sp>=11?167.f:sp>=8?495.f:1510.f))continue;
        if(!eye.plant(pos,r))continue;
        if(!eye.cast&&occ.blocked(pos,V(r)))continue;
        float d=sqrtf(d2);
        float q=d/rate;
        int lod;
        if(moving&&!eye.cast&&((sp==15&&d>5)||(sp==14&&d>12)))continue;
        if(eye.cast)lod=eye.far||d>37.f||sp<8&&d>26.f?3:2;
        else if(sp>=14){if(q>(sp==14?42.f:29.f))continue;lod=q<11?0:q<19?1:2;}
        else if(sp>=11){if(q>148.f)continue;lod=q<14?0:q<37?1:2;}
        else if(sp>=8)lod=q<16?0:q<48?1:q<109?2:3;
        else lod=q<15?0:q<36?1:q<(moving?48:86)?2:3;
        if(moving&&!eye.cast&&sp<8)lod=d>16.f?3:2;
        if(moving&&!eye.cast&&sp>=8&&sp<=10&&d>31.f)lod=3;
        ++seen;
        V tint=colorOf(g);
        if(lod==3){flatTree(g,id,tint);++sprites;}
        else model(g,id,lod,tint);
    }
    if(!eye.cast){info[3]=seen;info[4]=sprites;}
}
void shadows(Depth&d,float size,V center,bool far){
    V rt=unit(V(-sun.y,sun.x,0)),up=cross(sun,rt);
    d.eye=center;d.k=d.n*.5f/size;d.b=(d.n-1)*.5f;d.r=rt;d.v=-up;d.s=sun;d.valid=true;
    eye.start(center,sun,rt,up,d.n,d.n,d.k,true);eye.far=far;
    depth=d.d;memset(depth,0,sizeof(float)*d.n*d.n);
    staticPass();plantPass();
}
inline float grain(int x,int y){return noise[(((x&255)+((y&255)<<8))<<1)]*(1/255.f);}
inline float randomMap(float x,float y){
    int i=int(floorf(x)),j=int(floorf(y));float a=x-i,b=y-j;
    return mix(mix(grain(i,j),grain(i+1,j),a),mix(grain(i,j+1),grain(i+1,j+1),a),b);
}
inline float arctan(float y,float x){
    float p=absf(x),q=absf(y);
    float k=low(p,q)/high(1.e-12f,high(p,q));
    float t=k*(.999866f+k*k*(-.3302995f+k*k*(.18014f-.06437f*k*k)));
    if(p<q)t=1.57079633f-t;
    if(x<0)t=3.14159265f-t;
    return y<0?-t:t;
}
inline V horizon(V d){
    float alt=high(0.f,d.z);
    float x=arctan(d.y,d.x)*325.94932f+1023.5f;
    float y=clip(arctan(alt,sqrtf(d.x*d.x+d.y*d.y))*325.94932f-.5f,0.f,510.999f);
    int i=int(floorf(x)),j=int(y);
    float a=x-i,b=y-j;
    int id=int(phase);
    auto sample=[&](int k)->V{
        auto p=sky+2048*(j+512*k);
        int l=i&2047,r=(i+1)&2047;
        return mix(mix(rgb(p[l]),rgb(p[r]),a),mix(rgb(p[l+2048]),rgb(p[r+2048]),a),b);
    };
    V c=sample(id);
    if(phase>id+.001f)c=mix(c,sample((id+1)&3),phase-id);
    return c*(1.f/184);
}
inline float rolloff(float v){
    float q=high(v-.61f,0.f);
    return sqrtf(high(.0f,low(.61f,v)+q/(1.f+1.88f*q)));
}
inline uint encode(V c){
    V s(rolloff(c.x),rolloff(c.y),rolloff(c.z));
    return pack(s*261.4f-V(2.3f,1.8f,0.f))|0xff000000;
}
inline float mortar(float x,float y,float width,float height){
    float u=absf(fract(x+.5f)-.5f),v=absf(fract(y+.5f)-.5f);
    return ((u<width||v<height)?.837f:1.f)+.076f*(grain(int(floorf(x)),int(floorf(y)))-.5f);
}
inline float sunAt(V p,float cosa){
    const Depth& sh=contact.valid&&len2(p-contact.eye)<sq(102.f)?contact:remote;
    float scale=1.59f+1.67f*(1-cosa);
    if(sh.n<1)return 1;
    return sh.block(p,scale,!moving);
}

inline uint shade(Particle a,V delta,float depth){
    V p=eye.eye+delta;
    int m=a.c>>24;
    V n=dir(a.n);
    if((m<31)&&dot(n,delta)>0)n=-n;
    float dist=sqrtf(len2(delta)),height=n.z,late=weights[1],spring=weights[3];
    V albedo=rgb(a.c)*(1.f/255.f);
    float oc=(a.n>>24)*(1/255.f);
    float emit=0,trans=0;
    float up=step(.487f,.888f,height);
    float frost=snow*up;
    float cosine=dot(n,sun);
    float light=sunAt(p,sat(absf(cosine)));
    if(m>=30){
        if(m==30){
            albedo*=.896f+.20f*grain(int(p.x*32-p.z*4),int(p.y*31+p.z*19));
            frost*=.84f;
        }else{
            trans=m==33||m==39?.138f:m==36?.04f:.465f;
            frost=0;
            if(snow>.001f&&(m==32||m==35||m==39)){
                float tex=randomMap(p.x*2.3f,p.y*2.3f+p.z);
                frost=snow*step(.31f,1.05f,.182f*n.z+.236f*tex+(oc-.64f)*1.45f);
            }
            if(m==34||m==37){albedo*=1.1f;trans=.69f;}
            light=.169f+.831f*light;
        }
    }else if(m==4||m==17){
        float tex=randomMap(p.x*.094f,p.y*.094f);
        float part=dist<160?randomMap(p.x*2.86f,p.y*2.86f):.5f;
        float fibre=dist<24?grain(int(p.x*34),int(p.y*34)):.5f;
        albedo=albedo*(V(.924f,.976f,.951f)+V(.267f,-.051f,.081f)*late+V(.092f,.087f,.055f)*spring);
        albedo*=.987f+.277f*(tex-.5f)+.235f*(part-.5f)+.054f*wave(p.x*.893f-p.y*.025f)+.191f*(fibre-.5f);
        if(frost>0.f){
            float drift=step(-.167f,.108f,.092f+.33f*(tex-.5f)+.17f*(randomMap(p.x*.339f,p.y*.339f)-.5f)+.405f*(part-.46f)+.427f*(fibre-.5f));
            frost=step(.074f,.89f,frost*(1.f+1.38f*(tex-.5f)+.67f*(part-.5f)))*(.207f+.748f*drift);
            albedo=mix(albedo,V(.648f,.521f,.307f),snow);
        }
    }else if(m==23){
        float t=randomMap(.084f*p.x+.055f*p.z,.084f*p.y+.055f*p.z);
        float s=randomMap(.77f*p.x+p.z*.51f,.77f*p.y+.48f*p.z);
        float strata=randomMap(p.z*.491f,p.x*.176f+p.y*.097f);
        float v=sat(.35f+t*.67f-(albedo.x-albedo.y)*3.f+.55f*(s-.5f));
        albedo=mix(albedo,mix(V(.214f,.383f,.186f),V(.36f,.55f,.253f),spring),v*(.67f-.62f*late));
        albedo*=.676f+t*.417f+.188f*strata+.25f*(s-.5f);
        frost=snow*step(.13f,.782f,height*.823f+.92f*(t-.57f)+.74f*(s-.524f)+.381f*(strata-.555f));
    }else if(m==6||m==9){
        if(m==6&&albedo.x<.52f){
            float wear=randomMap(p.x*.27f,p.y*.27f);
            albedo*=.84f+.127f*wear+.152f*(grain(int(p.x*66),int(p.y*66))-.5f);
            if(frost>0.f)frost*=sweptAsphalt(p.x,p.y,wear,randomMap,step);
        }else if(m==9){
            bool swept=p.x>-103.f&&p.x<-77.f&&p.y>77.f&&p.y<127.f;
            frost*=swept?.045f+.115f*randomMap(p.x*.27f,p.y*.27f):.71f;
        }else frost*=.38f;
    }else if(m==15){
        if(dist<23.f)albedo*=albedo.x>.76f?mortar(p.x*1.4f,p.y*1.65f,.011f,.012f):mortar((p.x+p.y)*2.18f,(p.x-p.y)*2.18f,.023f,.023f);
        if(frost>0.f){
            float slush=step(.295f,.736f,.59f*randomMap(p.x*.46f,p.y*.46f)+.41f*randomMap(p.x*2.86f,p.y*2.86f));
            bool west=p.x>-176.f&&p.x<-145.f&&p.y>78.f&&p.y<132.f;
            frost*=west?.523f+.45f*slush:.115f+.738f*slush;
            albedo*=1.f-.118f*snow*(1.f-slush);
        }
    }else if(m==1||m==2){
        albedo*=.796f+.09f*grain(int((p.x+p.y)*.78f),int(p.z*.23f));
        frost*=.57f;
    }else if(m==5||m==8||m==16){
        frost=0;emit=m==5?.83f:m==16?.42f:albedo.x>.87f&&albedo.y<.58f?.82f:.116f;
    }else if(m==24){
        frost=0;albedo*=.84f+.29f*grain(int(p.y*7),int(p.z*6));
    }else{
        float u=absf(n.z)>.6f?p.x:p.x*n.y-p.y*n.x,v=absf(n.z)>.6f?p.y:p.z;
        albedo*=.947f+.073f*randomMap(u*.633f,v*.633f)+.063f*(grain(int(u*12),int(v*12))-.5f);
        if(m==10&&dist<18)albedo*=mortar(u*3.75f,v*10.81f,.018f,.055f);
        else if((m==11||m==0)&&dist<33.f)albedo*=mortar(u*.943f,v*1.42f,.014f,.018f);
        else if(m==12){
            float tex=randomMap(u*14.8f,v*14.8f);
            albedo=mix(albedo,V(.21f,.35f,.291f),step(.453f,.83f,tex)*.59f);
        }
        if(p.z<23)frost*=.817f;
    }
    if(frost>.001f)albedo=mix(albedo,V(.916f,.948f,.99f)*(.929f+.114f*randomMap(.49f*p.x,.49f*p.y)),frost);
    V hemi=mix(bounce,skyLight,sat(.552f+.489f*n.z))*(oc*oc);
    float diffuse=mix(high(.0f,cosine),.631f+.246f*absf(cosine),trans);
    V c=albedo*albedo*(hemi+direct*(light*diffuse)+V(emit));
    if(m>=31)c=c+albedo*albedo*V(.92f,.72f,.31f)*(trans*(.27f+.731f*light)*.36f);
    else if(m==1||m==2||m==12){
        V view=delta*(1/high(.01f,dist));
        float v=dot(view,n);V reflect=view-n*(2.f*v);
        float f=sat(1+v);f*=sq(sq(f));
        if(m==12)c=c+V(.895f,.704f,.451f)*(.225f*f+.013f);
        else{
            V b=mix(V(.083f,.135f,.076f),V(.441f,.493f,.542f),snow);
            V env=b;float skyRatio=step(-.111f,.134f,reflect.z);
            if(skyRatio>0){V sc=horizon(reflect);env=mix(b,sc*sc*.815f,skyRatio);}
            c=c*.775f+env*V(.73f,.87f,1.03f)*(.276f+.479f*f);
        }
        float q=sat(dot(reflect,sun));
        q=sq(sq(sq(sq(sq(q)))));
        c=c+direct*((m==12?q:sq(sq(sq(q))))*light*.53f);
    }
    float fog=air*dist*(1.f-.29f*sat((p.z-29.f)/325.f));
    float scatter=fog/(1.f+fog*.61f);
    return encode(mix(c,haze,sat(scatter)));
}
inline uint shadeMotion(Particle a,V delta){
    int m=a.c>>24;
    V n=dir(a.n);
    if(m<=30&&dot(n,delta)>0)n=-n;
    float cosine=dot(n,sun);
    V p=eye.eye+delta,albedo=rgb(a.c)*(1.f/255.f);
    float oc=(a.n>>24)*(1/255.f);
    float light=sunAt(p,sat(absf(cosine)));
    float fade=snow*sat((n.z-.49f)*2.2f);
    float diffuse=high(.0f,cosine);
    if(m>=31){
        float t=m==33||m==39?.143f:m==36?.04f:.455f;
        diffuse=mix(diffuse,.624f+.236f*absf(cosine),t);
        light=.2f+.80f*light;
        albedo*=1.f+.1f*t;
        fade=m==32||m==35||m==39?snow*sat((oc-.694f)*2.16f):0;
    }else if(m==4||m==17){
        float band=grain(int(p.x*.167f),int(p.y*.163f));
        albedo=albedo*(V(.924f,.976f,.951f)+V(.267f,-.051f,.081f)*weights[1]+V(.092f,.087f,.055f)*weights[3]);
        albedo*=.901f+.087f*band+.102f*grain(int(p.x*3.11f),int(p.y*3.11f));
        fade*=.695f+.28f*band;
    }else if(m==23){
        float t=grain(int(p.x*.085f),int(p.y*.085f));
        float v=sat(.354f+t*.67f-(albedo.x-albedo.y)*3.f);
        albedo=mix(albedo,mix(V(.214f,.383f,.186f),V(.36f,.55f,.253f),weights[3]),v*(.67f-.62f*weights[1]));
        fade=snow*sat(n.z*1.25f+t*.66f-.48f);
    }else if(m==6||m==9){
        if(m==6&&albedo.x<.52f){albedo*=.905f;fade*=.26f;}
        else fade*=m==9?((p.x>-103.f&&p.x<-77.f&&p.y>77.f&&p.y<127.f)?.103f:.71f):.38f;
    }else if(m==15)fade*=(p.x>-176.f&&p.x<-145.f&&p.y>78.f&&p.y<132.f)?.75f:.52f;
    else if(m==1||m==2){albedo*=.76f;fade*=.54f;}
    else if(m==24)fade=0;
    else if(m==5||m==8||m==16)light+=.66f;
    else if(m==12)albedo*=1.06f;
    albedo=mix(albedo,V(.91f,.94f,.991f),fade);
    V hemi=mix(bounce,skyLight,sat(.553f+.486f*n.z))*(oc*oc);
    V c=albedo*albedo*(hemi+direct*(light*diffuse));
    if(m==1||m==2){
        float r=delta.z-n.z*(2*dot(n,delta));
        V env=mix(V(.03f,.044f,.052f),V(.159f,.218f,.324f),sat(r*.31f+.443f));
        c=c+env;
    }
    float mist=air*sqrtf(len2(delta));
    return encode(mix(c,haze,sat(mist/(1.f+.694f*mist))));
}

void resolve(){
    int emptyDown=0;
    for(int y=0;y<eye.h;y++){
        V v=eye.f+eye.ey*(y-eye.by);
        for(int x=0;x<eye.w;x++){
            int i=y*eye.w+x;float inv=depth[i];V ray=v+eye.ex*(x-eye.bx);
            if(inv<=.00018f){emptyDown+=ray.z<-.37f;V a=horizon(ray);result[i]=encode(a*a);}
            else if(moving)result[i]=shadeMotion(pixels[i],ray*(1.f/inv));
            else result[i]=shade(pixels[i],ray*(1.f/inv),inv);
        }
    }
    info[10]=emptyDown;
}
inline float hash(uint i){
    i^=i>>16;i*=0x7feb352du;i^=i>>15;i*=0x846ca68bu;i^=i>>16;return i*(1.f/4294967296.f);
}
void weather(){
    bool fall=weights[1]>weights[2];
    float fade=fall?step(.37f,.91f,weights[1]):step(.2f,.73f,weights[2]);
    if(fade<.005f||eye.eye.z>69)return;
    for(int i=0;i<(fall?220:3170);i++){
        float a=hash(i*47+13),b=hash(i*47+17),c=hash(i*47+1),v=hash(i*47+19),k=timeNow*(v+.7f)+a*12;
        V q=V(a*29,b*29,c*15)+V(-.483f,.228f,-.68f-.53f*v)*timeNow-eye.eye;
        q.x+=wave(k)*(fall?.45f:.12f);q.y+=wave(k*.854f+c*8)*.28f;
        q=V((fract(q.x/29+.5f)-.5f)*29,(fract(q.y/29+.5f)-.5f)*29,(fract(q.z/15+.5f)-.5f)*15);
        auto p=eye.apply(q+eye.eye);
        if(p.z<.74f)continue;
        float cx=p.x/p.z+eye.bx,cy=p.y/p.z+eye.by;
        float r=clip((fall?.068f:.014f)*(1+v*.84f)*eye.k/p.z,.72f,15.f);
        if(cx+r<0||cy+r<0||cx-r>=eye.w||cy-r>=eye.h)continue;
        V color=fall?mix(V(189,65,14),V(255,209,34),b):V(248,250,255);
        float s=wave(k),t=wave(k+1.5708f);
        float alpha=fade*step(.65f,1.74f,p.z)*(1-step(9.3f,14.f,sqrtf(len2(q))))*(1-step(6,7.4f,absf(q.z)))*(fall?.93f:.33f+.44f*a);
        for(int y=high(0,int(cy-r));y<=low(eye.h-1,int(cy+r));y++)for(int x=high(0,int(cx-r));x<=low(eye.w-1,int(cx+r));x++){
            if(depth[y*eye.w+x]*p.z>1)continue;
            float dx=x-cx,dy=y-cy;
            float l=sqrtf(sq(dx)+sq(dy)+(fall?3.9f*sq(dx*s+dy*t):0))/r;
            auto&c=result[y*eye.w+x];c=pack(mix(rgb(c),color,alpha*(1-step(fall?.63f:.13f,1,l))))|0xff000000;
        }
    }
}
OUT uint draw(int w,int h,int motion,float qual,int particles){
    float*s=settings;
    V origin=vec(s),front=vec(s+3),right=vec(s+6),up=vec(s+9);
    float scale=s[12]*w*.5f;
    timeNow=s[13];phase=s[14];
    sun=vec(s+15);skyLight=vec(s+18);direct=vec(s+21);bounce=vec(s+24);haze=vec(s+27);
    air=s[30];live=s[31];snow=s[32];flower=s[33];litter=s[34];
    for(int j=0;j<4;j++)weights[j]=s[35+j];
    moving=motion!=0;rate=qual;
    bool refresh=cold!=(live<.5f);cold=live<.5f;
    if(!remote.valid||refresh)shadows(remote,1090,{-122,-52,39},true);
    if(origin.z<142.f){
        if(!contact.valid||refresh||len2(origin-contact.eye)>sq(45.f))shadows(contact,133.f,origin+V(0,0,5),false);
    }else contact.valid=false;
    eye.start(origin,front,right,up,w,h,scale,false);
    if(maxPixels<w*h){
        // Grow in fixed tiers. No steady-state per-frame allocations.
        if(maxPixels)heap=(uint)mainDepth;
        maxPixels=w*h<=280000?280000:w*h<=1300000?1300000:w*h<=2700000?2700000:w*h;
        mainDepth=space<float>(maxPixels);pixels=space<Particle>(maxPixels);result=space<uint>(maxPixels);
    }
    depth=mainDepth;memset(mainDepth,0,sizeof(float)*w*h);
    split(6);staticPass();split(7);plantPass();split(8);resolve();split(9);
    if(particles)weather();
    return (uint)result;
}
