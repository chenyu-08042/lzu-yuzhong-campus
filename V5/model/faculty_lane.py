"""隆基大道西段 · 菊园至闻欣堂。

实拍 02、03 与拍摄者行走方向确定建筑和道路的相对位置。沿用
OSM 教工宿舍 29、31、30 号和隆基大道，楼层及色彩取自临路样本。
机房轮廓、花木、路灯、减速带与路牌具体里程为估计。干旱实验室
西侧窄屋顶参考学生导览 V4-G，温室的断面、数量和做法属推定。
"""
from math import atan2, cos, sin, hypot, pi
from random import Random

from common import (Face, Model, Point, LineString, Polygon, rect, fields, unary_union,
                    z, CLAD, PATH, ROAD, MASON, GLASS, METAL, LIGHT, sweep)
from landmarks import common as original
from streets import pave
from paving5 import sidewalls

NEAR, BACK, ACROSS = 464554877, 464554878, 464554879
GREENHOUSE = 464554927
REPLACE = (NEAR, BACK, ACROSS, GREENHOUSE)
# The other teacher residences further uphill are outside this observation.
START, NEXT = fields[346706573][2][::-1][:2]
YAW = atan2(NEXT[1]-START[1], NEXT[0]-START[0])
SINE, COSINE = sin(YAW), cos(YAW)
STONE = 'd8d2c7'
LIGHT_WALL = 'efece1'
PEACH = 'e2b9a3'


def axis(east):
    """Northing at a given easting on the straight west part of Longji."""
    return START[1] + (east-START[0])*SINE/COSINE


def point(east, lateral=0.):
    """Point at road station east. Lateral metres are positive to the south."""
    return east+lateral*SINE, axis(east)-lateral*COSINE


def _dorm_frame(key, m=None):
    a,b = fields[key][2][3], fields[key][2][2]
    x,y = .5*(a[0]+b[0]),.5*(a[1]+b[1])
    return Face(m, x, y, 0., atan2(b[1]-a[1], b[0]-a[0]))


def _patch(F,x0,d0,x1,d1):
    return Polygon([F.xyz(u,d)[:2] for u,d in ((x0,d0),(x0,d1),(x1,d1),(x1,d0))])


def _band(x0,d0,x1,d1):
    return Polygon([point(u,d) for u,d in ((x0,d0),(x0,d1),(x1,d1),(x1,d0))])


def _bend(offset):
    """Quarter circle returning into the service street at the road's west end."""
    r = 4.2 + 5.98-offset
    return [point(START[0]+(8.1-r*cos(a))*COSINE, 10.18-r*sin(a))
            for a in (pi*i/36 for i in range(19))]


def _paths():
    n,b,a = [_dorm_frame(k) for k in (NEAR,BACK,ACROSS)]
    return (
        ('教工宿舍29号门前',3.36,[n.xyz(0,.054)[:2],point(n.x,-4.36)]),
        ('教工宿舍31号门前',2.37,[b.xyz(0,.054)[:2],(-280.37,86.41),(-252.51,86.83)]),
        ('教工宿舍30号门前',2.37,[a.xyz(0,.054)[:2],(-223.95,87.24),(-252.51,86.83)]),
        ('桃李食园北侧支路',2.41,[(-312.36,47.),(-311.74,21.07),(-309.05,18.51),
                            (-308.38,-8.96),(-306.59,-11.62),(-298.41,-11.44)]),
        ('配套用房前',1.95,[(-311.88,30.99),(-306.2,31.03)]),
        ('干旱实验室西侧温室',1.83,[(-250.3,2.65),(-236.26,2.65),(-235.41,3.)]),
    )


def aprons():
    """Merge into the main pedestrian layer before kerbs and map masks are cut."""
    paths = [LineString(p).buffer(w*.5,cap_style=2,quad_segs=5) for _,w,p in _paths()]
    x0 = START[0]+8.1*COSINE
    return unary_union([
        *paths, Polygon(_bend(3.09)+_bend(5.99)[::-1]),
        _band(x0,3.14,x0+1.,5.99),
        _band(START[0]+2.83,9.97,START[0]+3.90,13.35),
        _band(-193.96,-5.72,-192.33,-7.61),
        rect(-247.95, .531, -230.62, 5.498),
        _patch(Face(None,-304.67,32.43,0.,YAW-pi*.5),-8.94,.02,8.94,2.59)
    ])


