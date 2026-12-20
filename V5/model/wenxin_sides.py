"""闻欣堂两侧的场地。测量与建模边界见《闻欣堂依据》。

坐标系同 wenxin._hall，前墙中央为原点，u 向东、v 向北，单位米。
实拍者确认西侧仅一副简易羽毛球架、东侧为匹克球场。东侧片数、
方向与网门尺度依据地块可用宽深和照片估计，不是实测数据。
"""
from math import atan2, ceil, cos, hypot, pi, sin

from common import (CLAD, GLASS, LIGHT, MASON, METAL, PATH, Polygon, SPORT,
                    ball, rect, sweep, unary_union, z)
from paving5 import sidewalls
import wenxin as wx

WEST = (-46.70, 13.80, -19.72, 64.20)
EAST = (27.56, 10.75, 47.30, 55.15)
FENCE = (27.70, 10.89, 47.16, 55.01)   # axes of the dark green rails
GATE = (12.40, 15.16)                  # opening in the west run
GATE_V = 13.75
W_NET = (-28.78, 21.45)
COLUMNS = (32.62, 42.24)
ROWS = (24.46, 45.20)
AISLE = sum(COLUMNS)/2
CROSS = sum(ROWS)/2

# USA Pickleball Rulebook, section 2. A line is part of the area it bounds.
FOOT = .3048
INCH = FOOT/12
WIDTH, LENGTH = 20*FOOT, 44*FOOT
LINE, KITCHEN = 2*INCH, 7*FOOT
NET_WIDTH = 22*FOOT                    # between inner faces of the posts
NET_EDGE, NET_MID = 36*INCH, 34*INCH
NVZ, SERVICE, APRON, LINE_COLOUR = '4886b1', '3f609a', '499dbc', 'fcfbed'
RAIL, WIRE, BENCH = '17624f', '275749', '2e383e'

# Keep the two pedestrian approaches continuous back to the hall forecourt.
_WEST_PATH = ((-26.39,-7.35),(-26.39,12.30),(W_NET[0],14.68),
              (W_NET[0],W_NET[1]-5.))
_EAST_PATH = ((26.39,-7.35),(26.39,GATE_V),(FENCE[0],GATE_V),
              (AISLE,GATE_V),(AISLE,ROWS[0]))


def _world(path):
    H = wx._hall()
    return [tuple(map(float,H.xy(*p))) for p in path]


def west_route():
    return _world(_WEST_PATH)


def east_route():
    return _world(_EAST_PATH)


def net_centre():
    """Western freestanding net only. There is no marked badminton rectangle."""
    H = wx._hall()
    return (*map(float,H.xy(*W_NET)), float(H.a))


def court_centres():
    """Pickleball centres in world metres, net bearing in radians from +X."""
    H = wx._hall()
    return [(*map(float,H.xy(u,v)),float(H.a)) for v in ROWS for u in COLUMNS]


def reserved():
    # Include planting strips and wing returns. Keep all four streets outside.
    return wx._hall().plan(unary_union([
        rect(-55.1,-4.33,-16.59,72.15), rect(16.59,-4.33,51.35,72.15),
        _walks()]))


def _corner(r):
    # The low planter curb and the paving follow concentric arcs.
    return [(-34.791+r*sin(i*pi/16),-1.492+r*cos(i*pi/16)) for i in range(9)]


def _walks():
    """Return the additional south forecourts and the east gate approach."""
    bend = _corner(1.912)
    bend[0] = (bend[0][0],.42)
    return unary_union([
        rect(WEST[0],.42,-27.56,WEST[1]),
        Polygon(bend+[(bend[-1][0],-6.22),(-27.56,-6.22),(-27.56,.42)]),
        rect(27.56,-6.22,32.54,EAST[1]),
        rect(32.54,.42,36.21,EAST[1]),
        rect(19.72,17.40,EAST[0],19.72),
        rect(EAST[0]-2.58,19.72,EAST[0],EAST[3]),
    ])


