"""Wenxin Hall and an interpreted outdoor badminton layout.

All lengths are metres. Site evidence and limits are documented in 闻欣堂依据.md.
OSM way 346702564 is the *old* pitch south of the hall. Its geometry locates
the illustrative layout. Way 232146120 is a different site in the east.
"""
from common import *
import streets
from landmarks import relief_letters


# Placement parameters. These describe the scene, not a count surveyed on campus.
HALL_WAY = 232146122
SITE_WAY = 346702564
HALF_COLUMNS = 4                    # each of two banks flanking a central walk
ROWS = (17.8, 0., -17.8)            # offsets north of the old pitch centre
FIRST, PITCH = 7.8, 9.2             # first court centre from aisle, bay pitch
FIELD_OFFSET, ROTATION = (0., 0.), 0.  # EN translation, radians beyond site bearing
PLAY, EDGE, RUNOFF = '33886f', '337c69', 'af604e'
PAINT, FENCE, POST = 'fffbed', '315e54', '28617a'
DECK = (46.1, 27.7)                 # half extents
FX, FY = 45.55, 27.24               # fence half extents
SIDE_ENTRY = -11.65                 # matches the east walk to Boya Road
SIDE_AISLE = 42.67                  # between lamp bases and bench fronts
NORTH_ENTRY = 2.4                   # half clear gate width before posts
PAVING = .114
# World coordinates shared with the neighbouring road and walk centre lines.
LONGJI = (-125.8005,56.8809)
REAR_LINK = (-128.7767,149.4051)
WEST_LINK, EAST_LINK = (-185.4795,2.6106), (-76.,4.2)

# BWF Laws of Badminton, Section 4.1, Law 1 and Diagram A. Outside edges,
# including the 40 mm lines, define the legal rectangles.
DOUBLES, SINGLES, LENGTH = 6.10, 5.18, 13.40
LINE, SHORT, BACK = .04, 1.98, .76
END_HEIGHT, MID_HEIGHT, NET_DROP = 1.55, 1.524, .760


class _Frame(Face):
    """Use east/north for plans. Face.block still takes depth *out* of a wall."""
    def xy(self, east, north):
        return self.xyz(east, -north)[:2]

    def at(self, east, north, angle=0., rise=0.):
        return _Frame(self.m, *self.xy(east, north), self.z + rise, self.a + angle)

    def plan(self, polygon):
        return affinity.affine_transform(polygon, [self.u,-self.v,self.v,self.u,self.x,self.y])


def _hall(m=None):
    pts0 = fields[HALL_WAY][2]
    a, b = np.array(pts0[1]), np.array(pts0[3])
    x, y = (a + b) * .5
    return _Frame(m, x, y, float(z(-127.,98.)), atan2(*(b-a)[::-1]))


def _field(m=None):
    p = fields[SITE_WAY][2]
    x, y = np.array(Polygon(p).centroid.coords[0]) + FIELD_OFFSET
    a = atan2(p[2][1]-p[1][1], p[2][0]-p[1][0]) + ROTATION
    return _Frame(m, x, y, float(z(x,y))+PAVING, a)


def _hall_plan():
    # V4-G fig. 2 widens both shoulders at the south end, with a deeper east wing.
    return unary_union([rect(-16.59,0,16.59,60.74),rect(-24.56,0,-14.82,10.8),
                        rect(14.82,0,24.56,14.4)])


def _hall_walks():
    return unary_union([
        rect(-27.56,-7.4,27.56,0),
        rect(-27.56,0,-24.56,13.8), rect(-24.56,10.8,-16.59,13.8),
        rect(24.56,0,27.56,17.4), rect(16.59,14.4,24.56,17.4),
        rect(-19.72,13.8,-16.59,64.1), rect(16.59,17.4,19.72,64.1),
        rect(-16.59,60.74,16.59,64.1), rect(-1.85,64.1,1.85,82.4)])


def _links(F):
    # Join the rotated slab to the axis-aligned Boya Road footpath with one
    # shared cross-section. The other ends lap the existing road pavements.
    x, y = DECK
    lo,hi = SIDE_ENTRY-1.54,SIDE_ENTRY+1.54
    east,north = EAST_LINK
    return unary_union([F.plan(rect(-2.32,y,2.32,y+11.)),
                        F.plan(rect(-x-15.,lo,-x,hi)),
                        Polygon([F.xy(x,lo),(east,north-1.54),(east,north+1.54),F.xy(x,hi)])])


