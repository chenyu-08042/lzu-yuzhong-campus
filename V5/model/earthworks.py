"""Retaining faces, benches and accessible connections on the shared grade.

Wall segments follow the pairs of actual breaklines in access5.WALLS. Finishes,
bays, drainage and the two new ramp layouts are inferred at architectural scale.
"""
from common import *
from access5 import WALLS, east_ramp
from terrain5 import grids
from streets import at

STONE='b8ad9d'
RAIL='667478'


def handrail(m,p,q,interval=1.75,low=False,tone=RAIL):
    """Return both rails to their end posts. p and q are the walking surface."""
    a,b=np.asarray(p),np.asarray(q)
    count=max(1,math.ceil(np.linalg.norm((b-a)[:2])/interval))
    for x,y,h in np.linspace(a,b,count+1):
        m.box(x,y,h-.057,.055,.055,.994,tone,m=METAL)
    for h,r in ([ (.92,.036) ] if low else [(.92,.036),(.60,.024)]):
        m.beam(a+[0.,0.,h],b+[0.,0.,h],r,tone,5,METAL)


def _intervals(start,end,gaps):
    x=start
    for lo,hi in sorted(gaps):
        if lo>end:break
        if lo>x:yield x,min(lo,end)
        x=max(x,hi)
    if x<end:yield x,end


def retaining(m,info,breaks=(),high=False,style='ash'):
    """Battered face with lower plinth, coping and occasional weep holes."""
    axis,a,b,lo,hi=info[:5]
    grid=grids()[axis=='x']
    swap=axis=='y'
    def xy(t,s):
        return (s,t) if swap else (t,s)
    def h(t,s):
        return z(*xy(t,s))
    base,body,cap=(
        ('766550','958168','b7aa90') if style=='hill' else
        ('7f7669','a49d8d','cac1ae') if style=='field' else
        ('77756e','99958b','c4c1b6'))
    for start,end in _intervals(lo,hi,breaks):
        marks=np.unique(np.r_[start,grid[(grid>start)&(grid<end)],end])
        # Reverse the horizontal orientation when the high side faces east
        # or north. All faces then look towards the lower terrace.
        if h(a,(start+end)/2.) > h(b,(start+end)/2.):
            upper,lower,sg=a,b,1.
        else:
            upper,lower,sg=b,a,-1.
        if (sg<0.)^swap:marks=marks[::-1]
        def face(s):
            top,bottom=h(upper,s),h(lower,s)
            t,u=top+.112,min(top-.08,bottom-.164)
            def pt(d,w):
                return (*xy(d,s),w)
            heel,toe=upper+.108*sg,lower+.15*sg
            return [
                pt(toe,u),pt(toe*.75+heel*.25,u*.75+t*.25),
                pt(heel,t-.11),pt(heel+.048*sg,t-.11),
                pt(heel+.048*sg,t),pt(upper-.26*sg,t),
                pt(upper-.26*sg,t-.27)]
        for i,(s,t) in enumerate(zip(marks,marks[1:])):
            if abs(t-s)<.01:continue
            p,q=face(s),face(t)
            for j,col in enumerate([base,body,body,STONE,cap,body]):
                m.quad(p[j],q[j],q[j+1],p[j+1],col,MASON)
            for endcap in ([p] if i==0 else [])+([q] if i==len(marks)-2 else []):
                m.quad(endcap[0],endcap[4],endcap[5],endcap[6],body,MASON)
            # Small dark openings on the battered face at the foot of the wall.
            if abs(t-s)>2.4 and min(p[4][2]-p[0][2],q[4][2]-q[0][2])>.66:
                k=(s+t)/2.
                v=np.asarray(face(k)[1])
                v[0 if not swap else 1]+=.021*sg
                m.box(v[0],v[1],v[2]+.028,.135 if swap else .072,.072 if swap else .135,
                      .074,'504b42',m=METAL)
        if high:
            def post(s):
                return (*xy(upper-.188*sg,s),h(upper,s)+.108)
            handrail(m,post(start),post(end),2.17,True,'656b61')


