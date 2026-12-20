"""Street edges seen in the winter walk.

The photos constrain frontages, vehicle classes, and which curb is used.
Bay counts and spacings are fitted in road coordinates, not surveyed. All
positions descend from the same two polylines as the graded carriageways.
"""
from common import *
import streets
from parked_car import automobile
from teaching_detail import scooter, bicycle

# Positive u goes east, positive d goes south. The curb is 4.10 m off axis.
def station(m, line, east):
    a,b=next((p,q) for p,q in zip(line,line[1:]) if p[0]<=east<=q[0])
    level=a[1]+(east-a[0])*(b[1]-a[1])/(b[0]-a[0])
    return Face(m,east,level,0.,atan2(b[1]-a[1],b[0]-a[0]))

def library_side(m=None):
    return station(m,streets.ANT,108.68)

def opposite(m=None):
    return station(m,streets.SHU,169.65)

def outline(F,points):
    return Polygon([F.xyz(u,d)[:2] for u,d in points])

def aprons():
    """Merge these with the base walkway *before* triangulating curb faces."""
    return unary_union([
        outline(library_side(),[(-19.,-4.15),(19.,-4.15),(19.,-10.49),(17.,-11.7),
                                (-17.,-11.7),(-19.,-10.49)]),
        outline(opposite(),[(-14.86,4.15),(13.2,4.15),(13.2,18.34),(12.15,19.39),
                            (-12.23,19.39),(-14.86,16.82)]),
    ])

def reserved():
    return unary_union([
        aprons().buffer(.34,quad_segs=3),
        outline(opposite(),[(-15.,17.),(14.,17.),(14.,29.),(-12.,29.)]),
    ])

def paint(F,u0,d0,u1,d1,h=.132,col='dfd8c3'):
    streets.pave(F.m,outline(F,[(u0,d0),(u0,d1),(u1,d1),(u1,d0)]),h,col,PATH)

def at_ground(F,u,d,raise_by=.114,ang=0.):
    x,y=F.xyz(u,d)[:2]
    return Face(F.m,x,y,float(z(x,y))+raise_by,F.a+ang)

def ant_kerb(m):
    """A row of vehicles on the north side of Anting, clear of both crossings."""
    R=random.Random(2632)
    F=library_side(m)
    spacing=2.54
    colors=('c2c8cb','c33734','e8e8e3','303e4a','e5e5dc','bdc4c4','657584',
            'eceae3','ebeae2','b6bfc8','dee2e2','f1eee5','384952','e0e4da')
    for j in range(len(colors)+1):
        u=spacing*(j-7)
        paint(F,u-.027,-9.43,u+.027,-4.64)
    for j,color in enumerate(colors):
        if j in (2,9):continue
        u=spacing*(j-6.5)+R.uniform(-.115,.115)
        d=-6.92+R.uniform(-.23,.24)
        bearing=pi*.5 if j in (1,5,13) else -pi*.5
        automobile(at_ground(F,u,d,ang=bearing+R.uniform(-.048,.048)),color,j)
    for j in range(5):
        x,y=F.xyz(-15.42+7.9*j,-15.14)[:2]
        m.plants.append(['willow',x,y,float(m.ground_z(x,y))-.078,10.5+R.random()*2.92,1.11,'安亭路停车位后'])

def hire_sign(F):
    """Small square painted parking standard, modelled on both sides."""
    F.block(0,0,-.09,.486,.388,.208,'565a59',METAL)
    F.block(0,0,.118,.383,.158,1.094,'dfab26',METAL)
    F.block(0,0,1.22,.39,.17,.37,'edb92f',METAL)
    for sign in (-1,1):
        ink='38382e'
        def stroke(x0,h0,x1,h1):
            F.beam((sign*x0,sign*.089,h0),(sign*x1,sign*.089,h1),.023,ink,5)
        for a,b in zip([(-.071,1.29),(-.071,1.525),(.058,1.525),(.095,1.455),(.061,1.403)],
                       [(-.071,1.525),(.058,1.525),(.095,1.455),(.061,1.403),(-.071,1.403)]):
            stroke(*a,*b)
        for h,w in ((1.13,.269),(1.05,.227),(.9,.262),(.84,.198)):
            F.block(0,.082*sign,h,w,.01,.018,ink,METAL)
        for x in (-.062,.062):
            for j in range(8):
                h=.546+.065*sin(j*pi/4)
                k=.546+.065*sin((j+1)*pi/4)
                stroke(x+.055*cos(j*pi/4),h,x+.055*cos((j+1)*pi/4),k)

