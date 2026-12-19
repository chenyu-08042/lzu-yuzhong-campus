"""Low-cost silhouettes in the agricultural basin.

The OSM road graph fixes the scale and orientation of the settlements. None of
these model-generated footprints is an assertion about a particular address.
"""
from common import *
from collections import defaultdict
from outskirts import footprint
from outskirts_roads import drape, ribbon

WALL=('c8ba9f','b89477','c4af8e','b5765b','d2c2a7','bca887','c8aa8c','d9c6a9')
TILES=('866158','9a5944','79776d','536975','817163','86685c','a6684e','617f89')
SILLS=('d1c5ac','cabfab','d1c4a8','c4b597')
GLASS_DARK=('556670','65727a','4d6061','6c7370','566875')
CROPS=('a39c61','768949','ba9e64','819052','b99968','996f50','879556',
       'b7a360','ab8857','718349','c4a276','a5a05a')


class Plots:
    """Small uniform spatial index for distance-aware lots, courts and setbacks."""
    def __init__(self,district):
        self.d=district
        self.r=random.Random(541622)
        self.cells=defaultdict(list)
        self.fixed=unary_union([district.m.road_mask,district.roads,border])
        shapely.prepare(self.fixed)
        for q in district.objects:self.reserve(q)

    def keys(self,p):
        x0,y0,x1,y1=p.bounds
        return [(x,y) for x in range(math.floor(x0/75.),math.floor(x1/75.)+1)
                for y in range(math.floor(y0/75.),math.floor(y1/75.)+1)]

    def reserve(self,p):
        for k in self.keys(p):self.cells[k].append(p)

    def available(self,p):
        if self.fixed.intersects(p):return False
        return not any(o.intersects(p) for k in self.keys(p) for o in self.cells[k])

    def plot(self,x,y,w,d,a,margin=2.,maxdrop=4.4):
        D=self.d
        f=Face(D.m,x,y,D.ground(x,y),a)
        pad=footprint(f,0,0,w+2*margin,d+2*margin)
        if not self.available(pad):return None,None
        corners=footprint(f,0,0,w,d)
        base=D.ground(*np.asarray(corners.exterior.coords).T)
        if base.max()-base.min()>maxdrop:return None,None
        self.reserve(pad)
        D.objects.append(corners)
        f.z=max(f.z,float(base.max())-.9)
        return f,min(-.85,float(base.min())-f.z-.82)


def block(P,x,y,w,d,levels,a=0.,paint=None,detail=1):
    """Three distance levels, from articulated residence wings to skyline slabs."""
    f,b=P.plot(x,y,w,d,a,2.6,8.66 if levels>5 else 5.21)
    if f is None:return
    R=P.r
    c=paint or R.choice(WALL)
    r=R.choice(SILLS)
    glass=R.choice(GLASS_DARK)
    h=3.26*levels+.72
    f.block(0,0,b,w,d,h-b,c,CLAD,R.choice(('9e9687','a6a28d','908b81')))
    if detail or levels>=9:
        # Vertical cores carry the silhouette in raking views, including winter.
        u=w*R.choice((0.,-.21,.19))
        f.block(u,-d*.31,b,6.2,d*.45,h-b+2.19,tone(c,.92),CLAD,'c6b8a4')
        if detail==2:
            f.block(0,0,h,w+.81,d+.77,.37,r,CLAD,'a8a391')
            f.block(-.31*w,.16*d,h+.37,5.7,4.1,1.44,tone(c,.91),CLAD,'c9b8a6')
            f.block(0,d*.47,3.7,w+.35,1.79,.33,r,CLAD)
    # Long faces have rhythmic openings. On far blocks a few broken bands and
    # deeply shaded vertical recesses are sufficient from the campus.
    # Face.d points south at zero rotation. Show glazing on the campus side.
    sides=(1,-1) if detail else ((1,) if y>0 else (-1,))
    for s in sides:
        g=Face(f.m,x,y,f.z,a+(pi if s<0 else 0.))
        if detail==2:
            for u in (-.365*w,0.,.365*w):
                g.block(u,d*.5+.064,.5,1.63,.61,h,r,CLAD)
                g.plate(u,d*.5+.391,1.72,.778,h-2.,glass,GLASS)
        else:
            for u in (-.28*w,.28*w):
                g.plate(u,d*.5+.071,.34,1.96,h-1.,tone(c,.74),CLAD)
        skip=1 if detail else 2
        for j in range(0,levels,skip):
            n=4 if detail==2 else 2 if detail else 1
            cell=(w-2.55)/n
            for k in range(n):
                col=R.choice(GLASS_DARK) if detail else glass
                u=(k-(n-1)*.5)*cell
                g.plate(u,d*.5+.118,1.14+3.26*j,cell*.83,1.62,col,GLASS)
        if detail==2:
            for k in range(1,int(w/3.86)):
                g.plate(w*(k/int(w/3.86)-.5),d*.5+.156,.72,.266,h-.72,c,CLAD)
    if levels>=7 or (y<0. and detail):
        for s in ((-1,1) if detail else (-1 if x>0. else 1,)):
            g=Face(f.m,x,y,f.z,a+s*pi/2.)
            for k in (-1,1):
                g.plate(d*.254*k,w*.5+.08,1.1,1.49,h-1.92,glass,GLASS)


