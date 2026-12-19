"""榆中东门, x east, y north, z up, in model metres.

From the road one reads along +y. The two pedestrian openings are outside
the five-finned piers. Separate the durable architecture from the signage,
planting, street fittings and lane equipment that can change between visits.
See 东门依据.md for the image dates and what is interpreted.
"""
from common import *
from east_gate_letters import inscription, lintel, relief
import east_gate_gardens as beds
import east_gate_court as court


X, Y = 687., -105.
PAVEMENT = .114
WALL = 'caa486'
PIER = 'c39878'
SHADOW = '734b3e'
LIP = 'e3c3a0'
STEEL = '9faeaf'
DARK = '344448'
WHITE = 'e1dfd4'
MAIN = '18 · 榆中校区正门 / main gate'
SIDES = '18a · 正门 / 石砌缝与门岗'


def reserved():
    """Remove inherited garden instances here, before calling plant()."""
    return unary_union([rect(639,-154,800,-56),rect(687,-160,705,-150),
                        rect(687,-60,703,-39)])


class Gate:
    def __init__(self,m):
        self.m = m
        self.base = float(z(X,Y))+PAVEMENT
        self.f = Face(m,X,Y,self.base,pi/2)
        self.rng = random.Random(591907)
        self.foot = []
        self.flora = []

    def rect(self,u,d,w,t):
        return self.area([(u-.5*w,d-.5*t),(u+.5*w,d-.5*t),
                          (u+.5*w,d+.5*t),(u-.5*w,d+.5*t)])

    def area(self,outline):
        return Polygon([self.f.xyz(u,d,0.)[:2] for u,d in outline])

    def view(self,u,d,a):
        x,y,b = self.f.xyz(u,d,0.)
        return Face(self.m,x,y,b,self.f.a+a-pi*.5)

    def wing(self,s):
        """Swing each wing out around the front of its five-finned pier.

        The snow-season overhead shows a shallow V in plan, with the outer
        corner about four metres closer to the street than the inner pier.
        All architecture, jambs, turnstiles and footprints share this frame.
        """
        from copy import copy
        wing = copy(self)
        angle = pi*.5-s*.185
        x = X+4.14-cos(angle)*s*23.61-sin(angle)*5.79
        y = Y+s*23.61-sin(angle)*s*23.61+cos(angle)*5.79
        wing.f = Face(self.m,x,y,self.base,angle)
        return wing

    def plant(self,species,x,y,root,h,width,zone='东门花坛'):
        self.flora.append([species,x,y,root,h,width/h,zone])

    def panels(self,F,u,d,h,w,height,n,rows,colour,mat=CLAD,gap=.014):
        for k in range(n):
            for j in range(rows):
                F.plate(u+w*((k+.5)/n-.5),d,h+j*height/rows+gap*.5,
                        w/n-gap,height/rows-gap,tone(colour,self.rng.uniform(.967,1.028)),mat)


def name_wall(g):
    """Quiet, long planar front. Short polished returns turn the exposed ends."""
    F = g.f
    back = Face(g.m,X,Y,g.base,-pi/2)
    # A continuous stone core carries two faces of lightly varied large slabs.
    outline = [(10.03,.735),(9.956,.81),(-9.956,.81),(-10.03,.735),
               (-10.03,-.735),(-9.956,-.81),(9.956,-.81),(10.03,-.735)]
    wall = g.area(outline)
    g.foot.append(wall)
    g.m.extrude(wall,g.base-.55,3.94,'986e5b',ROCK,roof='cda98b')
    for Q in (F,back):
        g.panels(Q,0,.822,.057,19.92,3.296,20,3,WALL,ROCK,.013)
        Q.block(0,.814,-.052,19.96,.098,.195,'a47560',ROCK,cap='ba8f76')
        Q.block(0,.803,3.342,19.92,.064,.067,'c89d81',ROCK,cap='d9b596')
    for s in (-1,1):
        Q = Face(g.m,X,Y+s*10.03,g.base,pi if s>0 else 0)
        g.panels(Q,0,.012,.058,1.479,3.296,2,3,'b8856e',ROCK)
        F.block(s*9.991,0,.012,.081,1.488,3.395,'cda283',ROCK,cap=LIP)
    # The top is narrow and almost flush. It does not have a projecting cornice.
    for j in range(16):
        F.block((j-7.5)*1.245,0,3.383,1.234,1.608,.032,
                tone('d2ae92',g.rng.uniform(.973,1.034)),ROCK)
    inscription(F,.822)


