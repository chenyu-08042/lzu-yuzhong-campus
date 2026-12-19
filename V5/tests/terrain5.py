"""Numerical grade checks, independent of the render, with optional mesh tests.

Run python tests/terrain5.py or python tests/terrain5.py --mesh from V5.
An explicit --mesh file can contain a smaller grade-only assembly.
No assets are generated or replaced by this test.
"""
from pathlib import Path
import argparse
import json
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path[:0]=[str(ROOT/'model/sitebase'),str(ROOT/'model'),
              str(ROOT.parent/'Yuzhong-Campus-3D/model/src')]

import terrain5 as terrain
import streets
from shapely.geometry import LineString, Point
from crossings5 import road_profiles


def check_surface():
    grade,_,_,rills=terrain.design()
    xs,ys,h=grade.x,grade.y,grade.h
    assert np.isfinite(h).all() and np.all(np.diff(xs)>0.) and np.all(np.diff(ys)>0.)
    assert h.shape==(len(ys),len(xs))
    # Verify analytic barycentric interpolation on both halves of real
    # terrain cells, independent of the implementation of GroundSurface.
    rng=np.random.default_rng(5113)
    i=rng.integers(0,len(xs)-1,3200)
    j=rng.integers(0,len(ys)-1,3200)
    a,b,c=rng.dirichlet([1.,1.,1.],len(i)).T
    for dx,dy in [(1,0),(0,1)]:
        x=a*xs[i]+b*xs[i+dx]+c*xs[i+1]
        y=a*ys[j]+b*ys[j+dy]+c*ys[j+1]
        z=a*h[j,i]+b*h[j+dy,i+dx]+c*h[j+1,i+1]
        np.testing.assert_allclose(grade(x,y),z,rtol=0.,atol=1.e-9)
        np.testing.assert_allclose([terrain.z(u,v) for u,v in zip(x[:200],y[:200])],
                                   z[:200],rtol=0.,atol=1.e-9)
    # The western comparison window deliberately excludes newer buildings
    # and the deep eastern gullies on the far side of the plain.
    def crest(x,y,values):
        return float(np.max(values[np.ix_((y>-525.)&(y<540.),(x>-1370.)&(x<-810.))]))
    raw=crest(*terrain.observed())
    built=crest(xs,ys,h)
    assert abs(raw-built)<8. and np.max(np.abs(rills))<8.
    print(f'Grid {len(xs)} × {len(ys)}, west-window crest raw {raw:.1f} m / model {built:.1f} m')


def check_dsm_residuals():
    """Compare the final design with input samples, not survey accuracy."""
    import shapely
    from ground import border
    east,north,dem=terrain.observed()
    x,y=np.meshgrid(east,north)
    campus=(terrain.blendmask(x,y)==0.)&shapely.contains_xy(border,x,y)
    x,y=x[campus],y[campus]
    shapes=shapely.union_all([p.buffer(6.,quad_segs=3) for _,_,p in terrain.footprints()])
    shapely.prepare(shapes)
    buildings=shapely.contains_xy(shapes,x,y)
    difference=abs(terrain.z(x,y)-dem[campus])
    for label,mask in [('away from buildings',~buildings),('near buildings',buildings)]:
        median,upper=np.percentile(difference[mask],[50,90])
        print(f'DSM {label} n={mask.sum()}, absolute residual p50 {median:.2f} m / p90 {upper:.2f} m')
    # Catch datum shifts or accidental vertical exaggeration without
    # forcing the site to match high returns from buildings and trees.
    assert (~buildings).sum()>1000
    assert np.all(np.percentile(difference[~buildings],[50,90])<[1.2,3.5])


def check_benches():
    names={'东门','迎宾岛','群雕','至公楼','中心广场','下平台','昆仑堂阶前','北庭',
           '天山堂阶前','贺兰堂阶前','秦岭堂阶前','陇山堂阶前','闻欣堂',
           '游泳馆','紫芝苑','研究生公寓西一','研究生公寓西二','研究生公寓东一','研究生公寓东二',*[f'学{i}' for i in range(24,32)]}
    benches=terrain.SPORTS+[row for row in terrain.PADS if row[0] in names]
    assert {r[0] for r in benches}.issuperset(names)
    for name,a,b,c,d,level,_ in benches:
        x=np.linspace(a,c,51)[None,:]
        y=np.linspace(b,d,55)[:,None]
        error=np.max(np.abs(terrain.z(x,y)-level))
        assert error<1.e-7,(name,error)
    print(f'Level plots {len(benches)}, including {len(terrain.SPORTS)} sport/water surfaces')
    # Named stations are not a single straight line or a list of roof elevations.
    axes=[(730,-104),(687,-105),(610,-106),(348,-111),(270,-112),(165,-115),
          (75,-118),(-11.8,-119.37),(-96,-120),(-193,-119),(-429,-141),
          (-546,-133),(-619,-41),(-660,-49),(-797,-139)]
    levels=terrain.z(*np.array(axes).T)
    assert np.all(np.diff(levels)>0.) and 5.5<levels[8]-levels[1]<7.2
    print('Island to trailhead model levels (m)',np.round(levels,2).tolist())
    # Probe the two short ramps north of the small courts and the longer
    # east-side connection. The platform sits between two different grades.
    for start,end in [((428.,-375.6),(428.,-369.)),((453.6,-375.6),(453.6,-369.)),
                      ((457.6,-395.5),(466.4,-395.5))]:
        p=np.linspace(start,end,401)
        diff=np.diff(terrain.z(*p.T))
        peak=np.max(np.abs(diff))*len(diff)/np.linalg.norm(np.subtract(end,start))
        # Allow the small reverse fall for drainage on the adjoining walk.
        assert peak<1./12. and np.abs(diff).sum()-abs(diff.sum())<.03,(start,end,peak)