def village(P,x,y,nx,ny,angle=.03,rich=False,interval=32.):
    R=P.r;D=P.d
    origin=Face(D.m,x,y,0.,angle)
    for j in range(ny):
        for k in range(nx):
            if R.random()<.18:continue
            u=interval*(k-(nx-1)*.5)+R.uniform(-3.1,3.1)
            v=interval*.84*(j-(ny-1)*.5)+R.uniform(-2.6,2.6)
            X,Y,_=origin.xyz(u,v)
            w=R.uniform(.48,.82)*interval
            d=R.uniform(.29,.44)*interval
            a=angle+R.uniform(-.055,.055)
            f,b=P.plot(X,Y,w,d,a,1.33,3.77)
            if f is None:continue
            h=R.uniform(3.54,4.2)+(3.1 if R.random()<.29 else 0.)
            c=R.choice(WALL)
            tile=R.choice(TILES)
            f.block(0,0,b,w,d,h-b,c,BRICK,tone(tile,1.14))
            if R.random()<.68:
                # Two sloped roof planes and two gable ends.
                e=.36+w*.5
                r=.37+d*.5
                pitch=min(2.6,d*.16)
                for p,q in ((-r,0.),(0.,r)):
                    hp=h+(0. if p else pitch)
                    hq=h+(0. if q else pitch)
                    D.m.quad(f.xyz(-e,q,hq),f.xyz(e,q,hq),f.xyz(e,p,hp),
                             f.xyz(-e,p,hp),tile,TILE)
                for s in (-1,1):
                    D.m.surface([f.xyz(s*w*.5,s*d*.5,h),f.xyz(s*w*.5,-s*d*.5,h),
                                 f.xyz(s*w*.5,0,h+pitch)],[(0,1,2)],c,BRICK)
            if rich:
                f.plate(.15*w,d*.5+.038,.09,1.53,2.51,'674735',TIMBER)
                for t in (-.32,-.14,.326):
                    f.plate(t*w,d*.5+.07,1.02,w*.099,1.35,'556466',GLASS)
                if h>6:
                    for t in (-1,1):f.plate(t*w*.25,d*.5+.043,4.01,w*.32,1.42,'646c6d',GLASS)
                if R.random()<.38:
                    f.block(-.27*w,-.17*d,h+.62,.67,.85,1.32,'935e48',BRICK)
            if R.random()<.6:
                xx,yy,_=f.xyz(-w*.47,d*.5+2.96)
                D.plant(R.choice(('poplar','locust','juniper')),xx,yy,
                        R.uniform(6.3,11.31),R.uniform(.88,1.21),'村口与院落')


def southern_stands(P):
    """Twin curved roofs seen behind the red towers, LZU1909 099746, 13–16 s.

    The direction and relative size are visual controls. The internal oval,
    tier section, roof supports and dimensions are a low-detail interpretation.
    """
    D=P.d
    m=D.m
    x,y=583.7,-774.
    angles=np.linspace(0.,2*pi,33)
    perimeter=Polygon([(x+92.*cos(t),y+112.*sin(t)) for t in angles[:-1]])
    if not P.available(perimeter.buffer(1.)):return
    P.reserve(perimeter.buffer(2.2))
    D.objects.append(perimeter)
    ground=D.ground
    i=np.flatnonzero(abs(ground.x-x)<96.)
    j=np.flatnonzero(abs(ground.y-y)<115.)
    z0=float(ground.h[np.ix_(j,i)].max())+.29
    # The ground slab is level even where the source DSM includes roof noise.
    def rim(t,rx,ry,h):
        return (x+rx*cos(t),y+ry*sin(t),z0+h)
    def tier(t):
        rise=abs(cos(t))**1.8
        return (rim(t,92.,112.,-11.),rim(t,92.,112.,1.5+rise*8.13),
                rim(t,85.,107.,1.7+rise*9.61),rim(t,60.,100.,.87),
                rim(t,60.,100.,0.))
    for a,b in zip(angles,angles[1:]):
        p,q=tier(a),tier(b)
        for k,c in enumerate(('aca594','d0cbc1','637482','bab4a1')):
            m.quad(p[k],q[k],q[k+1],p[k+1],c,CLAD)
    m.roof(perimeter,z0,'a3a280',CLAD)
    # A capsule-shaped running track and planted infield require no texture.
    line=LineString([(x,y-42.12),(x,y+42.12)])
    for k,(r,c,mat) in enumerate([(46.8,'a55649',SPORT),(36.54,'59824a',TURF)]):
        m.roof(line.buffer(r,quad_segs=8),z0+.035+.061*k,c,mat)
    for r in (38.2,44.8):
        stripe=line.buffer(r,quad_segs=8).difference(line.buffer(r-.17,quad_segs=8))
        m.roof(stripe,z0+.067,'e5dbc6',SPORT)
    # White cantilever canopies over the two long stands, open at both ends.
    for s in (-1,1):
        prev=None
        for k,t in enumerate(np.linspace(-1.023,1.023,19)):
            # Double projection against 099746 / 04 and 173139 / 02.
            # Absolute canopy crown and both eaves are independent of the slab.
            h=39.5-z0-12.17*(1-abs(cos(t))**1.47)
            t=t if s==1 else pi+t
            points=(rim(t,95.,102.,h-.78),rim(t,95.,102.,h),
                    rim(t,69.83,94.,h+.82),rim(t,69.83,94.,h+.19))
            if k==0 or k==18:m.quad(*points,'bdc4c5',CLAD)
            if prev:
                for i,c in enumerate(('bebfb6','efefea','b0b9be','88929a')):
                    a=(i+1)%4
                    m.quad(prev[i],points[i],points[a],prev[a],c,CLAD)
            if k%3==0:
                m.beam(rim(t,84.,104.,1.),rim(t,93.,101.,h-.61),.89,'c6c3b7',6,CLAD)
                m.beam(rim(t,89.,102.,h-2.95),rim(t,72.,95.,h+.29),.31,'d6dbdb',4,CLAD)
            prev=points