def flags(g):
    """A north-side standard interprets the red strip in the winter view."""
    F,m = g.f,g.m
    u,d = 20.146,-5.37
    x,y,_ = F.xyz(u,d,0)
    g.foot.append(Point(x,y).buffer(.22,quad_segs=4))
    for h,r,ht,col,rt in [(-.23,.218,.572,'726a60',.218),(.342,.207,.101,STEEL,.14),
                           (.443,.123,.375,'667371',.096),(.786,.085,8.324,'c6c7bf',.048)]:
        m.col(x,y,g.base+h,r,ht,col,10,rt,METAL)
    ball(m,(x,y,g.base+9.183),(.086,.086,.109),'d8b16c',METAL,8,4)
    F.beam((u+.084,d,1.62),(u+.048,d,9.045),.011,'9c998f',4)
    for h in (7.306,9.018):
        m.col(x,y,g.base+h,.069,.062,'eee8cd',10,m=METAL)
    # Work in cloth coordinates. The leading edge stays fixed to the pole.
    def p(a,b):
        fold = a**.78*(.199*sin(9.55*a+b*.96)+.055*sin(18.3*a-b*1.12))
        return F.xyz(u-.058-a*1.131+fold,
                     d-a*1.55+.119*a*cos(6.13*a+b),
                     9.033-1.711*b-1.45*a+.118*a*sin(a*7.3+b))
    for k in range(14):
        for t in range(5):
            a,b = k/14,t/5
            c = tone('cb352c',1.08 if not k else .962+.064*cos(1.1*k+.49*t))
            m.quad(p(a,b),p(a,b+.2),p(a+1/14,b+.2),p(a+1/14,b),c,FLAG)


def pier(g,u,d,width,depth,height,count):
    """Deep shadow slots separate stone fins on both faces of each pier."""
    F,m = g.f,g.m
    gap = .232 if count==5 else .273
    w = (width-(count-1)*gap)/count
    g.foot.append(g.rect(u,d,width,depth))
    # An open well is visible inside each parapet from above. Only the ends
    # of the fins reach the skyline, the middle of each pier stays recessed.
    well = 1.22 if count==5 else .65
    F.block(u,d,-.36,width-.14,depth-1.071,height+.36-well,SHADOW,ROCK,cap='84796b')
    back = g.view(0.,0.,-pi/2)
    for i in range(count):
        a = u+(i-(count-1)/2)*(w+gap)
        jamb = i in (0,count-1)
        F.block(a,d,-.44,w,depth,height+.44-(0. if jamb else well+.013),'a97c63',ROCK,cap='b89270')
        for Q,x,y in [(F,a,d),(back,-a,-d)]:
            if not jamb:
                Q.block(x,y+.5*depth-.465,height-well-.045,w,.93,well+.045,PIER,ROCK)
                Q.block(x,y+.5*depth-.465,height-.008,w+.024,.954,.051,'cdab87',ROCK,cap='dfbfa0')
            g.panels(Q,x,y+.5*depth+.012,0,w,height,1,8 if count==5 else 7,PIER,ROCK,.012)
            Q.block(x,y+.5*depth-.084,-.067,w+.015,.229,.231,'ab785c',ROCK,cap=PIER)
        # The jamb faces are visible while passing under the cantilever.
        if jamb:
            sign = 1 if i else -1
            Q = g.view(a+sign*w*.5,d,pi if sign>0 else 0)
            g.panels(Q,0,.013,0,depth,height,round(depth/1.11),8 if count==5 else 7,PIER,ROCK)
            F.block(a,d,height-.008,w+.024,depth+.024,.051,'cdab87',ROCK,cap='dfbfa0')
    # A narrow shadow joint around the recessed roof well.
    for s in (-1,1):
        F.block(u,d+s*(depth/2-.727),height-well-.03,width-.13,.375,well+.087,'b88c70',ROCK,cap=LIP)