def reserved():
    """Narrow bands leave the existing Wenxin Hall and its side courts intact."""
    return unary_union([_band(-335.3,-11.4,-192.1,11.4),
                        _band(-192.1,4.96,-129.,10.58),_band(-122.,4.96,-87.,10.58),
                        rect(-315.,20.,-294.,42.61),
                        rect(-305.,64.1,-264.,68.51),
                        _band(-195.,-9.21,-189.9,-5.29),
                        _band(-182.74,-8.94,-181.33,-7.45),
                        aprons().buffer(.57,quad_segs=3)])


def _step(F):
    """Low level apron and two treads. No raised edge across the public walk."""
    for d,width,depth,drop,col in ((1.135,5.21,2.29,.129,'b3ab9f'),
                                   (.898,4.93,1.84,0.,'ccc5b8')):
        F.block(0,d,-.724,width,depth,.724-drop,col,PATH)
    for s in (-1,1):
        F.block(s*2.532,1.168,-.54,.235,2.22,.753,'b7b3aa',CLAD,STONE)
        F.block(s*2.532,1.168,.213,.275,2.26,.068,STONE,CLAD)


def _residence(m,key,pg):
    F = _dorm_frame(key,m)
    F.z = float(z(*F.xyz(0.,2.28)[:2]))+.114+.258
    half = .5*hypot(*(b-a for a,b in zip(fields[key][2][3],fields[key][2][2])))
    depth = pg.area/(half*2.)
    rng = Random(key)
    # Horizontal storeys remain level while the exposed plinth follows the slope.
    m.extrude(pg, F.z-1.81,2.27,'ada398',CLAD)
    m.extrude(pg, F.z+.46,5.51,PEACH,MASON)
    m.extrude(pg, F.z+5.97,2.858,LIGHT_WALL,MASON,roof='b7ada0')
    F.block(0,-depth*.5,8.827,half*2+.576,depth+.59,.162,'767671',METAL,'a09a90')
    F.block(0,-depth*.5,8.991,half*2+.655,depth+.644,.105,'605e58',METAL,'918880')
    # White rooftop stair enclosure, with a short rail returning over the top.
    F.block(-half*.29,-depth*.5,9.078,3.31,3.24,1.59,'e9e3d6')
    F.block(-half*.29,-depth*.5,10.665,3.53,3.52,.127,'d5cfc2',CLAD)
    for s in (-1,1):
        u = -half*.29+s*2.433
        for v in (-7.51,-6.43,-5.35,-4.27):
            F.beam((u,v,9.022),(u,v,9.68),.024,'d1d4ca',5)
        F.beam((u,-7.52,9.68),(u,-4.242,9.68),.031,'e4e5de',5)
    for a,dx,dd,length,bays in ((0.,0.,0.,half*2,11),(pi,0.,-depth,half*2,11),
                       (-pi*.5,-half,-depth*.5,depth,3),(pi*.5,half,-depth*.5,depth,3)):
        B=Face(m,*F.xyz(dx,dd),F.a+a)
        for level in range(3):
            h=.837+2.879*level
            for j in range(bays):
                if a==0. and j==bays//2:
                    continue
                u=(length-1.33)*((j+.5)/bays-.5)
                c=rng.choice(('4d5d62','54676a','42525a','424e52','63757e'))
                B.pane(u,.038,h,1.543 if bays>3 else 1.315,1.518,c,2)
                B.block(u,.095,h-.053,1.727 if bays>3 else 1.465,.213,.064,'b1aca2',CLAD)
                if j%4==1 and level==0:
                    B.block(u+.415,.199,h-.39,.807,.385,.374,'d6d2c6',METAL)
                    for row in range(3):
                        B.plate(u+.415,.402,h-.305+.079*row,.692,.029,'7d8583',METAL)
        if bays>3:
            for side in (-1,1):
                u=side*(length*.5-.401)
                B.beam((u,.112,.162),(u,.112,8.86),.053,'b7aca1',6)
                B.beam((u,.128,.416),(u,.306,.164),.054,'9a9b93',6)
        else:
            # Pale circular number medallion. The numeral is not legible in 02.
            u = 1.785 if a<0 else -1.785
            B.beam((u,.0,5.551),(u,.128,5.551),.603,'d8c6b9',22,CLAD)
            B.beam((u,.125,5.551),(u,.163,5.551),.536,'e0d3c5',22,CLAD)
            B.block(0.,.071,.25,length,.183,.192,'bfb6ac',CLAD)
    _step(F)
    F.portal(0,.247,-.012,4.02,3.475,.502,.325,LIGHT_WALL)
    F.block(0,.294,3.364,4.331,.789,.171,'e4e0d6',CLAD)
    F.block(0,.135,-.091,3.38,.168,3.209,'777d78',METAL)
    F.grid(0,.231,.122,3.268,2.758,4,2,'506269','c6c9c4',.067,True)
    for s in (-1,1):
        F.block(s*1.842,.517,1.28,.243,.055,.612,'e7e8dc',METAL)
        F.plate(s*1.842,.547,1.566,.194,.098,'a4aaa8',METAL)
        F.beam((s*.099,.431,.843),(s*.099,.431,1.32),.02,'bbbdb8',6)
    F.block(0,.367,2.559,3.311,.109,.107,'d2d2c8',METAL)
    for j in (1,2):
        F.pane(0.,.088,.81+2.879*j,1.91,1.58,'5c717b',3)
        F.portal(0.,.111,.722+2.879*j,2.208,1.834,.218,.116,
                 'e4ddd1' if j==1 else 'd6d3cb')
    if key==NEAR:
        # A short pale return visible below the western end of the south wall.
        F.block(-half+.76,.303,-1.18,1.52,.651,1.57,'aba598',CLAD,STONE)
    return pg