def southern_wing(P,x,y,w,d,n,a=0.,style='wing',c='d1c5ad'):
    """Long cream wings, projecting stair towers and distant pitched roofs.

    Each profile is independent of the modelled addresses on campus. Keep the
    silhouette in three dimensions, but draw shallow facade joints as bands.
    """
    f,b=P.plot(x,y,w,d,a,1.37,9.35)
    if f is None:return
    R=P.r
    h=n*(3.54 if style=='tower' else 3.23)+.9
    f.block(0,0,b,w,d,h-b,c,CLAD,'b2ada0')
    if style=='hip':
        # A narrow ridge with clipped ends, seen beyond the roof of each wing.
        tile=R.choice(('80554a','825850','845043','775e57'))
        e=.5*w+1.18
        r=.5*d+1.18
        v=(*[f.xyz(i*e,j*r,h+.159) for i,j in ((1,1),(1,-1),(-1,-1),(-1,1))],
           f.xyz(e-r*.85,0,h+4.99),f.xyz(r*.85-e,0,h+4.99))
        f.m.surface(v,[(0,1,4),(1,2,5),(1,5,4),(2,3,5),(3,0,4),(3,4,5)],tile,TILE)
        f.block(0,0,h-.24,w+2.48,d+2.48,.43,'d8ccba',CLAD)
    elif style=='tower':
        f.block(0,0,h,w*.91,d*.86,4.82,'68737a',GLASS,'aba99e')
        f.block(0,0,h+4.82,w*.94,d*.894,.49,'948e7c',CLAD)
        f.block(-.087*w,-.45*d,b,5.71,d*.21,h-b+1.,'a5957c',CLAD)
    elif style=='wing':
        for u in (-.33,0.,.33):
            f.block(u*w,-.17*d,h,5.82,7.92,R.uniform(2.1,3.15),'b3ad9e',CLAD,'c8c2af')
    # The west wing turns through a right angle. Work out the visible directions
    # explicitly so the two towers and their returns read from both video views.
    lx,ly=280.-x,-y
    normal=1 if lx*sin(a)-ly*cos(a)>0. else -1
    end=1 if lx*cos(a)+ly*sin(a)>0. else -1
    for angle,width,depth in ((a+(0. if normal>0 else pi),w,d),(end*pi*.5+a,d,w)):
        g=Face(f.m,x,y,f.z,angle)
        glass=R.choice(('697682','697578','747a7d','707771'))
        for i in range(n):
            g.plate(0.,.5*depth+.072,1.43+i*(h-.9)/n,width-2.51,1.43,glass,GLASS)
        count=max(3,int(width/(4.8 if style=='tower' else 6.7)))
        for i in range(1,count):
            u=width*(i/count-.5)
            g.plate(u,.5*depth+.164,.54,.926 if i%3 else 2.16,h-.54,c,CLAD)
        if style=='tower' or (style=='wing' and width==w):
            gap=6.44 if style=='tower' else 2.84
            g.plate(-.087*width if style=='tower' else 0.,.5*depth+.27,.64,
                    gap,h-.76,'536675',GLASS)
    if style=='wing' and w>84.:
        for t in (-.4,.4):
            f.block(w*t,-.45*d,b,5.2,d*.22,h-b+1.66,'b2a593',CLAD)


def south(P):
    """Southern blocks constrained by the surveyed loop and its service lanes."""
    R=P.r
    # Relative heights and massing follow LZU1909 099746 at 4–6 and 13–16 s.
    # Neither the ownership nor individual footprints are established.
    wing=southern_wing
    wing(P,-209.,-643.,129.,22.,10)
    for x,n in ((-261.,9),(-158.,10)):
        wing(P,x,-715.,112.,21.,n,-pi*.5)
    wing(P,-309.,-651.,51.,18.,6,.01,'flat')
    wing(P,-355.,-721.,87.,19.,11,-pi*.5)
    wing(P,-99.,-665.,45.,16.,5,.013,'flat')
    wing(P,-210.,-771.,65.,18.,7)
    # Two distinct towers flank the white double canopy when seen from Hongyuan.
    wing(P,117.,-874.,71.,31.,14,.017,'tower','c7b397')
    wing(P,788.,-965.,31.,26.,15,.024,'tower','c4b59d')
    for x,y,w,d,n,a in [
        (60.,-885.,30.,23.,6,.017),(175.,-884.,34.,24.,6,.017),
        (142.,-947.,109.,25.,4,.014),(239.,-950.,59.,27.,5,.034),
        (352.,-965.,70.,29.,6,.018),(436.,-957.,62.,27.,6,.017),
        (518.,-948.,68.,28.,7,.018),(574.,-1004.,84.,24.,6,pi*.5),
        (313.,-1019.,59.,23.,5,.01),(456.,-1049.,104.,24.,6,.04),
        (-283.,-1021.,66.,22.,7,.026),(-193.,-987.,69.,22.,6,.046),
        (-119.,-990.,59.,24.,7,.045),(-37.,-989.,85.,22.,7,.04)]:
        wing(P,x,y,w,d,n,a,'hip')
    # Offsets leave the OSM pairs of narrow roads intact between the long rows.
    for i,(x,w) in enumerate(((-36.,73.),(56.,64.),(151.,68.),(253.,51.),(319.,53.))):
        for j,y in enumerate((-630.,-676.,-721.,-765.)):
            yy=y+(9. if i in (1,2) else -6. if i==0 and not j else -3. if i==4 else 0.)
            xx=x+R.uniform(-1.5,1.5)
            levels=6+int(j>=2)+int(i==2 and j==3)
            wing(P,xx,yy,w,17.2,levels,.015,'wing' if j<2 else 'flat',
                 R.choice(('cfc3ae','cfbfaa','cec3ac','d5cbb7')))
    for x,y,w,d,h,a in [
        (-298.,-857.,54.,19.,7,.06),(-217.,-864.,65.,20.,7,.06),
        (-114.,-799.,53.,21.,6,-.08),(-129.,-730.,52.,17.,5,pi*.5),
        (-245.,-818.,79.,21.,6,.015),(-156.,-834.,62.,17.,7,.03),
        (-52.,-931.,75.,24.,8,-.04),(24.,-853.,66.,22.,5,.021),
        (264.,-904.,53.,22.,5,.045),(416.,-742.,64.,19.,5,.017),
        (434.,-635.,78.,22.,6,.045),(427.,-681.,74.,19.,6,.045),
        (470.,-822.,83.,20.,5,pi*.5),(414.,-822.,78.,21.,7,pi*.5),
        (537.,-1132.,69.,21.,6,.015),(394.,-1132.,85.,34.,5,.02),
        (664.,-1055.,73.,27.,3,.02),(661.,-1106.,66.,23.,3,.02)]:
        block(P,x,y,w,d,h,a,'c1b49f',1)
    for j,y in enumerate((-1107.,-1165.)):
        for k in range(7):
            block(P,-252.+k*93.+j*6.,y+R.uniform(-5.,5.),72.,18.,R.choice((6,7)),.023,
                  R.choice(('c6ada0','cbbda7','bb896f')),0)
    # Low street walls east of Xuefu Avenue. A few set-back higher volumes leave
    # recognisable gaps in the silhouette between the two parallel roads.
    for k in range(14):
        y=-558.-46.*k
        x=755.+.011*(-y-555.)
        block(P,x,y,R.uniform(28.,36.),13.,R.choice((2,2,3,4)),pi*.5+.016,
              R.choice(('bdab8f','b08e74','b5a182','c9b696')),0)
    for j in range(8):
        block(P,790.+2.6*j,-555.-76.*j,R.uniform(44.,61.),18.,
              R.choice((3,4,5)),pi*.5+.03,'c8b59d',0)
    for x,y in ((643.,-958.),(891.,-708.),(878.,-905.),(676.,-1196.)):
        village(P,x,y,3,4,.032,False,28.)