def check_roads():
    rows=streets.street_geometry()
    road_profiles(rows)
    grades=[]
    signed={}
    for r in rows:
        line=LineString(r['points'])
        s,p,d=terrain._sample(line,.5)
        h=terrain.z(*p.T)
        rise=100.*np.gradient(h,s)
        if r['name']=='图书馆南北侧':
            assert np.max(np.abs(rise))<5.5
        if r['category']!='main':continue
        w=r['width']
        offset=np.column_stack((-d[:,1],d[:,0]))*(w*.5)
        h0=terrain.z(*(p-offset).T)
        h1=terrain.z(*(p+offset).T)
        cross=(h1-h0)*100./w
        grades.append(np.column_stack((rise,cross)))
        if r['name'].startswith(('树帜','安亭','迪生','隆基')):
            profile=np.asarray(r['profile'])
            assert np.all(np.diff(profile[:,0])>0.)
            assert np.isfinite(profile).all()
            signed[r['name'][:2]]=profile[:,2]
            print(f"{r['name']}  {line.length:.1f} m   {h[0]:.2f} → {h[-1]:.2f} m   "
                  f"5 m grades {min(profile[:,2]):+.2f} to {max(profile[:,2]):+.2f} %, "
                  f"median absolute crossfall {np.median(abs(cross)):.2f} %")
    assert len(signed)==4
    assert signed['树帜'].min()<-1. and signed['树帜'].max()>1.
    assert signed['迪生'].min()<-.5 and signed['迪生'].max()>.5
    assert signed['安亭'].min()<-4. and signed['隆基'].max()>3.
    slopes=np.abs(np.concatenate(grades))
    stats=np.percentile(slopes,[50,95,100],axis=0)
    assert np.all(stats[2]<[7.,2.7]),stats
    assert np.all(stats[0]>[.5,.4]),stats
    print('Absolute grades p50 / p95 / peak (%)',np.round(stats[:,0],2).tolist())
    print('Absolute crossfall p50 / p95 / peak (%)',np.round(stats[:,1],2).tolist())


def check_trail():
    line=LineString(terrain.trail_points())
    assert line.is_simple and line.distance(Point(terrain.TRAIL_VIEW))<.05
    s,p,d=terrain._sample(line,.25)
    left=np.column_stack((-d[:,1],d[:,0]))
    h=terrain.z(*p.T)
    slope=np.gradient(h,s)
    cross=(terrain.z(*(p+left).T)-terrain.z(*(p-left).T))*.5
    assert 180.<h[-1]-h[0]<190.
    assert -.05<slope.min() and slope.max()<.30 and np.max(np.abs(cross))<.07
    for i in terrain.TRAIL_RESTS:
        center=line.interpolate(line.project(Point(*terrain.STOPS[i])))
        assert abs(terrain.z(center.x,center.y)-terrain.TRAIL_LEVELS[i])<.035
    print(f'Trail {line.length:.1f} m, rise {h[-1]-h[0]:.2f} m, '
          f'peak grade {100*slope.max():.2f} %, peak crossfall {100*np.max(np.abs(cross)):.2f} %')


