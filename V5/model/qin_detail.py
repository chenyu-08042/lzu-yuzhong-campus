"""Photo studies for the Anting Road elevation, in metres.

The northern screen is opaque brickwork between real staggered apertures. Its
inferred return wall is separate. Ground lines and clearances use the same
plaza datum as the adjoining stairs. No photographic texture is required.
"""
from math import pi, sin, cos, sqrt
from random import Random
from common import (Face, z, tone, Polygon, BRICK, CLAD, GLASS, METAL, LIGHT,
                    SOIL, FLAG)
from teaching import skin, fascia
from teaching_detail import curtain, door_bank, shifted, scooter, bicycle

RUST = 'a84c40'
DARK = '773a35'
LIP = 'd28270'
FRAME = '374247'


def arch_screen(F,d,clear,arch,top):
    """Clip running bond to the extrados, retaining full jambs from both sides.

    The two tapered ends of each course tuck into the dressed arch ring.
    Only the cut ends are trapezoidal. The continuous beds share a face
    across the entire run, keeping the cost independent of the brick count.
    """
    rng = Random(14737)
    half = clear+.401
    peak = arch(0.,True)-.068
    rise = peak-(arch(clear,True)-.068)
    radius = .5*(clear*clear/rise+rise)
    bottom = peak-radius+sqrt(radius*radius-half*half)
    depth = .13
    rear = d-depth
    nx,ny = 112,55
    dx,dy = half*2./nx,(top-bottom)/ny
    rx,rz = dx*.199,dy*.309

    def edge(h):
        return sqrt(max(0.,radius*radius-(radius+h-peak)**2))

    def panel(a,b,l,r,u,v):
        c = tone(RUST,rng.uniform(.926,1.061))
        p = F.xyz
        if r-l<.0001:
            # The two first courses taper to a point at the springings.
            F.m.surface([p(l,d,a),p(v,d,b),p(u,d,b)],[(0,1,2)],c,BRICK)
            F.m.surface([p(l,rear,a),p(u,rear,b),p(v,rear,b)],[(0,1,2)],DARK,BRICK)
        else:
            F.m.quad(p(l,d,a),p(r,d,a),p(v,d,b),p(u,d,b),c,BRICK)
            F.m.quad(p(r,rear,a),p(l,rear,a),p(u,rear,b),p(v,rear,b),DARK,BRICK)

    def course(a,b,row=None):
        # Split the crown course at the point where the two halves meet.
        if a<peak<b and row is None:
            course(a,peak)
            course(peak,b)
            return
        if a<peak:
            t0,t1 = edge(a),edge(b)
            spans = ((-half,-t0,-half,-t1),(t0,half,t1,half))
        else:
            spans = ((-half,half,-half,half),)
        for l,r,u,v in spans:
            if row is not None:
                for i in range(nx-row%2):
                    x = -half+(i+.5+.5*(row%2))*dx
                    a0,a1 = x-rx,x+rx
                    if a0<l+.036 or a1>r-.036:
                        continue
                    panel(a,b,l,a0,u,a0)
                    fascia(F,a0,d,a0,rear,b,b,a,a,'743b34',BRICK)
                    fascia(F,a1,rear,a1,d,b,b,a,a,'8b4539',BRICK)
                    skin(F,a0,a1,rear,d,a,a,'b46a53',BRICK)
                    p = F.xyz
                    F.m.quad(p(a0,rear,b),p(a1,rear,b),p(a1,d,b),p(a0,d,b),
                             '69342c',BRICK)
                    l=u=a1
            panel(a,b,l,r,u,v)

    last = bottom
    for j in range(ny):
        mid = bottom+(j+.5)*dy
        course(last,mid-rz)
        course(mid-rz,mid+rz,j)
        last = mid+rz
    course(last,top)


