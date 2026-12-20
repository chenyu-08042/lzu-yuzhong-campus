"""菊园 3–4 号公寓 · 雪后实拍 01。

The mapped wings are retained (OSM 232146099). V4-G places 3 south of 4
and shows the rounded lobby on their eastern link. Photo 01 constrains
the storefront sequence, glazing, tree habit and red parapet. Door width,
heights, parking counts and offsets from the loop road are interpretations.
The ground and vehicles follow the shared V5 surface in every season.
For the continuation along Longji, see faculty_lane.py (photos 02, 03).
"""
from math import atan2, cos, hypot, pi, sin
from random import Random

from common import (Face, Model, Polygon, rect, pts, z, tone,
                    BRICK, GLASS, METAL, LIGHT, CLAD, ROAD, PATH, SCREEN,
                    ball, sweep)
from landmarks import common as original_dorm, plain_roof, relief_letters
from teaching_detail import bicycle, wheel, basket
from streets import pave

GROUP = '30 · 菊园3–4号公寓'
X, Y = -464., -5.35                 # facade plane at the doors
ENTRY = X, Y
FLOOR = .128                        # 14 mm above the stock limestone
RED, DARK, CREAM = 'b55c50', '863d37', 'e7dfd2'
STEEL, INK = 'bec9c9', '353e43'


def reserved():
    """Leave the existing north–south road, its sidewalk and crossing free."""
    return rect(X-5.6, Y-9.75, -439.4, Y+9.75)


def plant(m):
    """Two dense ranks of evergreens, open overhead branchwork in winter."""
    rng = Random(341)
    def tree(kind, x, y, height, spread):
        root = float(m.ground_z(x, y))-.091
        m.plants.append([kind, x, y, root, height, spread, '菊园'])
    for sign in (-1, 1):
        for j in range(9):
            x = -461.21 + 2.44*j + rng.uniform(-.25, .25)
            y = Y + sign*rng.uniform(5.55, 6.15)
            tree('juniper' if j%4 else 'spruce', x, y,
                 rng.uniform(5.8, 8.4)*(.84 if sign < 0 else 1.), rng.uniform(.88, 1.04))
        for j in range(5):
            x = -462.35 + j*4.76 + rng.uniform(-.32,.32)
            tree('juniper', x, Y+sign*rng.uniform(7.66,8.17),
                 rng.uniform(6.3, 9.21), .91)
        for i, x in enumerate((-458.03, -451.18, -443.92)):
            tree('locust', x+sign*(.87+i*.29), Y+sign*(4.66+i*.12),
                 (12.9, 10.7, 12.6)[i]+sign*.76, .96 if sign>0 else .83)


def _wings(m, pg, base, rng):
    """Separate six-storey gables and dormitory balconies above the low link."""
    cut = rect(-474.41, -14.13, -469.33, 9.21)
    for wing in pts(pg.difference(cut)):
        plain_roof(m, wing, base, 19.5, RED, '738991', trim='e0d9cc', kick=3.)
        x0, y0, x1, y1 = wing.bounds
        m.box((x0+x1)*.5, (y0+y1)*.5, base+19.7,
              4.7, 3.31, 1.21, 'aa8d78', cap='d8cebd')
        ring = list(wing.exterior.coords)
        for (x, y), (u, v) in zip(ring, ring[1:]):
            w = hypot(u-x,v-y)
            if w < 6.1:
                continue
            F = Face(m, .5*(x+u), .5*(y+v), base, atan2(v-y,u-x))
            F.plate(0., .026, -1.89, w, 2.18, '928377', CLAD)
            # Narrow blank red endwalls are a prominent part of the view
            # looking uphill. A pale projecting rib rises past each eave.
            if abs(x-u) < .4:
                s = 1 if y0<Y else -1
                F.block(s*(w*.5-.34), .094, -.6, .51, .39, 20.83, CREAM, CLAD)
                F.block(0., .018, 19.47, w-.43, .43, .97, RED, BRICK, 'dbb19a')
                F.block(-s*w*.265, .11, 19.51, 2.73, .58, 2.04, RED, BRICK)
                for j in range(6):
                    F.pane(-s*w*.197, .065, 1.06+j*3.18, 1.25, 1.67,
                           rng.choice(('38495b','566874','4c626a')), 2)
                continue
            bays = max(2, round((w-1.02)/3.94))
            pitch = (w-1.02)/bays
            balconies = w>30 and ((y0<Y and F.u<0) or (y0>Y and F.u>0))
            for j in range(6):
                h = .39+j*3.18
                if balconies:
                    F.block(0., .384, h, w-.42, .886, .148, CREAM, CLAD)
                    F.block(0., .75, h+.1, w-.48, .172, .777, 'd8d3c7', CLAD)
                    F.block(0., .75, h+.865, w-.32, .228, .112, 'b6b7b3', METAL)
                for i in range(bays):
                    F.pane(pitch*(i+.5-bays*.5), .071, h+(.49 if balconies else .58),
                           pitch*.681, 1.99 if balconies else 1.77,
                           rng.choice(('486876','4e666c','355660','667c81')), 3)
            if balconies:
                for k in range(0,bays+1,2):
                    F.block(pitch*(k-bays*.5), .417, .39, .234, .886,
                            19.17, 'deded3', CLAD)
            if w>25:
                for k in (-1,1):
                    d = .954 if balconies else .134
                    p = k*(w*.5-.61)
                    F.beam((p,d,.01), (p,d,19.52), .064, '998b7f', 6)


