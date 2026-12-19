#include "../film/shading.hpp"
// Bake a soft contact term for the real-time viewer and portable mesh files.
// Bronzes are smoothed before baking; walls retain their own hard corners.
void shade(World&w){
    auto&m=w.models[0];
    constexpr int samples=17;
    vector<uint8_t> values(3*m.f.size(),255);
    #pragma omp parallel for schedule(dynamic,32)
    for(int i=0;i<int(m.f.size());i++){
        int type=m.col[i].m;
        if(type==LIGHT||type==SCREEN||type==TYPE||type==FLAG)continue;
        Index id=m.f[i];
        unsigned ids[]={id.a,id.b,id.c};
        V v[]={m.p[id.a],m.p[id.b],m.p[id.c]};
        V center=(v[0]+v[1]+v[2])*(1/3.f);
        V face=unit(cross(v[1]-v[0],v[2]-v[0]));
        if(type==RIDGE && (center.x<-1450||center.x>900||abs(center.y)>700))continue;
        if((type==ROAD||type==PATH||type==SPORT||type==TERRAIN||type==RIDGE)&&face.z<0)face=-face;
        for(int j=0;j<3;j++){
            V n=(type==BRONZE||type==RIDGE)?m.vertexNormal[ids[j]]:face;
            V U=unit(cross(n,abs(n.y)>.88f?V(1,0,0):V(0,1,0))),W=cross(U,n);
            V pos=v[j]+unit(center-v[j])*min(.066f,length(center-v[j])*.193f)+n*.019f;
            float phi=2.f*PI*rand01((i>>1)*392785u);
            float hit=0;
            for(int l=0;l<samples;l++){
                float z=sqrtf((l+.513f)/samples);
                float r=sqrtf(1.f-z*z);
                float t=phi+l*2.399963f;
                V dir=z*n+r*(cosf(t)*U+sinf(t)*W);
                float extent=type==BRONZE?.592f:type==RIDGE?24.1f:7.15f;
                float range=(.16f+.84f*frac(l*.428952f))*extent;
                if(w.hidden(pos,dir,range,.016f))hit+=1.f;
            }
            // Keep glass, balconies and adjacent flat panes luminous even on thin, double-sided shells.
            float k=type==BRONZE?.36f:type==GLASS?.14f:type==METAL?.218f:.284f;
            values[3*i+j]=uint8_t(roundf(255.f*(1.f-k*(hit/samples))));
        }
    }
    ofstream out("work/contact.bin",ios::binary);
    out.write((char*)values.data(),values.size());
}
bool intersect(RTCScene scene,V p,V d,RTCRayHit&h){
    h.ray={p.x,p.y,p.z,.0001f,d.x,d.y,d.z,0,8.02f,0xffffffff,0,0};
    h.hit.geomID=RTC_INVALID_GEOMETRY_ID;h.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene,&h);
    return h.hit.geomID!=RTC_INVALID_GEOMETRY_ID;
}
void canopy(World&w){
    // R = neutral leaf lightness, G = winter coverage, B = visible wood, A = summer coverage.
    const int px=192,W=px*8,H=px*4;
    vector<array<uint8_t,4>> img(W*H,{165,0,0,0});
    ofstream log("work/silhouettes.txt");
    season.set(0);
    for(int k=0;k<w.kinds;++k){
        const auto &g=w.models[k+1];
        V lo=g.p[0],hi=lo;
        for(auto&v:g.p){lo=low(lo,v);hi=high(hi,v);}
        float a=max(abs(lo.x),abs(hi.x))*1.062f;float b=(hi.z-lo.z)*1.07f;float h0=(hi.z+lo.z)*.5;
        log<<2*a<<" "<<b<<" "<<h0<<endl;
        auto live=w.prototypes[k],bare=w.prototypes[w.kinds+k];
        #pragma omp parallel for schedule(dynamic,2)
        for(int j=0;j<px;j++)for(int i=0;i<px;i++){
            float s=0.f,t=0.f,wood=0.f,illum=0.f;
            for(int y=0;y<3;y++)for(int x=0;x<3;x++){
                float xx=((i+(x+.5f)/3)/px-.5f)*2.f*a;
                float z=h0+(.5f-(j+(y+.5f)/3)/px)*b;
                V p={xx,-3.f,z},d={0,1,0};
                RTCRayHit hit;
                bool good=intersect(live,p,d,hit);
                if(good){
                    auto&h=hit.hit;
                    auto m=g.col[h.primID].m;
                    auto tint=g.col[h.primID].col();
                    s++;
                    if(m==WOOD||m==FINE){wood++;illum+=.71f;}
                    else{
                        float brightness=m==CORE?tint.x:tint.x*g.sample(h.primID,h.u,h.v).color/213.f;
                        float envelope=.716f+.263f*sat(z)+.187f*sat((3.f-hit.ray.tfar)/(.19f+a));
                        illum+=brightness*envelope;
                    }
                }
                if(bare&&intersect(bare,p,d,hit))t++;
            }
            int u=(k%8)*px+i,v=(k/8)*px+j;
            img[u+W*v]={(uint8_t)(s?min(255.f,illum*213.f/s):167.f),(uint8_t)roundf(t*255.f/9),
                (uint8_t)(s?roundf(wood*255.f/s):0),(uint8_t)roundf(s*255.f/9)};
        }
    }
    ofstream f("work/silhouettes.rgba",ios::binary);
    f.write((char*)img.data(),W*H*4);
}
void skymap(){
    const int W=2048,H=512;
    vector<RGB> img(W*H*4);
    for(int seasonId=0;seasonId<4;seasonId++){
        season.set(seasonId);
        #pragma omp parallel for
        for(int j=0;j<H;j++)for(int i=0;i<W;i++){
            float azi=((.5f+i)/W-.5f)*2*PI;
            float alt=(j+.5f)*PI/(2*H);
            V dir={cosf(azi)*cosf(alt),sinf(azi)*cosf(alt),sinf(alt)};
            V sky=clouds(dir,15.f);
            V packed=clampv(sqrt3(sky)*184.f,V(0),V(255.f));
            img[i+(j+seasonId*H)*W]={(uint8_t)roundf(packed.x),(uint8_t)roundf(packed.y),(uint8_t)roundf(packed.z)};
        }
    }
    ofstream fp("work/sky.rgb",ios::binary);
    fp.write((char*)img.data(),img.size()*3);
}
int main(){
    omp_set_num_threads(3);
    World world;world.load("work/world.bin",3);
    double now=omp_get_wtime();
    shade(world);cerr<<"Contact term "<<omp_get_wtime()-now<<"s\n";
    canopy(world);cerr<<"Foliage "<<omp_get_wtime()-now<<"s\n";
    skymap();cerr<<"Sky "<<omp_get_wtime()-now<<"s\n";
}