def brick_arch(F,clear,half,wing,arch,deck):
    """Thin dressed front ring; the rear arch no longer forms a long tunnel."""
    p = F.xyz
    height = deck-1.512
    d = half-.043
    arch_screen(F,d,clear,arch,height)
    # A separate set-back brick liner shades the small openings. The vault
    # finishes at the front beam so the cross members remain visible behind it.
    n = 74
    for i in range(n):
        l,r = [clear*(2.*k/n-1.) for k in (i,i+1)]
        a,b = arch(l),arch(r)
        u,v = arch(l,True),arch(r,True)
        for front,back in [(half+.09,half-.821),(-half+.5,-half-.089)]:
            # Looking up, both soffit strips face downwards.
            F.m.quad(p(l,back,a),p(r,back,b),p(r,front,b),p(l,front,a),
                     tone('925245',.946+.022*(i%4)),BRICK)
        for t,sign in [(half-.821,-1),(-half+.5,1),(-half,-1)]:
            x,y,h,k = (l,r,a,b) if sign>0 else (r,l,b,a)
            F.m.quad(p(x,t,h),p(y,t,k),p(y,t,deck),p(x,t,deck),
                     '77342d' if t>0 else '99493b',BRICK)
        # Face, intrados and narrow bevel are continuous across masonry joints.
        edge = half+.09
        F.m.quad(p(l,edge,a),p(r,edge,b),p(r,edge,v-.04),p(l,edge,u-.04),
                 tone(LIP,.98+.011*(i%5)),CLAD)
        F.m.quad(p(l,edge,u-.04),p(r,edge,v-.04),p(r,d,v),p(l,d,u),
                 'e4a187',CLAD)
        F.m.quad(p(r,-half-.089,b),p(l,-half-.089,a),p(l,-half-.089,u),
                 p(r,-half-.089,v),'bd735d',BRICK)
    F.block(0.,half-.424,height,wing*2.,.848,deck-height,RUST,BRICK)
    F.block(0.,half-.098,deck-.144,wing*2.+.11,.413,.18,'a35848',BRICK)
    F.block(0.,half+.084,deck-.032,wing*2.+.112,.087,.064,'d29c7d',CLAD)
    for sign in (-1.,1.):
        # The lowest brick apertures wrap past the visible springing.
        x = sign*(clear+.401+wing)*.5
        F.block(x,half-.201,-.608,wing-clear-.401,.407,height+.612,RUST,BRICK)
        F.block(sign*(wing-.202),half+.031,-.348,.404,.178,deck+.254,
                '9e493f',BRICK)
        F.block(sign*(wing-.824),half+.005,.017,.078,.051,height,
                '8c4037',BRICK)


def _landing(F,x,d):
    return z(*F.xyz(x,d)[:2])+.114+.90-F.z


def glazed_bays(F,deck):
    """Fold the glass entrance banks round a permanently open central lane.

    The exact rear doors are obscured in the photographs. A central 8.9 m
    opening and two clear side passages preserve the established route.
    """
    mask = []
    aisle = 4.45
    end = 14.48
    back = -3.81
    top = 5.921
    for sign in (-1.,1.):
        # Side glazing, floor-following plinth and deep reveal at the corner.
        x = sign*end
        d = -.18
        face = shifted(F,x,d,0.,-sign*pi*.5)
        low = _landing(F,x,d)
        face.block(0.,-.116,low-.281,7.147,.215,deck-low+.281,'633730',BRICK)
        curtain(face,0.,.018,low+.132,7.02,4.361,6,2,'335356',23+int(sign))
        curtain(face,0.,.018,top+.41,7.02,2.727,6,2,'436372',381+int(sign))
        for j in range(7):
            face.block((j-3)*1.17,.052,low,.067,.135,deck-low-.23,FRAME,METAL)
        face.block(0.,.097,top-.487,7.102,.271,.921,'9e493a',BRICK)
        face.block(0.,.092,low-.34,7.144,.236,.477,'665449',CLAD)
        c = (end+aisle)*.5*sign
        width = end-aisle
        low = _landing(F,c,back)
        F.block(c,back-.127,low-.411,width,.212,deck-low+.39,'433b39',BRICK)
        door_bank(F,c,back+.054,low+.028,width-.33,3.48,4,False,metal='415153')
        curtain(F,c,back+.047,low+3.53,width-.305,top-low-3.588,8,1,
                '365463',377+int(sign),bar=.052)
        F.block(c,back+.033,low-.223,width,.206,.267,'7e8078',CLAD)
        for j in range(9):
            u = sign*(aisle+.144+j*(width-.288)/8)
            F.block(u,back+.113,low+3.422,.072,.183,top-low-3.417,FRAME,METAL)
        F.block(sign*(aisle+.116),back+.049,low-.389,.234,.491,deck-low+.33,
                '834139',BRICK)
        # Footprints include the glass and the low door sill, never the arch.
        mask.append(Polygon([F.xyz(u*sign,v)[:2] for u,v in
                     [(aisle,back-.25),(end+.22,back-.25),(end+.22,3.41),
                      (end-.12,3.41),(end-.12,back+.27),(aisle,back+.27)]]))
    curtain(F,0.,back+.019,top+.426,2*end,deck-top-.57,22,3,'3a5661',428)
    for j in range(23):
        F.block((j-11)*end/11.,back+.076,top+.406,.078,.168,deck-top-.48,FRAME,METAL)
    return mask