def _approaches(H):
    # Close only exposed outer faces. Shared edges of the deck, the existing
    # paths and the front walks have the same finish height.
    m = H.m
    plan = H.plan(_walks())
    decks = H.plan(rect(*EAST).union(rect(*WEST)))
    adjacent = getattr(m,'walk_mask',Polygon()).intersection(plan.envelope)
    boundary = plan.boundary.difference(adjacent.union(decks).buffer(.004))
    wx._join_walk(m,plan)
    sidewalls(m,boundary,-.07,wx.PAVING,'ada190',PATH)


def _quad(Q,x0,y0,x1,y1,c,mat=SPORT):
    Q.m.quad(Q.xyz(x0,-y0),Q.xyz(x1,-y0),Q.xyz(x1,-y1),Q.xyz(x0,-y1),c,mat)


def _slab(F, bounds):
    """Vertical edge and underside. The coloured faces below own the top."""
    a,b,c,d = bounds
    top = [F.xyz(x,-y) for x,y in ((a,b),(c,b),(c,d),(a,d))]
    bottom = [(x,y,h-.36) for x,y,h in top]
    F.m.quad(*bottom[::-1],'a09786',PATH)
    for i in range(4):
        F.m.quad(bottom[i-1],bottom[i],top[i],top[i-1],'a8a08f',PATH)


def _concrete(F):
    # Weathered concrete control joints. No new regulation lines in the west.
    a,b,c,d = WEST
    u,v = (c-a)/6,(d-b)/10
    t = .007
    for i in range(6):
        x = a+i*u
        for j in range(10):
            y = b+j*v
            col = ('c5bfb3','c2bdb1','c5c0b5','c7c1b6')[(i*i+j*3+i*j)%4]
            _quad(F,x,y,x+u-t,y+v-t,col,PATH)
            _quad(F,x+u-t,y,x+u,y+v-t,'a7a297',PATH)
            _quad(F,x,y+v-t,x+u,y+v,'aba59a',PATH)


def _pickleball(Q):
    # Subdivide the mesh at the actual line edges. The centre service line
    # stops at the kitchen, and there are no badminton singles tramlines.
    w,h = WIDTH/2,LENGTH/2
    x = (-w,-w+LINE,-LINE/2,LINE/2,w-LINE,w)
    y = (-h,-h+LINE,-KITCHEN,-KITCHEN+LINE,KITCHEN-LINE,KITCHEN,h-LINE,h)
    for i,(a,b) in enumerate(zip(x,x[1:])):
        for j,(u,v) in enumerate(zip(y,y[1:])):
            if i in (0,4) or j in (0,2,4,6) or (i==2 and j!=3):
                c = LINE_COLOUR
            else:
                c = NVZ if j==3 else SERVICE
            _quad(Q,a,u,b,v,c)


