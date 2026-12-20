"""Common local frame for Wenxin Hall, its side courts and the former pitch.

Positive local u points along the facade to the east. v points behind the
colonnade. The sport types come from the photographer, not the historic OSM
labels. See 闻欣堂依据.md and wenxin_sides.py for scale and assumptions.
"""
from common import *
import streets

HALL_WAY, SITE_WAY = 232146122, 346702564
# The following colours and line widths apply only at the Wenshao mural site.
PLAY, EDGE = '33886f', '337c69'
PAINT, POST = 'fffbed', '28617a'
DECK = (46.1, 27.7)
SIDE_ENTRY = -11.65
PAVING = .114
# World coordinates shared with the neighbouring road and walk centre lines.
LONGJI = (-125.8005,56.8809)
REAR_LINK = (-128.7767,149.4051)
EAST_LINK = (-76.,4.2)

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
    x, y = np.array(Polygon(p).centroid.coords[0])
    a = atan2(p[2][1]-p[1][1], p[2][0]-p[1][0])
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


def former_pitch():
    """Retain this separate hardstand without assigning an unverified sport."""
    F=_field()
    pad=F.plan(rect(-DECK[0],-DECK[1],*DECK))
    return pad,_links(F)


def reserved():
    from wenxin_sides import reserved as edges
    H = _hall()
    return unary_union([H.plan(_hall_plan().union(_hall_walks())),edges(),*former_pitch()])


def auditorium(m):
    from wenxin_hall import auditorium as create
    return create(m)


def courts(m):
    from wenxin_sides import courts as add
    m.group('03e · 闻欣堂两侧 / 匹克球与简易羽网')
    add(m)


def plant(m):
    import wenxin_sides
    wenxin_sides.plant(m)
    # The old hardstand south of Longji is still framed by trees. No
    # regulation lines, nets or team courts are inferred at this location.
    F=_field(m)
    for side in (-1,1):
        for i in range(4):
            x,y = F.xy(side*(6.5+10.31*i),30.52)
            _plant(m,'juniper' if i%2 else 'spruce',x,y,6.07+.74*cos(i-side),.983)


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