def covered_trusses(F,deck):
    """Exposed red transverse beams, overhead lights and a fine pennant line."""
    for j,d in enumerate((-3.68,-.22,3.21)):
        b = 5.804+.39*j
        F.block(0.,d,b,31.94,.367,.601,'a35b4b',BRICK)
        F.block(0.,d,b-.086,31.94,.424,.095,'874b3c',METAL)
        F.block(0.,d,deck-.799,31.94,.467,.722,'884438',BRICK)
        for s in (-1.,1.):
            x = s*10.41
            F.block(x,d,b+.533,.308,.333,deck-b-.61,'914537',METAL)
            F.beam((x,d,b+.538),(x-3.26*s,d,deck-.664),.171,'844237',4)
            F.block(x*.701,d,b-.161,1.463,.302,.087,'6d5e55',METAL)
            F.block(x*.701,d,b-.186,1.367,.216,.039,'efdbb3',LIGHT)
    for x in (-12.6,-8.4,-4.2,.0,4.2,8.4,12.6):
        F.block(x,-.14,deck-.742,.253,9.407,.68,'985241',BRICK)
    # Coloured flags along the suspended line visible inside the north arch.
    n = 24
    colors = ('447d86','98414a','5e6499','c5a24b','8c4f7e','437586')
    def point(j):
        u = j/n-.5
        return 21.03*u,-3.415,5.385+1.82*u*u
    for j in range(n):
        p,q = point(j),point(j+1)
        F.beam(p,q,.012,'4c3c33',3)
        x,d,h = point(j+.5)
        a = (-.041 if j%2 else .027)
        F.m.quad(F.xyz(x-.175,d,h),F.xyz(x+.175,d,h),
                 F.xyz(x+.162+a,d+.034,h-.421),F.xyz(x-.15+a,d+.071,h-.433),
                 colors[j%len(colors)],FLAG)
        F.plate(x+a*.67,d+.066,h-.219,.121,.104,'decfa2',FLAG)