def _lobby(m, pg, base, rng):
    """A recessed glass entry beneath two curved brick spandrels."""
    F = Face(m, X, Y, base, pi*.5)
    link = pg.intersection(rect(-474.42,-14.13,-469.30,9.21))
    plain_roof(m, link, base, 6.94, 'ad594d', '878c87', 'c8ac99')
    for a, x in ((pi*.5,-469.39),(-pi*.5,-474.355)):
        for j in range(2):
            for y in (-12.43, 2.82):
                Face(m,x,y,base,a).grid(0,.062,.85+3.25*j,2.81,1.89,4,2,
                                          '4b6a75','bcc3bf',.047)
    rear = Face(m,-474.36,Y,base,-pi*.5)
    rear.grid(0, .052, .91, 11.4, 4.94, 13, 3, '4c6673', STEEL, .076)
    # Side returns and recessed lobby. The central sill is a single low
    # granite tread. Wall and sill are separate solids for collision.
    F.block(0., -2.77, -1.7, 10.58, 5.48, 8.56, RED, BRICK)
    for s in (-1,1):
        F.block(s*4.24, .18, -1.12, 1.99, .63, 4.16, 'aa5144', BRICK)
        F.block(s*3.24, .24, 0, .143, .57, 2.99, 'cd9b88', CLAD)
        F.block(s*4.23, .51, .73, 1.42, .085, 1.64, DARK, METAL)
        F.grid(s*4.23, .562, .81, 1.33, 1.48, 2, 2, '435260', STEEL, .046)
        side = Face(m,X-2.81,Y+s*5.29,base, pi if s==1 else 0.)
        for h in (.92,4.27):
            side.grid(0., .034, h, 3.72, 1.91, 4, 2, '4b6e79', STEEL, .05)
    F.block(0., .55, -.47, 6.53, 1.33, .47, 'b0aa9c', PATH, 'ccc8bb')
    F.block(0., 1.165, -.029, 6.52, .092, .036, '959795', PATH)
    F.grid(0, .035, 2.31, 6.16, .52, 9, 1, '40515b', STEEL, .045)
    F.block(0, .083, 2.25, 6.31, .186, .107, 'd8d9d3', METAL)
    for j in range(6):
        u = 1.033*(j-2.5)
        F.block(u, .086, .018, 1.021, .112, 2.24, 'd7dcd7', METAL)
        F.plate(u, .15, .281, .903, 1.883, rng.choice(('283944','324755','344350')), GLASS)
        F.plate(u, .162, .974, .908, .104,'b8c0be', METAL)
        if j in (0,4,5):
            F.plate(u+.087, .166, 1.287, .229, .291, 'e4e4d9', METAL)
            F.plate(u+.087, .174, 1.504, .218, .058, '8e403c', METAL)
            for h in (1.448,1.406,1.364):
                F.plate(u+.087, .174, h, .171, .016, '8a979f', METAL)
        handle = u+(.348 if j%2==0 else -.348)
        F.beam((handle,.21,.89),(handle,.21,1.43),.023,'dfdfd8',6)
        for h in (.9,1.42):
            F.beam((handle,.143,h),(handle,.21,h),.02,'c6cac6',5)
    F.block(0, .35, 2.865, 6.94, 1.16, .117, '503e39', METAL)
    F.block(0, .92, 2.812, 6.94, .142, .172, '7e453b', METAL)
    # Curvature is built into the floor plate, fascia, glass, rail and roof.
    def front(u):
        return 1.346-.0338*u*u
    def crown(width, outset, h, height, c):
        strip = [F.xyz(u, front(u)+outset)[:2]
                 for u in (width*(i/32.-.5) for i in range(33))]
        rim = Polygon([F.xyz(-width*.5,-5.41)[:2], *strip,
                       F.xyz(width*.5,-5.41)[:2]])
        m.extrude(rim,base+h,height,c,BRICK,roof='a29286')
    crown(10.9, .097, 2.989, 1.009, 'b35448')
    crown(11.19, .208, 6.2, .971, 'b6574a')
    crown(11.31, .226, 7.171, .082, 'd49780')
    for k in range(12):
        p, q = (10.56*(i/12.-.5) for i in (k,k+1))
        dp,dq = front(p)-.297, front(q)-.297
        def skin(low,high,depth,c,mat):
            m.quad(F.xyz(p,dp+depth,low), F.xyz(q,dq+depth,low),
                   F.xyz(q,dq+depth,high), F.xyz(p,dp+depth,high),c,mat)
        skin(3.998, 6.2, 0, rng.choice(('48677d','4a7089','507b91','53768c')), GLASS)
        skin(5.701, 5.761, .024, '263b42', METAL)
        skin(6.112, 6.209, .034, '6e5850', METAL)
        F.block(p,dp+.019,3.982,.065,.12,2.23,'384b53',METAL)
        if k%3==0:
            F.block(p,dp+.296,3.94,.124,.126,.792,CREAM,CLAD)
        for h in (4.159,4.414,4.672):
            F.beam((p,dp+.307,h),(q,dq+.307,h),.023,'9ca9ab',5)
    F.block(q,dq+.296,3.94,.124,.126,.792,CREAM,CLAD)
    for ch,u in zip('菊园3-4号公寓',(-2.181,-1.468,-.766,-.352,.067,.743,1.42,2.11)):
        a = atan2(1., -.0676*u)
        patch = Face(m,*F.xyz(u,front(u)+.114,0.),a)
        relief_letters(patch, ch, 0., 0., 3.51, .506, .68, 'ebe1cc', '745347', .047)
    return rect(-469.45,Y-5.29,X-.03,Y+5.29).union(rect(X-.04,Y-5.24,X+.5,Y+5.24)
               .difference(rect(X-.05,Y-3.237,X+.51,Y+3.237)))