def reserved():
    """Ground occupied by the building, courts and approaches, for planting masks."""
    H, F = _hall(), _field()
    return unary_union([H.plan(_hall_plan().union(_hall_walks())),
                        F.plan(rect(-DECK[0],-DECK[1],*DECK)),_links(F)])


def _join_walk(m, footprint):
    part = footprint.difference(getattr(m,'road_mask',Polygon()))
    old = getattr(m,'walk_mask',Polygon())
    # The same cut edge is used for both pedestrian layers and the map.
    streets.pave(m, part.difference(old), PAVING, 'cec4b3', PATH)
    m.walk_mask = old.union(part)


def _route(F, name, width, points, start=None, end=None):
    """Supply centre lines separately so export does not pave them a second time."""
    if not hasattr(F.m,'wenxin_routes'):
        F.m.wenxin_routes = []
    nodes = [F.xy(x,y) for x,y in points]
    if start is not None:
        nodes.insert(0,start)
    if end is not None:
        nodes.append(end)
    F.m.wenxin_routes.append(dict(
        category='walk',name=name,osm=[],width=width,
        points=[[round(float(v),4) for v in p] for p in nodes],
        source='V5 / interpreted approach, see 闻欣堂依据.md'))


def _plant(m, kind, x, y, height, width, base=None):
    if not hasattr(m,'plants'):
        return
    if base is None:
        base = float(getattr(m,'ground_z',z)(x,y)) - .078
    m.plants.append([kind, x, y, base, height, width, '闻欣堂'])


def _glass(F, u, d, h, w, high, nx, ny, seed):
    # Recessed sill, independent panes, continuous mullions and a shadowed head.
    tint = ('365265','436273','405c6c','506b78','527483','425d6d')
    frame = 'b9bdb6'
    F.plate(u,d,h,w,high,'263e48',GLASS)
    for i in range(nx):
        for j in range(ny):
            x = u+(i+.5-nx/2)*w/nx
            col = tint[(i*7+j*3+seed+i*j)%len(tint)]
            F.plate(x,d+.019,h+j*high/ny+.018,w/nx-.036,high/ny-.036,col,GLASS)
    for i in range(nx+1):
        F.block(u+(i/nx-.5)*w,d+.046,h,.062,.098,high,frame,METAL)
    for j in range(ny+1):
        F.block(u,d+.055,h+j*high/ny-.031,w+.075,.105,.062,frame,METAL)
    F.block(u,d+.069,h-.112,w+.28,.192,.086,'d9d1bd',CLAD)
    F.plate(u,d+.041,h+high-.165,w,.122,'31464f',GLASS)


def _doors(F, u, d, h, width, seed):
    # Paired doors with individual rails, a kick plate, projecting pulls and transom.
    jamb = 'a5aea9'
    _glass(F,u,d,h,width,2.56,2,1,seed)
    for i in (-1,1):
        x = u + i*width*.25
        F.block(x,d+.126,h+.027,width*.5-.06,.065,.167,'748589',METAL)
        F.block(x,d+.118,h+.934,width*.5-.055,.051,.076,jamb,METAL)
        a = u+i*.144
        for v in (.858,1.426):
            F.beam((a,d+.075,h+v),(a,d+.262,h+v),.022,'b8b8ab',6)
        F.beam((a,d+.262,h+.786),(a,d+.262,h+1.502),.025,'d2cdb9',7)
    _glass(F,u,d,h+2.68,width,.593,2,1,seed+2)


def _hipped(H):
    # Low hipped clay roof in the V3 colour family. Align the ridge to the
    # building footprint so the eaves project equally on both long sides.
    m = H.m
    eave, rise = 10.94, 2.68
    H.block(0,-30.37,10.58,34.13,61.74,.36,'e9dfc9',CLAD)

    def ring_at(t):
        w, n, h = 17.08*(1.-t), -.51+17.08*t, eave+rise*t
        return [H.xyz(x,-y,h) for x,y in ((-w,n),(w,n),(w,60.74-n),(-w,60.74-n))]

    for j in range(35):
        lower, upper = ring_at(j/35), ring_at((j+1)/35)
        for i in range(4):
            nxt = (i+1)%4
            p = [lower[i],lower[nxt],upper[nxt],upper[i]]
            c = tone('a56c51',(1.,.951,.937,.982)[i]*(.984+.024*cos(j*2.61)))
            if j == 34 and i%2 == 0:
                m.surface(p[:3],[(0,1,2)],c,TILE)
            else:
                m.quad(*p,c,TILE)
            if j%2 == 0:
                m.beam(*p[:2],.026,'965d48',4,TILE)
    ridge = ring_at(1.)
    for p,q in zip(ring_at(0.),ridge):
        m.beam(p,q,.097,'bc815e',7,TILE)
    m.beam(ridge[0],ridge[2],.126,'c2926c',8,TILE)