def settlement(P):
    D=P.d
    R=P.r
    D.group(63)
    southern_stands(P)
    south(P)
    # Small residential groups on the campus side of the gullies.
    for x,y,w,d,n,a in [
        (754.,-262.,53.,16.,5,.022),(748.,-322.,49.,17.,6,.022),
        (749.,-373.,62.,17.,6,.014),(748.,-411.,58.,16.,4,.021),
        (785.,-456.,47.,17.,5,pi/2+.034),(852.,-391.,65.,17.,6,pi/2+.035),
        (884.,-353.,52.,17.,5,.033),(886.,-306.,55.,17.,5,.033),
        (950.,-185.,61.,16.,6,.023),(957.,-226.,51.,16.,5,.023),
        (798.,49.,76.,16.,4,.036),(771.,86.,64.,17.,5,.03),
        (799.,151.,78.,16.,4,.041),(756.,201.,64.,17.,3,.032),
        (911.,21.,65.,16.,5,.028),(938.,80.,72.,19.,5,.041)]:
        block(P,x,y,w,d,n,a,detail=2)
    # Staggered groups over the two ravines, with setbacks for the market route.
    groups=[
        (1536.,-13.,4,2,79.,-59.,4,1),(1555.,353.,4,3,77.,63.,8,1),
        (1721.,29.,4,3,77.,74.,5,1),(1865.,-353.,4,2,68.,-91.,12,1),
        (2150.,411.,5,2,80.,80.,10,1),(1710.,-744.,5,3,87.,-73.,8,1),
        (2215.,-143.,5,3,91.,-87.,6,0),(2353.,695.,5,3,110.,-105.,7,0),
        (2636.,-774.,4,3,96.,-125.,12,0),(3025.,-838.,4,2,83.,-104.,10,0),
        (467.,-1530.,4,3,103.,-123.,5,0),(187.,-2050.,3,2,110.,-93.,7,0),
        (1385.,-1780.,4,3,106.,94.,8,0),(2050.,-2360.,4,3,98.,163.,7,0),
        (420.,1015.,3,2,80.,79.,4,0),(45.,1630.,4,2,94.,80.,6,0),
        (2410.,265.,3,2,78.,68.,11,0),
    ]
    for x,y,nx,ny,dx,dy,lv,detail in groups:
        a=R.uniform(-.16,.13)
        c=R.choice(('b19883','c4b6a4','bba286','b6a68e','cabca3'))
        for i in range(nx):
            for j in range(ny):
                u=i*dx+j*dx*.18
                v=j*dy
                xx=x+u*cos(a)-v*sin(a)
                yy=y+u*sin(a)+v*cos(a)
                w=R.uniform(41.,62.) if lv<10 else R.uniform(31.,44.)
                block(P,xx,yy,w,R.uniform(16.,21.),lv+R.randint(-1,2),a,
                      tone(c,R.uniform(.93,1.06)),detail)
    # Irregular low-rise rows preserve the difference between village and town.
    for args in [
        (-184.,516.,5,3,.03,True),(-38.,569.,5,5,.042,True),
        (166.,625.,4,4,-.15,True),(315.,618.,5,5,.183,True),
        (542.,364.,5,3,.028,True),(667.,332.,6,2,.025,True),
        (739.,88.,3,9,.031,True),(943.,-19.,4,3,.03,True),
        (939.,-306.,3,5,.02,True),(890.,-185.,3,3,.012,True),
        (905.,159.,4,5,.036,True),(868.,382.,4,4,.083,True),
        (1468.,293.,6,2,.023,True),(1516.,186.,5,3,.023,True),
        (1520.,100.,5,3,.04,True),(114.,841.,5,3,.13),
        (-365.,872.,4,5,-.13),(-171.,1098.,5,3,.06),
        (436.,845.,5,4,-.12),(646.,557.,4,3,.21),
        (918.,-1037.,5,5,.09),(-670.,-1093.,7,4,.11),
        (843.,-1429.,5,5,.017),(90.,-1500.,6,5,.12),
        (1804.,482.,6,4,-.07),(1960.,-165.,6,4,.009),
        (2298.,-540.,5,6,.02),(2104.,-1334.,7,4,.164),
        (-304.,1926.,5,5,-.084),(173.,2136.,5,4,.117),
        (2543.,893.,6,4,.21),(2785.,-41.,5,5,-.06),
        (-791.,-1905.,5,5,.082),(211.,-2691.,6,4,-.105),
        (2378.,-2048.,6,6,.04),(3217.,-1576.,6,6,-.144),
        (2055.,41.,6,3,.021),(1864.,-155.,4,3,.016),
        (639.,-1380.,6,4,-.04),(387.,-1377.,7,3,-.09),
        (832.,-1311.,4,2,-.07),(781.,-1609.,6,3,.121),
        (-519.,-807.,4,5,.04),(-457.,-1056.,6,2,.144)]:
        village(P,*args)