def _cabinet(m, x, width, vending, rng):
    """Stair-step plinths keep each cabinet level across the longitudinal slope."""
    y = Y-3.084
    support = z(x-.5*width,y)+FLOOR+.058
    F = Face(m,x,y,support,pi)      # faces north towards the lane
    shell = 'a62732' if vending=='red' else 'c8cfcc' if vending else 'd7dedb'
    F.block(0, 0, -.371, width-.08, .764, .372, '686968', CLAD)
    F.block(0, 0, .0, width-.012, .798, 1.978, shell, METAL)
    if vending:
        F.block(0,.004,1.949,width+.04,1.012,.29,'b4232c',METAL, 'd4bdb5')
        F.plate(0,.513,2.005,width-.04,.096,'8a2124', METAL)
        if vending=='silver':
            F.plate(.452,.419,.059,.266,1.843,'9eabae',METAL)
            F.block(.313,.468,.657,.036,.088,.877,'ccd2d4',METAL)
        F.plate(-.152,.407,.147,.887,1.692,'d5cec8',METAL)
        F.plate(-.152,.421,.193,.838,1.593,'2b3940',GLASS)
        for j in range(6):
            for i in range(7):
                u, h = .112*(i-3)-.152, .229+j*.249
                c = rng.choice(('8eaab8','939956','b5954b','a75c42','669675','b8bba8'))
                F.plate(u,.436,h,.074,.162,tone(c,.72),METAL)
                F.plate(u,.449,h+.047,.074,.08,c,METAL)
                F.plate(u,.439,h+.163,.033,.027,'afaca4',METAL)
            F.block(-.152,.445,.193+j*.249,.84,.059,.033,'b7bcbe',METAL)
        F.block(.447,.427,1.05,.235,.076,.446,'422f32',METAL)
        F.plate(.447,.478,1.171,.177,.266,'688191',SCREEN)
        F.block(.447,.432,.638,.236,.077,.198,'dedad4',METAL)
        F.plate(.447,.478,.71,.172,.055,'444d52',METAL)
        F.plate(-.13,.428,1.858,.864,.037,'f2e7cf',LIGHT)
    else:
        F.block(0,-.041,1.956,width+.016,1.31,.115,'d6dcd9',METAL)
        F.block(0,.548,1.875,width-.03,.118,.105,'998e81',METAL)
        F.plate(0,.613,1.902,width*.79,.047,'df915b',LIGHT)
        F.plate(0,.414,.068,width-.081,1.746,'828889',METAL)
        for i in (-1,0,1):
            for j in range(5):
                u,h = i*(width-.069)/3, j*.345+.084
                F.plate(u,.425,h,width/3-.034,.332,'ecefe9',METAL)
                F.plate(u,.435,h+.137,.169,.12,'495155',METAL)
                F.plate(u+.113,.444,h+.202,.035,.079,'4984a3',SCREEN)