def bikes(m):
    """Looking south from Tianshan Hall, the passage continues between rows."""
    F=opposite(m)
    r=random.Random(2020)
    for j,u in enumerate((-10.86,-6.5,6.58,10.33)):
        for a in (-.9,.9):
            paint(F,u+a-.024,7.42,u+a+.024,16.91,col='d6b04c')
        paint(F,u-.94,16.86,u+.94,16.924,col='d6b04c')
        for k in range(11):
            if r.random()<.158:continue
            x,d=u+r.uniform(-.1,.1),7.94+.806*k+r.uniform(-.061,.061)
            h=z(*F.xyz(x,d)[:2])+.114
            yaw=(pi if j%2 else 0.)+r.uniform(-.173,.144)
            if (j+k)%5==1:bicycle(F,x,d,h,yaw,2*k)
            else:scooter(F,x,d,h,yaw,3*k+j)
    hire_sign(at_ground(F,5.05,6.68,ang=pi))
    # The eye can pass under this high pine canopy. A narrow break on the
    # central axis frames the brick entry in the distance.
    for j in range(-4,5):
        if j==0:continue
        x,y=F.xyz(j*3.89+.49*cos(j),23.18+.52*sin(j*2.11))[:2]
        if m.walk_mask.distance(Point(x,y))>=.27:
            m.plants.append(['spruce',x,y,m.ground_z(x,y)-.074,8.45+1.31*sin(j),1.07,'庭前油松'])

def safety_cone(m,x,y):
    b=float(z(x,y))-.006
    m.box(x,y,b,.416,.414,.049,'333736',.17,METAL)
    m.col(x,y,b+.049,.19,.09,'353937',8,.167,METAL)
    for j,(a,c) in enumerate([(0.,'b63226'),(.156,'e6e5db'),(.276,'c33930'),(.392,'eee8da'),(.483,'c13732')]):
        t=(.156,.276,.392,.483,.581)[j]
        m.col(x,y,b+.139+a,.151-.189*a,t-a,c,9,.151-.189*t,METAL)
    m.col(x,y,b+.72,.048,.026,'32363a',8,m=METAL)

def standards(m):
    """Two groups of cones outside Helan and the 30 km/h sign over the approach."""
    F=station(m,streets.SHU,-17.98)
    for d in (-3.48,-2.51,-1.52,1.58,2.58,3.52):
        safety_cone(m,*F.xyz(.136*sin(5.26*d),d)[:2])
    F=at_ground(station(m,streets.SHU,209.53),0.,-5.13)
    m.col(F.x,F.y,F.z-.22,.124,5.92,'959fa3',9,.086,METAL)
    F.beam((0.,0.,5.42),(0.,7.59,5.42),.063,'b3b8b6',7)
    F.beam((0.,0.,5.62),(0.,2.43,5.42),.05,'b3b8b6',6)
    for j,d in enumerate((2.,3.44,4.88)):
        F.beam((-.011,d,5.42),(-.152,d,5.42),.50,'cc4536',24)
        F.beam((-.152,d,5.42),(-.18,d,5.42),.413,'f3f0db' if j!=2 else '285598',24)
        def stroke(y1,h1,y2,h2,color='343a39',w=.022):
            F.beam((-.191,d+y1,5.42+h1),(-.191,d+y2,5.42+h2),w,color,6)
        if j==0:
            for y in (-.206,.047):
                for h in (-.195,.195):
                    stroke(y,h,y+.157,h)
                stroke(y+.157,-.191,y+.157,.191)
            stroke(-.184,0,-.05,0)
            stroke(.047,-.191,.047,.191)
        elif j==1:
            for p,q in zip([(-.234,0),(-.103,0),(.079,.116),(.079,-.117)], [(-.103,0),(.079,.116),(.079,-.117),(-.103,0)]):
                stroke(*p,*q)
            for h in (-.125,0,.125):stroke(.123,h*.4,.244,h)
        if j:stroke(-.327,.326,.326,-.326,'c94336',.048)
    # Red street banners on a painted column. Typographic texture is
    # deliberately abstract: printed slogans and dates change over time.
    for u,d in ((137.3,5.53),(181.35,5.53),(56.3,5.62),(-3.07,5.58)):
        S=at_ground(station(m,streets.SHU,u),0,d)
        m.col(S.x,S.y,S.z-.24,.105,1.37,'397362',8,.09,METAL)
        m.col(S.x,S.y,S.z+1.11,.09,6.22,'dbddd9',8,.058,METAL)
        S.beam((0,0,6.79),(0,-.78,7.22),.053,'c7d4d6',6)
        S.beam((0,-.78,7.22),(0,-1.78,7.32),.05,'b8c3c4',6)
        S.block(0,-1.995,7.23,.36,.828,.115,'575e5f',METAL)
        S.block(0,-1.995,7.21,.27,.735,.021,'f7f1e4',LIGHT)
        for sg in (-1,1):
            for h in (2.83,4.906):
                S.beam((0,0,h),(0,sg*.969,h),.027,'474f56',5)
            S.block(0,sg*.541,2.86,.025,.758,2.02,'a51f37',FLAG)
            for i in range(8):
                for k in (-1,1):
                    S.block(-.015,sg*(.54+.107*k),4.62-i*.158,.011,.114,.073+.018*sin(k+i),'f2cfad',FLAG)

