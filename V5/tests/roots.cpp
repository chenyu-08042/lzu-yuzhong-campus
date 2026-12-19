// Check the trunk ring of every tree and the attachment height of plantings
// against the actual fixed triangles (including raised planters and bridges).
// Usage: python build.py roots
#include "../film/base.hpp"
int main(){
    World w;w.load("work/world.bin",1);
    auto fixed=rtcNewScene(w.dev);
    rtcAttachGeometryByID(fixed,rtcGetGeometry(w.summer,0),0);
    rtcCommitScene(fixed);w.scene=fixed;
    auto gap=[&](V p){
        RTCRayHit hit;
        if(!w.trace(p+V(0,0,1.25f),{0,0,-1},hit,90.f,.00001f))
            throw runtime_error("Missing terrain below a planting");
        return hit.ray.tfar-1.25f;
    };
    // Tag only wood. On steep hills the lowest foliage vertex can be several
    // metres from the base, above the downhill side of the tree.
    vector<vector<V>> ring(w.kinds);
    for(int k=0;k<w.kinds;k++){
        const auto& m=w.models[k+1];vector<int> seen(m.p.size());
        for(size_t j=0;j<m.f.size();j++)if(m.col[j].m==WOOD){
            auto f=m.f[j];
            for(auto id:{f.a,f.b,f.c})if(!seen[id]&&m.p[id].z<.0055f){
                seen[id]=1;ring[k].push_back(m.p[id]);
            }
        }
    }
    int trees=0,shrubs=0,transient=0,detached=0;
    float maxCentre=-1.e3f,maxRing=-1.e3f,maxBed=-1.e3f;
    for(const auto& it:plant){
        int species=int(it.t),asset=int(it.k);
        if(species>=14){++transient;continue;}  // loose leaf litter and ground cover
        if(species>=8){
            float dz=gap(it.p);
            maxBed=max(maxBed,dz);++shrubs;
            if(dz>.03f)++detached;
            continue;
        }
        const auto& foot=ring.at(asset);
        if(foot.empty())throw runtime_error("No woody base in a tree template");
        float delta=1000,low=1000;
        for(auto v:foot){
            V p=it.s*v;
            V near=it.p+V(p.x*it.cs-p.y*it.sn,p.x*it.sn+p.y*it.cs,p.z);
            float d=gap(near);
            delta=min(delta,d);low=min(low,p.z);
        }
        float dz=gap(it.p)+low;
        maxCentre=max(maxCentre,dz);maxRing=max(maxRing,delta);
        if(delta>.005f||dz>.005f){
            if(detached<8)cerr<<"Possible gap at "<<it.p.x<<" "<<it.p.y<<": "<<delta<<" / "<<dz<<"\n";
            ++detached;
        }
        ++trees;
    }
    rtcReleaseScene(fixed);
    cout<<"Checked "<<trees<<" tree bases. Max centre gap "<<maxCentre<<" m, max lower-ring gap "<<maxRing<<" m.\n";
    cout<<shrubs<<" beds/flowers, max anchor gap "<<maxBed<<" m. Skipped "<<transient<<" ground cover/litter placements.\n";
    cout<<"Detached: "<<detached<<"\n";
    return detached||trees==0||shrubs==0?1:0;
}
