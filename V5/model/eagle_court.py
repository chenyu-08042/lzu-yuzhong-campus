"""天贺庭院，坐标为局部米制，尺寸是影像估计。

实拍可见南侧直路、低绿篱、两行松柏、左侧蓝导览牌、上翘羽梢与收腰银柱。
OSM 346694253–257 给出庭院的四向接路。积雪遮挡处参考 2017 年 daniao
全景，保留中央分段环篱、浅色基台及侧向弧线。铺装颜色、背面及树数为推定。
"""
from common import *

X,Y = 71.16,-12.55
ANGLE = .041
CS,SN = cos(ANGLE),sin(ANGLE)
DEPTH = 6.04
AREA = '天贺庭院'
SOUTH = -34.53
WALK = .151


def xy(u,v):
    # Ease both arms into the actual teaching.side_routes underpasses.
    # Keep the monument frame rigid up to the outer edge of its paving.
    # The south approach is centred on the existing dropped kerb on 树帜大道.
    du=.0357*max(0.,-v-6.4)+.018*max(0.,v-9.)
    dv=-(.112*max(0.,u-9.25)+.119*max(0.,-u-9.25))*min(1.,max(0.,(17.-abs(v))/14.))
    return (X+(u+du)*CS-(v+dv)*SN,Y+(u+du)*SN+(v+dv)*CS)


def reserved():
    return unary_union([rect(44.8,-40.5,94.1,38.),
                        rect(62.2,37.5,79.6,49.5),rect(66.0,-48.5,80.5,-38.)])


def approach(sign,side):
    # Kerb return from the east/west arms to the straight axial paths.
    a=2.05 if side==1 else 2.14
    ru=18.55 if sign<0 else 17.38
    rv=18.85 if side>0 else 17.94
    return [(sign*(a+ru*(1-cos(t))),side*(2.36+rv*(1-sin(t))))
            for t in np.linspace(0,pi/2,26)]


def footprint():
    pieces=[rect(-25.35,-2.36,22.06,2.36),rect(-2.05,0,2.05,60.),rect(-2.14,SOUTH,2.14,0)]
    for u in [-1,1]:
        for v in [-1,1]:
            curve=approach(u,v)
            pieces.append(Polygon([(0,0),(0,curve[0][1]),*curve,(curve[-1][0],0)]))
    return unary_union(pieces)


def paving(m):
    field=footprint()
    # The existing street layer lies at +114 mm. Meet it at both ends without
    # a step at the edge of the flags. Close the exposed edge down to grade.
    def level(x,y):
        u=(x-X)*CS+(y-Y)*SN
        v=-(x-X)*SN+(y-Y)*CS
        edge=min(v-SOUTH,60.-v,u+25.35,22.06-u)
        return z(x,y)+.124+(WALK-.124)*min(1.,max(0.,edge/1.25))
    def world(pg):
        return Polygon([xy(x,y) for x,y in pg.exterior.coords])
    walk=world(field.segmentize(1.03))
    m.walk_mask=m.walk_mask.union(walk)
    edge=list(walk.exterior.coords)
    for a,b in zip(edge,edge[1:]):
        m.quad((*a,z(*a)-.064),(*b,z(*b)-.064),(*b,level(*b)),(*a,level(*a)),'a9a698',MASON)
    field=field.difference(Point(0,0).buffer(DEPTH,quad_segs=24))
    # The winter photos resolve grey flags at the mouth, but not the pattern
    # beneath the snow. Retain only a muted rose inset on the older cross axis.
    rng=random.Random(1144)
    for j in range(-35,60):
        if j< -14 or j>=17:
            dx=1.07 if j<0 else 1.025
            cols=range(-2,2)
        else:
            dx=1.31
            cols=range(-20,17)
        for i in cols:
            tile=rect(i*dx,max(j,SOUTH),(i+1)*dx,j+1.)
            for pg in pts(field.intersection(tile)):
                colour0='c8c6bc'
                if -14<=j<17 and (i+j)%2==0:
                    colour0='b79488' if abs(i)>3 else 'bfa299'
                m.roof(world(pg),level,tone(colour0,rng.uniform(.945,1.036)),PATH)
    # Stagger the brick apron up to, but never over, the road's lowered kerb.
    for row in range(5):
        y0=SOUTH-.874+row*.176
        for col in range(-10,10):
            x0=max(-3.83,(col+.5*(row%2))*.438)
            x1=min(3.83,(col+1+.5*(row%2))*.438)
            if x1>x0:
                m.roof(world(rect(x0,y0,x1,y0+.176)),sl(.127),
                       tone('a57668',rng.uniform(.84,1.12)),PATH)
    for s in [-1,1]:
        m.path([xy(s*2.062,SOUTH),xy(s*2.062,-20.30)],.156,
               lambda x,y:level(x,y)+.005,'e0d9ca',PATH,.62)
    # Existing paving continues underneath. Preserve four through passages on
    # the map instead of marking the whole circular planting as walkable.
    b=float(z(X,Y))
    m.col(X,Y,b-.081,DEPTH+.038,.243,'c3bfae',96,m=PATH)
    m.col(X,Y,b+.16,3.97,.012,'d7d5c9',80,m=PATH)