def court_lights(m):
    # Tapered, warm yellow monoliths seen against the willows in photo 12.
    for sign in (-1,1):
        for x in (-52.4,-37.8,-18.1,1.6,21.3,38.1):
            y=axial(x)+sign*16.22
            floor=float(z(x,y))+.11
            F=Face(m,x,y,floor,.023)
            F.block(0.,0.,-.095,.535,.49,.237,'8e9290',METAL)
            for a,b in ((.142,2.51),(2.51,3.53)):
                def ring(h):
                    w=.204-.013*h
                    offset=.36*max(0.,h-2.51)
                    return [F.xyz(u+offset,d,h) for u,d in [(-w,-w),(w,-w),(w,w),(-w,w)]]
                lo,hi=ring(a),ring(b)
                for j in range(4):
                    F.m.quad(lo[j-1],lo[j],hi[j],hi[j-1],
                             'eee1ab' if j==0 and b>3. else 'cfb66f',LIGHT if j==0 and b>3. else CLAD)
            F.m.quad(*hi,'ddcf9b',METAL)

def meadow(m):
    # Photo 22 and 23: a small convex crest, a tapered light with a solar
    # panel and a few broken stepping pads. The crest is real terrain.
    x,y=159.3,-112.76
    S=Face(m,x,y,z(x,y),-.31)
    m.col(x,y,S.z-.204,.084,1.16,'356746',8,.074,METAL)
    m.col(x,y,S.z+.955,.074,4.247,'cecfc9',8,.051,METAL)
    S.block(0,0,2.36,.374,.24,.491,'aaa8a1',METAL)
    S.beam((0,0,4.11),(0,.67,4.46),.034,'b3b4aa',6)
    S.block(0,.743,4.37,.264,.411,.1,'555958',METAL)
    S.block(0,.743,4.35,.183,.379,.023,'f8f7e3',LIGHT)
    def q(u,d,h=0):return S.xyz(u,d,5.22-.34*d+h)
    for y0 in (-.38,.0):
        for x0 in (-.51,-.255,0.,.255):
            m.quad(q(x0,y0),q(x0+.255,y0),q(x0+.255,y0+.38),q(x0,y0+.38),'485c78',GLASS)
            m.beam(q(x0,y0),q(x0+.255,y0),.012,'a4ada9',4,METAL)
            m.beam(q(x0,y0),q(x0,y0+.38),.012,'a4ada9',4,METAL)
    m.beam(q(-.51,.38),q(.51,.38),.016,'a4ada9',4,METAL)
    m.beam(q(.51,-.38),q(.51,.38),.016,'a4ada9',4,METAL)
    r=random.Random(2100)
    for j in range(25):
        # Placed along, rather than in, the east edge of the worn path.
        y0=-122.1+.975*j
        x0=np.interp(y0,[-122.1,-113.6,-105.6,-100.,-97.],[149.9,147.4,145.,145.,146.])
        a=.28 if y0<-104 else 0.
        x1=x0+2.08+r.uniform(-.071,.081)
        poly=affinity.rotate(rect(x1-.315,y0-.3765,x1+.315,y0+.3765),a+r.uniform(-.04,.04),use_radians=True)
        if j not in (6,8,18) and not poly.intersects(m.walk_mask):
            streets.pave(m,poly,.019,r.choice(('bcb0a0','be9b85','ba8c75','b99680')),PATH)
    # Two bench backs break the south horizon of the field.
    for u in (140.1,184.8):
        from landscape import bench
        bench(m,u,-157.3,.0)

def streetscape(m):
    ant_kerb(m)
    bikes(m)
    court_lights(m)
    standards(m)
    meadow(m)