def section(tri,start,end,n=320):
    """Intersect vertical rays with the highest face of selected ground layers."""
    p=np.linspace(start,end,n)
    low,high=p.min(0),p.max(0)
    q=tri[np.all((tri[:,:,:2].max(1)>low-.01)&(tri[:,:,:2].min(1)<high+.01),axis=1)]
    e,f=q[:,1]-q[:,0],q[:,2]-q[:,0]
    det=e[:,0]*f[:,1]-e[:,1]*f[:,0]
    keep=np.abs(det)>1.e-9
    q,e,f,det=[v[keep] for v in (q,e,f,det)]
    x,y=(p[:,None,:]-q[None,:,0,:2]).transpose(2,0,1)
    a=(x*f[:,1]-y*f[:,0])/det
    b=(y*e[:,0]-x*e[:,1])/det
    hit=(a>=-1.e-7)&(b>=-1.e-7)&(a+b<=1.0000001)
    top=np.where(hit,q[None,:,0,2]+a*e[:,2]+b*f[:,2],-np.inf).max(1)
    assert np.isfinite(top).all(),(start,end,'missing surface')
    assert np.min(top-terrain.z(*p.T)+terrain.SOIL_DROP)>-.005,(start,end,'buried')
    return top


def check_dropped_kerbs(filename,tri):
    """Probe both sides of every marked crossing, including the kerb seam."""
    from crossings5 import align
    network=filename.with_name('road_network.json')
    if not network.is_file():return
    rows=json.loads(network.read_text(encoding='utf8'))['segments']
    mains=[(LineString(r['points']),r['width']) for r in rows if r['category']=='main']
    crossings=align(mains,streets.at,rows)
    lower=tri[:,:,:2].min(1)
    upper=tri[:,:,:2].max(1)
    distance=np.linspace(.08,1.08,43)
    worst=0.
    for _,width,_,x,y,angle in crossings:
        normal=np.array([-np.sin(angle),np.cos(angle)])
        for sign in (-1,1):
            p=[x,y]+sign*normal[None,:]*(distance[:,None]+width*.5)
            nearby=np.all((upper>p.min(0)-.02)&(lower<p.max(0)+.02),axis=1)
            h=section(tri[nearby],p[0],p[-1],len(p))-terrain.z(*p.T)
            error=np.max(np.abs(h-(.004+.110*distance/1.55)))
            assert error<.004,(x,y,sign,error)
            worst=max(worst,error)
    print(f'Dropped kerbs {2*len(crossings)}, peak deviation {1000*worst:.2f} mm')


def check_hill_assembly(labels,groups,vertices,faces,mats,colors):
    """Check neighbouring hill faces and physical space along the footpath."""
    import shapely
    def named(prefix):
        return next(i for i,label in enumerate(labels) if label.startswith(prefix))
    trail=LineString(terrain.trail_points())
    ground=np.flatnonzero(groups==named('00 ·'))
    x,y=vertices[faces[ground],:2].mean(axis=1).T
    near=(x<-880.)&(x>-1360.)&(abs(y)<130.)
    corridor=trail.buffer(24.)
    shapely.prepare(corridor)
    in_strip=shapely.contains_xy(corridor,x[near],y[near])
    ids=ground[near][in_strip]
    # Compare only true neighbours sharing a full mesh edge. The metric
    # is the Euclidean distance of the three stored 8-bit colour channels.
    assert np.all(mats[ids]==23),'unexpected surface material at trail'
    f=faces[ids].astype(np.int64)
    a,b=f.ravel(),np.roll(f,-1,axis=1).ravel()
    key=np.minimum(a,b)*len(vertices)+np.maximum(a,b)
    order=np.argsort(key)
    shared=np.diff(key[order])==0
    i,j=order[:-1][shared]//3,order[1:][shared]//3
    rgb=colors[ids].astype(float)
    delta=np.linalg.norm(rgb[i]-rgb[j],axis=1)
    assert len(delta)>1000 and np.percentile(delta,95)<4.,'hill colour discontinuities'
    print(f'Ridge {len(delta)} shared edges, colour distance p95 {np.percentile(delta,95):.2f}')
    # Timber water bars at grade are walkable. The higher rails, slabs
    # and stones should remain outside the whole 2.30 m walking strip.
    ids=np.flatnonzero(groups==named('00c ·'))
    tri=vertices[faces[ids]]
    height=tri[:,:,2]-terrain.z(tri[:,:,0],tri[:,:,1])
    raised=np.isin(mats[ids],(7,13,18))&(height.max(axis=1)>.18)
    free=shapely.distance(shapely.polygons(tri[raised,:,:2]),trail).min()
    assert free>1.15,('obstruction',free)
    seats=tri[mats[ids]==18]
    centres=seats[:,:,:2].mean(axis=1)
    for k in terrain.TRAIL_RESTS:
        p=trail.interpolate(trail.project(Point(*terrain.STOPS[k])))
        near=np.linalg.norm(centres-[p.x,p.y],axis=1)<2.42
        level=terrain.z(p.x,p.y)-terrain.SOIL_DROP+.182
        seat=seats[near,:,2]-level
        # A level stone seat between 43 and 46 cm above its landing.
        assert np.any((np.ptp(seat,axis=1)<.001)&(abs(seat.mean(axis=1)-.445)<.015)),k
    print(f'Ridge {len(terrain.TRAIL_RESTS)} seats, raised features at least {free:.2f} m from centre')


