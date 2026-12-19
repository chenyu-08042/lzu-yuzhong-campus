"""Cuiying Shan. Preserve the Copernicus skyline, model the smaller erosion and planting bands."""
from common import *
import streets
from terrain5 import GroundSurface, design, smooth, grids, SOIL_DROP, STOPS, TRAIL_RESTS, trail_points


def terrain(m):
    m.group('00 · 萃英山与榆中盆地 / Copernicus')
    grade,west,erosion,rough=design()
    xs,ys=grade.x,grade.y
    X,Y=np.meshgrid(xs,ys)
    R=np.random.default_rng(417)
    H,W=X.shape
    Z=grade.h-SOIL_DROP
    m.ground_z=GroundSurface(xs,ys,Z)
    np.savez(WORK/'surface.npz',xs=xs,ys=ys,z=Z)
    V=np.stack([X,Y,Z],-1).reshape(-1,3)
    p=np.arange(H*W).reshape(H,W)[:-1,:-1].ravel()
    F=np.vstack((np.c_[p,p+1,p+W+1],np.c_[p+W+1,p+W,p]))
    x,y,h=V[F].mean(1).T
    def avg(a): return a.ravel()[F].mean(1)
    w=avg(west)
    slope=np.hypot(*np.gradient(Z,ys,xs))
    steep=avg(slope)
    strength=avg(erosion)
    # Composite masks for exposed loess, scrub, rows and mesa grassland.
    variation=(np.cos(x/53.+y/23.)+np.sin(y/31.-x/82)+.5*np.sin(x/16.+y/8.))/2
    patches=np.sin(.037*y+.01*x)+.7*np.sin(.019*x-.012*y)+.32*np.sin(.13*y-.032*x)
    vegetation=smooth(.72+.38*patches-.63*(steep-.36)+.21*np.cos(h*1.12)+.16*variation)
    green=np.stack([84+8*variation,103+10*variation,59+7*variation],1)
    pale=np.stack([180+14*variation,148+13*variation,106+14*variation],1)
    grass=np.stack([163+17*variation,151+8*variation,96+11*variation],1)
    distant=grass*(1-strength[:,None])+pale*strength[:,None]
    distant+=(green-distant)*(vegetation*(.38+.60*w))[:,None]
    distant*=np.clip(1+avg(rough)*.009+.023*R.standard_normal(len(x)),.83,1.16)[:,None]
    # The basin renderer stores a single colour on each terrain triangle.
    # Keep the broad soil/vegetation change smooth on the hill. Fine colour
    # and grain come from the position-based ridge material at render time.
    hill=smooth((-723.-x)/125.)*smooth((x+1550.)/150.)*smooth((840.-abs(y))/220.)
    broad_slope=avg(gaussian_filter(slope,5.))
    dry=smooth(.10+.71*broad_slope+.26*smooth((h-175.)/34.)+
               .14*np.sin(.013*y-.007*x)+.15*np.sin(.012*x+.006*y)+.08*np.cos(h*.041))
    warm=np.cos(.022*y+.006*x)+.6*np.sin(.019*x-.014*y)
    loess=np.column_stack((130.+32.*dry+4.*warm+12.*smooth((h-178.)/41.),
                           119.+16.*dry+3.*warm,74.+24.*dry+3.*warm))
    distant+=(loess-distant)*hill[:,None]
    for yc,hc in [(-145.,119.),(217.,130.)]:
        a=w*smooth(3.5*(1.-np.maximum(np.abs(y-yc)/80,np.abs(h-hc)/62)))
        distant+=a[:,None]*(np.array([157.,150.,96.])-distant)*.62
    t=smooth(np.maximum.reduce([(-540-x)/208,(x-723)/165,(y-443)/134,(-512-y)/130]))
    lawn=np.stack([108+variation*5,145+variation*5,64+variation*4],1)
    C=np.clip(lawn+(distant-lawn)*t[:,None],0,255)
    write_block(m,V,F,C,np.where(t>.35,RIDGE,TERRAIN))
    draw_letters(m)
    ridge_detail(m)


