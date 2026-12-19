#include "base.hpp"
// Probe the swept centreline at the output sample rate. Also tests the segment to the next pose.
int main(int argc,char**argv){
    World w;w.load("work/world.bin",4);string path;
    V eye,target,pre;
    float hfov,bank,s,t;
    int k=0;
    while(cin>>path>>eye>>target>>hfov>>bank>>s>>t){
        season.set(s);w.changeSeason();
        float nearest=50.f;int id=-1,mat=-1,inst=0;V contact;
        auto test=[&](V v,float maxd){
            RTCRayHit h;if(!w.trace(eye,v,h,maxd,.00001f))return;
            if(h.ray.tfar>=nearest)return;
            nearest=h.ray.tfar;id=h.hit.primID;
            mat=w.get(h.hit).col[id].m;inst=h.hit.instID[0];
            contact=eye+v*nearest;
        };
        if(k)test(unit(pre-eye),length(pre-eye)+.02f);
        for(int n=0;n<215;n++){
            float a=n*2.39996f,z=(n-107)/107.f,r=sqrtf(max(.0f,1.f-z*z));
            test({r*cosf(a),r*sinf(a),z},nearest);
        }
        printf("%d %.4f %.4f %d %d %d %.3f %.3f %.3f %.3f %.3f %.3f\n",
            k,t,nearest,mat,id,inst,eye.x,eye.y,eye.z,contact.x,contact.y,contact.z);
        ++k;pre=eye;
    }
}