def _service(W):
    # Student guide ch. 6 mentions ground-floor telecom service. Position
    # and detailing are interpreted, so use only a generic signal pictogram.
    _doors(W,0,.123,.161,2.30,3)
    for s in (-1,1):
        x = s*3.60
        _glass(W,x,.068,.963,2.91,2.461,3,2,3+s)
        W.block(x,.203,.913,3.08,.473,.076,'e4dcc6',CLAD)
        for h in (1.449,1.507):
            W.plate(x,.19,h,2.92,.039,'93c2d2',METAL)
    blue, ivory = '245079','f9f4e6'
    W.block(0,.207,3.522,10.25,.492,.744,blue,METAL)
    W.block(0,.348,4.27,10.47,.863,.079,'e2e2d4',CLAD)
    for h in (3.567,4.194):
        W.plate(0,.458,h,10.15,.025,'a5c5cb',METAL)
    for j in range(4):
        W.plate(-.726+j*.112,.469,3.701,.078,.104+j*.097,ivory,METAL)
    W.type('服务',.325,.471,3.895,.424,.541,ivory)


def _wings(H):
    for side,depth in ((-1,10.8),(1,14.4)):
        u = side*19.69
        H.block(u,-depth/2+.012,-.75,9.74,depth+.024,8.45,'d6cbb6',CLAD)
        H.block(u,-depth/2,7.70,10.04,depth+.38,.29,'eee6d4',CLAD,cap='a69f91')
        for sign in (-1,1):
            H.block(u, -depth/2+sign*(depth/2+.04),7.99,10.04,.206,.327,'dbd3c0',CLAD)
            H.block(u+sign*4.91,-depth/2,7.99,.2,depth,.327,'dbd3c0',CLAD)
        # Three recessed bays on the front and proportionally spaced side returns.
        for wall,count,w,shop in [(H.at(u,0),3,9.74,False),
                                  (H.at(24.56*side,depth/2,side*pi/2),int(depth/3.5),depth,side<0)]:
            wall.block(0,.047,-.19,w,.125,1.064,'a99e90',CLAD)
            if shop:
                _service(wall)
            for h in (3.79,4.09,7.33):
                wall.block(0,.079,h,w,.18,.118,'e6dec8',CLAD)
            for i in range(count):
                a = ((i+.5)/count-.5)*w
                for j in range(int(shop),2):
                    _glass(wall,a,.057,1.32+j*3.53,w/count*.525,1.971,2,2,i+j+side)
                wall.block(a+w/count*.335,.018,.95,.033,.042,6.304,'b7ac9b',CLAD)
        R = H.at(side*20.58,depth,pi)
        _doors(R,0,.066,.19,2.05,4)
        _glass(R,0,.083,4.68,3.92,1.98,4,2,side)
        R.block(0,.54,3.61,3.09,1.31,.153,'b3af9e',CLAD)

    # Long walls of the auditorium. Keep the lower wall mostly solid between
    # escape doors. Deep reveals frame the upper row of glazing.
    for side in (-1,1):
        W = H.at(16.59*side,0,side*pi/2)
        start = 10.8 if side<0 else 14.4
        length = 60.74-start
        mid = side*(start+length/2)
        W.block(mid,.051,-.51,length,.136,1.43,'a5998a',CLAD)
        for h in (5.92,10.14):
            W.block(mid,.12,h,length,.31,.149,'e4ddcc',CLAD)
        for i in range(9):
            x = side*(17.7+i*4.97)
            W.block(x+side*2.41,.114,.84,.483,.34,9.65,'e3d8bf',CLAD)
            _glass(W,x,.064,6.62,2.05,2.81,3,2,side+i)
            if i in (0,4,7):
                _doors(W,x,.141,.208,2.36,i+side)
                W.block(x,.556,3.66,3.41,1.35,.153,'c3bdab',CLAD,cap='a79d8e')
                W.block(x,.957,3.612,1.521,.165,.054,'ffe2b5',LIGHT)
            elif i in (2,5,8):
                for j in range(6):
                    W.block(x,.096,2.36+.102*j,1.06,.164,.064,'817e72',METAL)
        for u in (15.14,40.22,59.84):
            W.beam((side*u,.284,.08),(side*u,.284,10.59),.083,'958f85',7)
            for h in (1.34,4.54,7.74):
                W.beam((side*u,.284,h),(side*u,.284,h+.085),.115,'77786e',6)
    R = H.at(0,60.74,pi)
    R.block(0,.049,-.52,33.16,.137,1.47,'a99e8d',CLAD)
    R.block(0,.086,9.97,33.16,.214,.186,'efe4ce',CLAD)
    for i in range(-3,4):
        _glass(R,i*4.5,.065,6.87,2.39,2.39,3,2,i)
        if i==0:
            _doors(R,0,.141,.195,3.17,7)
            R.block(0,.871,3.75,5.39,1.98,.211,'c6bdac',CLAD)
        else:
            _glass(R,i*4.5,.066,1.68,2.35,1.71,3,2,i+2)