def threshold(F,main):
    """Partly folded door screens, a notice case and bins outside the queue."""
    # The winter photo shows closely spaced folds and small vision panels.
    # Both sets of leaves stay drawn back from the open central pair of doors.
    p = F.xyz
    if main:
        F.block(.0,.623,2.784,6.341,.169,.139,'4d4d46',METAL)
        for s in (-1.,1.):
            for i in range(9):
                a,b = sorted([s*(1.221+.21*k) for k in (i,i+1)])
                d = .616+.057*(i%2)
                e = .673-.057*(i%2)
                for low,hi in ((.048,1.398),(1.783,2.795)):
                    F.m.quad(p(a,d,low),p(b,e,low),p(b+.016,e,hi),p(a+.016,d,hi),
                             ('726d63','8a847a')[i%2],CLAD)
                F.m.quad(p(a,d,1.397),p(b,e,1.397),p(b+.016,e,1.785),p(a+.016,d,1.785),
                         '384143' if i%3!=1 else '544f47',GLASS)
        # A-frame warning sign and a pair of small sorting bins stand to either
        # side of a broad open approach. All of them touch the upper landing.
        for k in (-1.,1.):
            a,b = -2.946,-2.52
            t = 1.313+.216*k
            F.m.quad(p(a,t,.01),p(b,t,.01),p(b-.032,1.313,.726),p(a+.032,1.313,.726),
                     'e7bb36',METAL)
        F.block(-2.733,1.309,.68,.366,.061,.076,'cf8b23',METAL)
        F.plate(-2.735,1.469,.241,.233,.043,'373937',METAL)
        for j,c in enumerate(('dbab36','49946b','64a151')):
            x = 2.277+j*.367
            F.block(x,1.193,.012,.333,.389,.552,c,METAL)
            F.block(x,1.193,.564,.354,.416,.049,'3f4845',METAL)
            F.block(x,1.193,.613,.334,.377,.053,c,METAL)
            F.plate(x,1.389,.328,.12,.096,'d6ded8',METAL)
        # Low notice board to the left of the stairs, entirely against a pier.
        F.block(-6.536,4.068,.039,2.995,.123,1.88,'c9c9c2',METAL)
        F.plate(-6.536,4.144,.062,2.912,1.837,'f3f2e8',CLAD)
        F.type('兰州大学',-6.507,4.153,1.529,.157,.219,'3c5b71')
        for j in range(2):
            x = -7.23+j*1.393
            F.block(x,4.05,.0,.562,.313,.089,'b1b5af',METAL)
            F.plate(x,4.157,.284,1.227,1.023,'dce8ef',CLAD)
            for i in range(7):
                F.plate(x,4.165,.377+i*.117,1.107-.075*((i+j)%3),.021,
                        '80939f',CLAD)


def ant_sign(F,x,d):
    """Blue-and-white road blade, with the east end on the viewer's left."""
    u,v,_ = F.xyz(x,d)
    A = Face(F.m,u,v,z(u,v)+.114,pi)
    blue,white = '22577d','f4f4ee'
    A.block(.0,.0,-.076,.154,.174,3.369,blue,METAL)
    for h in (.172,.233,1.721,1.864,2.525,2.617):
        A.block(.0,.0,h,.164,.19,.065,white,METAL)
    A.block(.0,.0,2.873,1.982,.215,.492,blue,METAL)
    A.plate(.0,.113,2.882,1.974,.158,white,METAL)
    A.type('安亭路',.0,.121,3.192,.188,.318,white)
    A.type('Anting Road',.0,.123,2.961,.086,.071,blue)
    for s,name,c,english in [(-1.,'秦岭堂','东','E'),(1.,'陇山堂','西','W')]:
        A.type(c,s*.859,.123,3.189,.107,.129,white)
        A.type(english,s*.859,.123,2.962,.083,.088,blue)
        h = 1.787+s*.279
        A.block(s*.63,.0,h,1.365,.161,.394,white,METAL)
        A.type(name,s*.595,.091,h+.211,.147,.172,blue)
        A.plate(s*1.082,.087,h+.201,.294,.024,blue,METAL)
        for side in (-1.,1.):
            A.beam((s*1.229,.09,h+.214),(s*1.12,.09,h+.212+.092*side),.014,blue,4)


def south_bikes(F,x,d,n,seed):
    """Mixed short-wheelbase rentals and bicycles with an open central aisle."""
    r = Random(seed)
    for j in range(n):
        u = x+(j-.5*(n-1))*.821+r.uniform(-.052,.052)
        v = d+r.uniform(-.071,.083)
        h = z(*F.xyz(u,v)[:2])+.114-F.z
        model = scooter if (j+seed)%5 in (0,1,3) else bicycle
        yaw = 1.271+r.uniform(-.214,.241)
        if (j+seed)%5 in (1,2):
            yaw -= pi
        model(F,u,v,h,yaw,j+seed)


