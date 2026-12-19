#include "base.hpp"
int main(int argc,char**argv){
    int w=960,h=540;omp_set_num_threads(4);
    World world;world.load("work/world.bin",4);
    V spots[]={{710,-87,17},{496,-105,17},{321,-95,79},{220,-122,16},{105,-57,15},{40,-178,18},{-33,-120,18},{-292,-181,23},{667,-17,281}};
    for(int s:{1,2}){
        season.set(s);
        for(auto p:spots){
            Camera cam(w,h,p,p+V(-1,0,p.z>56?-.38f:0.f),82,0);
            double t=omp_get_wtime();
            int leaves=0,night=0,found=0,sky=0;
            #pragma omp parallel for reduction(+:leaves,night,found,sky) schedule(dynamic,3)
            for(int j=0;j<h;j++)for(int i=0;i<w;i++){
                auto dir=cam.dir(i+.5,j+.5);
                RTCRayHit hit;
                if(!world.trace(p,dir,hit)){sky++;continue;}
                auto& m=world.get(hit.hit);if(m.col[hit.hit.primID].m>=WOOD)leaves++;
                found++;V pos=p+dir*hit.ray.tfar;
                if(world.hidden(pos,season.sun,800))night++;
            }
            fprintf(stderr,"%.0f %.0f season=%d geom=%d plant=%d shadow=%d sky=%d %.3fs\n",p.x,p.y,s,found,leaves,night,sky,omp_get_wtime()-t);
        }
    }
}
