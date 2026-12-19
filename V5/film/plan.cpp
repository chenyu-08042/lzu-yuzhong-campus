// North-up, constant-scale horizontal cut from the very same world as the film.
// No perspective or relief exaggeration. Intersect faces BEFORE dropping verticals,
// otherwise an upright pier or a fence would be absent from the finished drawing.
#include "base.hpp"
namespace plan {
struct Frame {
    string id;
    int w,h;
    float west,north,density,cut;
    vector<Tint> paint;
    vector<float> z;
    vector<uint8_t> section;
    int locate(int i,int j)const{return i+w*j;}
    V project(V p)const{return V((p.x-west)*density-.5f,(north-p.y)*density-.5f,p.z);}
    static V palette(Tint t){
        V rgb=t.col()*255.f;
        // Stone reads warm against the cool vegetation. Retain line paint
        // and play surfaces, but reduce contrast around road markings.
        float val=.21f*rgb.x+.72f*rgb.y+.07f*rgb.z;
        switch(t.m){
          case TURF:case TERRAIN:case RIDGE:return mix(V(181,200,161),rgb,.20f);
          case PATH:return mix(V(241,232,211),rgb,.32f);
          case PLANTING:case LEAF:return mix(V(96,149,111),rgb,.60f);
          case ROAD:return val>148?mix(V(254,248,220),rgb,.26f):mix(V(174,186,181),rgb,.14f);
          case SPORT:return mix(V(227,228,201),rgb,.68f);
          case GLASS:case WATER:return V(133,183,184);
          case SOIL:return mix(V(161,143,112),rgb,.34f);
          case METAL:case BRONZE:return mix(V(75,97,96),rgb,.21f);
          case TYPE:case LIGHT:return V(251,247,228);
          default:return mix(V(232,221,196),rgb,.50f);
        }
    }
    void seam(V a,V b,V c,Tint t){
        V pt[3],v[3]={a,b,c};int n=0;
        for(int k=0;k<3;k++){
            V u=v[k],s=v[(k+1)%3];
            if((u.z<cut)!=(s.z<cut))pt[n++]=mix(u,s,(cut-u.z)/(s.z-u.z));
        }
        if(n!=2)return;
        V u=pt[0],s=pt[1];
        float r=max(1.12f,min(3.f,density*.041f));
        if(t.m==METAL||t.m==GLASS)r*=.74f;
        const int m=max(1,int(ceilf(length(s-u))));
        for(int j=0;j<=m;j++){
            V p=mix(u,s,float(j)/m);int dx=int(roundf(p.x)),dy=int(roundf(p.y)),rad=int(ceilf(r));
            for(int y=max(0,dy-rad);y<=min(h-1,dy+rad);y++)
              for(int x=max(0,dx-rad);x<=min(w-1,dx+rad);x++){
                float alpha=sat(r+.6f-sqrtf(sqr(x-p.x)+sqr(y-p.y)));
                auto& dst=section[locate(x,y)];
                dst=max(dst,uint8_t(alpha*255+.5f));
              }
        }
    }
    void fill(V a,V b,V c,Tint t){
        float low=min(a.z,min(b.z,c.z));
        if(low>cut)return;
        if(max(a.z,max(b.z,c.z))>cut)seam(a,b,c,t);
        int l=max(0,int(ceilf(min(a.x,min(b.x,c.x))))),r=min(w-1,int(floorf(max(a.x,max(b.x,c.x)))));
        int top=max(0,int(ceilf(min(a.y,min(b.y,c.y))))),bt=min(h-1,int(floorf(max(a.y,max(b.y,c.y)))));
        V d=b-a,e=c-a;
        float det=d.x*e.y-d.y*e.x;
        if(l>r||top>bt||fabsf(det)<1.e-6f)return;
        for(int y=top;y<=bt;y++)for(int x=l;x<=r;x++){
            float u=((x-a.x)*e.y-(y-a.y)*e.x)/det;
            float v=((y-a.y)*d.x-(x-a.x)*d.y)/det;
            if(u<-.000001f||v<-.000001f||u+v>1.000001f)continue;
            float height=a.z+d.z*u+e.z*v;
            int k=locate(x,y);
            if(height<=cut&&height>=z[k]){z[k]=height;paint[k]=t;}
        }
    }
    RGB resolve(int x,int y)const{
        int k=locate(x,y);
        float h0=z[k];V color=palette(paint[k]);
        auto delta=[&](int dx,int dy){
            int j=locate(clamp(x+dx,0,w-1),clamp(y+dy,0,h-1));
            return z[j]<-499.f?0.f:z[j]-h0;
        };
        if(h0< -499.f)return {218,224,204};
        // Stepped faces stay distinct from the ramp. One dark line follows
        // each riser and a narrow pale line catches its lit rim.
        const float px=delta(1,0),nx=delta(-1,0),py=delta(0,1),ny=delta(0,-1);
        float edge=max(max(px,nx),max(py,ny)),rim=-min(min(px,nx),min(py,ny));
        float light=1.f-.36f*ss((edge-.045f)*13.f)+.087f*ss((rim-.047f)*14.f);
        float ao=0,shade=0;
        for(float d:{.09f,.23f,.49f,1.06f,2.02f}){
            int radius=max(1,int(roundf(d*density)));
            const float x1=delta(-radius,0),x2=delta(radius,0);
            const float y1=delta(0,-radius),y2=delta(0,radius);
            ao+=sat((x1+x2)/(d+.10f))+sat((y1+y2)/(d+.10f));
            float sun=delta(-radius,-int(roundf(.71f*radius)));
            shade=max(shade,sat((sun-d*.91f)/(.13f+.16f*d)));
        }
        light*=1-.023f*ao-.15f*shade;
        color=mix(color*light,V(37,66,59),section[k]/255.f);
        auto channel=[](float c){return uint8_t(min(255.f,max(0.f,c+.5f)));};
        return {channel(color.x),channel(color.y),channel(color.z)};
    }
    void run(const Mesh& g){
        if(id.find_first_not_of("0123456789-abcdefghijklmnopqrstuvwxyz")!=string::npos||
          min(w,h)<10||max(w,h)>4800||!(density>0))throw runtime_error("Bad plan request");
        z.assign(w*h,-500.f);
        paint.resize(w*h);
        section.assign(w*h,0);
        float east=west+w/density,south=north-h/density;
        for(size_t j=0;j<g.f.size();j++){
            auto ix=g.f[j];V a=g.p[ix.a],b=g.p[ix.b],c=g.p[ix.c];
            if(max({a.x,b.x,c.x})<west||min({a.x,b.x,c.x})>east||
               max({a.y,b.y,c.y})<south||min({a.y,b.y,c.y})>north)continue;
            fill(project(a),project(b),project(c),g.col[j]);
        }
        vector<RGB> pixels(w*h);
        for(int y=0;y<h;y++)for(int x=0;x<w;x++)pixels[locate(x,y)]=resolve(x,y);
        ofstream out("work/plans/"+id+".ppm",ios::binary);
        out<<"P6\n"<<w<<" "<<h<<"\n255\n";
        out.write((char*)pixels.data(),3*pixels.size());out.close();
        if(!out)throw runtime_error("Error saving plan");
        ofstream mask("work/plans/"+id+".pgm",ios::binary);
        mask<<"P5\n"<<w<<" "<<h<<"\n255\n";
        for(int k=0;k<w*h;k++)mask.put(paint[k].m==TERRAIN||paint[k].m==TURF?255-section[k]:0);
        mask.close();
        if(!mask)throw runtime_error("Error saving footprint mask");
        cerr<<"Plan "<<id<<" "<<w<<" x "<<h<<" cut "<<cut<<" m\n";
    }
};
}
int main(){
    Mesh mesh;
    ifstream fp("work/world.bin",ios::binary);
    uint32_t header[4]={};fp.read((char*)header,sizeof(header));
    if(header[0]!=0x49525934)throw runtime_error("Missing or unsupported scene");
    mesh.load(fp,false);
    plan::Frame f;
    while(cin>>f.id>>f.w>>f.h>>f.west>>f.north>>f.density>>f.cut)f.run(mesh);
}