def stepped_plots(m):
    # West of the main stand two low walls leave a broad planted loess bank.
    m.group('50 · 萃英山麓 / 护坡与挡墙')
    retaining(m,WALLS[0],style='hill')
    retaining(m,WALLS[1],high=True,style='hill')
    for wall in WALLS[9:15]:
        retaining(m,wall,high=wall[1]<-466.,style='hill')
    rng=random.Random(236)
    for i in range(29):
        x=-524.1+2.65*sin(i*.79)
        y=273.9+i*4.82+rng.uniform(-.67,.67)
        botanical='juniper' if i%4 else 'spruce'
        m.plants.append([botanical,x,y,z(x,y)-.46,rng.uniform(3.41,5.62),1.08,'西操护坡'])
        if i%3:
            xx=x+2.4
            m.plants.append(['box',xx,y+1.6,z(xx,y+1.6)-.28,1.25,1.6,'西操护坡'])
    m.group('51 · 场地 / 台地与排水')
    retaining(m,WALLS[2],[(355.92,360.08)],style='field')
    retaining(m,WALLS[3],[(196.,199.1),(246.44,251.56)],style='field')
    retaining(m,WALLS[4],style='field')
    retaining(m,WALLS[5])
    retaining(m,WALLS[6])
    retaining(m,WALLS[7],[(329.37,332.25),(348.8,365.2)])
    retaining(m,WALLS[8],style='field')
    retaining(m,WALLS[15],[(-400.39,-394.11)])
    retaining(m,WALLS[16],style='field')


def tree_pits(m):
    """Two different borders frame the flag plaza in the winter overhead."""
    from paving5 import pave, sidewalls
    def curb(p):
        if p.is_empty:return
        inside=p.buffer(-.132,join_style=2)
        if inside.is_empty:return
        pave(m,inside,-.012,'796545',SOIL)
        edge=p.difference(inside)
        pave(m,edge,.096,'beb6a6',CLAD)
        sidewalls(m,edge.boundary,-.085,.096,'978e7d',MASON)
    # Individual cutouts follow the actual retained tree ledger. A missing
    # or relocated tree never leaves an unoccupied asphalt opening.
    for species,x,y,*_ in getattr(m,'plants',[]):
        if species not in ('ginkgo','poplar','locust','maple','willow'):continue
        if not (-58.<x<43. and -154.<y<-139.):continue
        p=rect(x-.856,y-.856,x+.856,y+.856)
        if not m.walk_mask.intersects(p):curb(p)
    # The northern side uses longer planting beds in the same three bays.
    for u,v in [(-56.8,-32.1),(-22.5,1.12),(10.97,39.6)]:
        def at(x,r):return (x,-119.1+.023*x+r)
        p=Polygon([at(u,20.18),at(v,20.18),at(v,34.47),at(u,34.47)])
        curb(p.difference(m.walk_mask))


def drains(m):
    """Recessed grate strips are on the computed low side of the roadway."""
    mask=m.road_mask
    for row in m.street_controls:
        if not row['name'].startswith(('安亭','树帜','迪生','隆基','励志','文魁')):
            continue
        line=LineString(row['points'])
        r=row['width']*.5
        for s in np.arange(17.5,line.length-3.,43.8):
            p,q=at(line,s,r),at(line,s,-r)
            sign=-1. if z(*p[:2])>z(*q[:2]) else 1.
            x,y,a=at(line,s,sign*(r-.36))
            if mask.boundary.distance(Point(x,y))>.51:continue
            def end(u,v):
                return (x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a))
            for w,d,off,col in [(.82,.397,.006,'85877d'),(.736,.326,.011,'353d40')]:
                def vertex(i,j):
                    p=end(i*w*.5,j*d*.5)
                    return (*p,z(*p)+off)
                m.quad(vertex(-1,-1),vertex(1,-1),vertex(1,1),vertex(-1,1),col,METAL)
            for u in np.linspace(-.313,.313,7):
                m.path([end(u,-.161),end(u,.161)],.033,sl(.017),'757e7b',METAL)


def stairs(m,start,end,lower,upper,width,count,groups=1):
    """One or more flights. All treads are horizontal and have a solid riser."""
    a,b=np.asarray(start),np.asarray(end)
    length=np.linalg.norm(b-a)
    axis=(b-a)/length
    left=np.array([-axis[1],axis[0]])
    angle=atan2(axis[1],axis[0])
    pitch=(upper-lower)/count
    n=count//groups
    run=length/groups
    tread=run/n if groups==1 else min(.38,run/n)
    for j in range(count):
        i,k=divmod(j,n)
        u=i*run+k*tread
        v=(i+1)*run if k==n-1 else u+tread
        h=lower+pitch*(j+1)
        x,y=a+axis*(u+v)*.5
        m.box(x,y,h-.62,v-u,width,.62,'9d988d',angle,PATH,cap='cbcabf')
        edge=a+axis*(u+.028)
        m.box(*edge,h-.024,.055,width+.006,.032,'e4dfcd',angle,PATH)
    for sign in (-1.,1.):
        offset=left*sign*(width*.5-.16)
        # The guard line follows the average slope through long landings.
        handrail(m,(*(a+offset),lower+.06),(*(b+offset),upper+.06))
        offset=left*sign*(width*.5+.064)
        p,q=a+offset,b+offset
        m.beam((*p,lower+.177),(*q,upper+.177),.147,'aaa394',4,MASON)