def _service(m):
    # The service building lies in the open wedge north of Taoli. Its doors
    # face the photographer. No exact footprint or use is recorded in OSM.
    H = Face(m,-304.67,32.43,float(z(-304.67,32.43))+.122,YAW-pi*.5)
    w,d=17.04,7.04
    H.block(0,-d*.5,-1.308,w,d,2.018,'a49e98',CLAD)
    H.block(0,-d*.5,.709,w,d,2.816,'d7a68f')
    H.block(0,-d*.5,3.524,w+.36,d+.357,.172,'8d8377',METAL)
    H.block(0,-d*.5,3.688,w+.44,d+.421,.063,'bbb2a4',METAL)
    for i,u in enumerate((-6.22,-2.177,2.177,6.22)):
        H.block(u,.041,-.044,1.663,.159,2.248,'756b63',METAL)
        H.block(u,.172,.033,1.541,.116,2.108,'7c8079' if i%2 else '6e716e',METAL)
        H.block(u,.254,.996,.038,.051,1.131,'676f6e',METAL)
        H.plate(u,.249,1.609,.294,.143,'e2dbcc',METAL)
        H.plate(u,.062,2.575,2.131,.65,'3b4040',METAL)
        for j in range(6):
            H.plate(u,.091,2.594+.102*j,2.081,.036,'656768',METAL)
        H.block(u-1.381,.061,2.606,.648,.095,.628,'ecddce',CLAD)
        H.plate(u-1.381,.117,2.674,.533,.489,'525e61',GLASS)
    for s in (-1,1):
        B=Face(m,*H.xyz(s*w*.5,-d*.5),H.a+s*pi/2)
        for j in (-1,1):
            B.pane(j*1.336,.047,1.58,1.747,1.041,'56666d',2)
        B.beam((2.769,.083,-.374),(2.769,.083,3.592),.051,'afa594',6)
    return _patch(H,-w/2,0.,w/2,-d)


def _glasshouse(m,pg):
    """Low framed houses along the west side of the dryland group."""
    x0,y0,x1,y1 = pg.bounds
    north = rect(x0,5.51,x1,22.28)
    for part in (pg,north):
        lo,bt,hi,tp = part.bounds
        r = (hi-lo)*.5
        mid = (hi+lo)*.5
        b = float(z(mid,(bt+tp)*.5))+.111
        steel = 'cdd6d3'
        m.extrude(part,b-.975,1.315,'b3aba0',CLAD)
        m.extrude(part,b+.34,1.786,'7f9c98',GLASS)
        # Each roof is separate from its sidewall. Ribs run across the
        # short span and horizontal purlins carry through to the gables.
        def at(k,y,dr=.0):
            p = pi*k/16
            return mid+(r+dr)*cos(p), y, b+2.126+(2.296+dr)*sin(p)
        for k in range(16):
            m.quad(at(k,bt),at(k,tp),at(k+1,tp),at(k+1,bt),
                   ('86aaa9','91adab','94afb1','9ab7b6')[k%4],GLASS)
            if k%2==0:
                m.beam(at(k,bt,.021),at(k,tp,.021),.033,steel,4,METAL)
        for y in (bt,tp):
            v = [at(k,y) for k in range(17)]
            m.surface(v,[(0,k,k+1) if y==bt else (0,k+1,k) for k in range(1,16)],
                      '789c9e',GLASS)
            for k in range(2,15,2):
                p=at(k,y)
                m.beam((p[0],y,b+2.12),p,.039,steel,4,METAL)
            a = 0 if y==bt else pi
            F = Face(m,mid,y,b,a)
            F.grid(0,.082,.068,2.225,2.412,2,2,'597476',steel,.07,True)
            F.block(0,.075,2.49,2.41,.285,.118,'dfe0d7',METAL)
        count=round((tp-bt)/2.88)
        for j in range(count+1):
            y=bt+j*(tp-bt)/count
            sweep(m,[at(k,y,.022) for k in range(17)],[.052]*17,steel,n=4)
            for x in (lo,hi):
                m.box(x,y,b+.281,.097,.107,1.891,steel,m=METAL)
        for x in (lo,hi):
            for h in (.34,1.268,2.12):
                m.box(x,(bt+tp)*.5,b+h,.127,tp-bt+.086,.076,steel,m=METAL)
    return [pg,north]