def _moped(F,index,coat):
    """Private e-bikes in a narrow rank, with a few winter handlebar covers."""
    def h(u):
        return z(*F.xyz(u,0.)[:2])+FLOOR-F.z
    for x in (-.49,.513):
        level = .227+h(x)
        wheel(F,x,level,.235,spokes=5)
        F.beam((x,-.039,level),(x,.039,level),.103,coat,8)
        for s in (-1,1):
            F.beam((x,.084*s,level),(x+.119*(-1 if x>0 else 1),.068*s,.482),
                   .027,'838e92',5)
    F.block(0,0,.142,.691,.333,.117,coat,METAL,INK)
    F.block(-.313,0,.233,.29,.344,.298, coat, METAL)
    F.block(-.391,0,.47,.527,.331,.126, coat, METAL)
    F.block(-.339,0,.583,.506,.303,.113, '363a3e', METAL)
    F.block(-.653,0,.484,.054,.214,.063,'c54235',LIGHT)
    F.block(-.692,0,.337,.028,.137,.079,'459f7d',METAL)
    F.beam((-.643,0,.476),(-.69,0,.365),.018, INK,4)
    F.beam((-.237,0,.227),(-.31,.148,.002+h(-.31)),.016,INK,4)
    sweep(F.m, [F.xyz(*q) for q in ((.225,0,.189),(.413,0,.501),(.377,0,.743),(.293,0,.945))],
          [.068,.106,.075,.036],coat,n=7)
    F.beam((.285,-.305,.95),(.285,.305,.95),.021,STEEL,6)
    F.block(.35,0,.846,.163,.18,.131,coat,METAL)
    F.block(.44,0,.864,.024,.14,.073,'d5dcd8',METAL)
    if index%4==0:
        F.block(-.597,0,.636,.257,.343,.213,coat,METAL)
        F.block(-.597,0,.852,.284,.366,.041,INK,METAL)
        F.block(-.736,0,.688,.037,.241,.028,'be4535',METAL)
    basket(F,.585,.552)
    for s in (-1,1):
        F.block(.284,s*.26,.926,.057,.134,.049,INK,METAL)
        if index%3==1:
            F.beam((.304,s*.189,.938),(.384,s*.294,1.147),.01,STEEL,4)
            ball(F.m,F.xyz(.39,s*.298,1.156),(.03,.072,.058),INK,METAL,7,4,F.a)
        if index%4==2:
            ball(F.m,F.xyz(.241,s*.242,.92),(.152,.096,.075), '526275',METAL,7,4,F.a)


