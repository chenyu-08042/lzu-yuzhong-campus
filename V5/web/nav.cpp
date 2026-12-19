#include "../film/base.hpp"
// Upright capsule rasterizer. The floor, solid roof and overhead clearance are separate.
namespace nav {
constexpr int P=3,X0=-1416,Y0=-568,W=3008*P,H=1120*P;
constexpr int N=W*H;
vector<float> terrain(N,-200),floorZ(N,-200),topZ(N,-200),ceilZ(N,999.f);
vector<uint8_t> wall(N);
inline V grid(V p){return {(p.x-X0)*P,(p.y-Y0)*P,p.z};}
inline int cell(int x,int y){return x+W*y;}
inline bool bounds(int x,int y){return unsigned(x)<W&&unsigned(y)<H;}
inline float floorLimit(float x,float y){
    if(x>=-125&&x<=-91&&y>=-164&&y<=-76)return 5.21f;
    if(x>=298&&x<=316&&y>=-124&&y<=-98)return 1.45f;
    if(x>=384&&x<=403&&y>=-124&&y<=-96)return 1.47f;
    if(x>=604&&x<=621&&y>=-112.3&&y<=-99.2)return 1.38f;
    if(x>=-41&&x<-13&&y>=-208&&y<-187)return 1.51f;
    if(x>=-222&&x<=-175&&y>=-269&&y<=-230)return 1.43f;
    if(y>=66&&y<=175&&x>=-430&&x<=-69)return 1.34f;
    return .361f;
}
inline bool groundLike(int mat){
    return mat==PATH||mat==ROAD||mat==SPORT||mat==RIDGE||mat==TERRAIN||mat==TURF;
}
// These permits concern the heights of actual tagged paving. A window sill, raised bed
// or shop counter inside the same rectangle must never become a replacement ground.
inline float pavingLimit(float x,float y,int mat){
    if(mat==PATH||mat==ROAD){
        if(x>=815)return 13.5f; // bridge deck, with the gully retained underneath
        if(x>=146&&x<=184&&y>=-53&&y<=-30)return 2.65f;
        if(x>=-48&&x<=-14&&y>=-57&&y<=-31)return 2.65f;
        if(x>=-63&&x<=-4&&y>=-205&&y<=-186)return 2.65f;
        if(x>=142&&x<=201&&y>=-198&&y<=-175)return 2.65f;
        if(x>=50&&x<=98&&y>=-159&&y<=-56)return 3.65f;
        if(x>=58&&x<=104&&y>=-222&&y<=-180)return 1.74f;
        if(x>=179&&x<=191&&y>=-404&&y<=-391)return 1.98f;
        if(x>=536&&x<=568&&y>=-218&&y<=-195)return 1.74f;
        if(x>=324&&x<=371&&y>=-381&&y<=-362)return 2.39f;
        if(x>=-167&&x<=-94&&y>=39&&y<=78)return 2.25f;
    }
    return .68f;
}
template<class Fn>inline void fill(V a,V b,V c,Fn handler){
    V lo=low(low(a,b),c),hi=high(high(a,b),c);
    int x0=max(0,int(ceilf(lo.x-.0001f))),x1=min(W-1,int(floorf(hi.x+.0001f)));
    int y0=max(0,int(ceilf(lo.y-.0001f))),y1=min(H-1,int(floorf(hi.y+.0001f)));
    if(x0>x1||y0>y1)return;
    V A=b-a,B=c-a;
    float area=A.x*B.y-A.y*B.x;
    if(abs(area)<.000001f)return;
    float inv=1.f/area;
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
        float u=((x-a.x)*B.y-(y-a.y)*B.x)*inv;
        float v=(A.x*(y-a.y)-A.y*(x-a.x))*inv;
        if(u>=-.00005f&&v>=-.00005f&&u+v<=1.00005f)handler(cell(x,y),x,y,a.z+u*A.z+v*B.z);
    }
}
inline void body(int i,float low,float hi){
    float h=floorZ[i];
    if(hi-h<.349f)return;
    topZ[i]=max(topZ[i],hi);
    if(low<h+1.92f)wall[i]=1;
    else ceilZ[i]=min(ceilZ[i],low);
}
inline void edge(V a,V b,V c){
    // On thin walls the longest edge and opposite corner determine a vertical interval.
    auto size=[](V v){return v.x*v.x+v.y*v.y;};
    float ab=size(a-b),bc=size(b-c),ca=size(c-a);
    if(bc>ab&&bc>=ca)swap(a,c);
    else if(ca>ab&&ca>bc)swap(b,c);
    V v=b-a;
    float d=size(v);
    if(d<.016f){
        int x=lroundf(a.x),y=lroundf(a.y);
        if(bounds(x,y))body(cell(x,y),min(a.z,min(b.z,c.z)),max(a.z,max(b.z,c.z)));
        return;
    }
    float t=sat(((c.x-a.x)*v.x+(c.y-a.y)*v.y)/d);
    int n=ceilf(sqrtf(d)*2.15f);
    for(int k=0;k<=n;k++){
        float u=k/float(n);
        V p=a+v*u;
        float z=u<=t?mix(a.z,c.z,u/max(t,.00001f)):mix(c.z,b.z,(u-t)/max(.00001f,1.f-t));
        int x=lroundf(p.x),y=lroundf(p.y);
        if(bounds(x,y))body(cell(x,y),min(z,p.z),max(z,p.z));
    }
}
void bake(World&w,int nTerrain){
    auto&g=w.models[0];
    for(int pass=0;pass<3;pass++){
        int start=pass==0?0:nTerrain,last=pass==0?nTerrain:g.f.size();
        for(int j=start;j<last;j++){
            int mat=g.col[j].m;
            const auto&q=g.f[j];V a=g.p[q.a],b=g.p[q.b],c=g.p[q.c];
            auto normal=unit(cross(b-a,c-a));
            a=grid(a);b=grid(b);c=grid(c);
            if(pass==0){
                fill(a,b,c,[](int i,int x,int y,float h){terrain[i]=topZ[i]=floorZ[i]=h;});
            }else if(pass==1){
                if(abs(normal.z)<.684f||mat==METAL||mat==TYPE||mat==GLASS||mat==LIGHT||mat==BRONZE||mat==LEAF)continue;
                fill(a,b,c,[mat](int i,int x,int y,float h){
                    float east=x/float(P)+X0,north=y/float(P)+Y0;
                    float upper=groundLike(mat)?pavingLimit(east,north,mat):floorLimit(east,north);
                    if(h>=floorZ[i]&&h-terrain[i]<upper)floorZ[i]=h;
                });
            }else{
                if(groundLike(mat)||mat==TYPE||mat==FLAG||mat==PLANTING)continue;
                if(abs(normal.z)<.689f)edge(a,b,c);
                if(abs(normal.z)>.0001f)fill(a,b,c,[mat](int i,int x,int y,float h){
                    if(mat==WATER){wall[i]=1;return;}
                    body(i,h,h);
                });
            }
        }
    }
    for(auto&it:plant){
        int type=int(it.t);
        if(type>10||it.s.z<.88f||it.p.x<-780||it.p.z>91)continue;
        auto c=grid(it.p);
        float r=type==8||type==10?.302f*max(it.s.x,it.s.y):
             type==9?.16f:max(.124f,min(.34f,it.s.x*.0147f));
        if(type==6||type==7)r=max(r,min(.776f,it.s.x*.087f));
        int x=int(roundf(c.x)),y=int(roundf(c.y)),R=max(0,int(ceilf(r*P)));
        for(int j=-R;j<=R;j++)for(int i=-R;i<=R;i++){
            if(!bounds(x+i,y+j)||sqr(i)+sqr(j)>sqr(P*r))continue;
            int k=cell(x+i,y+j);
            float bottom=it.p.z,top=bottom+it.s.z;
            if(bottom<floorZ[k]+1.31f&&top>floorZ[k]+.87f)wall[k]=1;
        }
    }
    // Cannot climb a vertical return or jump off the outer cheek of a stair.
    for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){
        int i=cell(x,y);
        if(terrain[i]<-100.f){
            int j=(terrain[i-1]>-99.f?i-1:i-W);
            terrain[i]=terrain[j];floorZ[i]=floorZ[j];topZ[i]=topZ[j];
        }
        if(x<(-766-X0)*P)continue;
        for(int j:{-1,1,W,-W}){
            if(floorZ[i]-floorZ[i+j]>.436f)wall[i]=1;
        }
    }
    ofstream fo("work/walkmesh.raw",ios::binary);
    int settings[]={W,H,P,X0,Y0};fo.write((char*)settings,sizeof(settings));
    for(int i=0;i<N;i++){
        int16_t v=int16_t(lroundf(floorZ[i]*50.f));
        fo.write((char*)&v,2);
    }
    fo.write((char*)wall.data(),N);
    for(int i=0;i<N;i++)fo.put(uint8_t(min(255,max(0,int(ceilf((topZ[i]-floorZ[i])*4.f))))));
    for(int i=0;i<N;i++)fo.put(uint8_t(min(255,max(0,int(floorf((ceilZ[i]-floorZ[i])*8.f))))));
}
}
int main(int argc,char**argv){
    World w;w.load("work/world.bin",3);
    if(argc<2)throw runtime_error("Expected triangle count for ground layer");
    nav::bake(w,atoi(argv[1]));
}