def _markings(m):
    # A shallow segmented speed bump. Every row takes the crossfall from
    # the DEM/road fit. A small clear margin remains at both gutters.
    x0=-322.81
    def pt(x,d,h):
        x,y=point(x,d)
        return x,y,float(z(x,y))+h
    for j in range(17):
        p,q = (7.14*(i/17.-.5) for i in (j,j+1))
        profile = [(-.209,.003),(-.124,.041),(.0,.055),(.124,.041),(.209,.003)]
        for (u,h),(v,k) in zip(profile,profile[1:]):
            m.quad(pt(x0+u,p,h),pt(x0+u,q,h),pt(x0+v,q,k),pt(x0+v,p,k),
                   '4d4941' if j%2==0 else 'dbab51',ROAD)
    # The next crossing and the thin yellow road line appear in photo 03.
    for j in range(9):
        v=.847*(j-4)
        pave(m, _band(-194.68,v-.203,-191.35,v+.203), .021,'e8e4cf',ROAD)
    for x in (-220.5,-212.2,-203.9,-181.71,-173.41,-165.11,-156.81,-148.51,-140.21):
        pave(m,_band(x,-.058,x+3.19,.058),.012,'d0aa60',ROAD)
    pave(m,_band(-194.17,-3.67,-191.72,-3.42),.026,'31393d',ROAD)
    for j in range(14):
        x=-194.11+j*.177
        pave(m,_band(x,-3.67,x+.049,-3.42),.029,'7c8283',ROAD)


def _pavers(m,x0,bed):
    # A short basket-weave paving sample along the photographed bend.
    # Warp the brick bed around the same centre as its kerb. Pairs of
    # stretcher bricks turn by 90 degrees in alternate squares.
    rng=Random(291)
    colours=('883f36','954c3e','a75743','914637','a65947','a35141')
    size=.568
    def corner(u,d):
        if u<0:
            a=u/5.19
            u,d=(10.18-d)*sin(a),10.18-(10.18-d)*cos(a)
        x,y=point(x0+u*COSINE,d)
        return x,y,float(z(x,y))+.138
    for i in range(-14,31):
        for j in range(3):
            for k in range(2):
                w,b=(size,.5*size) if (i+j)%2 else (.5*size,size)
                u=i*size+(size-w)*k
                d=4.144+j*size+(size-b)*k
                points=[corner(u+.008,d+.008),corner(u+.008,d+b-.008),
                        corner(u+w-.008,d+b-.008),corner(u+w-.008,d+.008)]
                brick=Polygon([p[:2] for p in points])
                col=rng.choice(colours)
                if bed.covers(brick):
                    m.quad(*points,col,PATH)
                else:
                    pave(m,brick.intersection(bed),.138,col,PATH)