def wing_roof(g,s):
    F,m = g.f,g.m
    centre,span = s*30.34,22.66
    F.block(centre,1.51,3.981,span,7.91,1.013,'a17760',ROCK,cap='847d73')
    for Q in (F,g.view(0.,0.,-pi/2)):
        front = Q is F
        mid = centre if front else -centre
        d = 5.466 if front else 2.445
        g.panels(Q,mid,d+.014,4.007,span,.971,21,1,'c39474',ROCK)
        Q.block(mid,d+.013,4.975,span+.05,.126,.112,'c49b7b',ROCK,cap='dfb993')
        Q.block(mid,d-.053,3.947,span+.012,.162,.114,'885f4d',ROCK)
    # The beam projects a short distance past the main pier, towards the lanes.
    F.block(s*19.04,1.51,4.007,.099,7.942,1.084,'b88566',ROCK,cap=LIP)
    F.block(s*19.12,1.53,4.996,.18,7.728,.086,'aa7a5f',ROCK)
    # Recessed soffit, longitudinal rails and small round downlights.
    for j in range(9):
        F.block(s*(25.72+j*.732),1.49,3.945,.716,7.764,.044,'dfcbb3',ROCK)
    for d in (-2.214,-.61,2.84,5.192):
        F.block(s*28.9,d,3.874,6.76,.157,.119,'855d4d',ROCK)
    for d in (-1.502,1.19,4.435):
        for a in (26.93,29.72,31.56):
            x,y,v = F.xyz(s*a,d,3.902)
            m.col(x,y,v,.142,.062,'655952',10,m=METAL)
            m.col(x,y,v-.011,.107,.014,'fff1c9',10,m=LIGHT)
    # Low light wells, bent metal flashings and dividers as seen from the air.
    for j in range(3):
        a = s*(27.86+4.978*j)
        F.block(a,1.57,4.985,4.782,7.218,.036,'968f83',ROCK)
        F.block(a,1.59,5.017,.129,7.21,.084,'bbb19e',METAL)
    F.block(s*28.71,1.21,5.023,5.995,3.64,.133,'837b6b',METAL)
    for j in range(4):
        F.block(s*(26.47+1.49*j),1.21,5.156,1.456,3.59,.072,'a9b3a0',GLASS)
    for d in (-.625,1.23,3.053):
        F.block(s*28.71,d,5.205,6.105,.057,.074,'d4ccb8',METAL)
    lintel(F,s*33.08,5.48,4.533,10.716)