def land_colour(D):
    """Apply distant fields directly to pairs of existing ground triangles.

    This is a colour/material pass only. The terrain sampler, all elevation
    values, road cuts and the western letter planting remain unchanged.
    """
    m=D.m
    for V,F,C,G,M in m.blocks:
        if not len(G) or not m.labels[G[0]].startswith('00 · '):continue
        if np.all(G==G[0]):break
    else:raise ValueError('The basin needs the primary terrain mesh')
    points=V[F]
    low=points.min(axis=1)
    high=points.max(axis=1)
    x,y,h=((low+high)*.5).T
    n=np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0])
    slope=np.hypot(n[:,0],n[:,1])/np.maximum(np.abs(n[:,2]),1.e-4)
    campus=border.buffer(12.,quad_segs=2)
    shapely.prepare(campus)
    exterior=(x>-1080)&~shapely.contains_xy(campus,x,y)
    # Broad patches, then smaller parallel strips close to the school. Quantise
    # the pair midpoint to prevent pinwheel or checkerboard artefacts.
    u=x+.072*y+17.*np.sin(y*.0045)+23.*np.sin(x*.0033)
    v=y-.049*x+21.*np.sin(x*.0027)+12.*np.sin(y*.0063)
    close=(np.abs(x)<950)&(np.abs(y)<1395)
    far=(x>1860)|(np.abs(y)>1660)
    w=np.where(far,297.,np.where(close,86.,172.))
    band=np.where(far,155.,np.where(close,37.,69.))
    r=np.floor(v/(band*4.))
    i=np.floor((u+45.*np.sin(r*17.31))/w)
    j=np.floor((v+12.*np.sin(i*4.75))/band)
    key=(17*i+7*j+11*np.floor(j*.31)+np.floor(i*j*.4327)).astype(int)
    index=key%len(CROPS)
    hetero=np.sin(u*.004+v*.007)+np.sin(v*.006)+.8*np.cos(u*.002-v*.009)
    # Preserve the contour and loess palette at gullies and steep boundaries.
    farmland=(exterior&(h<88.)&(slope<.096)&(hetero>-.94)&
              (np.abs(y)<3560.)&(x<3800.)&((key%15)!=5))
    urban=(((x>698)&(x<956)&(y>-486)&(y<301)) |
           ((x>-390)&(x<643)&(y<-563)&(y>-1237)) |
           ((x>1510)&(x<2380)&(y>-974)&(y<615)))
    farmland &= ~urban
    farmland &= ~((x < -832.) & (x > -950.) & (y > -93.) & (y < 105.))  # trail benches
    urban &= exterior&(slope<.14)
    palette=np.array([colour(v) for v in CROPS])
    level=(.972+.065*np.sin(x*.042-y*.018)+.045*np.cos(y*.062+x*.011))
    C[farmland]=np.clip(palette[index[farmland]]*level[farmland,None],0,255)
    M[farmland]=TURF
    # Silty vacant ground and peripheral lots are intentionally left between
    # street blocks instead of filling every gap with the same planted lawn.
    C[urban]=(C[urban]*.18+np.array([166.,150.,113.])*level[urban,None]*.82).clip(0,255)
    M[urban]=TURF
    # Soil and canopy shadow between the housing, sports ground and open fields.
    # Keep the terrain triangles themselves, including the graded road shoulders.
    meadow=((x>352.)&(x<712.)&(y< -514.)&(y> -605.))
    outer_wood=((x> -420.)&(x<352.)&(y<-529.)&(y> -604.))
    near_beds=((x> -167.)&(x<50.)&(y<-387.)&(y> -481.))
    mask=(meadow|outer_wood|near_beds)&(slope<.12)
    batch=np.floor((y-.024*x)/14.)+np.floor((x+.023*y)/69.)*11.
    hue=np.array([colour(v) for v in ('90824c','97824e','869355','748a49','b1965d')])
    C[mask]=np.clip(hue[batch[mask].astype(int)%5]*level[mask,None],0,255)
    M[mask]=TURF
    grove=mask&(((x> -14.)&(x<51.)) | ((x> -156.)&(y< -467.)&(y> -489.)))
    C[grove]=np.array([107.,118.,64.])*level[grove,None]
    # The building courts are interrupted by tree lawns and paths rather than
    # a uniform ochre pad. Do not displace a single ground vertex.
    courts=urban&(y<-630.)&(x<604.)&(y>-1240.)&(x>-368.)
    gardens=courts&((np.sin(y*.11+x*.005)+.66*np.cos(x*.045))>.39)
    C[gardens]=(np.array([126.,135.,79.])*level[gardens,None]).clip(0,255)
    return points,x,y,h,slope,n