def _sidewalks(m):
    x0=START[0]+8.1*COSINE
    pieces = [Polygon(_bend(3.124)+_bend(5.969)[::-1]),
              _band(START[0]+2.89,10.18,START[0]+3.892,13.31)]
    for s in (-1,1):
        for a,b in ((x0,-255.72),(-247.82,-190.69)):
            pieces.append(_band(a,s*4.105,b,s*5.969))
    red=unary_union(pieces).intersection(m.walk_mask).difference(m.road_mask.buffer(.185))
    pave(m,red,.129,'985b4f',PATH)
    _pavers(m,x0,red)
    # Pale individual coping blocks trace the outside of the red walkway.
    edge=unary_union([_band(a,s*5.876,b,s*6.013) for s in (-1,1)
                      for a,b in ((x0,-255.72),(-247.82,-190.69))]+[
                        Polygon(_bend(5.876)+_bend(6.013)[::-1])])
    paths = unary_union([LineString(p).buffer(w*.5+.23) for _,w,p in _paths()])
    edge=edge.difference(paths).difference(m.road_mask.buffer(.19))
    pave(m,edge,.19,STONE,PATH)
    sidewalls(m,edge.boundary,-.068,.19,'b3a694',PATH)
    # Narrow pale guiding strips at the schoolhouse entries.
    for _,w,line in _paths()[:3]:
        for sign in (-1,1):
            side=LineString(line).offset_curve(sign*(w*.5-.067))
            stripe=side.buffer(.045,cap_style=2).intersection(m.walk_mask)
            pave(m,stripe,.143,'d2c4ab',PATH)
    for x in (-309.34,-306.98,-304.62):
        # Three low pale blocks beyond the right walkway, never in its path.
        px,py=point(x,7.21)
        F=Face(m,px,py,float(z(px,py))-.077,YAW)
        F.block(0.,0.,-.033,.588,.449,.458,'d1ccbc',CLAD,STONE)


def _lamps(m):
    # Simple shoulder-mounted lamps with a dark shoe and green painted base.
    for sign in (-1.,1.):
        for x in ((-321.47,-297.55,-267.02,-233.45,-206.36) if sign>0 else
                  (-318.46,-290.55,-263.77,-238.92,-210.5)):
            px,py=point(x,sign*6.193)
            F=Face(m,px,py,float(z(px,py)),YAW)
            F.block(0.,0.,-.181,.315,.306,.272,'aaa596',CLAD)
            m.col(px,py,F.z+.079,.094,1.331,'357665',8,.081,METAL)
            m.col(px,py,F.z+1.401,.081,4.862,'e8e4d8',8,.049,METAL)
            F.beam((0.,0.,5.869),(0.,-sign*1.19,6.297),.044,'e3e4de',6)
            F.block(0.,-sign*1.363,6.216,.273,.766,.126,'86908d',METAL)
            F.block(0.,-sign*1.363,6.187,.202,.599,.041,'ebe8ce',LIGHT)
    # In 03 two thin lines cross the road west of the hall. Both poles
    # stand behind the walk and outside either side court.
    ends=[]
    for side in (-1,1):
        x,y=point(-182.05,side*8.18)
        h=float(z(x,y))+6.116
        ends.append((x,y,h))
        m.col(x,y,h-6.37,.101,6.572,'a79987',8,.073,METAL)
        m.box(x,y,h-.078,1.09,.102,.114,'66665a',YAW,METAL)
    for offset in (-.26,.26):
        def cable(f):
            a,b=ends
            x,y,h=(p*(1-f)+q*f for p,q in zip(a,b))
            return x+offset*COSINE,y+offset*SINE,h-.245*4*f*(1-f)
        for j in range(10):
            m.beam(cable(j/10),cable((j+1)/10),.016,'555351',4,METAL)
    # Service wires against the sky behind the older dwellings.
    for d in (11.19,11.73):
        points=[(-328.34,6.22),(-296.67,6.61),(-263.83,6.22)]
        for j,(x,h) in enumerate(points):
            px,py=point(x,-d)
            if d==11.19:
                m.col(px,py,z(px,py)-.26,.087,h+.56,'a49e90',8,.065,METAL)
                m.box(px,py,z(px,py)+h-.051,.091,1.469,.104,'686b65',YAW,METAL)
            if not j:
                continue
            start,level=points[j-1]
            a=point(start,-d)
            last=(*a,z(*a)+level)
            for k in range(1,11):
                f=k/10.
                q=point(start+(x-start)*f,-d)
                now=(*q,(z(*a)+level)*(1-f)+(z(px,py)+h)*f-.26*4*f*(1-f))
                m.beam(last,now,.013,'49504e',4,METAL)
                last=now