def hedge(m,line,width,height,seed):
    """A clipped hedge, offset from the pavement, with soil and a stone edge.

    Use the same live seasonal shrubs as the rest of the campus. A narrower
    inner volume closes the gaps below the foliage and gives the path a solid
    border even at the coarsest foliage LOD.
    """
    rng=random.Random(seed)
    path=LineString(line).segmentize(1.)
    bed=path.buffer(width*.5,cap_style=2,join_style=2)
    m.walk_mask=m.walk_mask.difference(bed)
    m.path(list(path.coords),width,sl(.157),'74664e',SOIL)
    rim=list(bed.exterior.coords)
    for p,q in zip(rim,rim[1:]):
        m.quad((*q,z(*q)-.075),(*p,z(*p)-.075),(*p,z(*p)+.168),(*q,z(*q)+.168),'afa68e',CLAD)
    m.path(rim,.086,sl(.168),'d2c7af',CLAD,.98)
    core=path.buffer(width*.35,cap_style=2,join_style=2)
    m.roof(core,sl(.12+height*.625),'596e36',LEAF)
    bds=list(core.exterior.coords)
    for p,q in zip(bds,bds[1:]):
        m.quad((*q,z(*q)+.15),(*p,z(*p)+.15),(*p,z(*p)+height*.625+.12),
               (*q,z(*q)+height*.625+.12),'465936',LEAF)
    count=max(2,math.ceil(path.length/(width*.49)))
    for at in np.linspace(.34*width,path.length-.34*width,count):
        q=path.interpolate(at)
        h=height*rng.uniform(.976,1.025)
        m.plants.append(['box',q.x,q.y,z(q.x,q.y)+.134,h,1.04*width/h,AREA])


def inner_garden(m):
    """Four sight and walking gaps stay the same width through both radii."""
    b=float(z(X,Y))
    for i in range(4):
        a0=ANGLE+i*pi/2
        def arc(r,opening=.945):
            gap=math.asin(opening/r)
            return [(X+r*cos(a),Y+r*sin(a)) for a in np.linspace(a0+gap,a0+pi/2-gap,22)]
        inner,outer=arc(4.09),arc(5.92)
        bed=Polygon(outer+inner[::-1])
        m.walk_mask=m.walk_mask.difference(bed)
        m.extrude(bed,b+.155,.055,'866f55',SOIL)
        m.path(list(bed.exterior.coords),.112,b+.23,'d6c9b6',CLAD)
        # Small seasonal shrubs alone fall below the walker's trunk threshold.
        # Close the woody centre while leaving all four cardinal gaps open.
        core=Polygon(arc(5.677,1.094)+arc(5.096,1.094)[::-1])
        m.extrude(core,b+.201,.424,'475932',LEAF,roof='586d35')
        for r,t,n,h,w in [(5.397,'box',13,.691,1.19),(4.532,'barberry',12,.618,.936)]:
            row=LineString(arc(r))
            for j in range(n):
                q=row.interpolate((j+.5)*row.length/n)
                m.plants.append([t,q.x,q.y,b+.18,h*(1.+.031*sin(j*7.5+i)),w/h,AREA])
    m.walk_mask=m.walk_mask.difference(rect(X-1.14,Y-1.52,X+1.14,Y+1.52))