def bank(D,a,b,w=.52,height=.27,color='98794e'):
    """A shallow raised earthen field divider with both edges buried."""
    m=D.m
    u,v=np.asarray(b)-a
    ln=hypot(u,v)
    dx,dy=-v*w/ln,u*w/ln
    prev=None
    for t in np.linspace(0.,1.,max(3,math.ceil(ln/8.2)+1)):
        x=a[0]+u*t;y=a[1]+v*t
        curr=[(x+s*dx,y+s*dy,D.ground(x+s*dx,y+s*dy)+(height if s==0 else -.151))
              for s in (-1,0,1)]
        if prev:
            for k in (0,1):m.quad(prev[k],curr[k],curr[k+1],prev[k+1],color,SOIL)
        prev=curr


def fields_near(P):
    """Narrow beds north of the track and on the open southern/western edges."""
    D=P.d
    R=P.r
    for x,y,angle,span,depth,n in [
        (-455.,596.,.077,119.,199.,7),(-366.,689.,.085,54.,107.,4),
        (-74.,733.,-.16,177.,68.,6),(-777.,-729.,.139,127.,193.,7),
        (590.,689.,.108,102.,152.,5),(728.,519.,.075,111.,131.,5),
        (975.,211.,.025,85.,139.,5),(511.,-1418.,-.114,132.,213.,6)]:
        f=Face(D.m,x,y,0.,angle)
        for k in range(n):
            wid=span/n
            center=(k-(n-1)*.5)*wid
            length=depth*R.uniform(.85,1.01)
            parcel=footprint(f,center,0,wid-1.6,length)
            if not P.available(parcel):continue
            c=R.choice(CROPS)
            drape(D,parcel,.049,c,TURF)
            u=center-wid*.5
            a,b=[f.xyz(u,t*length*.5)[:2] for t in (-1,1)]
            bank(D,a,b,.62,R.uniform(.23,.42),R.choice(('8f734b','9b774d','a68c59')))
            if k%3==1:
                for t in np.arange(.024,.99,11./length):
                    xx,yy=np.array(a)+t*(np.array(b)-a)
                    D.plant('poplar',xx,yy,R.uniform(8.,13.2),1.,'田间防风林')
    # A small park east of the southeast corner follows the mapped polygon.
    park=Polygon(fields[232146062][2])
    drape(D,park,.061,'80974b',TURF)
    path=unary_union([park.buffer(-2.1,join_style=2).difference(park.buffer(-4.,join_style=2)),
                      ribbon([(742.,-479.),(742.4,-433.)],2.4),
                      ribbon([(718.,-457.),(769.,-456.)],2.4)])
    drape(D,path,.121,'c8b394',PATH)
    D.walks=D.walks.union(path)
    for k in range(5):
        for j in range(5):
            if k==2 or j==2:continue
            D.plant(R.choice(('locust','spruce','ginkgo')),722.+k*10.1,-474.+j*9.1,
                    R.uniform(6.21,10.43),.95,'街心小园')
    # A few translucent-plastic greenhouse shapes follow the fan, with a
    # segmented barrel roof instead of a flat white patch on the terrain.
    for cx,cy,ang in [(-431.,793.,.074),(636.,791.,.117),(307.,1164.,.26),
                      (901.,504.,-.125),(-583.,-1250.,.02)]:
        for j in range(4):
            f,b=P.plot(cx+j*15.*cos(ang),cy+j*15.*sin(ang),11.8,43.,ang,1.2,2.51)
            if f is None:continue
            f.block(0,0,b,11.8,43.,.98-b,'b1ab8e',CLAD)
            for i in range(6):
                def point(k,d):
                    return f.xyz(-5.96*cos(k*pi/6),d,.975+2.78*sin(k*pi/6))
                D.m.quad(point(i,21.55),point(i+1,21.55),point(i+1,-21.55),
                         point(i,-21.55),'b4beb0',CLAD)
                for s in (-1,1):
                    d=s*21.55
                    D.m.surface([f.xyz(0,d,.97),point(i,d),point(i+1,d)],
                                [(0,1,2)],'a8b4a0',CLAD)