def draw_letters(m):
    # Read westwards from the teaching area. Work in a vertical projection but drape onto actual triangles.
    m.group('00a · 萃英山 / 兰大植被字')
    R=random.Random(113)
    bands=[
      [[(-22,35),(-14,22)],[(20,35),(12,22)],[(-36,12),(36,12)],[(-31,-7),(31,-7)],[(-43,-29),(43,-29)]],
      [[(-35,11),(35,11)],[(2,36),(1,14),(-2,0),(-12,-16),(-29,-27),(-38,-31)],
       [(1,11),(7,-3),(19,-18),(35,-31)]]]
    for k,(cy,cz,xmin) in enumerate([(-145.,119.,-1238.),(217.,130.,-1120.)]):
        area=unary_union([LineString(seg).buffer(5.48,quad_segs=3) for seg in bands[k]])
        bounds=np.arange(-56,57)
        scan=np.linspace(-775,xmin,260)
        hmap=m.ground_z(scan[None,:],cy+bounds[:,None])
        hmap=np.maximum.accumulate(gaussian_filter(hmap,[1.15,1.72]),axis=1)
        xs=gaussian_filter(np.array([np.interp(cz+bounds,row,scan) for row in hmap]),[2.5,1.6])
        def at(a,b):
            x=xs[round(a)+56,round(b)+56]
            return x,cy+a,m.ground_z(x,cy+a)
        for u in range(-50,50,2):
            for v in range(-40,42,2):
                if not area.intersects(rect(u+.68,v+.68,u+1.32,v+1.32)): continue
                top=[]
                for a,b in [(u,v),(u+2,v),(u+2,v+2),(u,v+2)]:
                    x,y,h=at(a,b); top.append((x+.81,y,h+1.19))
                m.quad(*top,R.choice(['163f26','173923','143928','1c3d22']),PLANTING)
                x,y,h=at(u+1,v+1)
                m.col(x+.45,y,h-1.15,R.uniform(1.7,2.2),R.uniform(3.1,4.22),
                      R.choice(['183d23','193b27','1d4b2d','163820']),6,.49,PLANTING,R.uniform(0,6))
                m.plants.append(['juniper',x+.15,y,h-.58,R.uniform(3.4,4.8),1.28,'字林'])