def grove(m):
    rng=random.Random(7024)
    for sign in [-1,1]:
        for side in [-1,1]:
            kerb=LineString([xy(*p) for p in approach(sign,side)])
            width=1.07 if side>0 else 1.46
            row=kerb.offset_curve(sign*side*width*.5)
            edge=list(row.coords)
            m.path(list(kerb.coords),.135,sl(.175),'d7ccb4',CLAD)
            if side>0:
                edge=[xy(sign*2.585,56.55),*edge]
            else:
                # Leave a break beside the small entrance bay.
                edge=[xy(sign*2.87,-28.64),*edge]
                hedge(m,[xy(sign*2.87,SOUTH+.26),xy(sign*2.87,-30.31)],width,.82,6+sign)
            hedge(m,edge,width,.78 if side<0 else .713,10+sign+side*3)
        # Mirror the trunks, not the crowns. Dense foreground junipers frame a
        # clear view of both wingtips. Spruce rows continue behind the shaft.
        for u,v,h,w in [
            (7.75,-28.23,6.163,1.24),(6.41,-26.38,7.11,1.47),(5.28,-21.32,6.68,1.34),
            (5.98,-15.52,5.98,1.23),(7.99,-11.23,5.61,1.15),(11.52,-8.12,5.56,1.12),
            (16.32,-5.92,5.24,1.14),(12.22,7.61,5.22,1.14),(7.54,12.18,5.64,1.02),
            (4.81,17.9,6.11,1.14),(4.65,24.62,6.58,1.16),(4.88,32.6,6.07,1.11)]:
            x,y=xy(sign*u,v)
            m.plants.append(['juniper',x,y,m.ground_z(x,y)-.103,h*rng.uniform(.984,1.022),w,AREA])
        # Low, dark secondary growth skirts the buttressed trunks in the
        # entrance view without encroaching on the axial walking clearance.
        for u,v in [(6.54,-27.5),(5.17,-22.8),(6.18,-16.56),(7.67,-12.25)]:
            x,y=xy(sign*u,v)
            m.plants.append(['box',x,y,m.ground_z(x,y)-.049,1.06,1.53,AREA])
        for u,v in [(10.49,-23.7),(9.31,-15.74),(10.07,21.),(10.07,31.6),
                    (10.07,42.4),(10.07,51.5)]:
            x,y=xy(sign*u,v)
            m.plants.append(['spruce',x,y,m.ground_z(x,y)-.068,rng.uniform(5.75,7.83),1.02,AREA])
        for i in range(5):
            x,y=xy(sign*(19.31+i*.12),-6.58+i*8.26)
            if not m.walk_mask.intersects(Point(x,y).buffer(.85)):
                m.plants.append(['topiary',x,y,m.ground_z(x,y)-.035,1.83,.93,AREA])


