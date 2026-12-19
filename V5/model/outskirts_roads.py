"""Join clipped campus roads to OSM ways, then continue selected axes into the valley.

The old road data have no bridge survey. Decks, road widths and the unsurveyed
parts of the road graph are interpretative. See 校外依据.md for the distinction.
"""
from common import *
from paving5 import pave
from terrain5 import SOIL_DROP, GroundSurface
from streets import at, smooth, pts_lines

ASPHALT='566169'
PAINT='e8e4cd'
EAST=np.asarray(fields[398946714][2][::-1]+[[4430.,-37.3]])
XUEFU=LineString([(806.03,-36.32),*fields[166831024][2][:2]])
GATE=LineString(EAST[:4])
MARKET=[(1328.,-85.82),(1317.,-28.),(1298.,28.),(1276.,80.),(1264.5,115.4),
        (1269.,146.),(1300.5,187.),(1375.,227.),(1505.,230.),(1635.,235.)]
SPANS=[(1020.,1312.),(1344.,1540.)]


def east(x):
    return float(np.interp(x,*EAST.T))


def avenue(y):
    return float(np.interp(y,[-473.60,-95.64,-36.32],[821.99,808.06,806.03]))


def ribbon(p,w):
    line=p if isinstance(p,LineString) else LineString(p)
    return line.buffer(w*.5,quad_segs=2,cap_style=2,join_style=2,mitre_limit=1.7)


def drape(D,shape,h,c,mat=ROAD):
    """Use the shared SW–NE triangle cuts and the same nominal paving datum."""
    first=len(D.m.blocks)
    pave(D.m,shape,h-SOIL_DROP,c,mat,tol=.003)
    # Near-collinear boundary cuts can collapse on conversion to float32.
    for i in range(first,len(D.m.blocks)):
        v,f,C,G,M=D.m.blocks[i]
        p,q,r=v[f].transpose(1,0,2)
        valid=(q[:,0]-p[:,0])*(r[:,1]-p[:,1])>(q[:,1]-p[:,1])*(r[:,0]-p[:,0])
        if not valid.all():D.m.blocks[i]=(v,f[valid],C[valid],G[valid],M[valid])