def southern_planting(D):
    """Shelter belts and narrow plots in the 099746 clip, mostly 4–6 s."""
    m=D.m
    R=random.Random(20081223)
    # The existing masks account for the humanities buildings, running tracks,
    # entrance walks and the realigned road at the southeast corner.
    area=rect(-507.,-645.,731.,-365.)
    hard=unary_union([pg.intersection(area) for pg in (
        m.road_mask,m.walk_mask,D.roads,getattr(m,'campus_occupied',Polygon()))])
    hard=hard.buffer(1.95,quad_segs=2)
    shapely.prepare(hard)
    cells=defaultdict(list)
    for kind,x,y,b,h,w,name in m.plants+D.plantings:
        if h<2. or not (-500.<x<735. and -666.<y<-358.):continue
        cells[math.floor(x/4),math.floor(y/4)].append((x,y))
    def put(t,x,y,height):
        if shapely.contains_xy(hard,x,y):return
        i,j=math.floor(x/4),math.floor(y/4)
        for a in (i-1,i,i+1):
            for b in (j-1,j,j+1):
                if any((p-x)**2+(q-y)**2<11. for p,q in cells[a,b]):return
        cells[i,j].append((x,y))
        D.plant(t,x,y,height,R.uniform(.98,1.31),'南缘林带')

    # The denser evergreen grove is visible even in snow. Leave a mixed edge
    # facing the fields and a lower row near the north–south service road.
    for j in range(16):
        for i in range(12):
            x=-13.+i*5.54+j*.12+R.uniform(-1.16,1.16)
            y=-477.+j*5.62+i*.08+R.uniform(-1.18,1.18)
            if (j>11 and i<=4) or R.random()<.093:continue
            t=R.choice(('spruce','spruce','spruce','juniper','locust'))
            put(t,x,y,R.uniform(6.2,9.5) if i>9 else R.uniform(8.,13.2))
    for (x1,y1),(x2,y2),s,t in [
        ((-170.,-478.),(-16.,-474.),4.98,'spruce'),
        ((-111.,-469.),(-14.,-468.),4.84,'spruce'),
        ((-170.,-380.),(-60.,-380.),6.98,'locust'),
        ((-163.,-383.),(-163.,-467.),6.27,'poplar'),
        ((-280.,-499.),(-178.,-495.),6.25,'spruce'),
        ((-379.,-492.),(-293.,-490.),6.74,'poplar'),
        ((-465.,-522.),(-273.,-519.),7.43,'poplar'),
        ((-443.,-572.),(-143.,-569.),6.96,'locust'),
        ((-449.,-587.),(-101.,-585.),8.76,'poplar'),
        ((-160.,-553.),(46.,-544.),6.34,'poplar'),
        ((-67.,-573.),(356.,-559.),7.25,'locust'),
        ((60.,-526.),(300.,-523.),7.73,'poplar'),
        ((319.,-510.),(671.,-501.),6.52,'poplar'),
        ((357.,-528.),(688.,-519.),6.37,'spruce'),
        ((421.,-555.),(688.,-550.),7.25,'locust'),
        ((451.,-584.),(674.,-578.),7.12,'poplar'),
        ((528.,-621.),(693.,-619.),7.17,'poplar'),
        ((530.,-637.),(696.,-642.),8.73,'locust'),
        ((679.,-530.),(677.,-590.),7.24,'spruce'),
        ((698.,-612.),(689.,-528.),7.86,'poplar')]:
        for u in np.linspace(0.,1.,int(hypot(x2-x1,y2-y1)/s)+1):
            if R.random()<.109:continue
            x=x1+(x2-x1)*u+R.uniform(-1.31,1.31)
            y=y1+(y2-y1)*u+R.uniform(-1.01,1.01)
            put(t,x,y,R.uniform(7.37,11.28) if t=='spruce' else R.uniform(8.59,14.51))

    # Bare ridges of the fields beside the existing low laboratory range.
    for i in range(6):
        y=-393.-13.47*i
        a,b=(-156.,y),(-23.-R.uniform(1.,8.),y+2.04)
        if not hard.intersects(LineString([a,b]).buffer(.65)):
            bank(D,a,b,.55,.236,'9e8051' if i%2 else '927a4f')


def windbreaks(P):
    D=P.d
    R=P.r
    # Keep clusters at human scale near the campus. Farther out, the same
    # tree prototypes form broken rows with gaps at roads and building plots.
    for a,b,spacing in [
        ((-525.,457.),(-388.,463.),7.),((-516.,486.),(-501.,721.),8.4),
        ((-516.,717.),(-310.,744.),10.),((-537.,697.),(-518.,865.),8.5),
        ((-300.,590.),(-264.,1013.),9.2),((-246.,643.),(75.,618.),12.5),
        ((37.,492.),(61.,699.),8.2),((113.,768.),(338.,1677.),15.),
        ((165.,767.),(378.,1660.),16.),((344.,449.),(478.,693.),13.),
        ((511.,468.),(741.,407.),11.),((436.,313.),(671.,317.),9.7),
        ((689.,327.),(750.,860.),13.),((550.,812.),(577.,1217.),17.),
        ((729.,-3.),(720.,267.),9.),((870.,-58.),(868.,134.),8.6),
        ((891.,-64.),(889.,116.),11.),((945.,27.),(960.,395.),13.),
        ((919.,-118.),(964.,-328.),12.),((772.,-213.),(770.,-413.),10.1),
        ((814.,-493.),(831.,-806.),9.6),((718.,-557.),(702.,-1263.),11.),
        ((740.,-579.),(748.,-1256.),12.),((-466.,-554.),(484.,-537.),9.1),
        ((-375.,-606.),(-64.,-608.),8.2),((53.,-591.),(308.,-592.),8.),
        ((-459.,-537.),(-448.,-859.),9.2),((-671.,-616.),(-520.,-947.),13.),
        ((-389.,-883.),(-405.,-1225.),12.),((383.,-630.),(373.,-895.),9.),
        ((-303.,-1064.),(314.,-1051.),12.),((4.,-619.),(6.,-799.),9.),
        ((83.,-587.),(84.,-785.),9.),((224.,-611.),(232.,-804.),8.),
        ((-276.,-1192.),(464.,-1176.),13.),((367.,-1263.),(682.,-1268.),11.),
        ((-351.,-628.),(-52.,-627.),6.67),((-285.,-674.),(-303.,-807.),8.14),
        ((-37.,-651.),(338.,-651.),8.35),((-347.,-790.),(357.,-785.),9.24),
        ((-301.,-1126.),(264.,-1123.),13.47),((161.,-1033.),(170.,-1247.),10.81),
        ((335.,-844.),(350.,-676.),6.69),((382.,-705.),(472.,-707.),6.74),
        ((503.,-609.),(506.,-863.),7.46),((689.,-632.),(686.,-899.),7.88),
        ((527.,-661.),(662.,-664.),7.32),((439.,-887.),(685.,-887.),7.71),
        ((484.,-912.),(620.,-918.),7.6),((575.,-982.),(576.,-1104.),8.47),
        ((812.,-1098.),(849.,-587.),12.6),((406.,-1433.),(689.,-1433.),10.7),
        ((599.,-1263.),(305.,-1327.),15.),((652.,-1587.),(748.,-1268.),10.),
        ((1315.,-68.),(1275.,36.),9.),((1505.,-98.),(1930.,-90.),14.),
        ((1492.,-69.),(1920.,-61.),15.),((1655.,-789.),(1611.,300.),18.),
        ((1898.,253.),(2400.,262.),16.),((1295.,-248.),(1270.,-815.),14.),
        ((1550.,453.),(1583.,956.),18.),((1814.,-845.),(2433.,-832.),17.),
        ((-721.,-1897.),(-345.,-1910.),17.),((184.,-2590.),(533.,-1911.),17.),
        ((-405.,1423.),(-85.,1329.),17.),((219.,1783.),(501.,1941.),19.)]:
        n=max(3,int(math.dist(a,b)/spacing))
        kind=R.choice(('poplar','poplar','poplar','locust','spruce'))
        for k in range(n):
            if R.random()<.115:continue
            u=k/(n-1)
            x=a[0]+u*(b[0]-a[0])+R.uniform(-1.27,1.27)
            y=a[1]+u*(b[1]-a[1])+R.uniform(-1.27,1.27)
            D.plant(kind,x,y,R.uniform(8.2,14.1),R.uniform(.87,1.3))
    # Sparse native scrub lines occupy the cooler side of the branching washes.
    for x,y in [(1098.,300.),(1148.,-1.),(1208.,-166.),(1080.,-336.),
                (1012.,-495.),(967.,-708.),(1370.,-386.),(1412.,79.),
                (-703.,817.),(-789.,1038.),(-839.,-769.),(-891.,-1236.)]:
        for _ in range(34):
            xx=x+R.gauss(0.,26.)
            yy=y+R.gauss(0.,63.)
            if 1012.<xx<1540. and -115.<yy<-61.:continue
            D.plant(R.choice(('juniper','spruce','box')),xx,yy,
                    R.uniform(2.28,6.7),R.uniform(1.16,1.9),'沟缘灌木')