def _net(Q, west=False):
    """Woven net with a sagging top band, knotted sides and two uprights."""
    half = 3.05 if west else NET_WIDTH/2
    edge, mid = (1.55,1.524) if west else (NET_EDGE,NET_MID)
    radius = .043 if west else .036
    tape = .081 if west else LINE
    yarn = '364345' if west else '293441'
    post = '106e60' if west else '2f4f5c'

    # 36 in is measured at each sideline, inside the 22 ft post gap.
    # Include those stations explicitly in the tape, including the short
    # level leads between the sidelines and the posts.
    span = half if west else WIDTH/2
    knots = [i*span/5 for i in range(-5,6)]
    if not west:
        knots = [-half,*knots,half]

    def top(x):
        return mid + (edge-mid)*min(1.,(x/span)**2)

    def base(x):
        return top(x)-.76 if west else .024

    # Ribbons are double-sided in the viewer, GLB and the offline renderer.
    for i in range(1,320):
        x = (i/160-1)*half
        Q.plate(x,.001,base(x),.0028 if west else .0024,top(x)-base(x)-tape,yarn,METAL)
    for x,y in zip(knots,knots[1:]):
        a,b = top(x),top(y)
        for i in range(39):
            t = i/39
            p,q = base(x)*(1-t)+(a-tape)*t,base(y)*(1-t)+(b-tape)*t
            width = .0024 if i else .014
            Q.m.quad(Q.xyz(x,-.001,p),Q.xyz(y,-.001,q),
                     Q.xyz(y,-.001,q+width),Q.xyz(x,-.001,p+width),yarn,METAL)
        if west:
            Q.m.quad(Q.xyz(x,0,a-tape-.019),Q.xyz(y,0,b-tape-.019),
                     Q.xyz(y,0,b-tape),Q.xyz(x,0,a-tape),'22544c',METAL)
        for d in (-.006,.006):
            Q.m.quad(Q.xyz(x,d,a-tape),Q.xyz(y,d,b-tape),
                     Q.xyz(y,d,b),Q.xyz(x,d,a),'fbf7e8',METAL)
        Q.m.quad(Q.xyz(x,.006,a),Q.xyz(y,.006,b),
                 Q.xyz(y,-.006,b),Q.xyz(x,-.006,a),'fffff6',METAL)
    for s in (-1,1):
        u = s*(half if west else half+radius)
        Q.m.col(*Q.xy(u,0),Q.z-.045,radius,edge+.045,post,8,m=METAL)
        Q.m.col(*Q.xy(u,0),Q.z-.03,.081,.052,'627572',8,m=METAL)
        if west:
            for h in (.82,1.427):
                Q.m.col(*Q.xy(u,0),Q.z+h,.047,.016,'dbd6be',7,m=METAL)
        else:
            Q.block(s*(half-.014),0.,base(half),.028,.018,
                    edge-base(half)-tape,'454954',METAL)
            Q.block(u+s*.044,0,edge-.181,.054,.068,.14,'425f64',METAL)
            Q.beam((u+s*.059,0,edge-.111),(u+s*.059,.106,edge-.111),
                   .014,'c1c1a8',6)
    if not west:
        Q.block(0,0,.004,.043,.014,mid-.004,'e0ded2',METAL)


def _decks(F):
    m = F.m
    west,east = rect(*WEST),rect(*EAST)
    for bounds in (WEST,EAST):
        _slab(F,bounds)
    _concrete(F)
    _net(F.at(*W_NET),west=True)
    courts = [(x,y) for y in ROWS for x in COLUMNS]
    # Never silently turn a spacing edit into overlapping, clipped courts.
    clear = unary_union([rect(x-15*FOOT,y-30*FOOT,x+15*FOOT,y+30*FOOT)
                         for x,y in courts])
    if (not rect(*FENCE).buffer(-.05).covers(clear)
            or abs(clear.area-len(courts)*30*60*FOOT**2)>.001):
        raise ValueError('Review the pickleball clearances in wenxin_sides.py')
    pads = unary_union([rect(x-WIDTH/2,y-LENGTH/2,x+WIDTH/2,y+LENGTH/2)
                        for x,y in courts])
    surround = east.difference(pads)
    m.roof(F.plan(surround),F.z,APRON,SPORT)
    for x,y in courts:
        Q = F.at(x,y)
        _pickleball(Q)
        _net(Q)
    m.walk_mask = m.walk_mask.union(F.plan(west.union(surround)))


def _diamonds(Q, width, bottom, top):
    """Two clipped families of diagonals. No transparent wall spans the door."""
    height, pitch = top-bottom,.083
    for side in (-1,1):
        offset = side*.0021
        # Diamond openings are a little taller than wide in the close-up.
        span = .77*height
        for j in range(-ceil(span/pitch),ceil(width/pitch)):
            x = j*pitch
            u,v = max(0.,-x),min(span,width-x)
            if v-u<.007:
                continue
            a,b = (bottom+u/.77,bottom+v/.77) if side>0 else (top-u/.77,top-v/.77)
            Q.m.quad(Q.xyz(x+u,offset,a-.0032),Q.xyz(x+v,offset,b-.0032),
                     Q.xyz(x+v,offset,b+.0032),Q.xyz(x+u,offset,a+.0032),WIRE,METAL)


