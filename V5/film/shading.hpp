#pragma once
#include "base.hpp"
#include "winter_road.hpp"
// Coordinate-space materials so growth and weather stay locked to the geometry under fast camera motion.
inline float seam(float t,float w,float dx){
    return (1-smooth(w*.33f-dx,w+dx,fabsf(frac(t+.5f)-.5f)))*min(1.f,w*1.8f/max(.0001f,dx));
}
inline float bricks(float x,float y,float freq,float aspect,float gap,float px,bool stagger=false){
    y*=freq;x*=freq/aspect;
    if(stagger)x+=.5f*(int(floorf(y))&1);
    float d=px*freq;
    float r=noise(floorf(x)*.9721f,floorf(y)*.9325f);
    float line=max(seam(x,gap/aspect,d/aspect),seam(y,gap,d));
    return 1.f+(r-.5f)*.107f*(1-smooth(.4f,1.9f,d))-.185f*line;
}
inline float dirt(V p,float px) {
    float x=p.x+p.z*.377f,y=p.y-.916f*p.z;
    float h=1.f+.13f*(noise(x*.66,y*.66)-.5f)+.09f*(noise(x*3.4,y*3.4)-.5f);
    if(px<.18f)h+=(noise(x*13.71f,y*13.71f)-.5f)*.115f*(1-smooth(.02f,.18f,px));
    return h;
}
inline V clouds(V dir,float t,bool small=false){
    auto& ss=season;
    float h=sat(dir.z);
    float k=1.f/(.197f+h);
    float x=dir.x*k*1.064f+t*.0045f,y=dir.y*k*1.357f-t*.0027f;
    float l=dot(dir,ss.sun);
    float intensity=max(.0f,l);
    V sky=mix(ss.horizon,ss.zenith,1-expf(-h*4.8f));
    sky+=V(.33f,.29f,.22f)*pow5(intensity)*(.22f+.61f*h);
    if(dir.z<.001f)return sky;
    float swirl=.56f*(noise(x*2.f,y*2.f)-.5f);
    float n=fbm(x*1.755f+4.83f,y*1.755f-.781f+swirl,small?3:6);
    float upper=fbm(.61f*x-1.123f*y,.873f*y+1.467f*x,small?2:4);
    float cloud=smooth(.52f-.083f*ss.snow,.691f,n+.072f*(upper-.494f))*smooth(.042f,.203f,h);
    float wisps=smooth(.436f,.766f,upper)*.251f*(.62f+h*.43f);
    float scatter=sqr(intensity);
    sky=mix(sky,V(.962f,.954f,.947f),wisps);
    V Vc=mix(V(1.057f,.959f,.897f),V(.656f,.744f,.81f),sat((n-.52f)*2.54f));
    Vc+=V(.56,.51,.42)*(.22f+.64f*scatter);
    sky=mix(sky,Vc,cloud*.958f);
    V starcolor=mix(V(1,.882,.635),V(1,.966,.899),ss.snow);
    sky+=starcolor*(.346f*scatter*scatter+min(3.f,.0042f/(1.00043f-l)));
    if(l>.99973f)sky+=starcolor*(smooth(.99973f,.999978f,l)*3.76f);
    return sky;
}
struct Finish{
    V base;
    float smoothness=0.f,emission=0.f,trans=0.f,ao=1.f,ambient=1.f;
    int kind;
};
struct Shading {
    World& world;
    int quality=1;
    float time=0;
    explicit Shading(World&w):world(w){}
    Finish material(const RTCHit& hit,V p,V& n,float pix,float dist)const {
        const Mesh&mesh=world.get(hit);
        auto tint=mesh.col[hit.primID];
        int m=tint.m;
        V c=tint.col();
        if(m==WOOD||m==TERRAIN||m==RIDGE||m==BRONZE)n=mesh.normal(hit,n,m);
        auto& s=season;
        Finish mat;mat.kind=m;
        if(m>=WOOD){
            const Instance&it=plant[hit.instID[0]-1];
            n=it.normal(n);
            int gen=int(it.t);
            float h=sat((p.z-it.p.z)/it.s.z);
            auto pal=[&](int season){return it.color[season].col();};
            if(m==WOOD){
                float bark=1.f;
                if(pix<.15f)bark=.89f+.18f*noise(62.f*p.x+12.f*p.z,54.f*p.y-5.f*p.z)+.153f*(noise(18.f*p.x,27.f*p.y)-.57f);
                c=c*bark;
                mat.ao=.79f+.21f*smooth(.0f,.135f,h);
                if(s.snow>0)c=mix(c,V(.899f,.921f,.942f),s.snow*smooth(.376f,.91f,n.z));
            }else{
                V pcol=s.blend(pal(0),pal(1),pal(2),pal(3));
                float tex=m==CORE?1.f:mesh.sample(hit.primID,hit.u,hit.v).color*(1/216.f);
                float bright=c.x*tex;
                mat.ao=.688f+.312f*h;
                mat.trans=.47f;
                if(m==FINE) {
                    pcol=V(.327,.264,.214);mat.trans=.11f;mat.ao=.92f;
                    pcol=mix(pcol,V(.568,.594,.597),s.snow*.35f);
                }else if(m==FALL){
                    pcol=pal(1);mat.trans=.05f;mat.ao=.77f;
                }else if(m==SWARD){
                    mat.trans=.379f;mat.ao=.695f+.314f*h;bright*=.78f+.35f*h;n=V(0,0,1);
                }else if(m==HERB){
                    pcol=V(.33,.475,.171);mat.trans=.55f;
                }else if(m==FLOWER||m==SPRING){
                    if(m==SPRING)pcol=V(1.f,.83f,.794f);
                    mat.ao=.97f;mat.trans=.647f;bright*=1.121f;
                }else if(m==NEEDLE||m==HEDGE||m==CORE){
                    float ice=s.snow*(m==CORE?.78f:smooth(.38f,.969f,.26f*h+.37f*tex+.157f*n.z+.238f*noise(p.x*3.f,p.y*3.f+.91f*p.z)));
                    if(m==HEDGE ||m==CORE)ice*=smooth(.36f,.91f,h);
                    // The clipped evergreen ring projects above the snow around the seal.
                    if((m==HEDGE || m==CORE) && fabsf(p.x-730.f)<11.f && fabsf(p.y+104.f)<11.f)ice*=.31f;
                    pcol=mix(pcol,V(.966f,.98f,1.f),ice);
                    if(m==CORE)bright=mix(bright,.868f,ice);
                    mat.trans=m==CORE?.054f:.367f;
                }
                if(m!=FINE&&m!=FALL&&m!=FLOWER){
                    // The broad distribution approximates the orientation of many different leaflets.
                    auto rad=unit((p-it.p)/it.s-V(0.f,0.f,m==HEDGE?.32f:.544f));
                    n=unit(n*.48f+rad*.57f+V(.0,.0,.647));
                }
                c=pcol*bright;
            }
            mat.base=lin(c);
            return mat;
        }
        n=unit(n);
        float nz=n.z;
        float up=smooth(.46f,.86f,nz);
        float d=s.snow*up;
        float x=p.x,y=p.y;
        if(m==TERRAIN || m==TURF){
            float a=fbm(x*.078f,y*.085f,4);
            float b=noise(x*.331f,y*.36f);
            float u=fbm(x*1.41f,y*1.41f,3);
            float stripes=.5f-.5f*cosf((x*.937f-y*.04f)+a*.274f);
            float g=1.f+.177f*(a-.49f)+.128f*(b-.5f)+.172f*(u-.5f)+.039f*(stripes-.5f);
            if(pix<.169f){
                float speck=noise(x*14.1f+.45f*y,y*21.3f);
                g+=.277f*(speck-.5f)*(1.f-smooth(.013f,.139f,pix));
                if(pix<.06f)g+=.2f*(h2(int(floorf(129*x)),int(floorf(111*y)))-.5f)*(1-smooth(.0f,.052f,pix));
            }
            c=s.blend(c*V(.943,.961,.943),c*V(1.169,.96,1.02),V(.648,.521,.307),c*V(1.054,1.03,.966));
            c*=g;
            float depth=smooth(.074f,.89f,d+(a-.5f)*1.38f*d+(u-.5f)*.67f*d);
            if(d==0.f)depth=0.f;
            // Snow in FIELD-21..23 breaks into tufts over the dry lawn.
            // Filter small ice clumps as the camera rises. Their position is
            // defined in metres, so the texture stays fixed during a fly-by.
            if(d>0.f){
                float grain=0.f;
                if(pix<.25f)
                    grain=(noise(7.19f*x+.72f*y,8.42f*y)-.5f)*(1.f-smooth(.037f,.25f,pix));
                float tufts=.33f*(a-.5f)+.17f*(b-.5f)+.405f*(u-.46f)+grain*.427f;
                float drift=smooth(-.167f,.108f,tufts+.092f);
                depth*=.207f+.748f*drift;
            }
            c=mix(c,V(.911,.939,.971)*(.938f+.126f*b+.085f*(u-.5f)),depth);
            mat.smoothness=.018f;
        }else if(m==RIDGE ||m==ROCK){
            float f=fbm((x+.35f*y)*.063f,y*.081f+p.z*.043f);
            float strata=noise(p.z*.54f,x*.088f+y*.087f);
            float v=noise(x*.783f,y*1.08f+p.z*.414f);
            if(m==RIDGE){
                float a=smooth(.23f,.76f,.35f+f*.67f-.51f*(c.x-c.y)*6.2f+.27f*(v-.47f));
                V spring=mix(c*V(.94f,.987f,.98f),V(.373,.547,.252),a*.78f);
                V summer=mix(c*V(.93f,.99f,.97f),V(.234,.378,.182),a*.68f);
                c=s.blend(summer,c,V(.49,.413,.366),spring);
                c*=.718f+f*.374f+.181f*strata+.21f*(v-.52f);
                float cov=s.snow*smooth(.14f,.793f,nz*.827f+.92f*(f-.57f)+.741f*(v-.527f)+.426f*(strata-.556f));
                c=mix(c,V(.916,.931,.962)*(.911f+.177f*v),cov);
            }else{
                float core=noise(38.75f*x-6.913f*y,18.1f*y+43.931f*p.z);
                c*=.885f+.136f*v+.159f*(f-.42f)+.21f*(core-.47f);
                c=mix(c,V(.89,.91,.93),.81f*s.snow*up);
            }
        }else if(m==GLASS||m==WATER){
            mat.smoothness=m==GLASS?.627f:.807f;
            if(m==WATER){
                n=unit(n+V(.068f*(noise(x*3.f,y*2.f)-.5f),.058f*(noise(x*.46f,y*4.56f)-.5f),0));
                c=mix(c,V(.63,.824,.861),s.snow);
            }else{
                c*=.841f-.046f*s.snow;
                float u0=y*n.x-x*n.y;
                float venetian=noise(floorf(u0*.479f)*1.3333f,floorf((p.z+.71f)*.2839f)*1.06f);
                c*=.88f+.249f*venetian;
                if(pix<.087f&&fabsf(n.z)<.15f){
                    float curtain=abs(cosf(u0*18.341f))*.069f;
                    c*=1.f+curtain*smooth(.48f,.79f,venetian);
                }
                if(c.y>c.x*1.275f)c=c*V(.821,1.04,1.08);
                mat.ao=.836f;
                if(nz>.63f)c=mix(c,V(.86,.918,.978),d*.71f);
            }
        }else if(m==BRONZE){
            float patina=fbm(x*8.53f+p.z*3.1f,y*8.76f-p.z*2.88f);
            c=mix(c,V(.212,.334,.295),smooth(.456f,.799f,patina)*.647f);
            c*=.90f+.18f*noise(38*x+y,44*y+p.z*31.f);
            mat.smoothness=.536f;
            c=mix(c,V(.838,.87,.917),s.snow*smooth(.63f,.99f,nz));
        }else if(m==LEAF||m==PLANTING){
            c*=.84f+.279f*noise(x*5.7f,y*6.8f+p.z*8.1f);
            if(m==LEAF){
                c=c*V(.87,.978,.94);
                c=mix(c,V(.881,.92,.963),s.snow*up*.87f);
            }else {c*=.86f; mat.ao=.825f;}
        }else if(m==LIGHT||m==SCREEN){
            mat.emission=m==LIGHT?.89f:.32f;
        }else if(m==TYPE){
            if(c.x>.9f&&c.y<.56f)mat.emission=.62f;
            mat.smoothness=.128f;
        }else if(m==METAL||m==FLAG){
            mat.smoothness=m==METAL?.195f:.018f;
            if(d>.03f)c=mix(c,V(.873,.906,.953),d*.808f);
        }else{
            float finish=1.f;
            if(m==ROAD||m==SPORT){
                float wear=noise(x*.139f+.025f*y,y*.26f);
                if(m==ROAD && c.x<.52f){
                    c=c*V(.897,.889,.88);mat.smoothness=.033f+.19f*d;
                    finish*=.931f+.135f*wear;
                    if(pix<.12f)finish+=.274f*(noise(x*53.f,y*65.f)-.5f)*(1-smooth(.012f,.097f,pix));
                    if(d>0.f){
                        d*=sweptAsphalt(x,y,wear,noise,smooth);
                        if(pix<.115f){
                            float fine=noise(x*6.34f+.57f*y,y*18.3f);
                            d*=1.f+.355f*(fine-.5f)*(1.f-smooth(.007f,.115f,pix));
                        }
                    }
                }else if(m==SPORT){
                    // Only the blue courts east of Wenxin have been swept.
                    const bool swept=x>-103.f&&x<-77.f&&y>77.f&&y<127.f;
                    d*=swept?.045f+.115f*wear:.71f;
                }else d*=.38f;
            }else if(m==PATH){
                float p1=.70711f*(x+y),p2=.70711f*(x-y);
                if(c.x>.76f){
                    finish=bricks(x-.024f*y,y+.024f*x,1.65f,1.352f,.012f,pix);
                    c=c*V(.974,.979,.983);
                }else finish=bricks(p1,p2,3.2f,1.019f,.021f,pix);
                if(d>0.f){
                    float slush=noise(x*.46f,y*.46f);
                    float marks=noise(2.77f*x+.39f*y,3.06f*y);
                    if(pix<.139f)marks+=(noise(15.2f*x,14.7f*y)-.5f)*.78f*(1.f-smooth(.018f,.139f,pix));
                    float patch=smooth(.295f,.736f,.59f*slush+.41f*marks);
                    // Less snow on walked stone. Keep the unswept concrete
                    // by the west net pale, including its expansion joints.
                    bool west=x>-176.f&&x<-145.f&&y>78.f&&y<132.f;
                    d*=west?.523f+.45f*patch:.115f+.738f*patch;
                    finish*=1.f-.118f*s.snow*(1.-patch);
                }
            }else if(m==BRICK ||m==CLAD ||m==MASON){
                float u=abs(nz)>.59f?x:n.y*x-n.x*y;
                float v=abs(nz)>.59f?y:p.z;
                if(m==BRICK){
                    finish=bricks(u,v,10.81f,2.883f,.059f,pix,true);
                    c*=1.025f;
                }else if(m==CLAD)finish=bricks(u,v,1.42f,1.49f,.017f,pix);
                else if(c.x>.62f)finish=bricks(u,v,1.34f,1.823f,.012f,pix);
                if(nz>.61f&&p.z<24)d*=.79f;
                else if(nz<.63f)d*=.16f;
            }else if(m==TILE){
                d*=.887f+.091f*noise(x*.221f,y*.151f);
                float u=(abs(n.x)>abs(n.y)?y:x);
                finish=.892f+.108f*cosf(u*24.f)+.089f*cosf(p.z*37.1f);
                finish=mix(finish,.969f,smooth(.083f,.264f,pix));
            }
            c*=finish*(.383f+.617f*dirt(p,pix));
            if(d>.001f)c=mix(c,V(.949,.951,.971)*(.936f+.085f*noise(x*.3f,y*.3f)),d);
        }
        mat.base=lin(c);return mat;
    }
    V specular(V p,V v,V n,int m,float d)const {
        V r=reflect(v,n);
        if(m==GLASS||m==WATER){
            RTCRayHit hit;
            if(quality>=1&&d<395.f&&world.trace(p+n*.009f,r,hit,580.f,.012f)){
                auto&h=hit.hit;V q=p+r*hit.ray.tfar;
                V nn{h.Ng_x,h.Ng_y,h.Ng_z};
                if(dot(nn,r)>0)nn=-nn;
                Finish a=material(h,q,nn,.079f,hit.ray.tfar);
                V lit=season.sky*(.69f+.253f*nn.z)+season.sunlight*(.72f*max(0.f,dot(nn,season.sun)));
                return a.base*lit*a.ao+season.horizon*(1-expf(-.00073f*hit.ray.tfar));
            }
            return r.z<-.06f?V(.134,.177,.114):clouds(r,time,true)*.821f;
        }
        return mix(season.ground,season.sky,.5f+.5f*r.z);
    }
    V pixel(const Camera&cam,float x,float y,float&depth,V&normal,uint32_t seed,int sampleNo,int samples)const {
        V v=cam.dir(x,y);RTCRayHit hit;
        if(!world.trace(cam.eye,v,hit)){
            depth=8300.f;normal=V(0);
            return clouds(v,time);
        }
        float dist=hit.ray.tfar;
        depth=dist;
        auto&h=hit.hit;
        V p=cam.eye+v*dist,n{h.Ng_x,h.Ng_y,h.Ng_z};
        if(h.instID[0]==RTC_INVALID_GEOMETRY_ID&&dot(n,v)>0)n=-n;
        if(h.instID[0]!=RTC_INVALID_GEOMETRY_ID && dot(plant[h.instID[0]-1].normal(n),v)>0)n=-n;
        auto a=material(h,p,n,dist/cam.fx,dist);normal=n;
        auto&s=season;
        V sun=s.sun;
        if(quality>1){
            float phi=rand01(seed-sampleNo)*2*PI+2.39996323f*sampleNo;
            float spread=sqrtf((sampleNo+rand01(seed+15651))/float(samples))*(.00475f+.0047f*s.snow);
            V ru=unit(cross(sun,V(0,0,1)));sun+=spread*(cosf(phi)*ru+sinf(phi)*cross(ru,sun));
        }
        float lam=dot(n,sun);
        float direct=max(0.f,lam);
        if(a.trans>0.f)direct=mix(direct,.619f+.245f*abs(lam),a.trans);
        float sunVisible=0.f;
        if(direct>.004f || a.smoothness>.23f){
            bool shadow=world.hidden(p+sun*.003f,sun,1320,.0061f);
            sunVisible=shadow?0.f:1.f;
        }
        float u=sat(.552f+.489f*n.z);
        V env=mix(s.ground,s.sky,u)*a.ao;
        V ambient=env;
        V lit=ambient+s.sunlight*(sunVisible*direct);
        V rgb=a.base*lit;
        if(a.trans>0){
            float back=pow5(max(.0f,dot(v,s.sun)));
            rgb+=a.base*V(.91f,.726f,.328f)*a.trans*(.27f+.79f*sunVisible)*(.35f+1.27f*back);
        }
        if(a.smoothness>.015f){
            float fresnel=pow5(1-sat(-dot(n,v)));
            if(a.kind==GLASS||a.kind==WATER){
                V mirror=specular(p,v,n,a.kind,dist);
                const float response=a.kind==GLASS?.218f-.034f*s.snow:.291f;
                rgb=rgb*.656f+mirror*V(.716f,.882f,1.01f)*(response+.548f*fresnel);
            }
            float l=sat(dot(reflect(v,n),sun));
            float exp=a.kind==GLASS?1143.f:a.kind==BRONZE?39.f:94.f;
            float spec=expf(-exp*(1-l));
            rgb+=s.sunlight*(a.smoothness*spec*sunVisible*(a.kind==BRONZE?.756f:1.47f));
            if(a.kind==BRONZE)rgb+=V(.86,.697,.456)*(.238f*fresnel+.026f*u);
        }
        rgb+=a.base*a.emission;
        float m=s.mist*dist*(1.f-.29f*sat((p.z-29.f)/325.f));
        float scatter=1-expf(-m*(.645f+.432f*smooth(176.f,1320.f,dist)));
        float fwd=pow5(sat(dot(v,s.sun)));
        V haze=mix(s.horizon*.863f,V(1.13,1.,.838),fwd*.54f);
        return mix(rgb,haze,scatter);
    }
};
