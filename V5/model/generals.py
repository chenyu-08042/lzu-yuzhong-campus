"""将军院, eleven courtyard houses and their gardens.

Visual controls: LZU1909 clips 768079 (14.5–17.5 s) and 099746 (16–19 s)
supplied by the user. The two flights show the deep hipped roofs of the three
larger houses, the staggered centre row, the bend of the southern garden and
repeated hedges. Dimensions are estimated against OSM way 232121002.
"""
from functools import lru_cache
from common import *


MAIN='22 · 将军院 / small red roofs'
DETAIL='22a · 将军院 / 玻璃门廊、檐沟与庭院'
ANGLE=.031

# West, centre and east. The middle column sits several metres farther south
# than the adjacent houses. The southernmost pair flank the entrance garden.
COURT=(
    (94.1,196.1,0,False),(136.9,190.3,1,False),(179.0,196.6,2,False),
    (95.0,163.8,0,False),(138.0,156.4,1,False),(180.7,164.0,2,False),
    (95.8,129.6,0,False),(139.1,121.3,1,True), (181.6,129.8,2,False),
    (96.1,94.2,0,True),                       (182.7,95.0,2,True),
)


def reserved():
    return Polygon([(79.8,69.8),(200.1,72.3),(198.8,216.8),(78.3,214.2)])


def lane(y,east):
    return 161.76-.01545*(y-103.7) if east else 116.26-.03346*(y-102.26)


def paths():
    """Approaches shared by terrain, paving, the map and the garden.

    Build in plan only. Terrain construction queries this before z is available.
    """
    for x,y,side,deep in COURT:
        f=Face(None,x,y,0.,ANGLE)
        u=-2.84 if deep and side!=0 else 2.84 if deep else 0.
        front=f.xyz(u,7.24 if deep else 6.57)[:2]
        turn=f.xyz(u,11.55 if deep else 10.42)[:2]
        p=[front,turn]
        if y<100.:
            p+=([(109.8,83.25),(113.77,87.7),(121.35,91.9)] if side==0 else
                [(168.0,83.4),(163.4,88.49),(157.41,95.03)])
        else:
            a,b=turn
            t=b+(.63 if side==0 else -.63)
            p.append((lane(t,side==2),t))
        yield '将军院门前便道',2.24,p,1.21
        if side==1:
            h=turn[1]+.65
            yield '将军院横向步道',2.24,[turn,(lane(h,True),h)],.0
    for x,y in [(112.64,210.45),(160.07,213.1)]:
        yield '将军院北侧至网球场',2.8,[(x,y),(x,217.)],.0


# Footprints are specified in a local frame with v positive towards the south.
# The larger houses have a recessed centre and two projecting front hips.
# The other eight have a shallow transverse wing and a small rear projection.
SHEETS={
    True:((-10.94,-7.33,10.94,5.38),(-11.23,-.32,-4.16,7.41),
          (4.16,-.32,11.23,7.41)),
    False:((-11.46,-3.42,11.46,5.16),(-3.93,-7.14,3.69,.61),
           (-2.93,.49,2.93,6.39)),
}
SLOPE=.341
EAVE=3.77


def _facets(box):
    """Oriented triangles and trapezoids of one rectangular hip."""
    x,y,X,Y=box
    r=min(X-x,Y-y)*.5
    p=[(x,y),(X,y),(X,Y),(x,Y)]
    q=[(x+r,y+r),(X-r,y+r),(X-r,Y-r),(x+r,Y-r)]
    planes=[(0,1,-y),(-1,0,X),(0,-1,Y),(1,0,-x)]
    for j in range(4):
        i=(j+1)%4
        yield Polygon([p[j],p[i],q[i],q[j]]),np.asarray(planes[j])*SLOPE


def _above(pg,n):
    """Clip a planar face to the half-plane where its roof is higher."""
    a,b,h=n
    d=hypot(a,b)
    if d<1.e-9:return pg if h>0 else Polygon()
    v=np.array([a,b])/d
    t=np.array([-v[1],v[0]])*70.
    p=-v*h/d
    return pg.intersection(Polygon([p+t,p-t,p-t+70.*v,p+t+70.*v]))


