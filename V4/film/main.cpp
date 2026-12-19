#include "shading.hpp"
#include <sstream>
struct Pose {
    string out;
    V eye,target;
    float hfov=78,roll=0,season=0,t=0;
    Camera cam;
};
struct Frame {
    int w,h,n;
    vector<V> raw,pos,nrm,lit;
    vector<float> depth;
    vector<RGB> result;
    Frame(int width,int height):w(width),h(height),n(w*h),raw(n),pos(n),nrm(n),lit(n),depth(n),result(n){}
    int idx(int x,int y)const{return x+w*y;}
    int near(int x,int y)const{return idx(max(0,min(w-1,x)),max(0,min(h-1,y)));}
    void sample(Shading& sh,const Pose& pose,int spp,int quality){
        const Camera& cam=pose.cam;
        sh.time=pose.t;sh.quality=quality;
        uint32_t frame=scramble(int(pose.t*239.999f));
        #pragma omp parallel for schedule(dynamic,2)
        for(int j=0;j<h;j++)for(int i=0;i<w;i++){
            int id=idx(i,j);
            uint32_t key=uint32_t(id)*24+frame;
            V sum(0);
            float dx=rand01(key+45454189u),dy=rand01(key+74155329u);
            int stride=spp==4?3:spp==8?3:spp==6?5:spp==12?5:spp==3?2:spp==16?7:1;
            float best=10;
            for(int s=0;s<spp;s++){
                float u=.5f,v=.5f;
                if(spp>1){
                    if(spp==4){
                        static constexpr float qx[]={.375,.875,.125,.625},qy[]={.125,.375,.625,.875};
                        int index=(s+(int(dx*4)))&3;
                        u=(dy<.5f?1.f-qx[index]:qx[index])+.229f*(rand01(key+s*19+22222)-.5f);
                        v=qy[index]+.229f*(rand01(key+s*19+99991)-.5f);
                    }else if(spp==6){
                        static constexpr int rooks[6]={2,5,0,3,1,4};
                        u=(s+.5f+.88f*(rand01(key+17*s+183711)-.5f))/6.f;
                        v=(rooks[s]+.5f+.88f*(rand01(key+17*s+934721)-.5f))/6.f;
                        if(dx<.5f)u=1-u;
                        if(dy<.5f)v=1-v;
                        if(frac(dx*2)<.5f)swap(u,v);
                    }else if(stride>1){
                        u=(s+rand01(key+s*17+129767))/spp;
                        v=((s*stride+int(dy*spp))%spp+rand01(key+s*33+896271))/spp;
                        if(dx<.5f)u=1-u;
                    }else{
                        u=frac(dx+s*.75487766625f);v=frac(dy+s*.569840291f);
                    }
                }
                float d;V normal;
                sum+=sh.pixel(cam,i+u,j+v,d,normal,key+s,s,spp);
                float r=sqr(u-.5f)+sqr(v-.5f);
                if(r<best){
                    best=r;depth[id]=d;pos[id]=cam.eye+cam.dir(i+u,j+v)*d;nrm[id]=normal;
                }
            }
            raw[id]=sum*(1.f/spp);
        }
    }
    void occlude(const Camera& cam,int q){
        // World units, two spatial scales. Reject cross-silhouette samples.
        #pragma omp parallel for schedule(dynamic,4)
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){
            int i=idx(x,y);
            V c=raw[i];float d=depth[i];V p=pos[i],n=nrm[i];
            if(q>0&&d<540.f){
                float px=d/cam.fx;
                float radius=min(72.f,max(6.f,4.1f/px));
                float dist=min(8.7f,max(1.f,radius*px*1.66f));
                float phi=h2(x,y)*2.f*PI,dx=cosf(phi),dy=sinf(phi);
                float ao=0.f;
                int count=q>1?16:9;
                for(int k=0;k<count;k++){
                    float r=1.26f+radius*sqr((k+.31f)/count);
                    int ix=int(x+.5f+dx*r),iy=int(y+.5f+dy*r);
                    float t=dx*(-.737369f)-dy*.675490f;
                    dy=dy*(-.737369f)+dx*.675490f;dx=t;
                    if(ix<0||iy<0||ix>=w||iy>=h)continue;
                    V b=pos[idx(ix,iy)]-p;
                    float len=length(b);
                    float v=max(0.f,(dot(n,b)-.011f-.032f*px)/max(.017f,len)-.081f);
                    ao+=v*sqr(sat(1-len/dist));
                }
                float lum=luma(c);
                c*=1.f-min(.41f,(q>=3?1.38f:2.18f)*ao/count)*(.985f-.45f*smooth(.119f,.76f,lum))*(1-smooth(177.f,515.f,d));
            }
            lit[i]=c;
        }
    }
    World*worldRef=nullptr;
    #include "post.hpp"
    #include "weather.hpp"
    inline RGB grade(V c,float nx,float ny,float grain){
        c=high(c,V(0.f));
        float v=1.016f-.099f*sqr(sat((nx*nx+ny*ny)*.57f));
        c*=v;
        float y=luma(c);
        c=mix(V(y),c,1.056f);
        auto gamma=[](float x){
            x=max(.0f,x-.0021f);
            if(x>.59f)x=.59f+.426f*(1.f-expf(-(x-.59f)*2.38f));
            return sqrtf(x);
        };
        c=V(gamma(c.x),gamma(c.y),gamma(c.z));
        c=c*1.025f-V(.016f,.011f,.005f)+V(.005,.005,.006);
        c=c*255.f+V(grain);
        c=clampv(c,V(0),V(255.99f));
        return RGB{(uint8_t)c.x,(uint8_t)c.y,(uint8_t)c.z};
    }
    void finish(const Pose& pose,const Pose*prev,int quality,int spp,bool saveHistory){
        if(quality>=3)ambient(pose.cam,spp>5?2:1,scramble(int(pose.t*238.9f)+62));
        if(prev&&quality>=2)temporal(prev->cam);
        if(saveHistory&&quality>=2){
            history=lit;historyDepth=depth;
        }else{history.clear();historyDepth.clear();}
        if(prev&&quality>=2)shutter(pose.cam,prev->cam);
        if(quality>=1)glow();
        if(quality>=1)particles(pose,prev);
        
        #pragma omp parallel for
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){
            int i=idx(x,y);
            V a=lit[i];
            if(quality>=2&&x>1&&x<w-2&&y>1&&y<h-2){
                V k=(lit[i-1]+lit[i+1]+lit[i-w]+lit[i+w])*.25f;
                a+=clampv((a-k)*.137f,V(-.025f),V(.028f));
            }
            result[i]=grade(a,(2*x-w)/float(w),(2*y-h)/float(h),rand01(i));
        }
    }
    void save(const string& path){
        auto fp=path=="-"?stdout:fopen(path.c_str(),"wb");
        if(!fp)throw runtime_error("Cannot open output "+path);
        if(fp!=stdout)fprintf(fp,"P6\n%d %d\n255\n",w,h);
        if(fwrite(result.data(),sizeof(RGB),n,fp)!=size_t(n))throw runtime_error("Short write");
        if(fp!=stdout)fclose(fp);
    }
};
int main(int argc,char**argv){
    if(argc<6){
        cerr<<"Usage: render world.bin width height samples poses.txt [quality=2] [threads=4]\n";
        return 1;
    }
    int w=atoi(argv[2]),h=atoi(argv[3]),spp=atoi(argv[4]);
    int quality=argc>6?atoi(argv[6]):2;
    int jobs=argc>7?atoi(argv[7]):4;
    omp_set_num_threads(jobs);
    Frame f(w,h);
    World world;world.load(argv[1],jobs);
    Shading sh(world);f.worldRef=&world;
    vector<Pose> poses;
    string line;ifstream fp(argv[5]);
    while(getline(fp,line)){
        if(line.empty()||line[0]=='#')continue;
        istringstream is(line);
        Pose pose;
        if(!(is>>pose.out>>pose.eye>>pose.target>>pose.hfov>>pose.roll>>pose.season>>pose.t))throw runtime_error("Bad camera: "+line);
        pose.cam=Camera(w,h,pose.eye,pose.target,pose.hfov,pose.roll);
        poses.push_back(pose);
    }
    if(poses.empty())throw runtime_error("No cameras");
    double start=omp_get_wtime();
    for(int k=0;k<int(poses.size());k++){
        auto& p=poses[k];season.set(p.season);world.changeSeason();
        double t=omp_get_wtime();
        f.sample(sh,p,spp,quality);double rays=omp_get_wtime()-t;
        f.occlude(p.cam,quality);
        bool previous=k>0&&p.t-poses[k-1].t<.061f&&p.t>poses[k-1].t;
        bool next=k+1<int(poses.size())&&poses[k+1].t-p.t<.061f&&poses[k+1].t>p.t;
        f.finish(p,previous?&poses[k-1]:nullptr,quality,spp,next);
        f.save(p.out);
        fprintf(stderr,"%d/%zu %s t=%.3f season=%.3f %.3fs + %.3fs total %.1fs\n",k+1,poses.size(),p.out.c_str(),p.t,p.season,rays,omp_get_wtime()-t-rays,omp_get_wtime()-start);
    }
}
