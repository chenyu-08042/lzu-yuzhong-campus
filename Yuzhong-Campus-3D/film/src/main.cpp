#include "daylight.hpp"
istream& operator>>(istream&is,V&v){return is>>v.x>>v.y>>v.z;}
int main(int argc,char**argv){
 if(argc!=7){cerr<<"survey mesh.vtx w h msaa shadow_size cameras.txt\n";return 2;}
 int w=stoi(argv[2]),h=stoi(argv[3]),count=stoi(argv[4]),sd=stoi(argv[5]);
 if(w<=0||h<=0||w>8192||h>8192||sd>8192||sd<32||!(count==1||count==4||count==8))throw runtime_error("Unsupported screen or samples");
 int nth=getenv("R_THREADS")?max(1,atoi(getenv("R_THREADS"))):4;
 omp_set_num_threads(nth);
 Mesh m;m.load(argv[1]);Daylight renderer(m,w,h,count);
 ifstream cameras(argv[6]); if(!cameras)throw runtime_error("No camera list");
 unique_ptr<Sunmap> sh;
 string out,subtitle,prev;
 V eye,at,center,prior;
 float angle,tilt,extent,last=0,exposure,fog,alpha;
 int t=0;double t0=omp_get_wtime();
 while(cameras>>out>>eye>>at>>angle>>tilt>>center>>extent>>exposure>>fog>>alpha>>subtitle){
    Cam cam(eye,at,w,h,angle,tilt);
    if(last!=extent||len(prior-center)>.0001f||!sh){
       sh.reset();
       sh=make_unique<Sunmap>(m,center,extent,sd);
       prior=center;last=extent;
    }
    if(prev!=subtitle){renderer.loadCaption(subtitle);prev=subtitle;}
    double before=omp_get_wtime();
    renderer.render(cam,*sh,exposure,fog,alpha);
    FILE*fp=out=="-"?stdout:fopen(out.c_str(),"wb");
    if(!fp)throw runtime_error("Output path does not exist: "+out);
    if(fp!=stdout)fprintf(fp,"P6\n%d %d\n255\n",w,h);
    auto&buf=renderer.frame;if(fwrite(buf.data(),1,buf.size(),fp)!=buf.size())return 4;
    if(fp!=stdout)fclose(fp);
    ++t;double now=omp_get_wtime();
    if(out!="-"||t==1||t%15==0)fprintf(stderr,"V3 %s | %d frames | %d triangles | %.3fs render, %.1fs total, %.2f fps\n",out.c_str(),t,int(renderer.draw.tris.size()),now-before,now-t0,t/(now-t0));
 }
 if(!t||!cameras.eof())throw runtime_error("Camera list is invalid.");
 return 0;
}