@lru_cache(maxsize=2)
def roof_parts(deep):
    """Upper envelope of intersecting hips, with the concealed faces removed."""
    sheets=SHEETS[deep]
    footprint=unary_union([rect(*p) for p in sheets])
    faces=[v for box in sheets for v in _facets(box)]
    parts=[]
    for i,(pg,h) in enumerate(faces):
        for j,(other,k) in enumerate(faces):
            if i//4==j//4 or pg.is_empty or not pg.intersects(other):continue
            if np.linalg.norm(h-k)<1.e-8:
                if i>j:pg=pg.difference(other)
            else:pg=pg.difference(_above(other,k-h))
        for polygon in pts(shapely.set_precision(pg,.0001)):
            parts.append((polygon,h))
    # Each shared edge is built once. Horizontal ridge tiles are wider than
    # the diagonal hip caps. Valleys receive a darker recessed flashing.
    seams=[]
    for i,(pg,h) in enumerate(parts):
        for other,k in parts[i+1:]:
            if np.linalg.norm(h-k)<1.e-7:continue
            for line in shapely.get_parts(pg.boundary.intersection(other.boundary)):
                if line.geom_type!='LineString' or line.length<.11:continue
                p,q=list(line.coords)[0],list(line.coords)[-1]
                def pt(v):return (*v,EAVE+np.dot(h,(*v,1)))
                mid=(np.array(p)+q)*.5
                # Compare a point slightly within the first polygon to the
                # neighbouring roof plane to identify an internal valley.
                delta=(h-k)[:2]
                valley=pg.contains(Point(mid+delta*.032))
                seams.append((pt(p),pt(q),valley))
    return footprint,parts,seams


def transform(f,pg):
    return Polygon([f.xyz(u,v)[:2] for u,v in pg.exterior.coords])


def roof(f,deep,red):
    m=f.m
    plan,parts,seams=roof_parts(deep)
    edge=transform(f,plan)
    m.extrude(edge,f.z+EAVE-.259,.238,'ede6d6',CLAD)
    m.extrude(edge.buffer(.043,join_style=2),f.z+EAVE-.126,.123,'793c35',METAL)
    for pg,n in parts:
        p,t,_=tri(pg)
        v=[f.xyz(x,y,EAVE+np.dot(n,(x,y,1.))) for x,y in p]
        c=tone(red,1.00+.24*n[0]-.12*n[1])
        m.surface(v,t[:,::-1].tolist(),c,TILE)
    for p,q,valley in seams:
        size=.047 if valley else (.113 if abs(p[2]-q[2])<.01 else .083)
        f.beam(p,q,size,'803f38' if valley else tone(red,1.21),5,TILE)


def building(m,x,y,side,deep,k):
    m.group(MAIN)
    # Keep the threshold above the footpath, also on the most sloping plots.
    u=-2.84 if deep and side!=0 else 2.84 if deep else 0.
    f=Face(m,x,y,0.,ANGLE)
    step=f.xyz(u,8.79 if deep else 7.88)
    f.z=z(*step[:2])+.114+.456
    plan=roof_parts(deep)[0].buffer(-.49,join_style=2)
    if not deep:plan=plan.difference(rect(-1.45,4.09,1.45,6.41))
    body=transform(f,plan)
    wall=('e3dfcf','e3e0d6','d9dace','e1dcca')[k%4]
    m.extrude(body,f.z-1.76,1.979,'9c9481',CLAD)
    m.extrude(body.buffer(.09,join_style=2),f.z+.21,.19,'ccc3b0',CLAD)
    m.extrude(body,f.z+.39,EAVE-.61,wall,CLAD)
    roof(f,deep,('ac4334','ad4132','b34836','a5392f')[k%4])
    return f,body


def window(f,u,d,width,key,front=False):
    """White reveals, narrow meeting rails and the dark line of a transom."""
    z0=.77 if front else .95
    h=2.04 if front else 1.78
    glass=('4a646b','59757c','526e72','4c6673','516675')[key%5]
    f.plate(u,d+.034,z0-.085,width+.16,h+.16,'f2efe0',CLAD)
    f.plate(u,d+.047,z0,width,h,'594f45',TIMBER)
    f.plate(u,d+.058,z0+.067,width-.137,h-.13,glass,GLASS)
    if front:
        f.block(u,d+.122,z0-.132,width+.273,.257,.134,'dad5c3',CLAD,'ebe6d7')
        f.plate(u,d+.067,z0+h-.24,width-.12,.17,'354e53',GLASS)
        for s in (-1,1):
            if (key+s)%3:
                f.plate(u+s*width*.409,d+.072,z0+.087,width*.104,h-.36,'92a8a5',GLASS)
    f.plate(u,d+.082,z0+h*.713,width,.063,'ede8db',METAL)
    for s in (-1,1):f.plate(u+s*width*.237,d+.083,z0,.078,h,'e5e4d9',METAL)