def network(D):
    """Restore continuations from the subset, keeping synthetic links separate."""
    pieces=[]
    top=rect(-4200,533,4350,4350)
    bot=rect(-4200,-4350,4350,-530)
    def add(p,w,name,way=None,clip=None,source=None):
        src=source or ('OSM' if way else 'V5 / inferred link')
        line=LineString(p)
        pg=ribbon(line,w)
        if clip is not None:
            line=line.intersection(clip)
            pg=pg.intersection(clip)
        for t in pts_lines(line):
            if t.length>.04:
                D.route(t.coords,w,name,[way] if way else [],src)
        pieces.append(pg)
    names={
        166831004:(13.,'北侧公路'),166831024:(13.,'学府大道'),
        232120952:(5.45,'北坡山道'),232146087:(6.2,'南侧环路'),
        245935917:(5.45,'北侧支路'),367204435:(6.2,'北侧乡道'),
        411937012:(6.2,'西南坡脚路'),443242783:(6.2,'南侧支路'),
        448219467:(5.45,'西南连接'),
    }
    for i,n,k,t,p in layout:
        if k!='highway':continue
        if i not in names and not (370087933<=i<=370087937 or
                408288048<=i<=408288057 or 448219449<=i<=448219466):continue
        w,name=names.get(i,(5.45 if t=='service' else 6.2,'外围支路'))
        if i==232120952:
            # The western return bends south after leaving the original crop.
            p=[[-571.24,217.19],*p[3:]]
            add(p,w,name,i,top.union(rect(-4200.,-400.,-1050.,550.)))
            continue
        add(p,w,name,i,top if max(v for _,v in p)>533 else bot)
    # Keep the last axis point from the east road source instead of using a straight
    # extrapolation of the short approach at the main gate.
    add(EAST[:4],13.,'东门外街',398946714,rect(1020.,-500.,1360.,20.))
    add([(1267.96,-86.72),(1540.,east(1540.)),(1860.,east(1860.)),
         (2310.,-68.),(2660.,-38.),(2940.,-49.),(3260.,-185.),
         (3470.,-338.),(3910.,-478.),(4449.,-516.)],13.,'东向公路')
    add(smooth(MARKET,23.),9.2,'集市街',source='V5 / photographs and route description, inferred')
    # A shoulder road and branches follow the north valley and southern plateau.
    add([(-283.87,563.21),(-287.12,588.86)],5.45,'北侧支路连接')
    add([(200.15,501.93),(232.92,501.74)],6.2,'北侧村口')
    add([(245.65,574.70),(277.21,569.19)],6.2,'北侧村巷')
    # Follow the low basin northwards; a straight extension up the adjacent
    # ridge would climb over 100 m in less than half a kilometre.
    add([(248.29,1987.98),(182.,2160.),(95.,2428.),(47.,2660.),(-91.,3050.),
         (-221.,3230.),(-31.,3320.),(430.,3330.),(325.,3700.),
         (180.,4050.),(-19.,4430.)],12.8,'北向公路')
    add([(-535.91,3507.39),(-603.,3620.),(-647.,3880.),(-499.,4430.)],6.2,'北向乡道')
    add([(733.94,-1274.04),(709.,-1452.),(619.,-1650.),(541.,-1973.),
         (355.,-2450.),(57.,-2990.),(-36.,-3240.),(-86.,-4478.)],13.,'南向公路')
    add([(837.08,-804.12),(852.,-1047.),(833.,-1162.),(733.94,-1274.04)],6.2,'南侧连接路')
    add([(-911.51,-1682.14),(-842.,-2083.),(-652.,-2357.),(-409.,-2420.),(355.,-2450.)],6.2,'坡脚乡道')
    add([(608.27,-903.15),(683.,-899.),(698.,-883.),(701.,-738.),
         (706.,-711.),(724.74,-708.)],6.2,'南侧环路东口')
    add([(367.96,-905.09),(484.,-903.),(608.27,-903.15)],6.2,'南侧环路东段')
    add([(350.3,-617.37),(380.,-606.),(494.,-603.),(723.08,-606.)],5.9,'场地北路')
    # Turn west before the abrupt cross-slope south of the approach. Follow
    # the flatter shelf of the DSM between the two rows at the lower bend.
    add(smooth([(494.,-603.),(490.,-684.),(473.,-705.),(365.51,-706.)],17.),
        5.45,'场地西侧支路')
    add([(-336.96,-1071.),(-226.,-1080.),(-36.,-1076.),(42.,-1055.),(324.,-1062.),
         (467.,-1078.),(606.39,-1081.18)],5.45,'南侧环路内街')
    add([(495.5,523.18),(528.,622.),(570.,810.),(486.,1060.),(190.,1130.)],5.6,'北侧村路')
    # Connection between the northeastern roadside settlements and the valley floor.
    add([(880.,east(880.)),(879.,92.),(848.,230.),(796.,338.),(642.,403.),
         (518.,437.),(452.9,435.)],6.5,'东侧村路')
    add([(1328.,-85.82),(1317.,-240.),(1264.,-742.),(1246.,-1094.),
         (1225.,-1570.),(1180.,-1930.),(1090.,-2258.),(938.,-2450.),
         (825.,-2520.),(640.,-2535.),(355.,-2450.)],10.6,'沟东公路南段')
    add([(1635.,235.),(1620.,598.),(1641.,890.),(1810.,1402.),(1771.5,1995.),
         (1640.,2252.),(1369.,2484.),(1208.,2601.),(976.,2873.),
         (761.,3208.),(627.,3293.),(430.,3330.)],8.,'镇北道路')
    add([(1635.,235.),(1634.,-79.),(1670.,-537.),(1750.,-962.),
         (1860.,-1410.),(2080.,-1700.),(2350.,-2615.),(2680.,-3460.),(3125.,-4478.)],9.4,'镇南道路')
    add([(1635.,235.),(2225.,245.),(2570.,324.),(2958.,395.),(2940.,-49.)],8.,'镇区横街')
    add([(2225.,245.),(2230.,-330.),(2160.,-810.),(2144.,-1532.),(2022.48,-1624.18)],7.2,'镇区纵街')
    add([(1670.,-537.),(2110.,-525.),(2478.,-458.),(2700.,-320.),(2711.,-40.)],7.3,'镇区南街')
    # Turnarounds at mapped dead ends: the western hill service road and
    # a small village lane near the northern boundary of the campus.
    for x,y in ((-1519.41,213.81),(54.08,467.76)):
        pieces.append(Point(x,y).buffer(5.44,quad_segs=4))
    # Tiny rounding slivers at OSM line joins should not become kerbs.
    joined=shapely.set_precision(unary_union(pieces),.002)
    return joined