def landing(m,x0,y0,x1,y1,h,depth=.34):
    m.box((x0+x1)*.5,(y0+y1)*.5,h-depth,x1-x0,y1-y0,depth,'9c9284',m=PATH,cap='cecabf')


def run(m,x0,x1,y,width,h0,h1,deep):
    """Sloping deck with return kerbs and handrails, running west to east."""
    def points(d,h):
        return (x0,y+d,h0+h),(x1,y+d,h1+h)
    a,b=points(-width*.5,0.)
    c,d=points( width*.5,0.)
    A,B=points(-width*.5,-deep)
    C,D=points( width*.5,-deep)
    m.quad(a,b,d,c,'c2bbaa',PATH)
    m.quad(A,B,b,a,STONE,MASON)
    m.quad(D,C,c,d,STONE,MASON)
    m.quad(C,A,a,c,STONE,MASON)
    m.quad(B,D,d,b,STONE,MASON)
    for s in (-1.,1.):
        p,q=points(s*(width*.5-.053),.073)
        m.beam(p,q,.068,'d9d2bf',4,MASON)
        handrail(m,*points(s*(width*.5-.088),.0))


def access(m):
    m.group('52 · 出入口 / 梯道与缓坡')
    # Zi Zhi, lower approach and 1.63 m deep entrance landing. The existing
    # upper flight in architecture.py contributes five additional risers.
    upper=z(357.,-378.)+.864
    apron=upper-.75
    stairs(m,(357.,-369.75),(357.,-372.25),12.954,apron,15.1,7)
    landing(m,349.45,-374.45,364.55,-372.25,apron)
    landing(m,349.50,-378.,364.50,-376.37,upper,1.04)
    landing(m,346.6,-369.46,348.99,-367.14,12.99)
    run(m,332.,346.6,-368.3,2.32,14.,12.99,1.21)
    landing(m,329.60,-377.96,332.,-367.14,14.,1.22)
    run(m,332.,346.6,-376.8,2.32,14.,upper,1.02)
    landing(m,346.6,-377.96,349.50,-375.64,upper,1.02)
    handrail(m,(329.71,-377.87,14.),(329.71,-367.23,14.))
    handrail(m,(329.71,-367.23,14.),(331.93,-367.23,14.))
    handrail(m,(331.93,-375.72,14.),(331.93,-369.38,14.))
    handrail(m,(346.66,-375.72,upper),(349.34,-375.72,upper))

    # East track entrance. Horizontal rests between the two sloping decks
    # and at both ends. The separate wide stair is set into the lawn beyond.
    def level(x):return float(east_ramp(x))+.114
    for x0,x1 in [(576.5,579.1),(597.2,599.7),(617.8,620.4)]:
        landing(m,x0,74.8,x1,77.2,level(x0))
    for x0,x1 in [(579.1,597.2),(599.7,617.8)]:
        run(m,x0,x1,76.,2.4,level(x0),level(x1),.32)
    for y in (74.89,77.11):
        handrail(m,(597.2,y,level(597.2)),(599.7,y,level(599.7)))
    handrail(m,(576.61,77.11,level(577)),(579.1,77.11,level(577)))
    handrail(m,(617.8,74.89,level(619)),(620.29,74.89,level(619)))
    stairs(m,(628.,84.),(628.,71.),3.994,6.294,5.62,16,4)
    stairs(m,(-386.8,358.),(-390.5,358.),14.434,15.584,3.60,8)
    stairs(m,(189.42,-397.25),(187.10,-397.25),14.734,15.800,5.68,8)
    stairs(m,(249.,-371.75),(249.,-374.),13.914,14.674,4.60,5)


def add(m):
    stepped_plots(m)
    tree_pits(m)
    drains(m)
    access(m)
    # The campus planting pass checks full-size tree canopies. Add low
    # tufts on the mountain afterwards to retain each small grass clump.
    from ridge import trail_gardens
    trail_gardens(m)