def _portico(H):
    floor = PAVING + .45
    # Six free-standing piers leave five open bays. The enclosed wall is behind
    # the pillars, so the full width of the sheltered landing stays walkable.
    H.block(0,1.3,-.42,29.55,3.4,floor+.42,'c5bcad',PATH,cap='dfd6c4')
    for j in range(3):
        d = 4.075-.43*j
        h = PAVING+.15*(j+1)
        H.block(0,d,-.14,26.5,.43,h+.14,'b4a999',PATH,cap='ded6c6')
        H.block(0,d+.171,h+.002,26.5,.038,.006,'978f83',METAL)
    for x in (-13.31,-7.5,7.5,13.31):
        p = [(x,4.228,1.096),(x,3.125,1.425),(x,2.645,1.425)]
        for a,b in zip(p,p[1:]):
            H.beam(a,b,.035,'9b9e99',7)
        for a in p:
            H.beam((a[0],a[1],a[2]-.867),a,.031,'868f8f',6)
    # Straight east ramp rises 0.45 m over 7.2 m to the end of the landing.
    for d in (.285,2.45):
        for x,h in ((14.775,floor),(18.375,floor-.225),(21.975,PAVING)):
            H.beam((x,d,h),(x,d,h+.891),.029,'838f8e',6)
        for h in (.524,.891):
            H.beam((14.775,d,floor+h),(21.975,d,PAVING+h),.034,'9ba5a0',7)
    p = [H.xyz(u,d,h) for u,d,h in [(14.775,2.45,floor),(21.975,2.45,PAVING),
                                    (21.975,.285,PAVING),(14.775,.285,floor)]]
    H.m.quad(*p,'d7d0bf',PATH)
    for i,j in ((0,1),(2,3)):
        H.m.quad((*p[i][:2],H.z),(*p[j][:2],H.z),p[j],p[i],'bab19f',PATH)
    for j in range(5):
        u = (j-2)*5.
        _glass(H,u,.087,4.24,4.61,5.19,4,3,j)
        H.block(u,.096,3.928,4.9,.297,.257,'cfc9b9',CLAD)
        if j in (1,2,3):
            _doors(H,u,.083,floor,2.657,j)
            for side in (-1,1):
                _glass(H,u+side*1.864,.079,floor+.118,.925,3.174,1,2,j+side)
        else:
            _glass(H,u,.079,floor+.149,4.56,3.17,4,2,2*j)
        H.block(u,1.238,9.512,1.616,.31,.079,'ffefd4',LIGHT)
    for i in range(6):
        x = (i-2.5)*5.
        H.block(x,2.453,floor,.871,.906,9.11,'eee6d4',CLAD)
        H.block(x,2.453,floor,1.044,1.023,.615,'b8ae9d',CLAD)
        H.block(x,2.453,1.179,1.061,1.043,.097,'e4dcc7',CLAD)
        H.block(x,2.453,9.319,1.127,1.221,.289,'ddd6c5',CLAD)
        for k in range(1,8):
            H.plate(x,2.914,1.216+k*1.012,.871,.021,'c4bdaf',CLAD)
    # Projecting limestone fascia and cast characters, centred over the door axis.
    for h,height,d,w,c in [(9.58,.192,2.776,30.24,'c9c3b5'),(9.772,1.918,2.703,30.,'e5dbc4'),
                          (11.69,.119,2.81,30.21,'b3a997'),(11.809,.287,3.017,30.66,'f2e9d5')]:
        H.block(0,(d+.087)*.5,h,w,d+1.013,height,c,CLAD)
    for x in (-12.,-9.,-6.,6.,9.,12.):
        H.plate(x,3.259,9.78,.024,1.88,'c8beab',CLAD)
    relief_letters(H,'闻欣堂',0,3.29,10.72,1.46,2.835,'745337','554636',.099)
    for side in (-1,1):
        x = side*24.65
        H.block(x,1.61,-.021,1.67,1.81,.468,'bdb3a2',CLAD,cap='79543c')
        for dx in (-.43,.43):
            for dy in (-.49,.49):
                _plant(H.m,'box',*H.xy(x+dx,-1.61+dy),.616,2.1,H.z+.386)
        _plant(H.m,'scarlet',*H.xy(x,-1.61),.805,1.28,H.z+.384)