def door(f,u,d):
    f.block(u,d+.058,-.021,2.17,.162,2.86,'725446',TIMBER)
    for s in (-1,1):
        f.plate(u+s*.489,d+.146,.18,.902,2.277,'3b555c',GLASS)
        f.plate(u+s*.489,d+.162,.32,.901,.27,'876449',TIMBER)
        f.plate(u+s*.164,d+.172,.96,.043,.52,'dbbc7d',METAL)
    f.plate(u,d+.152,2.55,1.95,.222,'677778',GLASS)
    f.block(u,d+.176,2.79,2.33,.316,.187,'d5ccb7',CLAD,'ebe6d8')
    f.block(u,d+.316,2.737,.536,.161,.109,'574b3b',METAL)
    f.plate(u,d+.405,2.76,.434,.059,'f3e3b5',LIGHT)


def porch(f,side,deep):
    m=f.m
    u=-2.84 if deep and side!=0 else 2.84 if deep else 0.
    front=7.07 if deep else 6.21
    back=4.89 if deep else 4.09
    left,right=(-4.64,4.64) if deep else (-1.45,1.45)
    f.block((left+right)/2,(front+back)/2,-.76,right-left,front-back+.045,.76,
            '938c7d',CLAD,'d6cabc')
    door(f,u,back)
    if deep:
        # Long sheltered terrace between the two projecting front rooms.
        window(f,-u*.483,back,4.26,side+3,True)
        f.block(0,5.97,3.036,9.314,2.791,.146,'dcd4bb',CLAD)
        for i in range(9):
            a=(i-4)*1.038
            f.m.quad(f.xyz(a-.519,7.45,3.224),f.xyz(a+.519,7.45,3.224),
                     f.xyz(a+.519,4.82,3.558),f.xyz(a-.519,4.82,3.558),
                     '758692' if i%2 else '81929a',METAL)
            if i:f.beam((a-.519,7.45,3.228),(a-.519,4.82,3.562),.024,'8797a0',4)
        f.block(0.,7.385,3.05,9.344,.129,.174,'766b5c',METAL)
        for u0 in (-4.637,4.637):
            f.m.quad(f.xyz(u0,7.42,3.106),f.xyz(u0,4.82,3.106),
                     f.xyz(u0,4.82,3.558),f.xyz(u0,7.42,3.228),'b4afa0',CLAD)
        for x in (-4.35,-1.52,1.52,4.35):
            f.block(x,6.72,-.013,.207,.218,3.12,'e8dfce',CLAD)
        start,end=(-1.36,4.42) if u<0 else (-4.42,1.36)
        c=(start+end)*.5
        f.block(c,6.92,.682,end-start,.092,.086,'7a5942',TIMBER)
        for t in np.linspace(start,end,12):f.block(t,6.91,.0,.089,.091,.69,'915f48',TIMBER)
    else:
        # Small covered threshold and narrow sidelights.
        for s in (-1,1):
            f.plate(s*1.897,5.936,.784,.54,1.78,'546b6e',GLASS)
            f.plate(s*1.897,5.948,1.9,.54,.063,'e9e2cf',METAL)
            f.block(s*1.293,6.03,-.073,.192,.193,3.46,'efebde',CLAD)
        f.block(0,5.963,3.007,3.19,1.284,.178,'e4d9c9',CLAD,'b6b7ae')
        m.col(*f.xyz(0,6.179,3.15),.86,.129,'f5f0dd',12,m=CLAD)
    # Top surface of the third tread is level with the terrace.
    for i in range(3):
        d=front+.17+i*.357
        f.block(u,d,-.85,2.849,.36,.85-i*.152,'a49988',CLAD,'d3cbba')
        f.plate(u,d+.185,-.152*i-.045,2.848,.041,'e9dfca',CLAD)