def carved_wall(g,s):
    """Low sculpted stone wraps the fronts of the two curved end bays.

    The photograph resolves the relief fields and their pale edges but not
    individual scenes. The mountains, swirls and architectural silhouettes
    below are interpretive, shallow polygon carvings.
    """
    F,m = g.f,g.m
    centre = s*36.575
    # Cylinder returns progressively into the jamb at the open end of the bay.
    edges = np.linspace(-4.523,4.523,25)
    radii = 5.047 + .654*np.cos(edges*.357) + .083*s*edges
    def depth(u):
        return np.interp(u,edges,radii)
    def at(u,v,h):
        return F.xyz(centre+u,depth(u)+h,v)
    arc = [(centre+u,r) for u,r in zip(edges,radii)]
    footprint = g.area(arc+[(centre+4.523,-1.83),(centre-4.523,-1.83)])
    m.extrude(footprint,g.base-.43,4.447,'b78970',ROCK)
    g.foot.append(footprint)
    # Solid relief base and a light-receiving margin above its kick course.
    # Cut the carving into the same vertical bays as its support. A single
    # long triangle would cut through the curved front at grazing angles.
    strips = [rect(lo,0,hi,4.2) for lo,hi in zip(edges,edges[1:])]
    def carve(shape,bottom,top,colour):
        lo,_,hi,_ = shape.bounds
        q0 = max(0,edges.searchsorted(lo)-1)
        q1 = edges.searchsorted(hi)
        # The concealed back of each carving is embedded in solid stone.
        for strip in strips[q0:q1]:
            for panel in pts(shape.intersection(strip)):
                uv,triangles,_ = tri(panel)
                m.surface([at(u,v,top) for u,v in uv],triangles.tolist(),colour,ROCK)
        for panel in pts(shape):
            for rim in (panel.exterior,*panel.interiors):
                a = list(rim.coords)
                for (u,v),(w,t) in zip(a,a[1:]):
                    if abs(w-u)<1.e-7:
                        steps = [0.,1.]
                    else:
                        stops = edges[(edges>min(u,w))&(edges<max(u,w))]
                        steps = [0.,*sorted((stops-u)/(w-u)),1.]
                    for ra,rb in zip(steps,steps[1:]):
                        x,y = u+ra*(w-u),v+ra*(t-v)
                        p,q = u+rb*(w-u),v+rb*(t-v)
                        m.quad(at(x,y,bottom),at(p,q,bottom),at(p,q,top),at(x,y,top),
                               'bea58d',ROCK)
    carve(rect(-4.39,.819,4.39,3.803),-.024,.032,'d5bba6')
    for v in (.728,3.842):
        carve(rect(-4.411,v,4.411,v+.057),-.028,.074,'d8bb9f')
    warm = ['e1c4aa','ead3bb','e5caaf','e4ceb7']
    def ink(points,width,level,idx):
        contour = LineString(points).buffer(width,cap_style=2,join_style=2,mitre_limit=2.2)
        carve(contour,.018,level,warm[idx])
    for j in range(2):
        peak = [(-4.21,3.05),(-3.5,3.24),(-2.8,3.1),(-1.85,3.63),(-1.28,3.37),
                (-.94,3.44),(-.28,3.088),(.71,3.48),(1.57,3.09),(2.22,3.24),
                (3.33,3.46),(4.22,3.211)]
        ink([(u*s,v-j*.243) for u,v in peak],.048,.088-j*.021,j)
    # Broken relief facets catch raking light on the ridge and river ledges.
    for j,(u,v,w,h) in enumerate([(-3.52,3.19,.72,.24),(-2.,3.39,.70,.39),
                                  (-1.32,3.21,.57,.28),(.68,3.37,.93,.39),
                                  (2.37,3.17,.61,.26),(3.28,3.34,.84,.32)]):
        p = [(-.94,-.83),(-.61,-.51),(-.32,-.52),(-.07,.05),
             (.27,-.33),(.58,-.31),(.81,-.82),(.38,-.54),(.09,-.57),
             (-.08,-.36),(-.27,-.84),(-.47,-.72)]
        carve(Polygon([(s*(u+a*w),v+b*h) for a,b in p]),.024,.064+.003*j,warm[(j+1)%4])
    for i in range(6):
        ox = -4.03+1.39*i
        v = .93+.021*(i%4)
        ink([(ox,v),(ox+.41,v+.046),(ox+.96,v+.042),(ox+1.232,v+.017)],
            .029,.092+.004*(i%3),2)
    if s>0:
        # Stepped walls and a sequence of roofs disappearing into the relief.
        for j,(x,y,w) in enumerate([(-3.13,1.64,1.67),(-1.13,1.69,1.8),
                                   (.613,1.41,1.24),(2.706,1.61,2.32)]):
            h = y+.677
            for u in np.linspace(x-w*.404,x+w*.404,4):
                carve(rect(u-.06,y,u+.06,h),.023,.122,warm[1])
            roof = [(x-w*.56,h),(x-w*.59,h+.18),(x-w*.4,h+.174),
                    (x-w*.22,h+.452),(x+w*.22,h+.452),(x+w*.4,h+.174),
                    (x+w*.59,h+.18),(x+w*.56,h)]
            carve(Polygon(roof),.018,.134,warm[2])
            carve(rect(x-w*.515,y-.12,x+w*.515,y+.009),.023,.108,warm[0])
            ink([(x-w*.59,h+.18),(x-w*.36,h+.129),(x,h+.11),
                 (x+w*.36,h+.129),(x+w*.59,h+.18)],.031,.17,1)
            ink([(x-w*.266,h+.453),(x+w*.266,h+.453)],.025,.152,3)
            for u in np.linspace(x-w*.34,x+w*.34,5):
                delta = (x-u)*.32
                ink([(u,h+.173),(u+delta,h+.41)],.021,.155,0)
        ink([(-4.21,1.05),(-3.16,1.18),(-1.12,1.23),(.9,1.09),
             (1.51,1.063),(3.225,1.19),(4.224,1.36)],.084,.125,3)
    else:
        for j in range(3):
            ink([(-4.23+i*.351,1.37+j*.512+.181*sin(i*.48+.45*j))
                 for i in range(25)],.063,.079+j*.018,j)
        for j,(cx,cy,r) in enumerate([(-2.92,1.54,.58),(-.92,1.84,.836),(1.56,1.61,.62)]):
            a = Point(cx,cy)
            carve(a.buffer(r,quad_segs=10).difference(a.buffer(r-.13,quad_segs=10)),
                  .02,.149,warm[1])
            for k in range(4):
                u,v = (r-.08)*cos(k*pi/4),(r-.08)*sin(k*pi/4)
                ink([(cx-u,cy-v),(cx+u,cy+v)],.03,.144,2)
            carve(a.buffer(.169,quad_segs=6),.023,.162,warm[0])
        ink([(-3.91,1.72),(-1.67,2.74),(.19,2.323),(1.31,2.74),
             (3.7,2.27),(4.205,2.35)],.119,.203,3)
    # A recessed service wall with return glazing on the campus side.
    back = g.view(centre,-1.83,-pi/2)
    g.panels(back,0,.018,.061,9.,3.888,9,4,'bd9079',ROCK)
    back.block(0,.087,.143,8.469,.18,.615,'9f745d',ROCK,cap='deb78e')
    back.grid(0,.19,.816,7.924,2.36,7,2,'405768','9faaa9',.055,True)
    back.block(0,.225,.733,8.21,.441,.096,'caa486',ROCK,cap=LIP)
    back.block(0,.257,3.18,8.369,.63,.183,'926d5c',ROCK,cap=LIP)
    Q = g.view(centre-s*4.523,1.224,0 if s>0 else pi)
    g.panels(Q,0,.016,.012,5.939,3.848,6,4,'b88669',ROCK)
    Q.grid(-.559,.041,.753,4.265,2.41,4,2,'355159','aeb5ad',.064,True)
    Q.block(-.56,.143,.663,4.37,.26,.092,'d2ad8e',ROCK)
    Q.block(-.56,.127,3.137,4.41,.221,.137,'886454',ROCK)


