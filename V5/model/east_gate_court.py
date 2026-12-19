"""Current eastern entrance forecourt, based on the supplied winter sequence."""
from common import *
from streets import pave


def build(g):
    hatch(g)
    studs(g)
    approach_islands(g)
    marker(g)
    for s in (-1,1):
        star_lamp(g,s)
        verge_mast(g,s)


def star_lamp(g,s):
    """The two tall, radially branched fixtures inside the gates."""
    m = g.m
    x,y = 657.96,-105.18+s*28.73
    b = float(z(x,y))
    g.foot.append(Point(x,y).buffer(.292,quad_segs=3))
    for low,length,r,rt,col in [(-.317,.575,.369,.369,'858176'),
                                 (.243,.201,.271,.207,'ddd9c9'),
                                 (.435,2.13,.172,.141,'edeadf'),
                                 (2.534,9.227,.137,.092,'d7d9cf'),
                                 (11.737,.284,.186,.249,'7c8886'),
                                 (11.992,.678,.182,.157,'465154')]:
        m.col(x,y,b+low,r,length,col,10,rt,METAL)
    for j in range(6):
        a = pi*j/3.+.213
        F = Face(m,x,y,b,a)
        F.beam((.073,0,12.26),(.889,0,13.063),.069,'788486',7)
        F.beam((.889,0,13.063),(1.912,0,13.885),.051,'adb3ac',7)
        F.beam((.081,0,11.896),(.704,0,12.86),.034,'465154',6)
        F.block(2.08,0,13.808,.8,.33,.195,'536368',METAL,cap='899499')
        F.block(2.08,0,13.779,.681,.285,.041,'fbeebf',LIGHT)


def verge_mast(g,s):
    """Low over-road equipment on the two outer edges of the yellow box."""
    m = g.m
    x = 709.64
    road = m.road_mask.intersection(LineString([(x,-105.),(x,-105.+s*35.)]))
    if road.is_empty:
        return
    y = road.bounds[3 if s>0 else 1]+s*1.139
    b = float(z(x,y))
    F = Face(m,x,y,b,-s*pi*.5)
    g.foot.append(Point(x,y).buffer(.191,quad_segs=4))
    m.col(x,y,b-.26,.173,.596,'8b918d',8,m=METAL)
    m.col(x,y,b+.322,.094,5.045,'d2d6cc',8,.066,METAL)
    F.beam((0.,0,5.174),(3.687,0,5.387),.059,'d5d9d4',7)
    F.beam((0.,0,4.444),(1.017,0,5.243),.041,'bbc0c0',7)
    for u in (.921,2.973):
        F.block(u,0,5.176+u*.057,.236,.406,.207,'9fa8a2',METAL)
        for sign in (-1,1):
            F.block(u,.208*sign,5.208+u*.057,.148,.026,.108,'223236',GLASS)


def marker(g):
    """Small blue freestanding board at the north end of the wall planter."""
    F = g.f
    u,d = 9.448,2.272
    g.foot.append(g.rect(u,d,.763,.584))
    F.block(u,d,-.052,.763,.582,.241,'944637',METAL)
    for sign in (-1,1):
        a = u+sign*.303
        F.block(a,d,.156,.04,.047,1.32,'b6c0b7',METAL)
        F.beam((a,d,.773),(a,d+sign*.239,.104),.017,'b9c5bd',5)
    F.block(u,d,.456,.749,.063,1.044,'c6cec6',METAL)
    F.block(u,d,.493,.684,.075,.965,'416f91',METAL)
    for h in (.586,1.226,1.292):
        F.block(u,d,h,.502,.083,.024,'a4bec4',METAL)


def hatch(g):
    """Continuous two-way diagonal lattice on the entry box, following its kerbs."""
    m = g.m
    road = m.road_mask
    border = Polygon([(690.04,-124.55),(699.4,-124.55),(708.92,-125.18),
                      (718.83,-126.95),(718.83,-82.25),(708.58,-83.64),
                      (699.28,-84.59),(690.04,-84.59)])
    area = border.intersection(road.buffer(-.164,quad_segs=4))
    # Once the camera is rectified, the two dominant spatial frequencies in
    # the image are very close to 0.5 cycles per metre in both ground axes.
    # Union all stripes first to prevent coplanar shimmer at intersections.
    stripes = [area.difference(area.buffer(-.17,join_style=2))]
    for sign in (-1,1):
        for j in range(-21,22):
            v = -104.59+j*2.0
            p = LineString([(688.,v-sign*16.4),(721.,v+sign*16.6)])
            stripes.append(p.buffer(.061,cap_style=2).intersection(area))
    paint = unary_union(stripes)
    pave(m,paint,.019,'e9c556',ROAD)
    # Two parallel short stop lines and a dashed centre line leading west.
    for x,y in [(685.661,-119.43),(689.143,-89.93)]:
        part = rect(x-.128,y-3.363,x+.128,y+3.363)
        pave(m,part.intersection(road),.019,'e8e5d9',ROAD)
    for s in (-1,1):
        v = -119.35 if s<0 else -89.91
        for i in range(4):
            x = 658.7+i*5.174
            y = v+(x-687.)*.028
            p = Polygon([(x,y),(x+2.39,y+.067),(x+2.39,y+.163),(x,y+.096)])
            pave(m,p.intersection(road),.016,'eee9da',ROAD)


