"""A swept lane, wet wheel tracks and drifted kerbs on three photographed roads.

The axes below are the unrounded knots of the graded street profiles. We cut
the underlying asphalt itself. No transparent shell or floating overlay is
required. The extra rows let standard glTF vertex colours carry the winter
pattern even on devices without our world-space shader.
"""
import numpy as np
import shapely as shp

# Name, limits, half-width, estimated baseline snow left by a first sweep.
SECTIONS=[('安亭大道',-110.,254.,4.10,.26),('树帜大道',-63.,216.,4.10,.125),
          ('隆基大道',-336.,88.,3.90,.12)]

def profile(name,x,xs,ys):
    if name=='隆基大道':xs,ys=xs[::-1],ys[::-1]
    return np.interp(x,xs,ys)

def centre(name,x):
    if name=='安亭大道':return np.interp(x,[-111.28,75.93,260.87],[-183.13,-177.70,-172.51])
    if name=='树帜大道':return np.interp(x,[-65.51,73.96,150.,217.28],[-56.49,-53.35,-51.5,-49.95])
    return 51.37+(x+336.28)*17.25/658.83

def bands(network):
    lanes=[]
    for name,lo,hi,w,_ in SECTIONS:
        axes=next(r for r in network if r['name'].startswith(name) and r['category']=='main')
        xs,ys=np.array(axes['points']).T
        xx=np.array([lo,*sorted(xs[(xs>lo)&(xs<hi)]),hi])
        yy=profile(name,xx,xs,ys)
        if abs(axes['width']/2-w)>.001 or np.max(abs(centre(name,xx)-yy))>.002:
            raise ValueError(f'Recalibrate {name} in winter_road.py and the two shaders')
        # The outer cut extends beyond the kerb so it does not create slivers.
        offsets=[0.,.62,1.18,1.94,2.70,3.10,w-.45,w+.45]
        for s in (-1,1):
            for i,j in zip(offsets,offsets[1:]):
                lanes.append(shp.Polygon([*zip(xx,yy+s*i),*zip(xx[::-1],yy[::-1]+s*j)]))
    return np.array(lanes)

def subdivide(parts,network):
    masks=bands(network)
    # Only split intersected terrain cells. Each part remains on its own
    # sloping plane. Sharing a boundary is fine, overlapping a surface is not.
    tree=shp.STRtree(parts)
    a,b=tree.query(masks,predicate='intersects')
    affected=np.unique(b)
    remainder=np.delete(parts,affected)
    inside=shp.get_parts(shp.intersection(masks[a],parts[b]))
    outside=shp.get_parts(shp.difference(parts[affected],shp.union_all(masks)))
    split=np.concatenate((inside,outside))
    split=split[(shp.get_type_id(split)==3)&(shp.area(split)>.000015)]
    delta=abs(shp.area(parts[affected]).sum()-shp.area(split).sum())
    if delta>.015:raise ValueError(f'Asphalt cuts lost {delta} square metres')
    return np.concatenate((remainder,split))

def cover(x,y,wear,noise,smooth):
    result=.084+.125*wear
    for name,lo,hi,w,base in SECTIONS:
        yy=centre(name,x)
        sel=(x>lo)&(x<hi)&(abs(y-yy)<w+.45)
        u=x[sel]
        d=y[sel]-yy[sel]
        v=abs(d+.20*(noise(u*.119,d*.76)-.5))
        tyres=1.-smooth(.05,.53,abs(abs(v-1.94)-.76))
        rough=noise(u*1.17,d*3.22)
        edge=smooth(w-1.25,w+.08,v+.37*(rough-.5))
        q=np.clip(base+.215*(wear[sel]-.35)+.23*(rough-.5)+.709*edge-.225*tyres,.028,.954)
        fade=smooth(0.,5.,np.minimum(u-lo,hi-u))*(1.-smooth(w+.04,w+.45,v))
        result[sel]+=fade*(q-result[sel])
    return result