def _post(F,x,y,pivot=False):
    point = F.xy(x,y)
    r = .055 if pivot else .042
    for bottom,radius,h,c in ((-.064,r,1.858,RAIL),(-.035,r+.029,.078,'35695b'),
                               (1.715,r+.011,.057,'1b594b'),(1.794,r+.006,.027,RAIL)):
        F.m.col(*point,F.z+bottom,radius,h,c,8,m=METAL)


def _run(F,p,q):
    dx,dy = q[0]-p[0],q[1]-p[1]
    Q = F.at(*p,atan2(dy,dx))
    length = hypot(dx,dy)
    bays = ceil(length/3.04)
    for i in range(1,bays):
        _post(Q,i*length/bays,0)
    for h,r in ((.059,.022),(1.751,.031)):
        Q.beam((0,0,h),(length,0,h),r,RAIL,7)
    _diamonds(Q,length,.059,1.751)


def _door(F,y,outward,swing):
    # Both leaves swing INSIDE the fence. Offset the jambs so the posts
    # and their caps stay fixed, while the steel rails hinge around them.
    Q = F.at(FENCE[0],y,outward*(pi/2-swing*pi/180))
    width = (GATE[1]-GATE[0])/2-.075
    for x in (.071,width):
        Q.block(x,0.,.079,.054,.059,1.634,RAIL,METAL)
    for h in (.096,1.675):
        Q.block(.5*(width+.071),0,h,width-.071,.052,.044,RAIL,METAL)
    _diamonds(Q.at(.077,0),width-.077,.132,1.685)
    Q.block((width+.071)/2,0,.808,width-.071,.041,.242,
            '1c7058' if outward<0 else '165846',METAL)
    for h in (.797,1.043):
        Q.block((width+.071)/2,0,h,width-.071,.058,.027,RAIL,METAL)
    for h in (.238,1.43):
        Q.m.col(*Q.xy(.061,0.),Q.z+h,.041,.104,'4c806b',7,m=METAL)
    # Through handle with two visible, rounded pulls.
    for side in (-1,1):
        for h in (.85,1.0):
            Q.beam((width-.124,0,h),(width-.124,side*.082,h),.014,'89a197',5)
        Q.beam((width-.124,side*.082,.85),(width-.124,side*.082,1.),.013,'97aba4',5)


def _notices(Q):
    # Small signs seen on the left of the gate. Their text is not legible.
    Q.block(0,0,.991,.747,.032,.443,'ebe6ce',METAL)
    Q.block(-.689,0,1.057,.504,.032,.327,'425d68',METAL)
    for side in (-1,1):
        d = .018*side
        Q.plate(-.689,d,1.089,.448,.237,'dcdacb',METAL)
        Q.plate(-.689,d*1.15,1.196,.443,.053,'a85436',METAL)
        Q.plate(.128,d,1.307,.358,.036,'964730',METAL)
        for j in range(3):
            Q.plate(.09,d,1.107+j*.047,.308+j*.039,.015,'697378',METAL)
        for i in range(12):
            a,b = i*pi/6,(i+1)*pi/6
            Q.m.quad(*(Q.xyz(-.213+r*cos(t),d,1.214+r*sin(t))
                       for t,r in ((a,.118),(b,.118),(b,.094),(a,.094))),'b54a31',METAL)
        Q.m.quad(*(Q.xyz(-.213+x,d,1.214+y) for x,y in
                   ((-.084,.065),(.065,-.084),(.083,-.064),(-.065,.084))),'b54a31',METAL)


def _enclosure(F):
    a,b,c,d = FENCE
    lo,hi = GATE
    corners = ((a,lo),(a,b),(c,b),(c,d),(a,d),(a,hi))
    for p,q in zip(corners,corners[1:]):
        _run(F,p,q)
    for x,y in corners:
        _post(F,x,y,y in GATE)
    _door(F,lo,1,69)
    _door(F,hi,-1,82)
    _notices(F.at(a-.043,hi+1.02,-pi/2))