def _plumes(F,x,d,h,size,r):
    """A tussock of curved leaves, fine stems and a few pale seed heads."""
    for i in range(34):
        a = i*2.398+r.uniform(-.211,.211)
        out = size*r.uniform(.327,.781)
        high = size*r.uniform(.624,1.09)
        width = size*r.uniform(.021,.046)
        c = r.choice(('99733c','b08e50','b9a067','c0a46e','a3995d'))
        def point(t,y=.0):
            u = out*(.14+.31*t+.61*t*t)
            b = h+high*(1.68*t-.884*t*t)
            return F.xyz(x+u*cos(a)-y*sin(a),d+u*sin(a)+y*cos(a),b)
        for j in range(3):
            u,v = j/3.,(j+1)/3.
            F.m.quad(point(u,-width*(1.-u*.81)),point(u,width*(1.-u*.81)),
                     point(v,width*(1.-v*.81)),point(v,-width*(1.-v*.81)),c,SOIL)
        if i%6==0:
            q = point(.321)
            tip = F.xyz(x+out*.86*cos(a),d+out*.86*sin(a),h+high*1.42)
            end = F.xyz(x+out*1.27*cos(a),d+out*1.27*sin(a),h+high*1.57)
            F.m.beam(q,tip,.008,'bca06f',3,SOIL)
            F.m.beam(tip,end,.039,'d6c397',4,SOIL,r2=.009)


def reed_beds(m,F,side,name):
    """Pale retaining stone, staggered tree wells and winter seed heads."""
    r = Random(8289)
    for u,d,length,depth,h in [(27.26,4.44,18.23,3.921,-1.124),
                               (47.91,4.84,13.35,4.311,-1.101)]:
        x = u*side
        left,right = x-.5*length,x+.5*length
        back,front = d-.5*depth,d+.5*depth
        F.block(x,d,-2.724,length,depth,h+2.572,'b8b4a8',CLAD)
        for s in (-1.,1.):
            F.block(x,d+s*(.5*depth-.078),h-.157,length,.172,.157,'dedbd0',CLAD)
            F.block(x+s*(.5*length-.078),d,h-.157,.172,depth-.323,.157,'ddd9cc',CLAD)
        skin(F,left+.16,right-.16,back+.16,front-.16,h-.068,h-.068,'685342',SOIL)
        # Sloped white stone at the ends frames the two intervening paths.
        for sign in (-1.,1.):
            a = x+sign*.5*length
            b = a+sign*.716
            h0 = z(*F.xyz(b,d)[:2])+.114-F.z
            skin(F,a,b,back,front,h,h0+.053,'ddd9ce',CLAD)
            fascia(F,a,front,b,front,h,h0+.053,-2.41,-2.41,'bfb8a6',CLAD)
            fascia(F,b,back,a,back,h0+.053,h,-2.41,-2.41,'bfb8a6',CLAD)
            fascia(F,b,front,b,back,h0+.053,h0+.053,-2.41,-2.41,'bfb8a6',CLAD)
        n = round(length/2.49)
        for j in range(n):
            a = left+(j+.5)*length/n+r.uniform(-.362,.362)
            if side>0 or not j%2:
                _plumes(F,a,d+.863+r.uniform(-.187,.255),h-.085,r.uniform(.825,1.241),r)
            if not hasattr(m,'plants'):
                continue
            for b in (-1.,1.):
                X,Y,Z = F.xyz(a+b*.348,d-.793+r.uniform(-.276,.293),h-.137)
                m.plants.append(['box' if j%3 else 'barberry',X,Y,Z,r.uniform(.391,.624),
                                 1.71,'教学前庭·'+name])