def directory(m):
    """Blue map to the west of the entrance. Use a schematic of this campus,
    not a fictitious transcription of the small lettering hidden by distance.
    """
    x,y=xy(-6.03,SOUTH+.41)
    b=float(z(x,y))
    blue,white='116594','ebf1ee'
    def pos(u,v,h):
        return x+u*CS-v*SN,y+u*SN+v*CS,b+h
    def block(u,v,h,w,d,t,c,material=METAL):
        m.box(*pos(u,v,h),w,d,t,c,ANGLE,material)
    def mark(points,depth,c,mat=TYPE):
        m.surface([pos(u,depth,h) for u,h in points],[(0,1,2),(0,2,3)],c,mat)
    def patch(u,h,w,t,d,c):
        mark([(u-w/2,h-t/2),(u+w/2,h-t/2),(u+w/2,h+t/2),(u-w/2,h+t/2)],d,c)
    block(0,0,-.13,1.872,.318,.29,'aaa498',MASON)
    block(0,0,.16,1.79,.196,2.67,blue)
    block(-.827,-.035,.167,.139,.304,2.68,'08577f')
    block(.073,-.11,1.686,1.4,.072,.866,'174966')
    patch(.073,2.11,1.31,.764,-.149,'427f9d')
    # Locate the building blocks from the same OSM geometries used for the
    # surrounding campus. Leave the blue/white map simplified at this scale.
    for _,_,category,_,shape in layout:
        if category!='building' or len(shape)<3:continue
        x0,y0,x1,y1=Polygon(shape).bounds
        if x0< -610 or x1>733 or y0< -475 or y1>325:continue
        patch(.073+(x0+x1-123)*.00046,2.11+(y0+y1+150)*.00046,
              max(.009,(x1-x0)*.00089),max(.007,(y1-y0)*.00089),-.152,'a6d4db')
    for y0 in [-177,-53,152]:
        patch(.073,2.11+(y0+75)*.00092,1.24,.009,-.155,'e7efde')
    for x0 in [-390,-220,-93,74,275,423]:
        patch(.073+(x0-61.5)*.00092,2.11,.01,.69,-.155,'dcebed')
    patch(.084,2.135,.047,.047,-.159,'dd664c')
    m.letters('兰州大学榆中校区',pos(-.246,-.105,2.673),ANGLE,.073,.078,white)
    m.letters('Lanzhou University',pos(-.257,-.105,2.596),ANGLE,.032,.034,white)
    # The arrows are visible in the new photograph. Their names are
    # interpreted for wayfinding in this scene, not claimed to be verbatim.
    places=[(-.382,1.41,pi,'贺兰堂'),(.068,1.41,pi/2,'隆基大道'),(.518,1.41,0,'天山堂'),
            (-.382,.794,pi,'昆仑堂'),(.068,.794,-pi/2,'安亭大道'),(.518,.794,0,'至公楼')]
    for u,h,ang,name in places:
        def arrow(a,t):
            return pos(u+a*cos(ang)-t*sin(ang),-.111,h+a*sin(ang)+t*cos(ang))
        for a,t,r,s in [(-.056,0,.054,0),(.006,.046,.054,0),(.006,-.046,.054,0)]:
            m.beam(arrow(a,t),arrow(r,s),.0069,white,4,TYPE)
        m.letters(name,pos(u,-.108,h-.108),ANGLE,.045,.047,white)
        patch(u,h-.156,.093,.011,-.107,'9bc9da')
    for i in range(16):
        def emblem(t):
            return pos(-.127+cos(t)*.055,-.11,.34+sin(t)*.055)
        m.beam(emblem(i*pi/8),emblem((i+1)*pi/8),.0036,white,4,TYPE)
    m.letters('兰州大学',pos(.114,-.103,.34),ANGLE,.077,.082,white)


def paved(m):
    paving(m)
    inner_garden(m)
    grove(m)
    directory(m)