def ridge_detail(m):
    R=np.random.default_rng(31)
    # Quantised belts follow contours, with genuinely irregular gaps around the dry channels.
    X,Y=np.meshgrid(np.arange(-1348,-784,6.9),np.arange(-635,658,6.3))
    x=X.ravel()+R.uniform(-2.9,2.9,X.size); y=Y.ravel()+R.uniform(-2.4,2.4,X.size)
    h=m.ground_z(x,y)
    patch=np.sin(y*.042+x*.015)+.7*np.cos(x*.06-y*.016)+.46*np.sin(y*.1+x*.19)
    chance=smooth((patch+.52)*.56)*(.47+.32*np.cos(h*.88+y*.017))
    good=(h>50)&(R.random(len(h))<chance)&(h<233)
    for yc,zc in [(-145,119),(217,130)]:
        good&=~((np.abs(y-yc)<64)&(np.abs(h-zc)<53))
    trail=LineString(trail_points())
    rests=[trail.project(Point(*STOPS[k])) for k in TRAIL_RESTS]
    verge=unary_union([trail.buffer(2.25,quad_segs=3)] +
                      [trail.interpolate(s).buffer(3.44,quad_segs=5) for s in rests])
    good&=~shapely.contains_xy(verge,x,y)
    for xx,yy,zz in zip(x[good],y[good],h[good]):
        t='juniper' if R.random()<.56 else 'spruce'
        m.plants.append([t,xx,yy,zz-.53,R.uniform(3.4,7.2),R.uniform(1.1,1.75),'萃英山'])
    open_views(m.plants,m.ground_z)
    # Interpret the hillside path as a narrow, graded traverse with compact rest areas.
    m.group('00c · 萃英山 / 登高小径（走向推定）')
    from paving5 import pave
    # Both junctions are oblique. Extend across the whole mouth, then
    # trim against the north road and tuck the lower edge under the walk.
    v=np.array(trail.coords)
    def extend(a,b):
        return a+2.55*(a-b)/np.linalg.norm(a-b)
    extended=LineString(np.vstack([extend(v[0],v[1]),v,extend(v[-1],v[-2])]))
    shoulder=LineString(fields[232120952][2][3:]).buffer(
        5.45*.5,quad_segs=2,cap_style=2,join_style=2,mitre_limit=1.7)
    toe=Point(-807.,-138.7488)
    turn=toe.buffer(3.79,quad_segs=15)
    collar=toe.buffer(6.12,quad_segs=18)
    def strip(r):
        return extended.buffer(r,quad_segs=5,cap_style=2).difference(shoulder).difference(turn)
    outer,inner=strip(1.15),strip(.91)
    for p,level,colour,material in [(outer.difference(inner),-.026,'9e8160',SOIL),(inner,-.006,'b69872',ROCK)]:
        pave(m,p.difference(collar),level,colour,material,tol=.003)
        def apron(x,y):
            t=np.clip((6.12-np.hypot(x-toe.x,y-toe.y))/2.24,0.,1.)
            return level+(.111-level)*t
        pave(m,p.intersection(collar),apron,colour,material)
    # Occasional half-buried water bars follow steep stretches.
    for station in np.arange(8.,trail.length,6.30):
        u=trail.interpolate(station-1.)
        v=trail.interpolate(station+1.)
        if abs(z(u.x,u.y)-z(v.x,v.y))<.42:continue
        p=streets.at(trail,station,-.99)[:2]
        q=streets.at(trail,station,.99)[:2]
        m.path([p,q],.147,sl(.023),'82664d',TIMBER,.26)
    # Place the rail in the free sector of the bend. Both outgoing paths
    # remain open, including at the three hairpin turns.
    for s in rests:_overlook(m,trail,s)
    _exposed_edges(m,trail)
    _trail_rocks(m,trail)
    # Slender lattice towers visible along the skyline in the west track and Yushu views.
    m.group('00d · 萃英山 / 山脊桁架')
    for xx,yy,h in [(-1177,220,18),(-1109,438,15),(-954,603,16),(-1349,54,19),(-1221,-118,14)]:
        base=m.ground_z(xx,yy)
        def pt(t,a):
            r=1.85/(1.+3.5*t)
            return xx+r*cos(a),yy+r*sin(a),base+t*h
        for i in range(4):
            a=i*pi*.5
            for j in range(7):
                A=pt(j/7,a);B=pt((j+1)/7,a)
                m.beam(A,B,.076,'656460',4,METAL)
                m.beam(A,pt((j+1)/7,a+pi*.5),.049,'777872',4,METAL)
                m.beam(B,pt(j/7,a+pi*.5),.043,'898b84',4,METAL)
        for d in (.72,.84,.95):m.box(xx,yy,base+h*d,.19,4.96,.23,'757975',m=METAL)


def open_views(plants,ground):
    """Space the near conifers around a few sightlines towards the campus."""
    from scipy.spatial import cKDTree
    views=[(-1336.45,78.77,-.153,42.,.315),
           (-1328.,82.25,-.153,39.,.28),
           (-1262.61,-30.43,-.07,34.,.24),
           (-1115.04,-42.,-.066,29.,.24),
           (-1040.84,101.76,-.23,33.,.26)]
    trail=LineString(trail_points())
    road=LineString(fields[232120952][2][3:])
    avoid=trail.buffer(4.15).union(road.buffer(4.45))
    trees=[p for p in plants if p[-1]=='萃英山']
    if not trees:return
    space=cKDTree([p[1:3] for p in trees])
    def shade(x,y,h):
        for u,v,slope,run,span in views:
            d=x-u
            if not 1.<d<run or abs(y-v-slope*d)>d*span+2.15:continue
            if h>ground(u,v)+1.42-d*.133:return True
        return False
    moved=[]
    for entry in trees:
        _,x,y,b,h,_,_=entry
        if not shade(x,y,b+h):continue
        def candidates():
            for distance in (8.,12.,17.,22.,27.):
                for dy in (-distance,distance):
                    for dx in (0.,4.,-4.,8.,-8.):
                        u,v=x+dx,y+dy
                        a=ground(u,v)
                        if any(abs(v-yc)<64. and abs(a-zc)<53.
                               for yc,zc in [(-145.,119.),(217.,130.)]):continue
                        if shade(u,v,a+h-.53) or avoid.contains(Point(u,v)):continue
                        if space.query((u,v))[0]<4. or any(hypot(u-q,v-r)<4. for q,r in moved):continue
                        if abs(ground(u+1.,v)-ground(u-1.,v))>1.3:continue
                        yield u,v,a-.53
        result=next(candidates(),None)
        if result:
            entry[1:4]=result
            moved.append(result[:2])