def arch_cheeks(F,half):
    """Low granite shoulders at the springings, outside the 29.74 m stair."""
    def point(x,d,h):
        a,b,_ = F.xyz(x,d)
        return a,b,z(a,b)+.114+h
    def key(x1,x2,d1,d2,h1,h2,cap):
        a,b = sorted((x1,x2))
        top = [point(a,d2,h2),point(b,d2,h2),point(b,d1,h1),point(a,d1,h1)]
        floor = [point(a,d2,-.19),point(b,d2,-.19),point(b,d1,-.19),point(a,d1,-.19)]
        F.m.quad(*top,cap,CLAD)
        for j in range(4):
            F.m.quad(floor[j-1],floor[j],top[j],top[j-1],'b9b4a6',CLAD)

    for s in (-1.,1.):
        # Lower coping runs alongside the treads and returns into the pier.
        key(14.87*s,15.267*s,9.484,11.824,1.044,.121,'dbd8d0')
        key(14.87*s,15.267*s,half+.029,9.484,1.044,1.044,'d8d5cc')
        key(15.267*s,17.633*s,half+.03,8.833,.927,.927,'c6c5b4')
        key(15.267*s,17.633*s,8.833,9.484,1.042,1.042,'dfdbce')
        key(17.633*s,17.999*s,half+.03,9.484,1.042,1.042,'e0dbce')


def street_lights(F):
    """White crook arms above green sleeves on the southern Anting sidewalk."""
    # The light by the Qinling steps is outside the accessible approach;
    # farther west the two existing lamps outside the arch remain untouched.
    for j,(x,d,banner) in enumerate(((-13.16,12.737,False),
                                    (35.94,10.63,False),
                                    (57.39,10.241,True))):
        X,Y,_ = F.xyz(x,d)
        L = Face(F.m,X,Y,z(X,Y)+.114,pi)
        h = (7.013,7.107,7.052)[j]
        white = 'dedfda'
        for b,r,t,u,c in ((-.113,.159,.255,.119,'52776d'),
                          (.136,.099,1.268,.091,'377761'),
                          (1.401,.095,h-1.389,.064,white),
                          (h-.14,.068,.181,.067,'3c8666')):
            F.m.col(X,Y,L.z+b,r,t,c,10,u,METAL)
        for h1 in (1.32,1.408):
            F.m.col(X,Y,L.z+h1,.103,.042,white,10,.102,METAL)
        path = [(0.,.0,h-.98),(.0,.231,h-.624),(.0,.537,h-.396),
                (.0,.935,h-.332),(.0,1.295,h-.379)]
        for a,b in zip(path,path[1:]):
            L.beam(a,b,.046,white,7)
        L.block(.0,1.52,h-.459,.236,.627,.113,'617173',METAL)
        L.block(.0,1.55,h-.492,.212,.576,.042,'f6f1d4',LIGHT)
        if not banner:
            continue
        # Folded red street flags. The campus motto stands in for changing
        # campaign text; each side is typeset in its own reading direction.
        Z = shifted(L,0.,0.,.0,pi*.5)
        for side in (-1.,1.):
            for v in (3.005,4.948):
                Z.beam((.0,.0,v),(side*.918,.0,v),.018,'7b7b77',6)
            u = side*.507
            for k in range(6):
                a,b = u+(k-3)*.114,u+(k-2)*.114
                g = .034*sin(1.34*k)
                e = .034*sin(1.34*(k+1))
                Z.m.quad(Z.xyz(a,g,3.024),Z.xyz(b,e,3.024),
                         Z.xyz(b,.5*e,4.94),Z.xyz(a,.5*g,4.94),
                         tone('aa2338',.963+.064*(k%2)),FLAG)
            for face,x in ((Z,u),(shifted(Z,.0,.0,.0,pi),-u)):
                for label,c in enumerate('自强不息' if x<0 else '独树一帜'):
                    face.type(c,x,.043,4.583-.249*label,.158,.21,'f7ddaf')
                for k in range(4):
                    face.plate(x,.043,3.175+k*.042,.451-.017*k,.011,'d89273',FLAG)