def kiosk(g,s):
    """Small freestanding security booth west of the stone, off the carriageway."""
    m = g.m
    u,d = s*8.589,-6.632
    x,y = X+d,Y+u
    # Equal setbacks at the glazed corners turn the opening towards the driver.
    body = rect(x-1.34,y-.913,x+1.34,y+.913).buffer(-.356).buffer(.356,quad_segs=1)
    g.foot.append(body)
    def coat(extra,h,th,c,mat=METAL):
        m.extrude(body.buffer(extra,join_style=2),g.base+h,th,c,mat)
    coat(.123,-.386,.462,'736c5f',ROCK)
    coat(.025,.065,.848,'af995e')
    coat(.06,.811,.124,STEEL)
    coat(.0,.919,1.497,'304858',GLASS)
    coat(.071,2.376,.116,STEEL)
    coat(.237,2.489,.185,'405056')
    coat(.258,2.673,.121,'c5c7b6')
    coat(.011,2.79,.088,'b9b7ae')
    corners = list(body.exterior.coords)
    for j,((x0,y0),(x1,y1)) in enumerate(zip(corners,corners[1:])):
        m.col(x0,y0,g.base+.051,.063,2.46,STEEL,6,m=METAL)
        a = atan2(y0-y1,x0-x1)
        f = Face(m,(x0+x1)/2,(y0+y1)/2,g.base,a)
        length = hypot(x1-x0,y1-y0)
        if length<1.01:
            f.plate(0,.013,1.03,length-.066,1.19,'4a707a',GLASS)
            continue
        f.plate(0,.021,1.024,length-.094,1.165,'48707b' if j%3 else '48586a',GLASS)
        f.block(0,.049,2.18,length,.045,.047,'a9b7b5',METAL)
        f.block(0,.055,.113,.047,.058,2.269,'b7b8ad',METAL)
        f.block(0,.093,.84,length,.211,.103,'ced1bf',METAL)
        for k in range(3):
            f.plate(0,.052,.197+k*.188,length-.062,.028,'54656a',METAL)
    for k in (-1,1):
        m.box(x+.735*k,y,g.base+2.865,.154,.807,.162,'849392',m=METAL)


