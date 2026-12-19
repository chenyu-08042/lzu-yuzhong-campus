"""The name-wall planting, separate court island, walk-in route and street edges."""
from common import *
from east_gate_letters import roundel
from streets import pave


CENTRE = (730.,-104.)
RADIUS = 10.65
GRANITE = 'a57c66'
TRIM = 'ceae90'
EARTH = '65452e'


def _bed(g,outer,base,height,lip=.132):
    """Stepped stone retaining wall, projecting rim and an actual soil surface."""
    m = g.m
    foot = outer.buffer(.059,join_style=2)
    g.foot.append(foot)
    toe = .215 if height<.4 else .124
    m.extrude(foot,base-.273,.273+toe,'88614f',ROCK,roof='ad876f')
    m.extrude(outer,base+toe-.016,height-toe-.079,GRANITE,ROCK,roof=EARTH)
    cap = outer.buffer(.046,join_style=2)
    open_area = outer.buffer(-lip,join_style=2)
    m.extrude(cap.difference(open_area),base+height-.11,.11,'b28c70',ROCK,roof=TRIM)
    m.roof(open_area,base+height-.057,EARTH,SOIL)


def wall_beds(g):
    """The narrow planted trough touches the wall, not the circular island."""
    F,rng = g.f,g.rng
    # Close-set returns, eased ends and a lower inner layer of masonry.
    outer = g.area([(-9.132,.842),(9.132,.842),(9.132,2.134),(8.922,2.361),
                    (8.381,2.437),(-8.381,2.437),(-8.922,2.361),(-9.132,2.134)])
    _bed(g,outer,g.base,.894)
    for j in range(18):
        F.block((j-8.5)*.931,2.446,.143,.914,.021,.612,
                tone('ad826b',rng.uniform(.928,1.038)),ROCK)
    # Short cap stones retain the edge in silhouette even in winter.
    for j in range(14):
        F.block((j-6.5)*1.194,2.399,.881,1.184,.193,.025,
                tone('d2b196',rng.uniform(.964,1.033)),ROCK)
    # Three staggered ribbons. The outer two are low so they do not obscure
    # the lower brush tips as seen at eye level from the public forecourt.
    for row, (depth,spacing,h) in enumerate([(1.175,.444,.412),(1.652,.411,.349),(2.067,.383,.286)]):
        count = round(17.56/spacing)
        for j in range(count):
            u = ((j+.5)/count-.5)*17.66+rng.uniform(-.045,.045)
            d = depth+.068*sin(u*.923+row*.4)+rng.uniform(-.036,.036)
            patch = round((u+9.04)/2.97)
            kind = ('box' if j%3 else 'barberry') if row==0 else (
                ('pink' if patch%3==0 else 'scarlet') if row==1 else
                ('scarlet' if patch%3==0 else 'gold'))
            x,y,b = F.xyz(u,d,.808)
            g.plant(kind,x,y,b,h*rng.uniform(.91,1.103),spacing*1.435)
    # A low hedge leaves an inspection space at the foot of the wall,
    # in front of the new double rank of evergreen trees.
    rear = g.area([(-9.391,-.844),(-9.391,-1.81),(-8.99,-2.222),(-7.55,-2.326),
                   (-5.86,-2.266),(-3.62,-2.603),(0,-2.681),(3.62,-2.603),
                   (5.86,-2.266),(7.55,-2.326),(8.99,-2.222),(9.391,-1.81),(9.391,-.844)])
    _bed(g,rear,g.base,.506,.115)
    for j in range(30):
        u = (j-14.5)*.598
        x,y,b = F.xyz(u,-1.492,.417)
        g.plant('barberry' if j%10 in (4,5) else 'box',x,y,b,
                .609+.113*cos(u*.969),.947)
    for j in range(37):
        u = (j-18)*.476
        x,y,b = F.xyz(u,-1.897-.334*math.exp(-(u*.217)**2),.412)
        g.plant('pink' if j%9<3 else 'gold',x,y,b,rng.uniform(.277,.366),.578)