def _log_rail(m,posts,shoes=False):
    """Peeled round timber with a lower rail and iron shoes."""
    previous=None
    for x,y,h in posts:
        m.col(x,y,h-.18,.084,1.205,'745339',6,.064,TIMBER)
        # The six-sided sawn end of the post is a four-triangle fan.
        m.c[-4:]=[colour('b28d63')]*4
        if shoes:m.col(x,y,h-.03,.092,.133,'574f43',5,.088,METAL)
        if previous is not None:
            u,v,b=previous
            for off,r,c,n in [(.925,.046,'8f6947',5),(.445,.031,'75553d',4)]:
                m.beam((x,y,h+off),(u,v,b+off),r,c,n,TIMBER)
        previous=x,y,h


def _slab_seat(m,x,y,h,angle):
    """A chamfered stone seat on two separate feet."""
    dx,dy=cos(angle),sin(angle)
    for sign in (-1.,1.):
        u,v=x+sign*.49*dx,y+sign*.49*dy
        m.box(u,v,h-.023,.319,.413,.088,'8b7c67',angle,ROCK)
        m.box(u,v,h+.065,.249,.357,.230,'a4957e',angle,ROCK)
    ring=[]
    for a,b in [(-.76,-.19),(-.7,-.25),(.7,-.25),(.76,-.19),
                (.76,.19),(.7,.25),(-.7,.25),(-.76,.19)]:
        ring.append((x+a*dx-b*dy,y+a*dy+b*dx))
    slab=Polygon(ring)
    m.extrude(slab,h+.295,.127,'ab9b87',ROCK)
    m.extrude(slab.buffer(-.015,join_style=2),h+.422,.027,'d1c4af',ROCK)


def _overlook(m,trail,s):
    x,y,_=streets.at(trail,s)
    top=m.ground_z(x,y)+.182
    m.col(x,y,top-.57,2.55,.57,'b69c79',18,m=PATH)
    def vertex(k,r):
        return x+r*cos(k*pi/9.),y+r*sin(k*pi/9.),top+.008
    for i in range(18):
        m.quad(vertex(i,2.31),vertex(i,2.55),vertex(i+1,2.55),vertex(i+1,2.31),
               ['b8ab95','bbab92','b6a893'][i%3],PATH)
    def toward(point):
        return atan2(point.y-y,point.x-x)
    start,end=sorted(toward(trail.interpolate(s+j)) for j in (-3.4,3.4))
    angle=.5*(start+end)+(pi if end-start<pi else 0.)
    span=min(1.08,max(end-start,2*pi-end+start)*.5-.61)
    # At the high lookout, turn the seat towards the valley opening.
    if s>1000. and y<0.:angle-=.28
    _log_rail(m,[(x+2.36*cos(a),y+2.36*sin(a),top) for a in np.linspace(angle-span,angle+span,6)],True)
    _slab_seat(m,x+1.79*cos(angle),y+1.79*sin(angle),top,angle+pi*.5)


def _exposed_edges(m,trail):
    # Plan distances from the trailhead in metres. Keep a railing at
    # the entry and cover the exposed edges of the downhill banks.
    # The descending side changes at successive returns.
    for lower,upper,side in [(7.,18.,1),(247.,262.,-1),(275.,293.,1),
                             (318.,334.,1),(508.,525.,1),(683.,718.,-1),
                             (761.,777.,1),(833.,851.,1),(962.,973.,1),
                             (1015.,1040.,1),(1052.,1082.,1),(1208.,1219.,-1)]:
        posts=[]
        for s in np.linspace(lower,upper,1+math.ceil((upper-lower)/2.11)):
            x,y,_=streets.at(trail,s,1.37*side)
            posts.append((x,y,m.ground_z(x,y)+.036))
        _log_rail(m,posts)