def check_assembly(filename):
    with np.load(filename,allow_pickle=False) as src:
        labels,groups,vertices,faces,mats=[src[n] for n in ('labels','groups','vertices','faces','materials')]
        if any(n.startswith('00c ·') for n in labels):
            check_hill_assembly(labels,groups,vertices,faces,mats,src['colors'])
    def triangles(prefix,materials=()):
        ids=[i for i,label in enumerate(labels) if label.startswith(prefix)]
        assert len(ids)==1,(prefix,ids)
        use=groups==ids[0]
        if materials:use&=np.isin(mats,materials)
        return vertices[faces[use]].astype(float)
    file=filename.with_name('surface.npz')
    if file.exists():
        grade=terrain.design()[0]
        with np.load(file,allow_pickle=False) as src:
            for key,expected in [('xs',grade.x),('ys',grade.y),('z',grade.h-terrain.SOIL_DROP)]:
                np.testing.assert_allclose(src[key],expected,rtol=0.,atol=.00015,err_msg=key)
    layers=[]
    for prefix in ('01 ·','01a ·','01b ·'):
        tri=triangles(prefix)
        p=tri.mean(axis=1)
        offsets=tri[:,:,2]-terrain.z(tri[:,:,0],tri[:,:,1])
        departure=(p[:,2]-terrain.z(*p[:,:2].T))-offsets.mean(1)
        error=np.max(np.abs(departure))
        assert error<.0025,(prefix,error)
        if prefix=='01 ·':
            assert np.max(np.abs(offsets))<.00015
            normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
            assert normal[:,2].min()>-.00015
        print(f'{prefix} centroid departure {error*1000:.2f} mm over {len(tri)} faces')
        layers.append(tri)
    check_dropped_kerbs(filename,np.concatenate(layers[1:]))
    # Follow the same material distinction as the walking rasterizer.
    # A high stair or ramp must register as paving, never as a solid wall.
    layers.extend(triangles(prefix,(6,15)) for prefix in ('02 ·','52 ·'))
    flights=[
            ('中心广场',(74.3,-73.),(74.5,-91.),24),
            ('中心广场侧段',(71.5,-73.),(71.75,-91.),24),
            ('东操',(628.,69.),(628.,85.),16),
            ('西操',(-391.4,358.),(-385.8,358.),8),
            ('南操',(249.,-371.44),(249.,-374.38),5),
            ('人文北翼',(187.12,-397.25),(189.46,-397.25),8),
            ('紫芝苑下段',(357.,-369.),(357.,-374.28),7)]
    # Permit partial terrain-only assemblies. The last five risers are
    # constructed together with the dining hall in the complete model.
    if any(n.startswith('24f ·') for n in labels):
        layers.append(triangles('24f ·',(6,15)))
        flights.append(('紫芝苑上段',(357.,-374.28),(357.,-376.85),5))
    tri=np.concatenate(layers)
    for name,start,end,n in flights:
        step=np.abs(np.diff(section(tri,start,end)))
        actual=int(np.sum(step>.090))
        assert actual==n and step.max()<.170,(name,actual,step.max())
        print(f'{name} {actual} risers, max step including nosing {step.max()*100:.1f} cm')
    for name,start,end in [
            ('东操缓坡',(577.8,76.),(619.1,76.)),
            ('紫芝苑下坡段',(347.8,-368.3),(330.8,-368.3)),
            ('紫芝苑平台',(330.8,-368.3),(330.8,-376.8)),
            ('紫芝苑上坡段',(330.8,-376.8),(347.8,-376.8)),
            ('紫芝苑门前平台',(347.8,-376.8),(357.,-376.85))]:
        h=section(tri,start,end)
        peak=np.max(np.abs(np.diff(h)))*(len(h)-1)/np.linalg.norm(np.subtract(start,end))
        assert peak<.074,(name,peak)
        print(f'{name} peak {100*peak:.2f} %')
    for name,start,end in [
            ('东区田径场',(619.1,90.),(619.1,92.)),
            ('西区田径场',(-397.22,358.),(-396.53,358.)),
            ('南部运动场',(249.,-374.86),(249.,-375.22))]:
        track=triangles('03 · '+name,(9,))
        approach=np.concatenate((layers[1],track))
        contact=section(approach,start,end,128)
        assert np.max(np.abs(np.diff(contact)))<.025,(name,'abrupt edge')
        print(f'{name} walk meets its perimeter')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--mesh',nargs='?',type=Path,const=ROOT/'work/campus.npz')
    options=parser.parse_args()
    check_surface()
    check_dsm_residuals()
    check_benches()
    check_roads()
    check_trail()
    if options.mesh:check_assembly(options.mesh)