def details(f,side,deep,k):
    m=f.m
    m.group(DETAIL)
    for s in (-1,1):
        if deep:
            window(f,s*7.64,6.92,3.35,k+s,True)
        else:
            window(f,s*4.72,4.67,2.41,k+s,True)
            window(f,s*8.53,4.67,2.53,k+2*s,True)
        end=Face(m,*f.xyz(s*(10.45 if deep else 10.97),0),f.a+s*pi*.5)
        if deep:
            window(end,s*3.46,0.,2.27,k+s)
            window(end,-s*3.77,.29,2.17,k-s)
        else:
            window(end,-s*.05,0.,2.62,k+s)
        back=Face(m,f.x,f.y,f.z,f.a+pi)
        for x in (4.94,8.66):
            window(back,s*x,6.84 if deep else 2.93,2.02,k+int(x)+s)
        window(back,s*1.69,6.84 if deep else 6.65,1.82,k+2*s)
        # Downpipes follow the plaster return. Front hooks reach the gutter.
        u=s*(10.58 if deep else 10.83)
        d=7.02 if deep else 4.77
        f.beam((u,d,-.37),(u,d,3.19),.079,'d2d3c4',6)
        f.beam((u,d,3.19),(u,d+.34,3.63),.083,'babdb2',6)
    porch(f,side,deep)
    # Paired vertical flues punctuate the ridge, as in both flight sequences.
    x=-6.1 if deep else 1.22
    for i in range(2):
        u=x+i*.91
        h=5.27+i*.659
        f.block(u,-5.55,3.49,.58,.683,h-3.49,'d7b699',CLAD)
        f.block(u,-5.55,h,.716,.806,.153,'f3eade',CLAD,'9d8a73')
        m.col(*f.xyz(u,-5.55,h+.11),.147,.217,'988877',6,m=METAL)
        m.col(*f.xyz(u,-5.55,h+.318),.203,.084,'d9d4c5',6,.125,METAL)


def forecourt(m):
    """Parking recess, stone screen and low lamps, clear of the two lanes."""
    from paving5 import pave
    from outskirts import District
    from outskirts_street import car
    site=District(m)
    m.group(DETAIL)
    # Keep the front steps open while blocking the side of each terrace.
    for x,y,side,deep in COURT:
        f=Face(m,x,y,0.,ANGLE)
        if deep:
            site.keep(f,1.53 if side else -1.53,6.92,5.82,.23)
            for s in (-1,1):site.keep(f,s*4.35,6.72,.22,.24)
        else:
            for s in (-1,1):site.keep(f,s*1.293,6.03,.21,.21)
    pad=rect(107.62,89.66,117.0,98.51).difference(
        m.road_mask.buffer(.178).union(m.walk_mask))
    pave(m,pad,.114,'b9ad9d',PATH)
    m.walk_mask=m.walk_mask.union(pad)
    for i,c in enumerate(('c1c9c8','e4e1da','bbc2bd')):
        car(site,112.69-i*.75,91.31+i*2.71,-.047,c,walk=True)
    for i in range(4):
        y=89.93+i*2.71
        m.path([(108.,y),(113.84-i*.6,y)],.103,sl(.133),'f1e6c8',PATH,1.14)
    f=Face(m,140.54,95.47,z(140.54,95.47),-.083)
    f.block(0.,0.,-.391,6.42,.94,.626,'5c605c',CLAD,'bfc0ae')
    f.block(0.,0.,.22,6.12,.471,1.318,'938e7f',CLAD,'d4caba')
    f.plate(0.,.254,.317,5.55,1.027,'cbc8b9',CLAD)
    for s in (-1,1):
        f.block(3.08*s,0.,.123,.34,.704,1.58,'73716e',CLAD,'c9c1af')
        f.plate(2.66*s,.275,.44,.035,.779,'958368',BRONZE)
    site.keep(f,0,0,6.5,.96)
    for east in (False,True):
        s=1. if east else -1.
        for y in (104.8,133.,166.2,198.9):
            x=lane(y,east)+s*4.77
            f=Face(m,x,y,z(x,y),-.5*pi*s+.021)
            m.col(x,y,f.z-.21,.099,5.87,'346360',7,.067,METAL)
            m.col(x,y,f.z-.16,.159,.78,'285651',7,.121,METAL)
            f.beam((0.,0.,4.98),(0.,.83,5.83),.052,'2e625c')
            f.beam((0.,.83,5.83),(0.,1.44,5.71),.051,'2e625c')
            m.col(*f.xyz(0.,1.42,5.558),.23,.209,'2c564e',8,.071,METAL)
            m.col(*f.xyz(0.,1.42,5.375),.139,.199,'f4e4b9',8,.192,LIGHT)
            site.keep(f,0,0,.28,.28)
    return site.objects