def _wayfinding(m):
    """Blue junction pylon, blades and a schematic map at the west corner."""
    x,y=point(-192.84,-6.721)
    F=Face(m,x,y,z(x,y)+.114,YAW-pi*.5)
    blue,white='24608c','eaece6'
    F.block(0,0,-.19,.863,.226,2.841,blue,METAL)
    F.block(0.,.012,2.62,.889,.272,.066,'c0cccd',METAL)
    for k in (0,1):
        B=Face(m,x,y,F.z,F.a+pi*k)
        B.plate(0,.125,1.58,.683,.68,'95c3cd',METAL)
        for j in range(5):
            for i in range(3):
                B.plate((i-1)*.195,.135,1.63+j*.118,.155,.061,
                        '4c8b9d' if (i+j)%3 else '62936e',METAL)
        B.type('闻欣堂',0,.147,2.421,.12,.169,white)
        B.type('Wenxin Hall',0,.147,1.45,.062,.051,white)
        B.plate(0.,.14,.416,.065,.664,white,METAL)
        for s in (-1,1):
            B.beam((0.,.147,1.127),(.163*s,.147,.935),.026,white,5)
    F.block(-.424,0,2.688,.072,.114,.515,'d1d6d1',METAL)
    F.block(-.807,.014,2.823,1.69,.129,.367,blue,METAL)
    F.plate(-.807,.094,2.829,1.675,.141,white,METAL)
    F.type('隆基路',-.809,.112,3.073,.13,.241,white)
    F.type('Longji Road',-.809,.111,2.902,.077,.064,blue)
    F.block(-1.06,.006,2.265,1.23,.122,.348,white,METAL)
    F.type('闻欣堂',-1.042,.081,2.456,.131,.205,blue)


def building(m,key,pg):
    """Replace only the selected periphery entries. Preserve all other randomness."""
    ghost=Model()
    ghost.rng=m.rng
    if key==GREENHOUSE:
        label='32 · 校园配套 · 4927'
        col=m.rng.choice(('ddceb1','bd957b','d8c8b4','cfb79e','c7b39a'))
        roof=m.rng.choice(('aaa38f','839199','bfae95','ada89b'))
        original(ghost,pg,label,7.05,2,col,roof=roof)
    else:
        label='31 · '+fields[key][0]+' · '+str(key)[-4:]
        col=m.rng.choice(('d0b794','ba9174','d7bfa5','ddc49e'))
        original(ghost,pg,label,16.04,5,col,'dorm')
    previous=m.rng
    m.rng=Random(key)
    try:
        m.group(label)
        if key==GREENHOUSE:
            return _glasshouse(m,pg)
        solids = [_residence(m,key,pg)]
        if key==NEAR:
            solids.append(_service(m))
            _sidewalks(m)
            _markings(m)
            _lamps(m)
            _wayfinding(m)
        return solids
    finally:
        m.rng=previous


def plant(m):
    """The V5 locust and willow prototypes already carry whitewashed trunks."""
    rng=Random(2931)
    avoid=unary_union([m.walk_mask,m.road_mask])
    def add(t,p,h,w=1.):
        if avoid.distance(Point(p))<.16:
            return
        m.plants.append([t,*p,m.ground_z(*p)-.098,h,w,'隆基大道西段'])
    for sign in (-1,1):
        for i,x in enumerate((-326.5,-317.54,-309.11,-300.61,-292.65,-280.93,
                              -272.71,-264.8,-258.44,-245.06,-237.35,-229.62,
                              -222.19,-214.43,-206.84,-199.91)):
            px=x+(.92 if sign>0 else 0.)
            add('locust',point(px,sign*(7.61+.33*cos(i))),
                rng.uniform(10.8,13.87),rng.uniform(.876,1.04))
        for i in range(145):
            x=-327.+i*.907
            if -257.41<x<-246.13 or (sign>0 and -313.95<x<-302.79):
                continue
            if sign<0 and (-287.15<x<-282.63 or -195.<x):
                continue
            add('barberry' if i%6 else 'box',point(x,sign*6.554),
                rng.uniform(.574,.722),rng.uniform(1.49,1.74))
    # A low clipped hedge returns around the corner. Keep the path open.
    for j,pos in enumerate(_bend(6.74)[::3]):
        add('barberry' if j%3==1 else 'box',pos,.76,1.71)
    for x in (-180.17,-171.91,-163.66,-155.49,-147.14,-138.53,-131.03,
              -119.45,-111.21,-103.71,-95.39,-87.95):
        add('willow',point(x,7.53),rng.uniform(10.36,13.23),.92)
    for x in (-216.4,-209.3,-203.5,-197.7):
        add('willow',point(x,-10.45),rng.uniform(9.56,12.24),.954)
