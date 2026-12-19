// Included in Frame. All transport is scene-linear until the last call to grade().
    vector<float> reach,temp;
    vector<V> history;
    vector<float> historyDepth;
    void ambient(const Camera&cam,int samples,uint32_t frame){
        // Cosine-weighted short rays, then a depth and normal guided two-scale reconstruction.
        // The length is in metres. Broad vistas retain their natural aerial perspective.
        reach.resize(n);temp.resize(n);
        #pragma omp parallel for schedule(dynamic,4)
        for(int i=0;i<n;i++){
            float d=depth[i];
            if(d>440){reach[i]=0;continue;}
            V p=pos[i],N=nrm[i];
            V U=unit(cross(N,abs(N.y)>.94f?V(1,0,0):V(0,1,0))),W=cross(U,N);
            uint32_t key=frame+34929u+uint32_t(i)*863u;
            float ca=rand01(key)*2.f*PI;
            float amount=0;
            int count=d>136?1:samples;
            for(int j=0;j<count;j++){
                float z=sqrtf((j+rand01(key+j+37))/count);
                float r=sqrtf(1-z*z),a=ca+2.399963f*j;
                V dir=z*N+(cosf(a)*U+sinf(a)*W)*r;
                float maxd=1.62f+rand01(key+23+j)*8.91f;
                if(worldRef->hidden(p+.012f*N,dir,maxd,.011f))amount+=1.f;
            }
            reach[i]=amount*(1-smooth(200.f,440.f,d))/count;
        }
        for(int k:{1,3,5}){
            #pragma omp parallel for
            for(int y=0;y<h;y++)for(int x=0;x<w;x++){
                int i=idx(x,y);
                float d=depth[i];
                if(d>440){temp[i]=0;continue;}
                V N=nrm[i];float sum=reach[i]*1.45f,wgt=1.45f;
                float m=.043f+k*1.7f*d/cam.fx;
                for(int a=-k;a<=k;a+=k)for(int b=-k;b<=k;b+=k){
                    if(a==0&&b==0)continue;
                    int j=near(x+a,y+b);
                    float t=dot(nrm[j],N);
                    float weight=(a*b==0?1.f:.671f)*sqr(sat(.155f+.834f*t));
                    weight*=1.f/(1+sqr((d-depth[j])/(m*1.52f)));
                    sum+=weight*reach[j];wgt+=weight;
                }
                temp[i]=sum/wgt;
            }
            temp.swap(reach);
        }
        #pragma omp parallel for
        for(int i=0;i<n;i++){
            V c=lit[i];
            float ao=reach[i]*(.631f-.363f*smooth(.079f,.61f,luma(c)));
            lit[i]=c*(V(1.f)-V(.968f,1.026f,1.08f)*min(.57f,ao));
        }
    }
    static V interp(const vector<V>&buf,int i,int w,float u,float v){
        return mix(mix(buf[i],buf[i+1],u),mix(buf[i+w],buf[i+w+1],u),v);
    }
    void temporal(const Camera&prev){
        // Prior frame is sampled at a reprojected world point. Discard disoccluded samples.
        if(history.size()!=size_t(n))return;
        #pragma omp parallel for
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){
            int i=idx(x,y);
            V c=lit[i],proj=prev.project(pos[i]);
            float u=proj.x-.5f,v=proj.y-.5f;
            if(u<1||v<1||u>=w-2||v>=h-2||proj.z<.3f){raw[i]=c;continue;}
            int j=idx(int(u),int(v));
            float d=depth[i]<8100.f?length(pos[i]-prev.eye):8300.f;
            float margin=.09f+.013f*d;
            float mismatch=abs(historyDepth[near(int(proj.x),int(proj.y))]-d);
            if(mismatch>=margin*2.f){raw[i]=c;continue;}
            V old=interp(history,j,w,frac(u),frac(v));
            V a=lit[near(x-1,y)],b=lit[near(x+1,y)],d0=lit[near(x,y-1)],e=lit[near(x,y+1)];
            V lo=low(c,low(low(a,b),low(d0,e)))-V(.009f);
            V hi=high(c,high(high(a,b),high(d0,e)))+V(.009f);
            old=clampv(old,lo,hi);
            float delta=abs(luma(old-c))/(.126f+luma(c));
            float speed=sqr(x-u)+sqr(y-v);
            float blend=(.49f-.091f*smooth(72.f,920.f,speed))*(1-smooth(.37f,.82f,delta))*(1-smooth(margin*.42f,margin*2.f,mismatch));
            raw[i]=mix(c,old,blend);
        }
        raw.swap(lit);
    }
    void shutter(const Camera&cam,const Camera&prev,float factor=.147f){
        // Centred shutter, depth-gated gather. A gentle limit protects letterforms during rapid banks.
        #pragma omp parallel for
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){
            int i=idx(x,y);
            float d=depth[i];
            V point=cam.eye+cam.dir(x+.5f,y+.5f)*d;
            V before=prev.project(point);
            float u=(before.x-x-.5f)*factor,v=(before.y-y-.5f)*factor;
            float span=sqrtf(u*u+v*v);
            if(span<.64f){raw[i]=lit[i];continue;}
            if(span>13.3f){u*=13.3f/span;v*=13.3f/span;span=13.3f;}
            V sum=lit[i]*1.73f;
            float total=1.73f;
            int steps=min(7,int(1.5f+span*.84f));
            for(int j=1;j<=steps;++j){
                for(int sign:{1,-1}){
                    float t=sign*(j-.274f)/steps;
                    float a=x+u*t,b=y+v*t;
                    if(a<.0f||b<.0f||a>=w-1||b>=h-1)continue;
                    int k=idx(int(a),int(b));
                    float weight=(1-.29f*t*t)*(1-.88f*smooth(.099f,.68f,(d-depth[k])/d));
                    sum+=interp(lit,k,w,frac(a),frac(b))*weight;total+=weight;
                }
            }
            raw[i]=sum/total;
        }
        raw.swap(lit);
    }
    void glow(){
        // Small highlight diffusion and a very weak broad veil.
        const int scale=5;
        int W=(w+scale-1)/scale,H=(h+scale-1)/scale;
        vector<V> peak(W*H),mid(W*H),a(W*H);
        #pragma omp parallel for
        for(int j=0;j<H;j++)for(int i=0;i<W;i++){
            V sum;
            for(int y=j*scale;y<(j+1)*scale;y++)for(int x=i*scale;x<(i+1)*scale;x++){
                V c=lit[near(x,y)];
                float v=luma(c);
                sum+=c*smooth(.47f,1.61f,v);
            }
            peak[j*W+i]=sum/float(scale*scale);
        }
        for(int k:{1,3,6,11}){
            #pragma omp parallel for
            for(int y=0;y<H;y++)for(int x=0;x<W;x++){
                V total;
                for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){
                    int id=max(0,min(y+dy*k,H-1))*W+max(0,min(x+dx*k,W-1));
                    total+=peak[id]*((dy==0?2.f:1.f)*(dx==0?2.f:1.f));
                }
                a[x+y*W]=total*.0625f;
            }
            a.swap(peak);
            if(k==3)mid=peak;
        }
        #pragma omp parallel for
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){
            int i=idx(x,y);
            float a=max(0.f,min(float(W-1)-.01f,(x-2.f)/scale));
            float b=max(0.f,min(float(H-1)-.01f,(y-2.f)/scale));
            int j=int(a)+int(b)*W;
            V nearGlow=interp(mid,j,W,frac(a),frac(b)),farGlow=interp(peak,j,W,frac(a),frac(b));
            lit[i]=lit[i]*.988f+(nearGlow*.057f+farGlow*.024f)*(1.f-.54f*season.snow);
        }
    }