def pedestal(m,p):
    """Low pale stepped stone inside the thin, rectilinear metal railing."""
    def slab(w,d,h,depth,c,mat=MASON,cap=None):
        m.box(*p(0,0,h),w,d,depth,c,ANGLE,mat,cap=cap)
    slab(1.95,2.694,-.08,.173,'b6b4ac',cap='dfddd7')
    slab(1.69,2.429,.089,.093,'c5c1b7',cap='e8e4da')
    slab(1.51,2.228,.179,.547,'d5d0c6',CLAD)
    slab(1.64,2.313,.724,.071,'dfdbd3',CLAD)
    slab(1.311,1.783,.793,.081,'bbb9b2',CLAD)
    # The old overhead photograph shows a light relief, but no legible text.
    for i in range(16):
        x=(i-8)*.084
        h=.393+.058*sin(i*.766)
        m.quad(p(x,-1.114,.254),p(x+.084,-1.114,.254),
               p(x+.084,-1.153,h+.153),p(x,-1.128,h+.188),'e5e0d5',CLAD)
    corners=[(-1.025,-1.422),(1.025,-1.422),(1.025,1.422),(-1.025,1.422)]
    for a,c in zip(corners,corners[1:]+corners[:1]):
        for height in [.122,.812,.914]:
            m.beam(p(*a,height),p(*c,height),.019,'737c7a',6,METAL)
        spans=3 if a[0]==c[0] else 2
        for i in range(spans*6):
            u,v=[x+(y-x)*i/(spans*6) for x,y in zip(a,c)]
            if i%6:
                m.col(*p(u,v,.119),.012,.694,'727878',5,m=METAL)
            else:
                m.col(*p(u,v,.0),.03,.949,'737a7b',7,m=METAL)
                m.col(*p(u,v,.93),.044,.041,'aeb2ac',7,.022,METAL)