def bridge(D,xa,xb):
    """Soft transition from ground to a shallow concrete deck over each gully."""
    m=D.m
    n=math.ceil((xb-xa)/7.)
    xx=np.linspace(xa,xb,n+1)
    yy=np.array([east(x) for x in xx])
    current=D.ground(xx,yy)+SOIL_DROP
    t=(xx-xa)/(xb-xa)
    # Clearance is sampled on both kerbs as the channel is oblique to the deck.
    floor=np.maximum.reduce([D.ground(xx,yy+d) for d in (-8.72,0.,8.72)])+.093
    crown=.95*np.sin(t*pi)
    deck=(1.-t)*current[0]+t*current[-1]+crown
    for i in range(1,n):
        deck=np.maximum(deck,floor[i]-.068*np.abs(xx-xx[i]))
    mix=np.clip(np.minimum(t,1.-t)*(xb-xa)/25.,0.,1.)
    deck=np.maximum(deck,floor)
    def p(i,d,h=0):
        x=xx[i]; y=yy[i]+d
        # Blend endpoint crossfalls, instead of sampling the dip underneath a
        # ramp. A metre of clearance below a ramp must never impart a steep
        # grade to the roadway above it.
        base=((1.-t[i])*D.ground(xa,yy[0]+d)+t[i]*D.ground(xb,yy[-1]+d)
              +SOIL_DROP+crown[i])
        return x,y,max(D.ground(x,y)+SOIL_DROP,base+(deck[i]-base)*mix[i])+h
    def edge(i,d,h,v,k,c,mat):
        m.quad(p(i,d,h),p(i+1,d,h),p(i+1,v,k),p(i,v,k),c,mat)
    for i in range(n):
        edge(i,-6.5,0.,6.5,0.,ASPHALT,ROAD)
        edge(i,8.72,-.88,-8.72,-.88,'877b6d',MASON)
        edge(i,-.115,.017,.115,.017,'e5c27b',ROAD)
        for s in (-1,1):
            a,b=sorted((s*6.5,s*8.72))
            edge(i,a,.114,b,.114,'c6baa6',PATH)
            edge(i,s*6.5,0.,s*6.5,.114,'b7ac99',CLAD)
            edge(i,s*8.72,.114,s*8.72,-.88,'ada694',CLAD)
            edge(i,6.01*s-.078,.018,6.01*s+.078,.018,PAINT,ROAD)
            edge(i,8.45*s-.11,1.157,8.45*s+.11,1.157,'dfd7be',METAL)
            for h in (.54,1.):
                edge(i,8.45*s,h,8.45*s,h+.157,'a19c8f',METAL)
    for s in (-1,1):
        d=8.45*s
        for i in range(n+1):
            x,y,b=p(i,d)
            m.box(x,y,b+.07,.235,.325,1.093,'b8b29e',m=CLAD,cap='ebe1c6')
        D.objects.append(ribbon(list(zip(xx,yy+d)),.33))
    for i in range(3,n-1,4):
        x,y,h=p(i,0.)
        if h-D.ground(x,y)<1.32:continue
        m.box(x,y,h-1.31,1.67,16.2,.58,'adab9e',m=CLAD)
        for s in (-1,1):
            b=D.ground(x,y+4.85*s)-1.15
            m.col(x,y+4.85*s,b,.84,max(.4,h-b-1.19),'a4a296',8,m=MASON)
    edge=np.column_stack((xx,yy-8.72))
    outer=Polygon(np.vstack([edge,edge[::-1]+[0.,17.44]]))
    D.walks=D.walks.union(outer.difference(D.roads))
    # Interpolate the same diagonal as the two triangles of each deck quad.
    dd=np.array([-6.5,6.5])
    heights=np.asarray([[p(i,d)[2] for i in range(n+1)] for d in dd])
    return yy,GroundSurface(xx,dd,heights)


def profiles(D,spans):
    from crossings5 import road_profiles
    def sample(x,y):
        level=D.ground(x,y)+SOIL_DROP
        for centres,deck in spans:
            d=y-np.interp(x,deck.x,centres)
            hit=(x>=deck.x[0])&(x<=deck.x[-1])&(np.abs(d)<6.55)
            if hit.any():level[hit]=deck(x[hit],d[hit])
        return level
    road_profiles(D.rows,surface=sample)