def auditorium(m):
    """Build the hall at its original slot and return solid building footprints."""
    m.group('22 · 闻欣堂 / auditorium')
    H = _hall(m)
    _join_walk(m,H.plan(_hall_walks()))
    _route(H,'闻欣堂门前',4.3,[(0,-5.32),(0,-3.),(0,-1.15)],start=LONGJI)
    _route(H,'闻欣堂东坡道',1.78,[(22.92,-5.32),(22.92,-1.34),(14.54,-1.34),
                               (13.68,-1.15),(0,-1.15)])
    _route(H,'闻欣堂侧后便道',3.,[
        (-26.39,-5.32),(-26.39,12.3),(-18.155,12.3),(-18.155,62.42),
        (18.155,62.42),(18.155,15.9),(26.39,15.9),(26.39,-5.32),(-26.39,-5.32)])
    _route(H,'闻欣堂后门',3.7,[(0,62.42)],end=REAR_LINK)
    H.block(0,-30.37,-.8,33.18,60.74,11.38,'ded5c0',CLAD)
    _hipped(H)
    _wings(H)
    _portico(H)
    # Evergreen planting beside the hall, leaving the main entrance and side
    # doors unobstructed. V4-R is evidence for conifers, not for individual trees.
    for side in (-1,1):
        for i,d in enumerate((4.,12.,22.,29.,37.,45.,53.,60.)):
            x,y = H.xy((30.79 if i<2 else 23.89)*side,d)
            _plant(m,'spruce' if i%3!=1 else 'juniper',x,y,8.7+1.34*cos(i+side),1.06)
    return [H.plan(_hall_plan())]


def _positions():
    # Number the courts bank by bank, in rows from the north facing the hall.
    return [(s*(FIRST+i*PITCH),n) for s in (-1,1) for n in ROWS
            for i in range(HALF_COLUMNS)]


def court_centres():
    """Return (east, north, net bearing in radians from +X) for each court."""
    F = _field()
    return [(*map(float,F.xy(u,n)),F.a) for u,n in _positions()]


def _paint(Q):
    # Each coloured rectangle owns its part of the floor. No stack of nearly
    # coincident surfaces, no centre stripe through the space under the net.
    d,s,l = DOUBLES/2,SINGLES/2,LENGTH/2
    r = l-BACK
    x = [LINE/2,s-LINE,s,d-LINE,d,d+.55]
    y = [SHORT,SHORT+LINE,r-LINE,r,l-LINE,l,l+.55]
    x = [-u for u in x[::-1]]+x
    y = [-v for v in y[::-1]]+y
    for a,b in zip(x,x[1:]):
        u = abs((a+b)/2)
        for p,q in zip(y,y[1:]):
            n = abs((p+q)/2)
            if u>d or n>l:
                c = EDGE
            elif (u>d-LINE or s-LINE<u<s or n>l-LINE or SHORT<n<SHORT+LINE
                  or r-LINE<n<r or (u<LINE/2 and n>SHORT)):
                c = PAINT
            else:
                c = PLAY
            Q.m.quad(Q.xyz(a,-p),Q.xyz(b,-p),Q.xyz(b,-q),Q.xyz(a,-q),c,SPORT)