def rail(g,u,start,end):
    """Short rail aligned with travel, leaving both ends of each passage open."""
    F = g.f
    for v in np.linspace(start,end,4):
        for d0,h,r,c in [(-.14,.216,.093,'656c68'),(.037,1.009,.042,STEEL)]:
            g.m.col(*F.xyz(u,v,d0),r,h,c,7,m=METAL)
    for h in (.36,1.024):
        F.beam((u,start,h),(u,end,h),.037,STEEL,7)


def turnstiles(g,s):
    F = g.f
    # Two clear lanes. The readers and glass panels are parallel to travel.
    # In the model all the leaves are retracted.
    readers = (26.138,28.293,31.338)
    for j,u in enumerate(readers):
        u *= s
        body = LineString([F.xyz(u,v)[:2] for v in (.547,1.933)]).buffer(.139,quad_segs=4)
        g.m.extrude(body,g.base-.094,1.093,'869497',METAL,roof='b9c8c6')
        g.foot.append(body)
        F.block(u,1.238,.995,.281,1.314,.073,DARK,METAL)
        F.block(u,1.24,1.063,.057,1.127,.163,'6897a7',GLASS)
        for sign in (-1,1):
            v = 1.24+sign*.673
            F.block(u,v,1.015,.214,.268,.077,'182a31',METAL)
            F.block(u,v,1.087,.148,.153,.017,'48706f',GLASS)
            F.block(u,v+sign*.164,.762,.133,.046,.072,'85cc96',LIGHT)
            if j in (1,2):
                F.block(u,v,1.084,.047,.076,.347,STEEL,METAL)
                F.block(u,v,1.412,.207,.091,.247,'36474e',METAL)
                F.block(u,v+sign*.049,1.446,.168,.014,.163,'304c59',GLASS)
                F.block(u,v+sign*.058,1.581,.107,.014,.024,'a3d7b3',LIGHT)
        if j in (0,2):
            rail(g,u,-1.781,.412)
            rail(g,u,2.067,4.254)
    for sign in (-1,1):
        # Steel guide channels embedded in the two stone thresholds.
        for u in readers:
            F.block(s*u,1.19+sign*1.345,.003,.106,2.27,.013,'67777a',METAL)


def retractable(g,s):
    """Folded scissor lattice and raised striped arm on a drive-through lane."""
    F,m = g.f,g.m
    # The two OSM approach arcs are slightly offset from the wall centre.
    # Place each operator on its own outboard verge, clear of the carriageway.
    verge = 18.686 if s<0 else 19.362
    start,end = verge+.782,21.675
    count = max(7,round((end-start)/.228))
    d = .391
    g.foot.append(g.rect(s*(start+end)*.5,d,end-start,.579))
    for j,u in enumerate(np.linspace(start,end,count+1)):
        a = s*u
        F.block(a,d,-.215,.139,.436,.427,'545f61',METAL)
        F.block(a,d,.12,.069,.082,1.602,'758586',METAL)
        for side in (-1,1):
            v = d+side*.169
            F.block(a,v,.162,.047,.062,1.559,'b4bfb9',METAL)
            F.block(a,v,1.654,.076,.092,.116,DARK,METAL)
            if j==count:
                continue
            b = s*(u+(end-start)/count)
            for k in range(2):
                h = .269+k*.624
                F.beam((a,v,h),(b,v,h+.733),.034,'96a9ad',5)
                F.beam((a,v+.041,h+.733),(b,v+.041,h),.034,'a8b6b4',5)
                F.beam(((a+b)/2,v-.061,h+.366),((a+b)/2,v+.089,h+.366),
                       .046,'556468',6)
        F.beam((a,d+.161,1.636),(a,d-.161,1.636),.043,STEEL,5)
    # Powered end member, readable from either direction.
    a = s*(start-.168)
    F.block(a,d,-.193,.505,.727,1.988,DARK,METAL)
    F.block(a,d,1.794,.547,.765,.134,'91a1a1',METAL)
    for side in (-1,1):
        v = d+side*.377
        F.block(a,v,.088,.392,.031,.886,STEEL,METAL)
        F.block(a,v,1.09,.417,.044,.478,'2a3c45',GLASS)
        F.block(a,v+side*.037,1.251,.269,.026,.061,'a7cdc4',LIGHT)
    g.foot.append(g.rect(a,d,.539,.781))
    # Leave the boom open. Its raised tip is well clear of the driver's path.
    a = s*verge
    v = -1.165
    F.block(a,v,-.282,.419,.512,1.322,'525e60',METAL,cap='b2ae9d')
    F.block(a,v,.115,.423,.518,.244,'e7b448',METAL)
    F.block(a,v,.917,.446,.534,.178,'999e97',METAL)
    F.beam((a,v-.318,.86),(a,v+.325,.86),.133,'4f5355',10)
    for j in range(11):
        t0,t1 = .36*j,.36*(j+1)
        def q(t,delta):
            return a+s*(delta-t*.233),1.061+t*.972
        shape = Polygon([q(t0,-.068),q(t1,-.068),q(t1,.068),q(t0,.068)])
        paint = 'eae6d4' if j%2==0 else 'ce4536'
        relief(m,shape,lambda u,h,r:F.xyz(u,v+r,h),-.055,.055,paint,paint,METAL,METAL)
    g.foot.append(g.rect(a,v,.493,.674))
    # Low lane separator behind the arm, with reflective white crossbars.
    for j in range(5):
        v = -2.08-1.473*j
        F.block(a,v,-.209,.121,.124,1.149,WHITE,METAL)
        F.block(a,v,.728,.132,.136,.143,'bfb094',METAL)
    for h in (.211,.769):
        F.block(a,-5.016,h,.068,5.95,.072,WHITE,METAL)
    for j in range(27):
        F.block(a,-2.14-j*.217,.239,.038,.047,.54,'c2c5b9',METAL)
    g.foot.append(g.rect(a,-5.018,.151,6.198))


