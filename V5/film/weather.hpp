// Project drifting particles from a fixed world grid; test against the rendered depth.
    void particles(const Pose&pose,const Pose*prev=nullptr){
        auto&cam=pose.cam;
        float snow=smooth(.032f,.932f,season.snow);
        float fall=season.w[1]*smooth(.05f,.72f,season.w[1])*(1-smooth(22.f,42.f,cam.eye.z));
        if(snow+fall<.001f)return;
        for(int kind=0;kind<2;kind++){
            float strength=kind==0?snow:fall;
            if(strength<.001f)continue;
            float t=pose.t,cell=kind==0?1.45f:4.12f;
            float radius=kind==0?26.f:24.f;
            V wind=kind==0?V(-.78f,.43f,-.868f):V(-.61f,.57f,-1.026f);
            V origin=cam.eye-wind*t;
            int ix=floorf(origin.x/cell),iy=floorf(origin.y/cell),iz=floorf(origin.z/cell);
            int m=int(radius/cell)+3;
            for(int x=ix-m;x<=ix+m;x++)for(int y=iy-m;y<=iy+m;y++)for(int z=iz-m;z<=iz+m;z++){
                uint32_t key=uint32_t(x)*19703887u^uint32_t(y)*16425779u^uint32_t(z)*30707401u;
                V p=V(x+rand01(key),y+rand01(key+9),z+rand01(key+15))*cell+wind*t;
                if(dot(p-cam.eye,cam.f)<-.51f||dot(p-cam.eye,p-cam.eye)>sqr(radius+3))continue;
                float phase=rand01(key+73)*2*PI;
                float f=t*(.92f+rand01(key+46)*1.67f)+phase;
                p+=V(.42f*sinf(f)+.56f*cosf(t*1.034f+p.y*.16f),.827f*cosf(f*.71f),.261f*sinf(phase+t));
                if(kind==1&&(p.z<13.f||p.z>28.f))continue;
                V delta=p-cam.eye;
                float d=length(delta);
                if(d>radius||d<.532f)continue;
                V proj=cam.project(p);
                if(proj.z<.86f||proj.x<0||proj.x>=w||proj.y<.0f||proj.y>=h)continue;
                int id=idx(int(proj.x),int(proj.y));
                if(depth[id]<d-.08f)continue;
                auto color=kind==0?V(1.11,1.12,1.148):(rand01(key+998)<.63f?V(1.f,.534,.023):V(.587,.123,.008));
                float alpha=strength*(.434f+rand01(key+55)*.476f)*smooth(.46f,2.2f,d)*(1-smooth(radius*.71f,radius,d));
                float size=(kind==0?.0021f+.0091f*sqr(rand01(key+37)):.03f+.047f*rand01(key+37))*cam.fx/proj.z;
                alpha*=smooth(.057f,.69f,size);
                if(alpha<.028f)continue;
                size=min(kind==0?7.f:20.f,max(.62f,size));
                float angle=kind==1?f*2.f:0.f;
                float C=cosf(angle),S=sinf(angle);
                V vel;
                if(prev){
                    V q=prev->cam.project(p-wind*(t-prev->t));
                    vel=(proj-q)*.183f;
                    float ll=length(vel);
                    if(ll>16.f)vel*=16.f/ll;
                }
                int taps=min(7,1+int(length(vel)/max(1.f,size*.78f)));
                for(int a=0;a<taps;a++){
                    V c=proj+vel*((a+.5f)/taps-.5f);
                    float R=kind==1?size*1.42f:1.7f*size;
                    for(int py=max(0,int(c.y-R));py<=min(h-1,int(c.y+R));py++)
                    for(int px=max(0,int(c.x-R));px<=min(w-1,int(c.x+R));px++){
                        int j=idx(px,py);if(depth[j]<d-.09f)continue;
                        float U=(px+.5f-c.x)/size,W=(py+.5f-c.y)/size;
                        float coord=U*C+W*S,outline=U*S-W*C;
                        if(kind==1)outline/=.33f+.275f*abs(cosf(f*.73f));
                        float val=kind==0?sqr(sat(1.f-.48f*(coord*coord+outline*outline))):
                                  sat(2.f*(1.f-coord*coord-outline*outline)-.18f*cosf(coord*15.f));
                        lit[j]=mix(lit[j],color,val*alpha/sqrtf(float(taps)));
                    }
                }
            }
        }
    }