def frontage(D):
    m=D.m
    # Keep original asphalt and the existing kerb around the two gate loops.
    plaza=rect(799.92,-138.,810.,-53.)
    extension=unary_union([plaza,ribbon(XUEFU,35.).difference(rect(660.,-154.,799.92,-41.)),
                           ribbon(GATE,37.).intersection(rect(808.,-135.,998.,-40.)),
                           rect(714.,-172.,808.,-154.1),rect(716.,-35.,805.,-19.),
                           ribbon(LineString([(998.,east(998.)),(1020.,east(1020.))]),17.5),
                           rect(818.,-78.,869.,-2.),rect(818.,-181.,871.,-112.)])
    near=extension.difference(unary_union([m.road_mask.buffer(.178,quad_segs=2),
                                         m.walk_mask,D.roads]))
    drape(D,near,.168,'c5b6a2',PATH)
    D.walks=D.walks.union(near)
    # White bars across the north and south arms of the intersection, matched
    # to the eastern shop walk. Positions encode a plausible pedestrian route.
    for y in (-70.,-104.85,-124.,-255.,-381.):
        x=avenue(y)
        for d in np.arange(-5.91,6.21,.89):
            X=x+d
            m.path([(X+.08,y-2.14),(X-.08,y+2.14)],.413,sl(.021),PAINT,ROAD,1.1)
    for x in (824.,904.,959.):
        for d in np.arange(-5.91,6.21,.89):
            y=east(x)+d
            m.path([(x-1.98,y-.04),(x+1.98,y+.04)],.39,sl(.021),PAINT,ROAD,1.)
    # Approach arrows and setback stop lines, without obstructing the bars.
    arrow=Polygon([(-.94,.57),(-.12,.57),(-.12,-1.84),(.12,-1.84),
                   (.12,.57),(.94,.57),(0.,1.96)])
    for y,s in [(-62.,-1),(-113.25,1)]:
        f=Face(m,avenue(y)+s*1.66,y,0.,.03684+(0. if s==1 else pi))
        p=Polygon([f.xyz(a,-b)[:2] for a,b in arrow.exterior.coords])
        drape(D,p,.077,PAINT,ROAD)
        m.path([f.xyz(u,-4.37)[:2] for u in (-1.47,4.38)],.35,
               sl(.024),PAINT,ROAD,1.43)
    for line,start,end,breaks in [(XUEFU,12.,425.,[-70.,-103.,-124.,-255.,-381.]),
                                 (GATE,24.,210.,[824.,904.,959.])]:
        north=line is XUEFU
        for u in np.arange(start,end,5.7):
            x,y,a=at(line,u)
            if north and -132.<y<-62.:continue
            if min(abs((y if north else x)-v) for v in breaks)<4.9:continue
            for v in (0.,-3.2,3.2):
                q=[at(line,s,v)[:2] for s in (u,u+2.78)]
                m.path(q,.137,sl(.016),PAINT if v else 'e9bf6e',ROAD,1.4)
    # Recessed planting strip and sloped apron visible on either side of the
    # east-facing road in the gate panorama.
    for side in (-1,1):
        strip=((837.,875.5),(884.5,895.)) if side==1 else ((837.,895.),)
        for a,b in strip+((911.,952.),(968.,996.)):
            p=[(x,east(x)+side*9.3) for x in (a,b)]
            bed=ribbon(p,2.78).difference(D.roads)
            drape(D,bed,.182,'847451',SOIL)
            for v in (-1.44,1.44):
                m.path([(x,y+v) for x,y in p],.143,sl(.196),'d4c7ae',CLAD,2.3)


def roads(D):
    D.group(60)
    D.roads=network(D)
    gaps=unary_union([rect(a,-120.,b,-53.) for a,b in SPANS])
    surface=D.roads.difference(gaps).difference(D.m.road_mask)
    hill=rect(-1690.,-20.,-493.,711.).union(rect(-1560.,711.,-456.,1050.))
    drape(D,surface.difference(hill),SOIL_DROP,ASPHALT,ROAD)
    drape(D,surface.intersection(hill),SOIL_DROP,'967f63',ROAD)
    spans=[bridge(D,a,b) for a,b in SPANS]
    branch=LineString(smooth(MARKET,23.))
    shopwalk=unary_union([ribbon(branch,14.5),
                          rect(1371.,211.,1513.,242.),
                          rect(1312.,-94.35,1344.,-77.)])
    shopwalk=shopwalk.difference(D.roads)
    drape(D,shopwalk,.168,'c5bca7',PATH)
    D.walks=D.walks.union(shopwalk)
    frontage(D)
    for q in [[(800.,-104.85),(821.,-104.85)],
              [(823.,-81.),(901.,-79.5),(964.,-78.2),(996.,-77.4)],
              [(821.,-122.),(824.,-223.),(827.,-303.),(832.,-451.)],
              [(714.,-164.4),(784.,-164.4),(797.,-156.)]]:
        D.route(q,3.8,'沿街步道',kind='walk')
    profiles(D,spans)