def island(g):
    """Low ring, recessed green field and a raised stone roundel.

    The newer winter view gives the sector edges, including the low
    burgundy crescent on the street side. Annuals are interpretive.
    """
    x,y = CENTRE
    h = float(z(x,y))+.114
    m,rng = g.m,g.rng
    outer = Point(x,y).buffer(RADIUS,quad_segs=42)
    g.foot.append(outer)
    # The ring and soil are separate. The slight crown drains towards the kerb.
    m.extrude(outer,h-.158,.369,'9a715c',ROCK,roof=EARTH)
    m.extrude(outer.difference(outer.buffer(-.31)),h+.201,.12,
              'b08970',ROCK,roof='bd9a82')
    segs = 84
    for j in range(segs):
        a = 2*pi*j/segs
        b = 2*pi*(j+1)/segs
        def xy(r,v):
            return x+r*cos(v),y+r*sin(v)
        def level(r,v):
            return *xy(r,v),h+.215+.0214*(10.4-r)
        wedge = Polygon([xy(RADIUS+.027,a+.0006),xy(RADIUS+.027,b-.0006),
                         xy(RADIUS-.287,b-.0006),xy(RADIUS-.287,a+.0006)])
        m.extrude(wedge,h+.311,.054,tone('b38a71',rng.uniform(.94,1.047)),ROCK,roof='c7a68a')
        m.quad(level(10.353,a),level(10.353,b),level(4.78,b),level(4.78,a),
               tone('7d934c',rng.uniform(.972,1.023)),TURF)
    roundel(m,x,y,h+.884)
    # The campus-facing part is markedly higher and stays green in the
    # winter view. The lower street-facing crescent follows a bowed chord.
    # Do not paint all the way around the island with concentric flower rings.
    for j,(radius,step) in enumerate([(5.35,.755),(6.085,.826),(6.874,.864),
                                       (7.75,.904),(8.63,.932),(9.635,.967)]):
        n = round(2*pi*radius/step)
        for k in range(n):
            a = 2*pi*(k+.47*(j%2)+rng.uniform(-.147,.147))/n
            r = radius+rng.uniform(-.142,.142)
            u,v = r*cos(a),r*sin(a)
            green = u<1.99+.617*cos(.233*v)+.118*sin(1.07*v)
            root = h+.171+.0214*(10.4-r)
            # Shrub volume lifts the west half behind the seal. Near the
            # inner rim the top falls away to keep the raised type visible.
            rise = (.48,.687,.82,.89,.863,.746)[j]
            ht = (rise if green else .347+.038*cos(a*4))*rng.uniform(.90,1.133)
            kind = 'box' if green else 'barberry'
            g.plant(kind,x+u,y+v,root,ht,step*1.575,'东门校徽岛')
            # Small warm-colour drifts break up the foliage in flower.
            # These prototypes die back in the winter scene.
            if not green and j in (2,3,4) and k%7!=3:
                name = 'pink' if (k//5+j//2)%4==2 else 'scarlet'
                g.plant(name,x+u+.078,y+v-.082,root+.019,.452+.044*cos(1.4*v),step*1.147,'东门校徽岛')
            if green and j==5 and abs(v)>6.73 and k%6<4:
                g.plant('gold',x+u+.351*cos(a),y+v+.351*sin(a),root,.691,.575,'东门校徽岛')
    # The lights are outside the flowers and below their tops. Fixtures
    # are independent of the viewer's time-of-day illumination.
    for i in range(12):
        a = 2*pi*i/12
        u,v = x+10.118*cos(a),y+10.118*sin(a)
        m.col(u,v,h+.19,.102,.147,'50524c',8,m=METAL)
        m.col(u,v,h+.334,.08,.016,'ffe4a5',8,m=LIGHT)


def lamp(g,x,y,s):
    """Slender white swan-neck poles and their shorter curved inner brace."""
    m = g.m
    b = z(x,y)
    F = Face(m,x,y,b,pi/2 if s<0 else -pi/2)
    for h,r,l,rt,col in [(-.275,.199,.558,.17,'8e8d80'),(.271,.134,.977,.102,'dedfcd'),
                         (1.24,.099,5.721,.063,'e0e1d9')]:
        m.col(x,y,b+h,r,l,col,8,rt,METAL)
    for p,r in [([(-.01,5.125),(-.23,5.766),(-.371,6.27),(-.33,6.668),
                  (.047,7.035),(.676,7.322),(1.332,7.495),(1.77,7.57)],.049),
                ([(-.04,5.64),(.184,5.201),(.176,4.778),(.012,4.48)],.034)]:
        sweep(m,[F.xyz(u,0,h) for u,h in p],[r]*len(p),'e5e4da',METAL,6)
    F.block(1.834,0,7.486,.935,.315,.163,'a7b2b1',METAL)
    F.block(1.832,0,7.459,.791,.288,.043,'ffe8b1',LIGHT)
    g.foot.append(Point(x,y).buffer(.157,quad_segs=4))


def trees(g,s):
    """Two ranks outside each curving road, with light at the curb side."""
    m,rng = g.m,g.rng
    y0 = g.f.y
    for x in (710.2,718.,726.5,734.,741.6,749.6,757.2,764.8,772.8,780.8,788.8,796.2):
        # End the query before the detached service road along the shops.
        road = m.road_mask.intersection(LineString([(x,y0),(x,y0+52*s)]))
        if road.is_empty:
            continue
        edge = road.bounds[3 if s>0 else 1]
        # Never put a trunk in the pedestrian connection or a vehicle lane.
        for j in (0,1):
            xx = x+(2.1 if j else 0)+rng.uniform(-.71,.71)
            yy = edge+s*((6.81 if not j else 12.04)+rng.uniform(-.52,.68))
            if not 674<xx<798 or not -154<yy<-56:
                continue
            q = Point(xx,yy)
            if m.walk_mask.distance(q)<.91 or m.road_mask.distance(q)<3.28:
                continue
            kind = rng.choice(('juniper','spruce','poplar','maple')) if j else 'locust'
            ht = rng.uniform(6.22,9.11) if j else rng.uniform(6.192,8.061)
            g.plant(kind,xx,yy,z(xx,yy)-.106,ht,ht*rng.uniform(.904,1.052))
            for k in range(rng.randint(0,3)):
                a = xx+(k-1)*1.6
                b = yy-s*rng.uniform(1.21,2.36)
                p = Point(a,b)
                if m.road_mask.distance(p)>1.12 and m.walk_mask.distance(p)>.756:
                    g.plant('barberry' if k==1 else 'box',a,b,z(a,b)-.088,rng.uniform(.58,.92),1.738)
    # Whitewashed trunks and their unpaved surrounds continue beside the gate.
    for u,d in ((43.6,-9.47),(47.045,15.37),(43.72,20.67),
                (35.2,11.77),(39.31,14.44),(34.28,18.48),
                (38.49,21.91),(33.87,24.88)):
        x,y = g.f.x+d,y0+s*u
        if m.road_mask.distance(Point(x,y))<2.:
            continue
        h = z(x,y)+.114
        well = Point(x,y).buffer(1.197,quad_segs=7)
        m.extrude(well,h-.306,.388,'a59781',ROCK,roof='776248')
        m.extrude(well.difference(well.buffer(-.148)),h+.079,.072,'c1af9d',ROCK)
        g.plant('locust' if d>0 else 'spruce',x,y,h+.029,rng.uniform(6.373,8.225),6.874)
        for j in range(8):
            a = j*pi/4
            g.plant('box',x+.706*cos(a),y+.706*sin(a),h+.056,.388,.69)


def paving(g):
    """Drape accent bands on the existing triangulated grade, kerbs and drives."""
    from paving5 import sidewalls
    m = g.m
    road = m.road_mask
    # The public pedestrian connection extends between the diverging drives
    # to the west sidewalk of 学府大道. End at the agreed forecourt seam.
    link = Polygon([(765,-113.38),(781.9,-109.622),(800.,-108.849),
                    (800.,-88.913),(780.646,-90.148),(766.52,-94.23)])
    new = link.difference(road).difference(m.walk_mask)
    pave(m,new,.114,'c4bfb4',PATH)
    edge = new.boundary.difference(m.walk_mask.buffer(.009,quad_segs=2))
    edge = edge.intersection(rect(764.,-115.,799.91,-86.))
    sidewalls(m,edge,-.064,.114,'a99986')
    m.walk_mask = m.walk_mask.union(new)
    domain = rect(673,-153.9,800,-56.6)
    walks = m.walk_mask.intersection(domain).difference(road.buffer(.207,quad_segs=3))

    # Two restrained paving bands remain east of the traffic box.
    for x,w in [(753.25,1.501),(770.79,1.416)]:
        a = -104.+.038*(x-730.)
        for half,offset,clr in [(w*.5,.009,'a19a8c'),(w*.398,.017,'b1aa98')]:
            p = rect(x-half,a-36.,x+half,a+36.)
            pave(m,p.intersection(walks),.114+offset,clr,PATH)
    for s in (-1,1):
        # Threshold courses and drainage grates follow the angle of the
        # new gate rather than crossing the readers obliquely.
        wing = g.wing(s)
        u = s*29.8
        for dx in (-4.28,7.54):
            p = wing.rect(u,dx,7.818,1.304)
            pave(m,p.intersection(walks),.127,'ad9583',PATH)
            for j in (-1,1):
                q = wing.rect(u,dx+j*.55,7.816,.068)
                pave(m,q.intersection(walks),.139,'716c67')
        grate = wing.rect(u,8.626,6.688,.178)
        pave(m,grate.intersection(walks),.123,'565c5e',METAL)
        for j in range(-30,31):
            x,y,_ = wing.f.xyz(u+j*.109,8.626)
            m.box(x,y,z(x,y)+.124,.039,.188,.008,'959696',wing.f.a,METAL)
    for x in (671.16,678.04):
        for j,clr in ((0,'a1988b'),(1,'ada799')):
            p = rect(x+j*.243,-115.3,x+j*.243+(.105 if not j else .057),-94.9)
            pave(m,p.intersection(walks),.126,clr)
    rim = Point(*CENTRE).buffer(RADIUS+.596,quad_segs=42)
    pave(m,rim.difference(rim.buffer(-.198)).intersection(walks),.127,'8c7764',PATH)
    # Circular drain covers are flush with the walk surface.
    for x,y in ((700.14,-111.83),(698.89,-97.537),(727.447,-88.348),(732.376,-117.976),
                (748.413,-96.137),(762.182,-103.15),(784.413,-104.81)):
        p = Point(x,y)
        if not walks.covers(p.buffer(.55)):
            continue
        pave(m,p.buffer(.347,quad_segs=8),.125,'847f76',METAL)
        pave(m,p.buffer(.302,quad_segs=8),.136,'9d978b',METAL)
        for side in (-1,1):
            pave(m,rect(x-.017,y+side*.182-.066,x+.017,y+side*.182+.066),.143,'625e59',METAL)


def approach(g):
    paving(g)
    for s in (-1,1):
        trees(g,s)
        for x,d in ((704.038,41.467),(731.451,42.035),(759.392,37.77),(788.029,23.77)):
            y = g.f.y+d*s
            if g.m.road_mask.distance(Point(x,y))>1.5:
                lamp(g,x,y,s)
