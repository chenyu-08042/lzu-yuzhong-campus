// Independent cross-check: web body positions against the native, unquantised
// high-detail film scene. The film mesh is never used to choose a test path.
#include "../film/base.hpp"
#include <map>

struct Audit {
    World world;
    RTCScene ground;
    int piece=-1, triangle=-1;
    float hitHeight=0,foot=0;
    ofstream csv;
    bool matrix;
    long long total=0, gaps=0, obstacles=0, foliage=0, soft=0, under=0;
    map<int,int> bySurface;
    float maxGap=0, maxRise=0;
    Audit(bool all):csv(all?"work/corridors.csv":"work/clearance.csv"),matrix(all){
        world.load("work/world.bin",1);
        ground=rtcNewScene(world.dev);
        // A centreline can run exactly on a shared edge of two paving strips.
        rtcSetSceneFlags(ground,RTC_SCENE_FLAG_ROBUST);
        rtcAttachGeometryByID(ground,rtcGetGeometry(world.summer,0),0);
        rtcCommitScene(ground);
        csv<<"route,m,x,y,z,role,surface,depth,instance,face,height\n";
    }
    ~Audit(){rtcReleaseScene(ground);}
    // Multiple rays through leaf clusters can reach a hard surface behind.
    int cast(V p,V dir,float len,bool& brush){
        float near=.00001f;
        RTCRayHit h;
        while(near<len && world.trace(p,dir,h,len,near)){
            int m=world.get(h.hit).col[h.hit.primID].m;
            if(m!=LEAF && m!=LITTER && !(m>=DECIDUOUS && m<=SWARD)){
                piece=h.hit.instID[0]==RTC_INVALID_GEOMETRY_ID?0:int(h.hit.instID[0]);
                triangle=int(h.hit.primID);hitHeight=p.z+dir.z*h.ray.tfar-foot;
                return m;
            }
            brush=true;
            near=h.ray.tfar+.0005f;
        }
        return -1;
    }
    void path(string id, const vector<V>& sample, float length){
        int bad=0,branches=0,loose=0;
        float up=0,down=0;
        const float delta=length/(sample.size()-1);
        for(size_t i=0;i<sample.size();++i){
            V p=sample[i];foot=p.z;piece=triangle=-1;hitHeight=0;
            bool brush=false;
            auto record=[&](const char* role,int m,float d){
                csv<<id<<','<<i*delta<<','<<p.x<<','<<p.y<<','<<p.z<<','<<role<<','<<m<<','<<d<<','<<piece<<','<<triangle<<','<<hitHeight<<"\n";
            };
            RTCRayHit h;
            // The visible ground can be one step higher/lower than a
            // camera travelling on the stair nosings. Record sign and size.
            // Never treat low flowers or scattered leaves as a raised pavement.
            world.scene=ground;
            const bool floor=world.trace(p+V(0,0,.26),V(0,0,-1),h,2.f,.00001f);
            world.scene=world.summer;
            const float gap=floor?h.ray.tfar-.26f:2.f;
            up=max(up,-gap);down=max(down,gap);
            if(gap>.21f||gap<-.21f){
                ++loose;
                record("support",floor?world.get(h.hit).col[h.hit.primID].m:-1,gap);
            }
            if(fabsf(gap)>.08f)++under;
            int obstruction=cast(p+V(0,0,.25f),{0,0,1},1.59f,brush);
            // Chest, shoulder and head. Test both centre and perimeter,
            // and radial rays to catch thin walls at intermediate radii.
            for(int k=0;k<8 && obstruction<0;++k){
                V d(cosf(PI*k/4),sinf(PI*k/4),0);
                obstruction=cast(p+d*.22f+V(0,0,.29f),{0,0,1},1.52f,brush);
                for(float z:{.55f,1.22f,1.685f}){
                    if(obstruction>=0)break;
                    obstruction=cast(p+V(0,0,z),d,.22f,brush);
                }
            }
            if(obstruction>=0){
                ++bad;++bySurface[obstruction];
                record("body",obstruction,0);
            }
            if(brush){
                ++branches;
                bool atEye=false;
                cast(p+V(0,0,1.65f),{0,0,1},.07f,atEye);
                if(atEye){++soft;record("leaf",-1,0);}
            }
        }
        maxGap=max(maxGap,down);maxRise=max(maxRise,up);
        total+=sample.size();gaps+=loose;obstacles+=bad;foliage+=branches;
        if(!matrix || loose || bad)cout<<id<<" n="<<sample.size()<<" step="<<up<<"/"<<down<<" support="<<loose<<" hard="<<bad<<" foliage="<<branches<<'\n';
    }
    int run(){
        ifstream src(matrix?"work/corridors.dat":"work/footpaths.dat");string id;
        int n,lines=0;float length;bool done=false;
        while(src>>id>>n>>length){
            if(id=="END" && matrix){done=(lines>0 && n==2695 && lines==int(length));break;}
            if(n<2||length/(n-1)>.10001f)throw runtime_error("Invalid sample spacing");
            vector<V> points(n);for(auto& p:points)if(!(src>>p.x>>p.y>>p.z))throw runtime_error("Incomplete path");
            path(id,points,length);++lines;
        }
        for(auto [surface,count]:bySurface)cout<<"surface "<<surface<<" n="<<count<<'\n';
        cout<<"routes="<<lines<<" samples="<<total<<" maxStep="<<maxRise<<"/"<<maxGap
            <<" above8cm="<<under<<" support="<<gaps<<" hard="<<obstacles<<" foliage="<<foliage<<" centreLeaf="<<soft<<endl;
        return (matrix?!done:lines!=47)||obstacles||gaps||soft;
    }
};
int main(int argc,char** argv){
    Audit audit(argc>1 && string(argv[1])=="--matrix");
    return audit.run();
}