def _deck(F):
    m = F.m
    x,y = DECK
    deck = rect(-x,-y,x,y)
    positions = _positions()
    w,h = DOUBLES*.5+.55,LENGTH*.5+.55
    mats = [rect(i-w,j-h,i+w,j+h) for i,j in positions]
    banks = unary_union([rect(-41.69,-FY,-2.22,FY),rect(2.22,-FY,41.69,FY)])
    apron = rect(-2.22,-FY,2.22,y)
    trench = unary_union([rect(41.69*s-.074,-FY,41.69*s+.074,FY) for s in (-1,1)])
    area = unary_union(mats)
    if not banks.covers(area) or abs(area.area-4*w*h*len(mats))>.001:
        raise ValueError('Review the badminton offsets. Court surrounds overlap or exceed the site.')
    # The map uses the very same open areas between the court surrounds.
    m.walk_mask = m.walk_mask.union(F.plan(deck.difference(area)))
    for pg,c,mat in [
        (deck.difference(unary_union([banks,apron,trench])),'c0b9aa',PATH),
        (apron,'bd7863',SPORT), (trench,'475953',PATH),
        (banks.difference(area.union(trench)),RUNOFF,SPORT)]:
        m.roof(F.plan(pg),F.z,c,mat)
    # Close the slab down to the subgrade, including the edge at the three gates.
    top = [F.xyz(u,-v) for u,v in ((-x,-y),(x,-y),(x,y),(-x,y))]
    low = [(u,v,r-.38) for u,v,r in top]
    m.quad(*low[::-1],'ac9e86',PATH)
    for i in range(4):
        m.quad(low[i-1],low[i],top[i],top[i-1],'b2ac9f',PATH)
    for side in (-1,1):
        for j in range(-27,28):
            F.block(side*41.69,j,-.018,.161,.043,.022,'768077',METAL)
    for i,j in positions:
        Q = F.at(i,j)
        _paint(Q)
        _net(Q)


def _net(Q):
    m = Q.m
    half = DOUBLES*.5
    tape = .075*.5                   # 75 mm tape folded over the top cord
    knots, drops = 320, 38            # ca. 19 mm square openings
    def top(u):
        return MID_HEIGHT+(END_HEIGHT-MID_HEIGHT)*(u/half)**2

    # A dark woven net under a continuous white binding. Individual warp and
    # weft strips are kept double sided in the GLB, with a small depth offset.
    dark = '293637'
    thread = .00089
    for i in range(1,knots):
        u = (i/knots-.5)*DOUBLES
        h = top(u)
        m.quad(Q.xyz(u-thread,0,h-NET_DROP),Q.xyz(u+thread,0,h-NET_DROP),
               Q.xyz(u+thread,0,h-tape),Q.xyz(u-thread,0,h-tape),dark,METAL)
    segments = 10
    for i in range(segments):
        a,b = (i/segments-.5)*DOUBLES,((i+1)/segments-.5)*DOUBLES
        h,k = top(a),top(b)
        for j in range(1,drops+1):
            depth = tape+(NET_DROP-tape)*j/drops
            thick = thread*2 if j<drops else .007
            m.quad(Q.xyz(a,.001,h-depth),Q.xyz(b,.001,k-depth),
                   Q.xyz(b,.001,k-depth+thick),Q.xyz(a,.001,h-depth+thick),dark,METAL)
        for d in (-.005,.005):
            m.quad(Q.xyz(a,d,h-tape),Q.xyz(b,d,k-tape),
                   Q.xyz(b,d,k),Q.xyz(a,d,h),'fff9e7',METAL)
        m.quad(Q.xyz(a,.005,h),Q.xyz(b,.005,k),Q.xyz(b,-.005,k),Q.xyz(a,-.005,h),'fffef2',METAL)
    for side in (-1,1):
        u = side*half
        # The shaft lies on the doubles sideline. Sockets and tensioners extend
        # outwards from it and the mesh is tied all the way to both posts.
        x,y = Q.xy(u,0.)
        m.col(x,y,Q.z,.032,END_HEIGHT,POST,10,m=METAL)
        Q.block(u+side*.054,0,-.045,.173,.207,.068,'576e76',METAL)
        Q.block(u+side*.111,0,.023,.061,.073,.098,'435f64',METAL)
        Q.plate(u-side*.027,.001,END_HEIGHT-NET_DROP,.02,NET_DROP-tape,dark,METAL)
        for h in (.794,1.168,1.486):
            m.col(x,y,Q.z+h,.037,.019,'d4cbae',8,m=METAL)
        Q.block(u+side*.05,0,1.369,.071,.068,.126,'d2ac53',METAL)
        Q.beam((u,0,1.54),(u+side*.064,0,1.432),.008,'e5d4b6',4)
        Q.beam((u+side*.061,0,1.411),(u+side*.061,.063,1.411),.018,'70797b',6)


