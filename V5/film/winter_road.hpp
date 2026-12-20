#pragma once
// Absolute coordinates keep the weather still under a moving lens. These
// three grades match the transverse mesh rows cut by model/winter_road.py.
// Pass the corresponding smoothstep and world-space noise from each engine.
template<class Weather,class Curve> inline float sweptAsphalt(float x,float y,float wear,Weather weather,Curve soft){
    float asphalt=.084f+.125f*wear;
    float d=0.f, fromX=0.f, toX=0.f, halfW=4.10f, base=.12f;
    if(y>46.f&&y<68.f&&x> -336.f&&x<88.f){
        d=y-51.37f-(x+336.28f)*0.026182779f;fromX=-336.f;toX=88.f;halfW=3.90f;
    }
    else if(y> -190.f&&y< -166.f&&x> -110.f&&x<254.f){
        d=y+177.70f-(x-75.93f)*(x<75.93f?.02900486f:.02806315f);
        fromX=-110.f;toX=254.f;base=.26f;
    }else if(y> -62.f&&y< -44.f&&x> -63.f&&x<216.f){
        d=y-(x>150.f?(-51.50f+(x-150.f)*.02303805f):(-53.35f+(x-73.96f)*(x<73.96f?.0225138f:.02432930f)));
        fromX=-63.f;toX=216.f;base=.125f;
    }else return asphalt;
    if(__builtin_fabsf(d)>halfW+.45f)return asphalt;
    float v=__builtin_fabsf(d+.20f*(weather(x*.119f,d*.76f)-.5f));
    float tyres=1.f-soft(.05f,.53f,__builtin_fabsf(__builtin_fabsf(v-1.94f)-.76f));
    float rough=weather(x*1.17f,d*3.22f);
    float edge=soft(halfW-1.25f,halfW+.08f,v+.37f*(rough-.5f));
    float q=base+.215f*(wear-.35f)+.23f*(rough-.5f)+.709f*edge-.225f*tyres;
    float fade=soft(0.f,5.f,(x-fromX<toX-x?x-fromX:toX-x))*(1.f-soft(halfW+.04f,halfW+.45f,v));
    return asphalt+fade*((q<.028f?.028f:q>.954f?.954f:q)-asphalt);
}