def _paddle_sign(Q,colour):
    """Graphic paddle and ball on a low barrier. No invented venue lettering."""
    Q.block(0,0,-.018,.94,.371,.154,'394752',METAL)
    Q.block(0,0,.118,.843,.24,.513,colour,METAL)
    for s in (-1,1):
        d = .122*s
        # A short grip and a rounded paddle head.
        Q.m.quad(*(Q.xyz(u,d,h) for u,h in
                   ((-.173,.186),(-.134,.224),(.017,.402),(-.025,.437))),
                 'ebdebe',METAL)
        for i in range(10):
            a,b = i*pi/5,(i+1)*pi/5
            Q.m.surface([Q.xyz(.016,d,.438),Q.xyz(.016+.106*cos(a),d,.438+.107*sin(a)),
                         Q.xyz(.016+.106*cos(b),d,.438+.107*sin(b))],[(0,1,2)],'f9ecdf',METAL)
        ball(Q.m,Q.xyz(.219,d,.375),(.053,.004,.053),'f2d377',METAL,7,4,Q.a)


def _kit(F):
    # Narrow, colourful court dividers and a standing panel behind the courts,
    # clear of the minimum playing envelopes, the gate and the central crosswalk.
    for i,(x,y,a) in enumerate(((28.49,CROSS-.942,.06),(34.54,CROSS+.942,.03),
                                (40.42,CROSS-.942,-.04),(46.18,CROSS+.942,-.06),
                                (31.54,54.66,0.),(44.44,54.66,0.))):
        _paddle_sign(F.at(x,y,a),('ce5684','bd467c','ca617c')[i%3])
    Q = F.at(40.2,54.66)
    for s in (-1.,1.):
        Q.block(s*.514,0.,-.03,.042,.042,1.865,'518081',METAL)
        Q.block(s*.514,0.,.005,.114,.516,.064,'446d6a',METAL)
    Q.block(0,0.,.277,1.099,.036,1.564,'eadfb6',METAL)
    for j in (-1.,1.):
        Q.plate(.02,.021*j,1.48,.87,.151,'549a97',METAL)
        Q.plate(.02,.021*j,.555,.69,.776,'70b6ad',METAL)
        Q.plate(.02,.024*j,.778,.45,.283,'42869a',METAL)
        Q.plate(.02,.027*j,.921,.51,.022,'efebc7',METAL)
        for i in range(3):
            Q.plate(-.084,.021*j,.354+i*.059,.73-i*.047,.019,'838571',METAL)


def _on_walk(F,u,v,a=0.):
    return F.at(u,v,a,float(z(*F.xy(u,v)))+wx.PAVING-F.z)


def _bench(Q):
    """Low backless, black steel benches in pairs along the open court."""
    for x in (-.902,.902):
        for d in (-.18,.18):
            foot = float(z(*Q.xyz(x,d)[:2]))+wx.PAVING-Q.z
            Q.block(x,d,foot-.024,.066,.059,.421-foot,BENCH,METAL)
        Q.block(x,0,.378,.069,.491,.048,BENCH,METAL)
    for i in range(6):
        Q.block(0,(i-2.5)*.084,.424,2.095,.075,.031,
                '364245' if i%2 else BENCH,METAL)


def _lights(Q):
    """Two small white luminaires on swept arms above the western benches."""
    white = 'eeeadf'
    Q.m.col(Q.x,Q.y,Q.z-.08,.193,.197,'a69e8f',8,m=MASON)
    Q.m.col(Q.x,Q.y,Q.z+.085,.102,4.923,white,9,.047,METAL)
    Q.m.col(Q.x,Q.y,Q.z+.116,.125,.346,'a8b4b3',8,.102,METAL)
    for s in (-1,1):
        curve = [(0,0,4.677),(.243,.078,4.925),(.693,.21,5.156),(1.024,.287,5.224)]
        sweep(Q.m,[Q.xyz(s*x,d,h) for x,d,h in curve],[.042,.039,.035,.033],white,n=6)
        Q.beam((0,0,4.968),(s*.702,.222,5.149),.016,'d3d1c5',5)
        Q.beam((s*.816,.258,5.162),(s*1.279,.363,5.22),.082,'dde4df',6)
        Q.block(s*1.084,.307,5.09,.388,.193,.063,'fff2d4',LIGHT)