def studs(g):
    """Low pale bollards trace the eastward diverging tangents of the circle."""
    for s in (-1,1):
        for x,d in ((733.41,11.54),(735.78,15.47),(737.93,18.64),
                    (740.65,21.53),(743.84,24.17)):
            y = -104.+s*d
            q = Point(x,y)
            while g.m.road_mask.distance(q)<.41 and x<750.:
                x += .139
                q = Point(x,y)
            if x>=750.:
                continue
            h = float(z(x,y))+.114
            g.m.col(x,y,h-.188,.298,.316,'a29b8d',10,.284,ROCK)
            g.m.col(x,y,h+.125,.281,.241,'b0ac9d',10,.246,ROCK)
            g.m.col(x,y,h+.359,.249,.053,'d5ccb8',10,.209,ROCK)
            g.foot.append(q.buffer(.295,quad_segs=3))


def _head(a,inset=0.):
    """West end of the paired tree rows, looking toward the sculpture."""
    return 664.-(6.66-inset)*cos(a), -105.35+(6.51-inset)*sin(a)


def _flower_edge(g):
    """Seasonal interpretation on the low rounded end visible under snow.

    Keep the perennials within the grass edge. The ground-level planting
    dies back to a broken line of small shrubs in the winter scene.
    """
    def width(a):
        return (.97+.30*cos(2*a)+.18*cos(5*a)+.26*cos(9*a))*(1.-.48*(abs(a)*2/pi)**4)
    stations = np.linspace(-pi*.5,pi*.5,67)
    loam = Polygon([_head(a,.17) for a in stations] +
                   [_head(a,.37+width(a)) for a in stations[::-1]])
    pave(g.m,loam,.233,'765235',SOIL)
    # Cluster colour by arc length. Both outer rows taper to grass at the sides.
    rng = random.Random(4138)
    for i,(n,offset) in enumerate(((48,.14),(40,.52),(28,.88))):
        for j in range(n):
            a = pi*((j+.43+.17*(i%2)+rng.uniform(-.09,.09))/n-.5)
            t = width(a)
            if t<(.29,.62,.88)[i]:continue
            x,y = _head(a,.34+t*offset+rng.uniform(-.058,.058))
            if i==2:
                species = 'barberry' if abs(a)<.23 or .73<abs(a)<1.04 else 'box'
                h,w = .418,.835
            else:
                species = ('gold' if cos(5.8*a-.41)>.084 else
                           'pink' if i else 'scarlet')
                h,w = (.28,.55) if not i else (.368,.64)
            g.plant(species,x,y,z(x,y)+.193,h*rng.uniform(.88,1.13),w,'东门内松林花境')


def approach_islands(g):
    """Two ranks of conifers behind the inscription and clipped side gardens."""
    m = g.m
    # The main car approach divides at a rounded taper, leaving the sentry
    # kiosk on a stone verge at the west side of the inscription.
    tail = Polygon([_head(a) for a in np.linspace(pi*.5,-pi*.5,49)] +
                   [(671.59,-111.86),(682.49,-111.32),
                    (683.24,-110.61),(683.24,-99.54),(682.68,-98.84)])
    lawn(g,tail)
    _flower_edge(g)
    for s in (-1,1):
        for i,x in enumerate((663.13,668.91,674.53,680.07)):
            y = -105.27+s*(3.417 if i else 3.24)
            h = [10.74,9.63,8.95,7.69][i] + s*.29
            g.plant('spruce',x,y,z(x,y)+.106,h,11.31-.08*i)
        for x in (668.27,675.27):
            y = -105.37+s*8.22
            if g.m.road_mask.distance(Point(x,y))<.92:
                continue
            planting_well(g,x,y,'locust',7.28)
        side_lawn(g,s)


def lawn(g,outline):
    from paving5 import sidewalls
    m = g.m
    edge = outline.buffer(.126,join_style=1,quad_segs=3)
    inner = outline.buffer(-.116,join_style=1,quad_segs=3)
    pave(m,edge.difference(inner),.271,'ad9c84',ROCK)
    sidewalls(m,edge.boundary,-.145,.271,'98866f',ROCK)
    sidewalls(m,inner.boundary,.146,.271,'96816c',ROCK)
    pave(m,inner,.211,'697d45',TURF)


def planting_well(g,x,y,kind,h):
    b = float(z(x,y))
    q = Point(x,y).buffer(.961,quad_segs=6)
    g.m.extrude(q,b-.159,.32,'8c816e',ROCK,roof='73593e')
    g.m.extrude(q.difference(q.buffer(-.133)),b+.147,.071,'bfae93',ROCK)
    g.plant(kind,x,y,b+.088,h,h*.86)


def side_lawn(g,s):
    # A row of three clipped shrubs and low edging occupies each long side
    # plot. Keep the two through walks on their actual sight lines.
    m = g.m
    y = -105.29+s*34.98
    base = rect(645.32,y-3.05,678.02,y+3.05).buffer(-.98).buffer(.98,quad_segs=5)
    p = base.difference(m.road_mask.buffer(1.23,quad_segs=3))
    walk = LineString([(639.,-105.26+s*30.46),(666.,-105.26+s*31.72),
                       (681.8,-105.26+s*31.44)])
    p = p.difference(walk.buffer(2.21,quad_segs=3))
    if p.is_empty:
        return
    lawn(g,p)
    for j,xx in enumerate((651.61,662.93,674.03)):
        yy = y+s*.94
        if p.distance(Point(xx,yy))>.21:
            continue
        if m.road_mask.distance(Point(xx,yy))<2.4:
            continue
        g.plant('box',xx,yy,z(xx,yy)+.117,2.226-.176*(j%2),3.88)
    for xx in np.linspace(646.7,676.8,27):
        yy = y+s*2.48
        if p.covers(Point(xx,yy)):
            g.plant('barberry',xx,yy,z(xx,yy)+.144,.587,1.402)