def _clear_ground(trail):
    # Leave the walking surface, turning areas and road junctions unobstructed.
    rests=[trail.interpolate(trail.project(Point(*STOPS[k]))) for k in TRAIL_RESTS]
    region=shapely.union_all([trail.buffer(1.49),Point(-807.,-138.7488).buffer(4.24),
                            LineString(fields[232120952][2][3:]).buffer(3.22),
                            *[p.buffer(2.87) for p in rests]])
    shapely.prepare(region)
    return rests,region


def _trail_rocks(m,trail):
    rests,region=_clear_ground(trail)
    rand=random.Random(7053)
    def stone(x,y,r):
        if region.contains(Point(x,y)):return
        b=m.ground_z(x,y)
        a=rand.uniform(0.,pi)
        h=rand.uniform(.51,1.12)*r
        base=[]
        upper=[]
        for i in range(6):
            t=a+i*pi/3.
            u=r*cos(t)*rand.uniform(.81,1.12)
            v=r*sin(t)*rand.uniform(.60,.94)
            base.append((x+u,y+v,min(b-r*.23,m.ground_z(x+u,y+v)-.12)))
            upper.append((x+.64*u,y+.69*v,b+h*rand.uniform(.55,.97)))
        col=rand.choice(['97846b','948371','b49c7f','887d6b','ab957d'])
        for i in range(6):
            j=(i+1)%6
            m.quad(base[i],base[j],upper[j],upper[i],col,ROCK)
        m.surface(upper+[(x+.12*r,y-.05*r,b+h)],[(i,(i+1)%6,6) for i in range(6)],col,ROCK)
    for center in rests:
        for _ in range(5):
            t=rand.uniform(0.,2*pi)
            d=rand.uniform(3.48,6.43)
            x,y=center.x+d*cos(t),center.y+d*sin(t)
            stone(x,y,rand.uniform(.16,.44))
            for k in range(2):
                stone(x+rand.uniform(-.66,.66),y+rand.uniform(-.59,.59),rand.uniform(.078,.24))
    for s in (5.,8.,120.,274.,510.,520.,702.,1035.,1072.,1216.,1230.):
        for side in (-1.,1.):
            for j in range(2):
                x,y,_=streets.at(trail,s+rand.uniform(-1.5,1.5),side*rand.uniform(1.7,2.3))
                stone(x,y,rand.uniform(.16,.39))


def trail_gardens(m):
    """Patches of short grass. Sward instances disappear with snow cover."""
    trail=LineString(trail_points())
    rests,region=_clear_ground(trail)
    R=random.Random(803)
    def patch(x,y,size,n):
        for _ in range(n):
            a=R.uniform(-pi,pi)
            d=size*sqrt(R.random())
            u,v=x+d*cos(a),y+d*sin(a)
            if region.contains(Point(u,v)):continue
            slope=hypot(m.ground_z(u+.25,v)-m.ground_z(u-.25,v),
                        m.ground_z(u,v+.25)-m.ground_z(u,v-.25))*2.
            if slope>.65:continue
            h=R.uniform(.123,.326)
            w=min(h*R.uniform(1.7,3.4),.78,h*.5/max(.1,slope))
            m.plants.append(['sward',u,v,m.ground_z(u,v)-.03-.31*w*slope,h,w/h,'山路草丛'])
    for p in rests:
        for i in range(13):
            a=i*.485+R.uniform(-.18,.18)
            r=R.uniform(3.2,6.9)
            patch(p.x+r*cos(a),p.y+r*sin(a),R.uniform(.75,1.5),R.randint(5,11))
    for s in [2.,6.,11.,19.,516.,521.,708.,712.,985.,1059.,1078.,1145.,1214.,1218.,1228.,1232.]:
        for side in (-1.,1.):
            x,y,_=streets.at(trail,s,side*R.uniform(1.93,3.78))
            patch(x,y,R.uniform(.75,1.85),13)
    # Break up the longer traverses with discontinuous clumps at the
    # edge of the track. Leave the intervening scree visible.
    for s in np.arange(37.,1190.,14.7):
        bank=1. if R.random()<.5 else -1.
        x,y,_=streets.at(trail,s+R.uniform(-3.,3.),bank*R.uniform(1.97,4.74))
        patch(x,y,R.uniform(.73,1.52),R.randint(5,12))