def shaft(m,p):
    # Radial folds in the stainless-steel shaft continue into a four-sided
    # shoulder. Slightly tighter near mid-height, stepped out at each end.
    levels=[(.863,.433),(.965,.438),(1.251,.386),(1.835,.343),
            (2.8,.291),(3.929,.235),(4.564,.221),(5.32,.234),
            (5.83,.259),(6.046,.29),(6.266,.324),(6.386,.416),(6.552,.241)]
    profile=[(0.,1.),(.135,.80),(.38,.66),(.66,.63),(.854,.80)]
    tints=['dfe2dd','a5a6a3','ece8da','8c9290','666e70']
    def section(q,j):
        h,r=levels[q]
        t,amount=profile[j%5]
        a=(j//5+t)*pi/2
        # Slightly scoop up between the bright ribs at the foot.
        if q==1:
            h+=.214*sin(t*pi)
        if q==len(levels)-2:
            h+=.073*sin(t*pi)
        return p(r*amount*cos(a),r*amount*sin(a),h)
    for i in range(len(levels)-1):
        for j in range(20):
            m.quad(section(i,j),section(i,j+1),section(i+1,j+1),section(i+1,j),
                   tints[j%5],METAL)
    # Four small folded triangular plates hook under the breast of the bird.
    for j in range(4):
        ca,sa=cos(j*pi/2),sin(j*pi/2)
        def point(r,d,h):
            return p(ca*r-sa*d,sa*r+ca*d,h)
        pts0=[point(*q) for q in [(0.,0.,6.76),(.29,0.,6.076),
                                   (.521,0.,6.338),(.216,-.193,6.415),(.216,.193,6.415)]]
        m.surface(pts0,[(0,3,2),(0,2,4),(2,3,1),(2,1,4)],'969995',METAL)


def wing(m,p,side):
    # Tapered chord, shallow dihedral and elliptical leading edge. The lower
    # contour is deliberately broad at the root, then rises at the fingertip.
    profiles=[(.0,6.943,.383,.268,.0),(.286,7.057,.558,.273,-.03),
              (.592,7.134,.659,.308,-.083),(.983,7.201,.729,.327,-.076),
              (1.38,7.266,.685,.327,-.024),(1.73,7.332,.615,.289,.041),
              (1.966,7.387,.568,.245,.134),(2.178,7.461,.44,.177,.218),
              (2.27,7.505,.236,.111,.258),(2.315,7.554,.035,.027,.289)]
    def make_sections(rings,c):
        vertices=[];faces=[]
        n=len(rings[0])
        for k,ring0 in enumerate(rings):
            vertices.extend(ring0)
            if k:
                for j in range(n):
                    a,b=(k-1)*n+j,(k-1)*n+(j+1)%n
                    faces.extend(((a,b,b+n),(a,b+n,a+n)))
        end=len(vertices)-n
        for j in range(1,n-1):
            faces.extend([(0,j+1,j),(end,end+j,end+j+1)])
        if side<0:faces=[(i,k,j) for i,j,k in faces]
        m.surface(vertices,faces,c,METAL)
    def contour(u,q):
        _,h,d,t,dy=(np.interp(u,ux,key) for key in dims)
        return p(side*u,dy+d*cos(q),h+t*sin(q)+.055*cos(2*q))
    dims=np.array(profiles).T
    ux=dims[0]
    make_sections([[contour(u,q*pi/8) for q in range(16)] for u in ux],'33494b')
    # Raised overlapping vanes describe the folded underside as seen by a
    # pedestrian. Each follows the curved wing surface across the chord.
    for k in range(14):
        u=.085+k*.117
        line=[contour(u+.376*t,pi*(1.05+.726*t)) for t in np.linspace(0,1,8)]
        sweep(m,line,[.006,.018,.024,.029,.031,.024,.014,.004],
              tone('445659',.887+.061*cos(k*.7)),METAL,n=5)
    # Five individually lofted primary feathers. The cross section rotates
    # along the swept centreline so the hooks taper into open sky.
    for j in range(5):
        u0=1.476+.058*j
        h0=7.376-.069*j
        tip=(2.364+.215*j-.021*j*j,8.209-.144*j-.006*j*j)
        bend=(tip[0]+.264-.021*j,h0+.28-.042*j)
        rings=[]
        for t in np.linspace(0,1,13):
            a=1.-t
            u=a*a*u0+2*a*t*bend[0]+t*t*tip[0]
            h=a*a*h0+2*a*t*bend[1]+t*t*tip[1]
            du=a*(bend[0]-u0)+t*(tip[0]-bend[0])
            dh=a*(bend[1]-h0)+t*(tip[1]-bend[1])
            l=hypot(du,dh)
            d=.099*j-.168+t*(.58-.023*j)
            depth=.017+.291*sqrt(a)
            width=.005+.105*a**.83*min(1.,.25+3.*t)+.018*sin(t*pi)
            rings.append([p(side*(u-dh/l*width*sin(q)),d+depth*cos(q),h+du/l*width*sin(q))
                          for q in np.arange(8)*pi/4])
        make_sections(rings,tone('394d4e',1.06-.052*j))


def monument(m):
    b=float(z(X,Y))+.172
    def p(u,v,h):
        return X+u*CS-v*SN,Y+u*SN+v*CS,b+h
    pedestal(m,p)
    shaft(m,p)
    # Compact folded breast and tail, with the narrow head raised above the
    # inner leading edges. The tip silhouette is based on the new front view.
    ball(m,p(0.,.016,6.951),(.264,.684,.412),'33464a',METAL,16,9,ANGLE)
    sweep(m,[p(0,.45,6.92),p(0,.058,7.041),p(0,-.28,7.251),p(0,-.457,7.494),
             p(0,-.54,7.69),p(0,-.688,7.632),p(0,-.783,7.509)],
          [.207,.219,.177,.137,.094,.077,.013],'35484b',METAL,n=12)
    for j in range(-2,3):
        sweep(m,[p(j*.054,.282,6.947),p(j*.099,.716,6.917),p(j*.177,1.169-.06*abs(j),6.794)],
              [(.067,.064),(.077,.098),(.035,.092)],tone('364749',.98+.037*j),METAL,n=6)
    for side in [-1,1]:wing(m,p,side)


def add(m):
    m.group('49 · 天贺庭院 / 石板直路、绿篱与导览牌')
    paved(m)
    m.group('49a · 天贺庭院 / 展翅雕塑与金属立柱')
    monument(m)