def _fence_run(F, p, q):
    dx,dy = q[0]-p[0],q[1]-p[1]
    Q = F.at(*p,atan2(dy,dx))
    length = hypot(dx,dy)
    count = math.ceil(length/3.64)
    height, bottom = 3.11,.124
    for i in range(1,count):
        x = i*length/count
        Q.block(x,0,-.076,.091,.091,height+bottom+.144,FENCE,METAL)
        Q.block(x,0,0,.17,.17,.126,'456b5b',METAL)
    for h,r in [(bottom,.046),(1.071,.031),(2.151,.031),(height+bottom,.053)]:
        Q.block(length*.5,0,h-r*.5,length,r*1.1,r,FENCE,METAL)
    # Clip both families of chain-link diagonals to each *separate* run. No
    # invisible sheet, bar or wire is allowed to span a walk-through opening.
    for sign in (-1,1):
        for x in np.arange(-height,length,.187):
            a,b = max(0.,-x),min(height,length-x)
            if b-a<.021:
                continue
            h = bottom+(a if sign>0 else height-a)
            k = bottom+(b if sign>0 else height-b)
            d = .0032*sign
            Q.m.quad(Q.xyz(x+a,d,h-.0048),Q.xyz(x+b,d,k-.0048),
                     Q.xyz(x+b,d,k+.0048),Q.xyz(x+a,d,h+.0048),'355f52',METAL)


def _gate_sign(Q,ids):
    # Pictogram for the pedestrian entrance. The numeric ranges are derived
    # from the model layout. No official venue name or capacity is asserted.
    navy, ivory = '244a70','f4f4e9'
    for h in (1.571,2.174):
        Q.block(0,-.075,h,1.072,.104,.064,'82908c',METAL)
    Q.block(0,0,1.45,1.061,.084,.885,navy,METAL)
    Q.plate(0,.049,1.477,.992,.825,ivory,METAL)
    Q.plate(0,.056,1.699,.956,.587,navy,METAL)
    Q.type(f'{ids[0]:02d} - {ids[1]:02d}',0,.069,1.585,.163,.118,navy)
    # Angled feather fan and cork, read from across Longji Road.
    def p(x,y):
        return (.865*x+.502*y,.073,1.988-.502*x+.865*y)
    for i in range(-2,3):
        Q.beam(p(.033*i,-.091),p(.083*i,.182-.012*abs(i)),.014,ivory,5)
    for j in (-1,1):
        Q.beam(p(0,.206),p(j*.165,.162),.015,ivory,5)
    Q.beam(p(-.079,-.102),p(.079,-.102),.021,ivory,5)
    ball(Q.m,Q.xyz(*p(0,-.163)),(.071,.037,.068),ivory,METAL,9,5,Q.a)


def _enclosure(F):
    lower, upper = SIDE_ENTRY-1.78, SIDE_ENTRY+1.78
    _fence_run(F,(-FX,-FY),(FX,-FY))
    for side in (-1,1):
        x = side*FX
        _fence_run(F,(x,-FY),(x,lower))
        _fence_run(F,(x,upper),(x,FY))
        _fence_run(F,(x,FY),(side*NORTH_ENTRY,FY))
        for u,n in [(x,-FY),(x,FY),(x,lower),(x,upper),(side*NORTH_ENTRY,FY)]:
            F.block(u,-n,-.103,.145,.145,3.486,FENCE,METAL)
            F.block(u,-n,.015,.249,.249,.169,'637e70',METAL)
            F.block(u,-n,3.383,.171,.171,.045,'91a297',METAL)
            if abs(u)<FX or abs(n)<FY:
                F.block(u,-n,1.039,.152,.152,.113,'edc66b',METAL)
        for n,sign in ((lower,-1),(upper,1)):
            F.beam((x,-n,.136),(x,-n-sign*2.06,3.23),.029,FENCE,5)
        F.beam((side*NORTH_ENTRY,-FY,.125),(side*(NORTH_ENTRY+2.08),-FY,3.22),.029,FENCE,5)
        size = HALF_COLUMNS*len(ROWS)
        _gate_sign(F.at(side*(NORTH_ENTRY+.62),FY+.116,pi),
                   (1,size) if side<0 else (size+1,size*2))