def _court(m, rng):
    # Darker pavement over the walk link, clipped before the loop's sidewalk.
    area = rect(-463.94, Y-4.11, -438.63, Y+4.11)
    splay = Polygon([(-442.,Y-4.11),(-438.93,Y-4.86),
                     (-439.39,Y+4.88),(-442.,Y+4.11)])
    area = area.union(splay).difference(m.road_mask)
    # The shovelled centre stays darker than the snow-retaining parking bays.
    # Use the ordinary four-season surface response, without a baked white layer.
    drift = Random(301)
    south = [(-465.+i*.19,Y-2.46-.127*sin(i*.173)+drift.uniform(-.081,.059))
             for i in range(142)]
    north = [(-465.+i*.19,Y+1.73+.139*cos(i*.194)+drift.uniform(-.122,.124))
             for i in range(142)]
    drive = Polygon(south+north[::-1])
    pave(m,area.intersection(drive),FLOOR,'5f646a',ROAD)
    pave(m,area.difference(drive),FLOOR,'77797c',PATH)
    m.walk_mask = m.walk_mask.union(area)
    for sign in (-1,1):
        y = Y+sign*4.148
        for j in range(18):
            x = -463.775+j*1.193
            p,q = x,x+1.19
            def curb(t,offset,top):
                return t,y+offset,float(z(t,y)) + (.213 if top else -.098)
            for d in (-1,1):
                a,b = (p,q) if d==-1 else (q,p)
                m.quad(curb(a,d*.082,0),curb(b,d*.082,0),curb(b,d*.082,1),
                       curb(a,d*.082,1),'adaeaa',CLAD)
            m.quad(curb(p,-.082,1),curb(q,-.082,1),curb(q,.082,1),
                   curb(p,.082,1),'d2cabe',CLAD)
    for j in range(3):
        _cabinet(m,-444.28-j*1.321,1.321,'red' if j<2 else 'silver',rng)
        _cabinet(m,-448.147-j*1.127,1.127,False,rng)
    # Keep the whole centre aisle clear, including handlebars and wheel rims.
    paint = ('383f47','c8d0ce','6d8188','abb8bc','456779','393f45','b4d9d5')
    for j in range(22):
        x = -460.66+j*.896+rng.uniform(-.085,.085)
        y = Y+rng.uniform(2.91,3.12)
        a = (-.5 if j not in (3,5,11,15,19) else .5)*pi+rng.uniform(-.315,.29)
        F = Face(m,x,y,z(x,y)+FLOOR,a)
        if j in (3,6,10,11,17,20):
            bicycle(F, 0., 0., 0., 0., 4+j%2)
        else:
            _moped(F,j,rng.choice(paint))
    for j in range(6):
        x = -460.53+j*.99
        y = Y-3.007
        _moped(Face(m,x,y,z(x,y)+FLOOR,.5*pi+rng.uniform(-.29,.249)),
                j,'edb024' if j==5 else paint[j])


def residence(m, pg):
    """Replace the existing 3–4 solid; keep the old randomness of all other blocks."""
    # The legacy generator consumes choices for every bay in scene order.
    # A local discard pass preserves that state even if the footprint changes.
    ghost = Model()
    ghost.rng = m.rng
    original_dorm(ghost,pg,GROUP,19.5,6,'ca9371','dorm',roof='6d8790')
    previous = m.rng
    m.rng = Random(232146099)
    try:
        m.group(GROUP)
        _wings(m,pg,z(*pg.centroid.coords[0])+.44,m.rng)
        lobby = _lobby(m,pg,z(X+1.19,Y)+FLOOR+.124,m.rng)
        _court(m,m.rng)
    finally:
        m.rng = previous
    footprint = pg.union(lobby)
    m.walk_mask = m.walk_mask.difference(footprint)
    return [footprint]