def _stone(Q):
    # A shallow chamfer catches light on the three pale bicycle barriers.
    def ring(h,a,b,t):
        return [Q.xyz(u,-v,h) for u,v in ((-a+t,-b),(a-t,-b),(a,-b+t),(a,b-t),
                                            (a-t,b),(-a+t,b),(-a,b-t),(-a,-b+t))]
    layers = [ring(-.042,.302,.205,.019),ring(.314,.302,.205,.019),
              ring(.331,.284,.187,.011)]
    cap = [(0,j,j+1) for j in range(1,7)]
    Q.m.surface(layers[0][::-1],cap,'a29786',MASON)
    for i in range(2):
        p,q = layers[i:i+2]
        for j in range(8):
            Q.m.quad(p[j-1],p[j],q[j],q[j-1],'c7bfac' if not i else 'e0d7c5',MASON)
    Q.m.surface(layers[2],cap,'ddd4c2',MASON)


def _shelter(Q):
    # Transverse ribs on a small, open barrel-vaulted waiting canopy.
    steel = 'a2b0b3'
    for x in (-1.12,1.12):
        for y in (-2.36,2.36):
            low = float(z(*Q.xy(x,y)))+wx.PAVING-Q.z
            Q.block(x,-y,low-.048,.077,.077,2.373-low,steel,METAL)
            Q.block(x,-y,low-.014,.166,.157,.062,'708184',METAL)
        Q.beam((x,-2.53,2.325),(x,2.53,2.325),.043,steel,6)

    def rib(i,y):
        a = pi*i/12
        return Q.xyz(1.165*cos(a),-y,2.34+.546*sin(a))

    for i in range(12):
        a,b = rib(i,2.506),rib(i+1,2.506)
        Q.m.quad(a,b,rib(i+1,-2.506),rib(i,-2.506),
                 '819da2' if i%3 else '718f95',GLASS)
    for i in (2,6,10):
        Q.m.beam(rib(i,-2.5),rib(i,2.5),.022,steel,5,METAL)
    for y in (-2.47,-1.24,0.,1.24,2.47):
        sweep(Q.m,[rib(i,y) for i in range(13)],[.03]*13,steel,n=5)
        if abs(y)>2.:
            Q.beam((-1.195,-y,2.337),(1.195,-y,2.337),.038,steel,6)
            for i in (2,4,6,8,10):
                Q.m.beam(Q.xyz(0,-y,2.337),rib(i,y),.017,steel,5,METAL)
    for y in (-1.111,1.111):
        _bench(_on_walk(Q,.548,y,pi/2))


def _edging(F,points):
    """Narrow stone curb following the grade, including the curved corner."""
    for a,b in zip(points,points[1:]):
        u,v = b[0]-a[0],b[1]-a[1]
        L = hypot(u,v)
        count = ceil(L/.99)
        for i in range(count):
            x,y = a[0]+(i+.5)*u/count,a[1]+(i+.5)*v/count
            Q = _on_walk(F,x,y,atan2(v,u))
            Q.block(0,0,-.228,L/count-.008,.147,.326,'bcb6a6',CLAD,cap='e0dace')


def _furniture(F):
    for u in (-25.19,-27.77,-30.32):
        _stone(_on_walk(F,u,.16))
    for i in range(5):
        _bench(_on_walk(F,-31.91-i*2.29,1.077))
    for y in (6.2,12.,20.9,27.4,33.,40.2,47.1,53.,59.):
        for offset in (-1.13,1.13):
            _bench(_on_walk(F,-45.36,y+offset,pi/2))
    for y in (16.17,35.85,55.65):
        _lights(F.at(-46.16,y,pi/2))
    _edging(F,[(-46.78,64.21),(-46.78,.348),*_corner(1.84),(-32.951,-4.18)])
    _edging(F,[(32.466,-4.18),(32.466,.351),(36.283,.351),(36.283,10.69)])
    _shelter(_on_walk(F,33.87,5.06))