def _floodlight(Q):
    # Slender twin-arm standards along the sides of each four-court bank.
    m = Q.m
    steel = 'bac1bc'
    m.col(Q.x,Q.y,Q.z-.184,.242,.389,'abaea4',10,m=CLAD)
    m.col(Q.x,Q.y,Q.z+.205,.153,7.99,steel,9,.071,METAL)
    m.col(Q.x,Q.y,Q.z+.201,.177,.576,FENCE,9,m=METAL)
    Q.block(0,.133,.887,.149,.048,.372,'718486',METAL)
    for side in (-1,1):
        u = side*1.168
        Q.beam((0,.01,7.712),(u,.273,8.39),.052,steel,7)
        Q.beam((0,.01,8.16),(u,.273,8.39),.025,'8c9898',5)
        # Tilt the optical face towards the court, with a deep rear housing.
        def pt(x,v,h):
            return Q.xyz(u+x,.322+v,8.346+.41*v+h)
        lower = [pt(x,v,0.) for x,v in ((-.31,.22),(.31,.22),(.31,-.22),(-.31,-.22))]
        upper = [pt(x,v,.127) for x,v in ((-.31,.22),(.31,.22),(.31,-.22),(-.31,-.22))]
        m.quad(*lower[::-1],'809394',METAL)
        m.quad(*upper,'456883',METAL)
        for i in range(4):
            m.quad(lower[i-1],lower[i],upper[i],upper[i-1],'6a8390',METAL)
        for i in range(3):
            a,b = -.268+.183*i,-.106+.183*i
            m.quad(pt(a,-.176,-.009),pt(b,-.176,-.009),
                   pt(b,.182,-.009),pt(a,.182,-.009),'ffefd1',LIGHT)


def _bench(Q):
    for side in (-1,1):
        x = side*.869
        Q.block(x,0,.024,.094,.426,.361,'45605b',METAL)
        Q.block(x,0,.378,.096,.521,.046,'414f4e',METAL)
        Q.block(x,0,-.021,.16,.494,.067,'748279',METAL)
        Q.beam((x,-.212,.313),(x,-.342,.875),.028,'495f5c',6)
    for j in range(5):
        Q.block(0,(j-2)*.106,.421,2.276,.097,.042,
                ('a16b49','a97451','9e6844')[j%3],TIMBER)
    for j in range(3):
        Q.block(0,-.241-j*.024,.542+j*.107,2.276,.044,.091,'ad7953',TIMBER)


def _rest(Q):
    for s in (-1,1):
        _bench(Q.at(s*1.189,0))
        x = s*2.456
        Q.block(x,-.51,-.069,.079,.082,2.673,FENCE,METAL)
        Q.beam((x,-.51,1.893),(x,.689,2.428),.032,FENCE,6)
        Q.beam((x,-.857,2.562),(x,.846,2.42),.039,FENCE,6)
    # Ribbed, gently pitched cover over two benches. Leave space in front
    # so someone entering the side gate can pass without crossing a court.
    def roof(x,d):
        return Q.xyz(x,d,2.56-d*.083)
    for i in range(8):
        a,b = (i-4)*.674,(i-3)*.674
        Q.m.quad(roof(a,.84),roof(b,.84),roof(b,-.86),roof(a,-.86),
                 '87b6b0' if i%2 else '8fbdb7',METAL)
        Q.m.beam(roof(a,-.86),roof(a,.84),.023,'749696',5,METAL)
    Q.m.beam(roof(2.696,-.86),roof(2.696,.84),.023,'749696',5,METAL)
    for d in (-.86,.84):
        Q.m.beam(roof(-2.696,d),roof(2.696,d),.046,'497573',6,METAL)


def courts(m):
    """Replace the V4 bicycle storage interpretation in the existing group slot."""
    m.group('03e · 闻欣堂南 / 羽毛球场')
    F = _field(m)
    _join_walk(m,_links(F))
    _deck(F)
    _enclosure(F)
    for side in (-1,1):
        for n in ROWS:
            _floodlight(F.at(side*40.918,n,-side*pi/2))
            _floodlight(F.at(side*2.675,n,side*pi/2))
        for n in (-18.,0.,18.):
            _rest(F.at(side*44.551,n,-side*pi/2))
        # Stagger the evergreen row at the edge of the approach, clear of road trees.
        for i in range(4):
            x,y = F.xy(side*(6.5+10.31*i),30.52)
            _plant(m,'juniper' if i%2 else 'spruce',x,y,6.07+.74*cos(i-side),.983)
    _route(F,'羽毛球场北门与场内中道',4.44,[(0,FY),(0,-FY+1.53)],start=LONGJI)
    for side,entry,name in [(-1,WEST_LINK,'西'),(1,EAST_LINK,'东')]:
        u = SIDE_AISLE*side
        _route(F,'羽毛球场'+name+'门接路',3.08,
               [(FX*side,SIDE_ENTRY),(u,SIDE_ENTRY)],start=entry)
        _route(F,'羽毛球场'+name+'侧通道',2.24,[(u,FY-1.29),(u,-FY+1.29)])
    for a,b in zip(ROWS,ROWS[1:]):
        mid = (a+b)*.5
        _route(F,'羽毛球场排间通道',2.34,[(-SIDE_AISLE,mid),(SIDE_AISLE,mid)])