def hedge_core(m,x,y,h,blocks):
    """Clipped evergreen outline under the branch instances, visible in winter."""
    # A shallow bevel lets the individual crowns remain legible in a long row.
    outline=np.array([(-.94,-1.94),(.94,-1.94),(1.47,-1.39),(1.47,1.39),
                      (.94,1.94),(-.94,1.94),(-1.47,1.39),(-1.47,-1.39)])
    outline=outline@np.array([[cos(ANGLE),sin(ANGLE)],[-sin(ANGLE),cos(ANGLE)]])
    if blocks.intersects(Polygon(outline+[x,y])):return
    b=m.ground_z(x,y)
    def ring(u,a):
        return [(x+i*u,y+j*u,b+h*a) for i,j in outline]
    A,B,C=ring(.81,.063),ring(1.,.711),ring(.892,.849)
    for i in range(8):
        m.quad(A[i-1],A[i],B[i],B[i-1],'486634',LEAF)
        m.quad(B[i-1],B[i],C[i],C[i-1],'557638',LEAF)
    m.surface(C,[(0,i,i+1) for i in range(1,7)],'527037',LEAF)


def garden(m,obs):
    from paving5 import pave
    m.group(DETAIL)
    R=random.Random(11923)
    # The bed follows the *inside* of the asymmetric entrance curve. Keep its
    # stone coping on the same triangles as the surrounding terrain and paths.
    paved=unary_union([m.road_mask,m.walk_mask])
    centre=Point(139.,101.)
    island=rect(115.,90.,162.,110.).difference(paved)
    bed=next(p for p in pts(island) if p.contains(centre))
    bed=bed.buffer(-1.39,quad_segs=3).buffer(1.13,quad_segs=4).simplify(.037)
    rim=bed.difference(bed.buffer(-.254,quad_segs=3))
    pave(m,bed,.068,'7c8946',TURF)
    pave(m,rim,.141,'c4b8a1',CLAD)
    # Mown lawns next to the houses. A narrow perimeter strip follows each
    # footprint, leaving space for the walk to each terrace and ventilation.
    for i,pg in enumerate(obs[:11]):
        apron=pg.buffer(.628,join_style=2).difference(pg).difference(paved)
        pave(m,apron,.026,'bbb099',PATH)
    lawn=reserved().buffer(-1.27).difference(paved).difference(unary_union(obs[:11]))
    lawn=lawn.difference(bed)
    pave(m,lawn,-.024,'73974b',TURF)
    # Clearance is checked *after* removing the blanket campus planting for
    # this area, so the two distinctive lines of hedges survive deduplication.
    blocks=unary_union([paved,*obs])
    shapely.prepare(blocks)
    masks={}
    trees=[]
    hedges=[]
    def plant(t,x,y,h,w=1.,margin=.4,on_bed=False):
        if margin not in masks:
            masks[margin]=blocks.buffer(margin,quad_segs=2)
            shapely.prepare(masks[margin])
        if shapely.contains_xy(masks[margin],x,y):return False
        b=m.ground_z(x,y)+(.071 if on_bed else -.047)
        m.plants.append([t,float(x),float(y),float(b),float(h),float(w),'将军院'])
        if h>4.:trees.append((x,y))
        return True
    # Separate clipped crowns with low evergreen infill on both sides of
    # each lane. Every front path breaks the row at its actual crossing.
    for east in (False,True):
        for s in (-1,1):
            for j in range(25):
                y=102.4+j*4.27+.31*s+.26*east
                x=lane(y,east)+s*6.534
                h=R.uniform(2.33,2.82)
                if plant('topiary',x,y,h,4.31/h,1.69):
                    plant('box',x,y,1.31,2.43,.91)
                    hedge_core(m,x,y,h,blocks)
                    hedges.append((x,y))
    # A dense cluster in the bend and lower flowers on the inside edge.
    for j in range(2):
        for k in range(7):
            x=123.6+4.82*k+.85*j+R.uniform(-.62,.62)
            y=98.51+5.53*j+R.uniform(-.42,.52)
            if not bed.contains(Point(x,y)):continue
            plant(('maple','blossom','locust','ginkgo')[(j+3*k)%4],x,y,
                  R.uniform(5.67,8.77),R.uniform(.94,1.14),1.3,True)
    flowers=bed.buffer(-1.13,quad_segs=3).exterior
    for i,d in enumerate(np.arange(0.,flowers.length,.935)):
        p=flowers.interpolate(d)
        if p.y>106.36:continue
        t=('barberry','pink','scarlet','box','gold')[(i//8)%5]
        plant(t,p.x,p.y,.59,1.93,.41,True)
    # Selected canopy landmarks, including the two conifers in front of the
    # larger central house and a few evergreens at the eastern junctions.
    for t,x,y,h in [
        ('spruce',86.8,78.1,12.9),('spruce',111.5,101.57,11.7),
        ('ginkgo',112.9,81.4,9.4),('maple',117.4,83.1,8.67),
        ('spruce',131.24,112.53,11.42),('spruce',146.7,112.61,11.91),
        ('spruce',171.5,81.,12.9),('spruce',192.58,81.14,11.8),
        ('maple',153.4,114.7,7.9),('blossom',126.03,115.2,8.1),
        ('spruce',89.45,121.15,12.44),('spruce',104.12,121.1,10.02),
        ('spruce',171.6,122.1,12.04),('maple',194.7,114.8,7.86),
        ('maple',124.1,139.8,8.96),('ginkgo',124.6,153.3,10.13),
        ('maple',153.65,142.5,7.7),('maple',153.8,157.6,8.82),
        ('blossom',113.,144.9,7.6),('spruce',169.31,154.12,13.7),
        ('locust',103.54,154.25,11.4),('spruce',146.3,181.87,13.14),
        ('locust',123.84,180.48,12.72),('juniper',86.3,183.3,9.17),
        ('spruce',171.3,187.48,11.54),('ginkgo',191.65,177.42,8.2),
        ('blossom',151.81,200.08,8.21),('maple',104.6,204.7,8.37)]:
        # The walk alignment is more reliable than an individual tree centre.
        # Move a crown a few metres to the near side of the path if necessary.
        for i in range(42):
            angle=i*2.39996
            r=.78*sqrt(i)
            xx,yy=x+r*cos(angle),y+r*sin(angle)
            if not (81.<xx<196. and 76.<yy<208.):continue
            if any(hypot(xx-p,yy-q)<3.48 for p,q in trees):continue
            if any(hypot(xx-p,yy-q)<2.19 for p,q in hedges):continue
            if plant(t,xx,yy,h,1.23 if t=='spruce' else 1.07,1.23):break
    for x in np.arange(82.,199.,5.32):
        if 132.<x<151.:continue
        y=73.94+.022*(x-125.)+R.uniform(-.8,1.44)
        plant(R.choice(('locust','locust','maple','ginkgo')),x,y,
              R.uniform(9.12,12.47),1.,1.04)
    for y in np.arange(88.,207.,6.27):
        plant('locust' if y<120 else 'ginkgo',197.24-.012*(y-124.),y,
              R.uniform(6.8,9.87),.91,1.14)
    # Irregular open lawns with small groups of clipped shrubs. Leave the
    # fronts clear enough for the individual windows and porches to read.
    for x,y,side,deep in COURT:
        for k in range(5):
            X=x+R.uniform(-9.94,9.94)
            Y=y-R.uniform(12.4,19.1)
            if Y<72. or (side==1 and Y<109.):continue
            t=R.choice(('box','topiary','topiary','barberry'))
            h=R.uniform(.78,1.53)
            plant(t,X,Y,h,R.uniform(1.29,2.16)/h,1.19)


def villas(m):
    """Return the same footprints that the walkthrough uses for collisions."""
    houses=[]
    for k,(x,y,side,deep) in enumerate(COURT):
        f,pg=building(m,x,y,side,deep,k)
        details(f,side,deep,k)
        houses.append(pg)
    obs=houses+forecourt(m)
    garden(m,obs)
    return obs