def terraces(P,data):
    """A broken series of low earthen steps on the northern and southern cuts.

    Intersect an elevation plane and each selected terrain triangle analytically.
    The back of each step intersects the original slope, its lip extends downhill.
    """
    D=P.d
    D.group(65)
    m=D.m
    points,x,y,h,slope,n=data
    pick=(((x< -650.)&(x>-1295.)&(np.abs(y)>645.)&(np.abs(y)<1340.)) |
          ((x>912.)&(x<1500.)&(y<594.)&(y>-919.)))
    level=np.round((h-3.1)/15.2)*15.2+3.1
    pick&=(slope>.146)&(slope<.412)&(np.sin(x*.009-y*.014)+.51*np.cos(y*.023)>-.49)
    pick&=(points[:,:,2].min(1)<level)&(points[:,:,2].max(1)>level)
    reserve=unary_union([D.roads,*D.objects]).buffer(5.,quad_segs=1)
    shapely.prepare(reserve)
    for k in np.flatnonzero(pick):
        triplet=points[k].astype(float)
        q=float(level[k])
        hits=[]
        for i in range(3):
            a,b=triplet[i-1],triplet[i]
            if (a[2]>q)==(b[2]>q):continue
            hits.append(a[:2]+(b[:2]-a[:2])*((q-a[2])/(b[2]-a[2])))
        if len(hits)!=2 or np.linalg.norm(hits[0]-hits[1])<.68:continue
        if reserve.intersects(LineString(hits)):continue
        a,b=hits
        down=n[k,:2]/np.linalg.norm(n[k,:2])
        lip=down*min(2.73,.68/slope[k])
        d=b-a
        if d[0]*lip[1]<d[1]*lip[0]:a,b=b,a
        u,v=a+lip,b+lip
        A=(*a,q+.032); B=(*b,q+.032)
        U=(*u,q+.048); V=(*v,q+.048)
        col='ae9463' if sin((x[k]+y[k])*.008+q)>.3 else '888651'
        m.quad(A,B,V,U,col,RIDGE)
        m.quad(U,V,(*v,q-1.23),(*u,q-1.23),'aa8153',SOIL)


def pylons(P):
    """Open steel lattice and three sagging conductors beyond the market."""
    D=P.d
    D.group(62)
    m=D.m
    last=None
    for x,y in [(1202.,311.),(1356.,281.),(1513.,254.),(1698.,286.),(1874.,303.)]:
        for dy in (0.,15.,-13.,27.,-28.,44.):
            if P.available(rect(x-3.,y+dy-3.,x+3.,y+dy+3.)):
                y+=dy
                break
        else:continue
        bottom=D.ground(x,y)
        D.objects.append(rect(x-1.8,y-1.8,x+1.8,y+1.8))
        def pole(i,t):
            radius=(1.-t)*1.94+.372
            xx=x+radius*cos(pi*.25+i*pi*.5)
            yy=y+radius*sin(pi*.25+i*pi*.5)
            return xx,yy,(bottom+t*27.8 if t else D.ground(xx,yy)-.38)
        for i in range(4):
            for j in range(4):
                a=pole(i,j*.25); b=pole(i,(j+1)*.25)
                m.beam(a,b,.087,'757b77',4,METAL)
                m.beam(a,pole(i+1,(j+1)*.25),.058,'77837d',3,METAL)
                m.beam(b,pole(i+1,(j+1)*.25),.056,'868e88',3,METAL)
        arm=[]
        for side in (-1,0,1):
            ht=bottom+(27.48 if side==0 else 23.83)
            m.beam((x,y,ht-1.61),(x,y+3.54*side,ht),.084,'78817f',4,METAL)
            if side:m.beam((x,y,ht),(x,y+3.54*side,ht),.081,'79827e',4,METAL)
            m.col(x,y+3.54*side,ht-.66,.128,.71,'4f6669',5,m=METAL)
            arm.append(np.array([x,y+3.54*side,ht-.66]))
        if last is not None:
            for a,b in zip(last,arm):
                p=a
                for t in np.linspace(.1,1.,10):
                    q=a+(b-a)*t-np.array([0.,0.,t*(1.-t)*15.])
                    m.beam(p,q,.031,'525959',3,METAL)
                    p=q
        last=arm


def basin(D):
    P=Plots(D)
    settlement(P)
    D.group(64)
    data=land_colour(D)
    fields_near(P)
    windbreaks(P)
    southern_planting(D)
    terraces(P,data)
    pylons(P)