def _cycles(H):
    # Align wheels individually with z(x,y) on the sloping forecourt.
    from teaching_detail import bicycle, scooter
    for x,y,a,i in ((-23.36,-.904,2.54,0),(-24.716,-1.562,-.83,4),
                    (21.42,-.895,2.69,0),(23.53,-.825,-.375,1),
                    (-25.171,3.837,1.43,7),(25.07,-1.28,1.39,2),
                    (25.216,3.632,1.48,5),(25.17,5.804,1.373,1),
                    (25.198,8.245,1.815,3),(28.741,-.607,-.671,0)):
        h = float(z(*H.xy(x,y)))+wx.PAVING-H.z
        (scooter if i in (1,3) else bicycle)(H,x,-y,h,a,i)


def courts(m):
    """Add to the caller's existing component. This routine never changes IDs."""
    H = wx._hall(m)
    F = H.at(0.,0.,rise=wx.PAVING)
    _approaches(H)
    _decks(F)
    _enclosure(F)
    _kit(F)
    _furniture(F)
    _cycles(H)
    wx._route(H,'闻欣堂西侧简易羽毛球网',1.91,_WEST_PATH)
    wx._route(H,'闻欣堂东侧匹克球场入口',1.57,_EAST_PATH)
    wx._route(H,'匹克球场中央通道',2.,[(AISLE,ROWS[0]),(AISLE,CROSS),(AISLE,51.95)])
    wx._route(H,'匹克球场排间通道',1.5,[(29.14,CROSS),(AISLE,CROSS),(45.73,CROSS)])


def plant(m):
    """Seasonal instances rooted in the terrain on the tree belts, never the mats."""
    H = wx._hall()
    def tree(x,y,kind,h,w):
        wx._plant(m,kind,*H.xy(x,y),h,w)
    # Broad-based upright conifers beside the benches, broken by one bare crown.
    for i,x in enumerate((-34.59,-38.39,-42.36,-46.05,-50.44)):
        tree(x,-1.688+.176*sin(i),'juniper',6.71+.702*cos(i),2.16)
    for i,y in enumerate((2.93,8.14,13.59,18.72,23.83,28.67,34.28,
                          39.36,44.98,50.16,55.73,60.85,66.12)):
        tree(-49.74+.555*sin(i),y,'poplar' if i%4==2 else 'spruce',
             10.19+1.415*cos(7*i),1.42 if i%4==2 else 1.75)
        if i%2:
            tree(-53.49+.31*sin(3*i),y-1.018,'locust',11.53+.793*sin(i),.956)
    for i in range(7):
        tree(-46.93+4.476*i,67.94+.94*cos(i),'spruce' if i%3 else 'juniper',
             9.03+1.04*sin(i),2.01)
    tree(-30.762,70.737,'willow',11.54,.97)
    # Keep the camera sightline from the corner of the wing to the green gate.
    tree(34.448,-1.634,'juniper',7.43,2.053)
    tree(36.356,-1.853,'juniper',6.72,1.469)
    tree(39.76,5.194,'locust',12.71,1.136)
    for i in range(4):
        tree(39.94+3.096*i,-1.52+.287*sin(i),'juniper',7.41+.731*sin(i),1.637)
    for i in range(10):
        tree(49.661+.29*cos(i),5.096+5.696*i,
             ('spruce','juniper','spruce','locust')[i%4],9.52+1.392*sin(i),
             1.05 if i%4==3 else 1.68)
    for i in range(6):
        tree(22.418+.48*sin(i),23.82+5.578*i,'poplar' if i%3==0 else 'juniper',
             (12.71 if i%3==0 else 7.115)+.939*sin(i),1.17 if i%3==0 else 1.77)
    for i in range(7):
        tree(21.857+4.399*i,59.138+1.142*sin(i),'spruce' if i%2 else 'juniper',
             9.314+1.004*cos(i),1.91)
    for i in range(5):
        tree(22.545+5.943*i,66.488+1.718*sin(i),'maple' if i%3==1 else 'locust',
             11.323+1.063*sin(i),.92)