def perimeter(g,s):
    """Graded iron railings meet the two ends of the mapped boundary."""
    m = g.m
    end = (699.75,-40.73) if s>0 else (702.49,-157.95)
    start = g.wing(s).f.xyz(s*42.024,3.14)[:2]
    path = LineString([start,(695.57,Y+s*46.72),(698.02,Y+s*50.72),end])
    g.foot.append(path.buffer(.242,cap_style=2))
    xy = list(path.coords)
    for a,b in zip(xy,xy[1:]):
        length = math.dist(a,b)
        n = math.ceil(length/3.45)
        angle = atan2(b[1]-a[1],b[0]-a[0])
        for i in range(n):
            x,y = [u+(v-u)*i/n for u,v in zip(a,b)]
            ht = float(z(x,y))
            for h,d,c in [(-.365,2.468,'b2856d'),(2.093,.142,'d1ab89')]:
                w = .493 if h<0 else .542
                m.box(x,y,ht+h,w,w,d,c,angle,ROCK,cap='e2c4a1')
            Q = Face(m,x,y,ht,angle)
            step = length/n
            Q.block(step/2,0,-.519,step,.289,.939,'ad7a62',ROCK,cap='d4b08d')
            for h in (.528,1.636,1.862):
                Q.block(step/2,0,h,step,.08,.061,DARK,METAL)
            for j in range(11):
                dx = .268+(step-.536)*(j+.5)/11
                Q.block(dx,0,.414,.037,.05,1.556,'35464a',METAL)
                Q.block(dx,0,1.929,.064,.065,.071,'566262',METAL)
    x,y = end
    m.box(x,y,z(x,y)-.36,.499,.499,2.529,'b2856d',m=ROCK,cap=LIP)


def gateway(m):
    """Build the doorways and court. Return only footprints solid at body height."""
    g = Gate(m)
    m.group(MAIN)
    name_wall(g)
    flags(g)
    beds.wall_beds(g)
    beds.island(g)
    m.group(SIDES)
    for s in (-1,1):
        wing = g.wing(s)
        pier(wing,s*23.61,1.437,3.97,8.72,6.703,5)
        pier(wing,s*41.669,3.529,1.486,6.083,5.737,2)
        wing_roof(wing,s)
        carved_wall(wing,s)
        retractable(g,s)
        turnstiles(wing,s)
        perimeter(g,s)
    kiosk(g,-1)
    beds.approach(g)
    court.build(g)
    m.east_gate_plants = g.flora
    return g.foot


def plant(m):
    """Raised flower beds and planted tree wells are deliberately above paving."""
    m.plants.extend(m.east_gate_plants)
