"""Stadium stands and field furniture, east and south courts, tennis and badminton."""
from common import *


def stand(m,west):
    x,y,side,length=(-497.5,341.5,-1,131.4) if west else (659.5,180,1,36.8)
    m.group('03a · 西区看台 / 张弦膜棚' if west else '03b · 东区看台 / 短阶梯')
    b=z(x,y)-.24
    F=Face(m,x,y,b,-side*pi/2)
    rows=12 if west else 7
    n=12 if west else 4
    bay=length/n
    F.block(0,-rows*.47,-3.36,length,rows*.93,5.08,'dacdb9',cap='c9c0ab')
    for j in range(rows):
        w=-j*.923
        h=.427*j+2.43
        F.block(0,w,-.31,length,.948,h+.31,'c2c1b5',cap='e8dfcb')
        for k in range(n):
            xc=(k-(n-1)/2)*bay
            c='498bc2' if (k+j//4)%4 else '739fbd'
            F.block(xc,w-.019,h+.013,bay-1.67,.501,.24,c,METAL)
            F.block(xc,w-.319,h+.026,bay-1.69,.114,.546,c,METAL)
            for u in range(1,16):
                F.plate(xc+(u/16.-.5)*(bay-1.67),w+.238,h+.026,.021,.213,'3c6780',METAL)
            for s in (-1,1):
                F.block(xc+s*(bay*.5-.389),w+.22,h-.23,.766,.43,.235,'d8c0a1')
    for j in range(n):
        xc=(j-(n-1)/2)*bay
        F.grid(xc,.539,-.12,bay-2.09,1.84,6,2,'445a66')
        if j%3==1:F.grid(xc,.572,-.58,2.91,2.67,3,2,'485e68','bebab0',.068,True)
        F.block(xc,.437,2.08,bay,.679,.33,'d8d5c6')
    for i in range(n*6+1):
        F.block(-length*.5+i*bay/6,.36,2.38,.069,.069,1.05,'657781',METAL)
    for t in (2.71,3.42):F.block(0,.36,t,length,.077,.073,'7b8a8b',METAL)
    if west:
        F.block(0,-10.71,.05,length,1.18,8.86,'ccbea6',CLAD)
        F.block(0,-10.71,8.91,length+.32,1.42,.23,'eee6d0')
        F.block(0,-6.63,6.78,20.85,7.27,4.73,'dbd2bd',CLAD,cap='bdb4a1')
        F.grid(0,-2.941,7.55,18.1,3.26,9,2,'34495a','708587',.11,True)
        F.block(0,-6.8,11.49,22.68,8.23,.31,'dfcfb7')
        def rib(u,v):
            return (u,-12.75+v*20.77,11.91+2.12*v-.91*sin(v*pi)+.65*(1-abs(u)/length))
        for i in range(n+1):
            u=bay*(i-n/2)
            if abs(u)>9.:
                F.beam((u,-10.84,1.),rib(u,.1),.22,'c3b9ad',7)
                F.beam((u,-10.84,7.),rib(u,.52),.15,'d4cab5',6)
                F.beam((u,-10.84,7.),rib(u,0.),.16,'d4cab5',6)
            for j in range(10):
                v=j*.1;A=rib(u,v);B=rib(u,v+.1)
                L=(u,A[1],A[2]-.92*(1-.62*v))
                T=(u,B[1],B[2]-.92*(1-.62*(v+.1)))
                for a,b1,rd in [(A,B,.096),(L,T,.076),(A,L,.058),(L,B,.06)]:
                    F.beam(a,b1,rd,'aab1ae',5)
                if i==n:continue
                # Each membrane is singly arched transversely with a sag on its long axis.
                def p(t,v):
                    aa,bb,h=rib(u+t*bay,v)
                    return aa,bb,h+sin(t*pi)*(1.51+.39*v)+.079
                for k in range(8):
                    s=k/8;q=s+.125
                    m.quad(F.xyz(*p(s,v)),F.xyz(*p(q,v)),F.xyz(*p(q,v+.1)),F.xyz(*p(s,v+.1)),
                           'f4eddf' if k%7 else 'dfddd2',CLAD)
                    if j in [0,5,9]:
                        t=v if j!=9 else 1.
                        F.beam(p(s,t),p(q,t),.076,'7a8888')
                        F.beam((u+s*bay,rib(u,t)[1],rib(u,t)[2]-.09),p(q,t),.044,'9da6a5')
                if j in (0,9):
                    F.beam(A,rib(u+bay,v),.047,'868c85')
    else:
        for q in range(10):
            F.block((q-4.5)*4,-6.38,-.67,.11,.151,7.14,'62767a',METAL)
        for j in range(5):F.block(0,-6.4,5.26+.25*j,37,.064,.054,'647477',METAL)

def courts(m):
    stand(m,True);stand(m,False)
    m.group('03c · 田径场 / 网架围栏')
    for x,y,w,h in [(607,180,96,176),(-446,341.5,94,168)]:
        for s in (-1,1):
            yy=y+s*51
            Q=Face(m,x,yy,z(x,yy),pi if s==1 else 0)
            for i in range(19):
                u=-3.6+i*.4
                Q.beam((u,0,2.46),(u,.81,2.26),.013,'eee6db',3)
                Q.beam((u,.81,2.26),(u,1.98,.03),.013,'eee6db',3)
            for j in range(7):
                Q.beam((-3.6,.81+.194*j,2.26-.37*j),(3.6,.81+.194*j,2.26-.37*j),.012,'e7deca',3)
            yy=y+s*(h*.5+3.6)
            for dx in (-(w*.5+2),w*.5+2):
                m.col(x+dx,yy,z(x+dx,yy)-.25,.095,4.24,'435f51',7,m=METAL)
            start,end=x-(w+5.)*.5,x+(w+5.)*.5
            # Clear both the stair and the path at the south of the east track.
            runs=[(start,617.66),(620.54,624.99),(631.01,end)] if x>0 and s<0 else [(start,end)]
            for low,high in runs:
                count=max(1,round((high-low)*24/(w+5.)))
                for u in np.linspace(low,high,count+1):
                    m.col(u,yy,z(u,yy)-.15,.081,4.08,'435f51',7,m=METAL)
                    if u==high:continue
                    for j in (.16,1.39,2.64,3.87):
                        v=u+(high-low)/count
                        m.beam((u,yy,z(u,yy)+j),(v,yy,z(v,yy)+j),.037,'36594e',4,METAL)
        for s in (-1,1):
            for i in range(8):
                xx=x+s*(w*.5-.86-i*1.15); yy=y-21.
                m.box(xx,yy,z(xx,yy)+.062,.08,2.01,.017,'e5cbb8',m=SPORT)
    m.group('03d · 篮球场 / 篮圈与网球网')
    for x,y,nx,ny,w,h in [(-366,392.5,2,2,18,33)]:
        for i in range(nx):
            for j in range(ny):
                X,Y=x+(i-(nx-1)/2)*w,y+(j-(ny-1)/2)*h
                for side in (-1,1):
                    q=Y+side*(h-5)*.5
                    F=Face(m,X,q,z(X,q),0. if side==1 else pi)
                    F.block(0,.077,2.95,.71,.039,.59,'cf8451',METAL)
                    F.plate(0,.102,3.02,.56,.42,'e1d9cc')
                    for k in range(12):
                        a=k*pi/6;b=(k+1)*pi/6
                        F.beam((.23*cos(a),.31+.23*sin(a),3.05),(.23*cos(b),.31+.23*sin(b),3.05),.026,'cd3f2a',4)
                        if k%2==0:F.beam((.23*cos(a),.31+.23*sin(a),3.04),(.15*cos(b),.31+.15*sin(b),2.69),.011,'f3f0e4',3)
    # The west complex has low volleyball nets and a separate row of basketball hoops.
    from ground import WEST_VOLLEY
    for x,y in WEST_VOLLEY:
        h=z(x,y)+.086
        for side in (-1,1):
            m.col(x+side*5.,y,h-.16,.061,2.76,'407884',8,m=METAL)
            m.col(x+side*5.,y,h+.04,.141,1.62,'40749b',8,m=METAL)
            m.col(x+side*4.5,y,h+1.43,.018,1.75,'e3e0ce',6,m=METAL)
            for j in range(4):m.col(x+side*4.5,y,h+2.44+j*.195,.019,.095,'ba4731',6,m=METAL)
        for j in range(11):
            m.box(x,y,h+1.41+j*.1,9.81,.017,.015,'393f3e',m=METAL)
        for j in range(99):
            m.box(x-4.9+j*.1,y,h+1.41,.012,.014,1.,'42494c',m=METAL)
        m.box(x,y,h+2.38,9.8,.054,.07,'f5f2e6',m=METAL)
        m.box(x,y,h+1.405,9.8,.04,.04,'e5e3db',m=METAL)
    _equipment(m)
    import wenxin
    wenxin.courts(m)
    _mural_courts(m)


# The old map marks a rectangular sports site at each location. Video 768079,
# 14–17 s shows the seven courts north of Jiangjun and the blue/red multi-court
# area by the eastern dome. 099746, 4–7 s, and 768079, 22–24 s show the south
# track beside the history and culture building. See 闻欣堂依据.md for limits.
LIFT = .114
TENNIS_X = tuple(75.+18.*i for i in range(7))
TENNIS_Y = 239.
TENNIS_DOORS = (112.64,160.07)
EAST_BASKET = [(353.+14.5*(i-1.5),y,13.5,26.) for i in range(4) for y in (136.8,171.2)]
SOUTH_EDGE = 198.768     # east edge of the 2.34 m walk, snapped to the paving grid
SOUTH_BASKET = [(210.,y,15.,28.) for y in (-479.5,-446.5,-413.5)]
SOUTH_NET = 210.,-387.1
TRACK_X, TRACK_Y = 261.3,-436.
TRACK_W, TRACK_H = 77.4,118.8
COURT_WHITE = 'fff8e8'


def _slab(m, bounds):
    """Each pad has one elevation. Only the distinct coloured regions own its top."""
    site = rect(*bounds)
    h = z(*site.centroid.coords[0])+LIFT
    a,b,c,d = bounds
    loop = [(a,b),(c,b),(c,d),(a,d)]
    for (x,y),(u,v) in zip(loop,loop[1:]+loop[:1]):
        m.quad((x,y,h-.35),(u,v,h-.35),(u,v,h),(x,y,h),'aaa293',PATH)
    m.roof(site,h-.35,'aaa293',PATH)
    return site,h


def _outline(pg, width):
    return pg.difference(pg.buffer(-width,join_style=2))


def _surface(m, pg, h, colors, white=()):
    """Assign each piece once to avoid flicker at the painted lines."""
    if white:
        marks = unary_union(white).intersection(pg)
        m.roof(marks,h,COURT_WHITE,SPORT)
        pg = pg.difference(marks)
    for region,c in colors:
        m.roof(pg.intersection(region),h,c,SPORT)
        pg = pg.difference(region)
    if pg.area>.01:
        raise ValueError(('Uncovered court',pg.area))


def _tennis_floor(m,x,y,h):
    # ITF Rule 1. The two 6.40 m service boxes meet the 8.23 m singles lines.
    w,s,l=10.97/2,8.23/2,23.77/2
    court = rect(x-w,y-l,x+w,y+l)
    markings = [_outline(court,.05),rect(x-.025,y-6.4,x+.025,y+6.4)]
    for side in (-1,1):
        a=x+side*(s-.025)
        b=y+side*(6.4-.025)
        t=y+side*(l-.10)
        markings.extend([rect(a-.025,y-l,a+.025,y+l),rect(x-s,b-.025,x+s,b+.025),
                         rect(x-.025,t-.05,x+.025,t+.05)])
    _surface(m,court,h,[(court,'65a87b')],markings)
    return court


def _basket_floor(m,court,h,blue):
    # Green with red keys at the south track. The eastern dome courts are
    # blue with rose-coloured keys, centre circles and run-off.
    x,y,w,l=court
    area = rect(x-w/2,y-l/2,x+w/2,y+l/2)
    red = 'ba5663' if blue else 'ab534a'
    play = '3689b6' if blue else '56896f'
    centre = Point(x,y).buffer(1.8,quad_segs=12)
    markings = [_outline(area,.05),_outline(centre,.05),rect(x-w/2,y-.025,x+w/2,y+.025)]
    colors = [(centre,red)]
    for side in (-1,1):
        end=y+side*l/2
        line=end-side*5.8
        basket=end-side*1.575
        key=rect(x-2.45,min(end,line),x+2.45,max(end,line))
        colors.append((key,red))
        markings.append(_outline(key,.05))
        radius = 6.25 if blue else 6.75
        corner=w/2-.90
        rise=sqrt(radius*radius-corner*corner)
        angles=np.linspace(atan2(rise,-corner),atan2(rise,corner),33)
        path=[(x-corner,end)]+[(x+radius*cos(a),basket-side*radius*sin(a)) for a in angles]+[(x+corner,end)]
        markings.append(LineString(path).buffer(.025,cap_style=2,join_style=2))
        for center,r in ((line,1.80),(basket,1.25)):
            semi=[(x+r*cos(a),center-side*r*sin(a)) for a in np.linspace(0,pi,17)]
            markings.append(LineString(semi).buffer(.025,cap_style=2,join_style=2))
    _surface(m,area,h,colors+[(area,play)],markings)
    return area


def _join_walk(m,fields,band):
    """Connect a sports gate to the existing footway, keeping one paved surface."""
    from streets import pave
    from paving5 import sidewalls
    old=getattr(m,'walk_mask',Polygon())
    pg=band.difference(getattr(m,'road_mask',Polygon())).difference(old)
    pave(m,pg,LIFT,'d3c6b2',PATH)
    sides=band.boundary.intersection(pg.boundary).difference(fields)
    sidewalls(m,sides,-.08,LIFT,'ae9d83',PATH)
    m.walk_mask=old.union(pg)


def east_grounds(m):
    m.group('03 · 东区篮球场')
    east,h=_slab(m,(323.25,118.2,382.75,189.8))
    mats=unary_union([_basket_floor(m,c,h,True) for c in EAST_BASKET])
    m.roof(east.difference(mats),h,'b85a63',SPORT)
    _join_walk(m,east,rect(382.75,152.57,400.,155.43))
    m.group('03 · 网球场')
    tennis,h=_slab(m,(65.,220.,193.,258.))
    mats=unary_union([_tennis_floor(m,x,TENNIS_Y,h) for x in TENNIS_X])
    m.roof(tennis.difference(mats),h,'aa4d60',SPORT)
    # Match the two northward paths through Jiangjun. Door openings are cut in
    # the fence below. Walks meet the level pad along the shared edge at y=220.
    _join_walk(m,tennis,rect(65.,217.,193.,220.))
    m.group('03 · 球场')
    # 099746 at 23–25 s shows a single enclosure on the NW part of this site.
    # Snow hides all markings, so leave the rest open and avoid invented gear.
    old,h=_slab(m,(546.3,-4.7,611.7,36.8))
    cage=rect(546.8,20.3,578.8,36.3)
    m.roof(old.difference(cage),h,'96a299',SPORT)
    m.roof(cage,h,'77968b',SPORT)
    _join_walk(m,old,rect(611.7,6.13,625.,8.87))
    return [east,tennis,old,rect(*MURAL_SITE)]


def south_ground(m):
    # The northern stair lands at x=249. The walk centred on x=197.6 meets
    # the field along SOUTH_EDGE, without intersecting the coloured apron.
    site,h=_slab(m,(SOUTH_EDGE,-497.,301.5,-375.))
    x,y=TRACK_X,TRACK_Y
    d=(TRACK_H-TRACK_W)*.5
    spine=LineString([(x,y-d),(x,y+d)])
    def oval(inset):
        return spine.buffer(TRACK_W*.5-inset,quad_segs=26)
    outer,inner=oval(0.),oval(4*1.08)
    running=outer.difference(inner)
    lanes=[_outline(oval(j*1.08),.056) for j in range(4)]
    lanes.append(oval(4*1.08-.056).difference(inner))
    _surface(m,running,h,[(running,'b55a4c')],lanes)
    pitch=rect(x-24.5,y-40,x+24.5,y+40)
    markings=[_outline(pitch,.09),rect(x-24.5,y-.045,x+24.5,y+.045),
              _outline(Point(x,y).buffer(7.5,quad_segs=16),.09)]
    for side in (-1,1):
        b=y+40*side
        for w,t in ((30.,11.),(12.,4.)):
            markings.append(_outline(rect(x-w/2,min(b,b-side*t),x+w/2,max(b,b-side*t)),.09))
    stripes=unary_union([rect(x-24.5,y+j*8,x+24.5,y+(j+1)*8) for j in (-5,-3,-1,1,3)])
    _surface(m,inner,h,[(stripes,'679d56'),(pitch,'5c934d'),(inner,'639377')],markings)
    west=rect(SOUTH_EDGE,-497.,221.65,-375.)
    basket=[_basket_floor(m,c,h,False) for c in SOUTH_BASKET]
    u,v=SOUTH_NET
    volley=rect(u-4.5,v-9.,u+4.5,v+9.)
    lines=[_outline(volley,.05)]+[rect(u-4.5,v+i-.025,u+4.5,v+i+.025) for i in (-3.,0.,3.)]
    _surface(m,volley,h,[(volley,'64997f')],lines)
    m.roof(west.difference(unary_union(basket+[volley])),h,'b36557',SPORT)
    m.roof(site.difference(outer.union(west)),h,'629887',SPORT)


def _screen(m, a, b, h, color, height, posts):
    dx,dy=b[0]-a[0],b[1]-a[1]
    length = hypot(dx,dy)
    f = Face(m,*a,h,atan2(dy,dx))
    count=math.ceil(length/3.8)
    for i in range(count+1):
        u=i*length/count
        xy=tuple(round(float(k),3) for k in f.xyz(u,0)[:2])
        if xy in posts:
            continue
        posts.add(xy)
        f.block(u,0,-.075,.081,.081,height+.16,color,METAL)
    for k in (.1,height*.51,height):
        f.block(length*.5,0,k-.025,length,.05,.05,color,METAL)
    # Sparse wire with a clear gap above the slab. The open gateways are
    # separate runs, not a painted door on an uninterrupted collision plane.
    for x in np.arange(.12,length,.194):
        f.plate(x,0,.1,.011,height-.1,color,METAL)
    for v in np.arange(.208,height,.194):
        f.plate(length*.5,.005,v,length,.011,color,METAL)


def _fences(m,bounds,h,color,height,openings,dividers=()):
    x0,y0,x1,y1=bounds
    posts=set()
    for p,a,b,f in [
            ('north',x0,x1,lambda x:(x,y1)), ('south',x0,x1,lambda x:(x,y0)),
            ('west',y0,y1,lambda y:(x0,y)), ('east',y0,y1,lambda y:(x1,y))]:
        for c,w in sorted(openings.get(p,())):
            _screen(m,f(a),f(c-w*.5),h,color,height,posts)
            a=c+w*.5
        _screen(m,f(a),f(b),h,color,height,posts)
    for x in dividers:
        _screen(m,(x,y0+2.43),(x,y1-2.43),h,color,height-.62,posts)


def _double_lamp(m,x,y,h,high=7.75):
    f=Face(m,x,y,h,0.)
    m.col(x,y,h-.066,.132,high,'aab3b2',7,.062,METAL)
    f.block(0,0,.003,.27,.27,.426,'4b6260',METAL)
    for side in (-1,1):
        u=side*.51
        f.beam((0,0,high-.46),(u,0,high-.12),.044,'949e9e',5)
        f.block(u,0,high-.16,.61,.55,.14,'506377',METAL)
        f.block(u,0,high-.174,.50,.45,.024,'fcebc6',LIGHT)


def _tennis_bays(m,x,y,h):
    # Two opposed blue-green shade roofs on the shared fence, split at the net.
    for offset in (-5.18,5.18):
        q=Face(m,x,y+offset,h,pi/2)
        for s in (-1,1):
            q.block(0,s*.532,.412,3.56,.411,.071,'9d6c4a',TIMBER)
            q.block(0,s*.279,.627,3.56,.079,.277,'ae805c',TIMBER)
            for u in (-1.57,1.57):
                q.block(u,s*.532,-.015,.132,.35,.431,'3f5154',METAL)
                q.block(u,s*.284,-.032,.079,.068,2.63,'455b5d',METAL)
                q.beam((u,s*.284,1.948),(u,s*1.323,2.47),.033,'4b6569',4)
            for j in range(4):
                a,b=-2.105+j*1.055,-1.05+j*1.055
                m.quad(q.xyz(a,s*.05,2.651),q.xyz(b,s*.05,2.651),
                       q.xyz(b,s*1.57,2.47),q.xyz(a,s*1.57,2.47),
                       '378b9b' if j%2 else '4097a4',METAL)
            q.block(0,s*1.57,2.391,4.23,.063,.089,'345f75',METAL)


def _court_net(m,x,y,h,volley=False):
    # Tennis: ITF Rule 1, 0.914 m over centre, 1.07 m over doubles posts.
    # The short court at the NW corner of the south track uses a volleyball net.
    half,top,mid=(5.,2.43,2.43) if volley else (10.97*.5+.914,1.07,.914)
    floor=1.43 if volley else .032
    color='38454a'
    tape=.068 if volley else .059
    def height(u):
        return mid+(top-mid)*(u/half)**2
    f=Face(m,x,y,h,0.)
    for side in (-1,1):
        u=side*half
        m.col(x+u,y,h-.063,.057,top+.082,'346574',7,m=METAL)
        f.block(u+side*.113,0,.012,.377,.263,.086,'446572',METAL)
        if volley:
            f.block(u,0,.108,.171,.172,1.338,'395e97',METAL)
            f.block(u+side*.692,0,.01,1.37,.454,.221,'30507d',METAL)
    for i in range(8):
        a,b=(i*.25-1)*half,((i+1)*.25-1)*half
        A,B=height(a),height(b)
        for j in range(12):
            u,v=floor+(A-tape-floor)*j/12,floor+(B-tape-floor)*j/12
            m.quad(f.xyz(a,.003,u),f.xyz(b,.003,v),f.xyz(b,.003,v+.008),f.xyz(a,.003,u+.008),color,METAL)
        m.quad(f.xyz(a,0,A-tape),f.xyz(b,0,B-tape),f.xyz(b,0,B),f.xyz(a,0,A),'f6f0dd',METAL)
    for u in np.arange(.083-half,half,.086):
        f.plate(u,0,floor,.008,height(u)-tape-floor,color,METAL)
    if not volley:
        f.block(0,0,.002,.052,.023,mid-.001,'e8e4dc',METAL)


def _hoops(m,court,h,color):
    x,y,_,length=court
    for side in (-1,1):
        f=Face(m,x,y+side*(length*.5-1.20),h,0 if side>0 else pi)
        f.block(0,-1.78,.005,.944,1.338,.365,color,METAL)
        f.block(0,-1.59,.37,.233,.283,1.76,color,METAL)
        f.beam((0,-1.59,2.044),(0,-.18,3.207),.118,color,6)
        f.beam((0,-1.63,1.20),(0,-.416,2.969),.048,color,5)
        f.block(0,-.147,3.13,.524,.274,.217,color,METAL)
        f.block(0,-.031,2.90,1.8,.062,1.05,'8eabad',GLASS)
        white='f1ebdd'
        for wid,bottom,high in ((1.80,2.90,1.05),(.59,3.05,.45)):
            for s in (-1,1):
                f.plate(s*(wid/2-.022),.012,bottom,.044,high,white,METAL)
            for t in (bottom,bottom+high-.044):
                f.plate(0,.012,t,wid-.088,.044,white,METAL)
        f.block(0,.096,3.006,.162,.20,.042,'b44a27',METAL)
        for j in range(12):
            a,b=j*pi/6,(j+1)*pi/6
            p,q=(.225*cos(a),.375+.225*sin(a),3.05),(.225*cos(b),.375+.225*sin(b),3.05)
            f.beam(p,q,.012,'d95832',4)
            r,t=(.141*cos(a),.375+.141*sin(a),2.68),(.141*cos(b),.375+.141*sin(b),2.68)
            m.quad(f.xyz(*p),f.xyz(*r),f.xyz(r[0]+.008,r[1]+.005,r[2]),
                   f.xyz(p[0]+.008,p[1]+.005,p[2]),white,METAL)
            if j%2==0:
                f.beam(p,t,.006,white,3)


def _pitch_goals(m,h):
    for side in (-1,1):
        q=Face(m,TRACK_X,TRACK_Y+40*side,h,0 if side<0 else pi)
        for u in (-2.5,2.5):
            q.beam((u,0,0),(u,0,2.),.047,'f6efe1',6)
            q.beam((u,.018,.05),(u,1.44,.05),.037,'e3e0d6',5)
            q.beam((u,0,2.),(u,1.44,.05),.029,'d0d5cb',5)
        q.beam((-2.5,0,2.),(2.5,0,2.),.047,'f6efe1',6)
        for j in range(-20,21):
            q.beam((j*.125,0,2.),(j*.125,1.44,.05),.007,'e7ede4',3)
        for j in range(14):
            t=(j+1)/14
            q.beam((-2.5,t*1.44,2.-1.95*t),(2.5,t*1.44,2.-1.95*t),.007,'e7ede4',3)


def _equipment(m):
    h=z(129.,TENNIS_Y)+LIFT
    _fences(m,(65.5,220.5,192.5,257.5),h,'76414a',3.65,
            {'south':[(u,2.8) for u in TENNIS_DOORS],'west':[(252.,2.2)]},
            [84.+18.*i for i in range(6)])
    for x in TENNIS_X:
        _court_net(m,x,TENNIS_Y,h)
    # The first dividing fence at the west end lacks the row of paired shelters.
    for x in (102.,120.,138.,156.,174.):
        _tennis_bays(m,x,TENNIS_Y,h)
    for x in (66.,84.,102.,120.,138.,156.,174.,192.):
        for y in (226.3,251.7):
            _double_lamp(m,x+.158,249.5 if x == 66. and y > TENNIS_Y else y,h)
    h=z(353.,154.)+LIFT
    _fences(m,(323.75,118.8,382.25,189.2),h,'415d64',3.31,
            {'west':[(154.,3.05)],'east':[(154.,3.05)],'south':[(353.,2.84)]})
    for court in EAST_BASKET:
        _hoops(m,court,h,'405369')
    for x in (324.17,338.5,353.,367.5,381.83):
        for y in (126.,181.25):
            _double_lamp(m,x,y,h)
    h=z(579.,16.)+LIFT
    _fences(m,(546.8,20.3,578.8,36.3),h,'425e58',4.19,{'south':[(574.82,2.66)]})
    h=z(249.,-436.)+LIFT
    _fences(m,(199.28,-496.5,300.9,-375.58),h,'45615c',3.53,
            {'north':[(249.,5.2)],'west':[(-430.,3.2),(-397.25,3.2)]})
    for court in SOUTH_BASKET:
        _hoops(m,court,h,'336c5b')
    _court_net(m,*SOUTH_NET,h,volley=True)
    _pitch_goals(m,h)
    for x in (200.,220.76):
        for y in (-490.,-464.,-445.,-418.,-390.):
            _double_lamp(m,x,y,h)
    for x in (222.8,298.46):
        for y in (-482.,-392.):
            _double_lamp(m,x,y,h,14.65)
    # Low roof and two benches by the building side of the south courts.
    for y in (-455.,-451.):
        m.box(200.63,y,h+2.46,1.61,3.99,.13,'c3cdc9',m=METAL)
        m.box(200.63,y,h+.421,.48,3.69,.068,'975c4e',m=TIMBER)
        for s in (-1,1):
            m.box(200.26,y+s*1.61,h,.092,.092,2.464,'576261',m=METAL)
            m.box(200.63,y+s*1.61,h,.45,.142,.425,'56605d',m=METAL)


# 173139 at 12.53 s. The mural, tower 53 and the low white site huts are
# cross-checked against 099746 at 7.2 s. No complete view of the playing area
# is available. Keep these interpreted counts separate from those at Wenxin.
MURAL_SITE = (418.4,-415.4,457.6,-375.6)
MURAL_COURTS = [(x,y,0.) for y in (-386.14,-404.86) for x in (439.55,450.22)]
MURAL_TABLES = [(x,y) for y in (-386.14,-404.86) for x in (423.05,430.59)]
MURAL_GAZEBO = (433.1,-378.45)


def _table_tennis(m,x,y,h):
    """Outdoor table with folding X-frame, return bar and blue mesh."""
    f=Face(m,x,y,h,0.)
    red,white='9d453e','f8f7ef'
    # 2.74 by 1.525 m, with 20 mm boundary lines and a 3 mm doubles centre.
    f.block(0,0,.706,1.525,2.74,.051,'25477c',METAL,cap=white)
    for side in (-1,1):
        u=side*.372
        f.block(u,0,.757,.741,2.70,.003,'2a5baf',METAL)
        u=side*.63
        for k in (-1,1):
            f.block(u,k*.974,.005,.104,.189,.046,'43555a',METAL)
            f.block(u,k*.17,.005,.104,.154,.046,'43555a',METAL)
            f.beam((u,k*1.081,.701),(u,k*.17,.041),.035,red,5)
            f.beam((u,k*.194,.696),(u,k*.975,.041),.035,red,5)
            f.block(u,k*.57,.349,.091,.059,.068,'b4bdbe',METAL)
        f.block(u,0,.669,.047,2.31,.043,red,METAL)
        u=side*.915
        f.block(u,0,.702,.026,.024,.217,'44516a',METAL)
        f.block(side*.833,0,.712,.175,.029,.022,'44516a',METAL)
    for v in (-.974,.974):
        f.block(0,v,.104,1.281,.042,.041,red,METAL)
    f.plate(0,0,.761,1.83,.145,'2a435c',METAL)
    f.block(0,0,.903,1.836,.014,.0095,white,METAL)


def _shelter(m,x,y,h):
    """Four dark posts, gold fascia and the small grey tiled roof by the walk."""
    f=Face(m,x,y,h,0.)
    f.block(0,0,-.014,4.35,4.35,.112,'847b71',CLAD,cap='bdb9ad')
    for u in (-1.55,1.55):
        for d in (-1.55,1.55):
            for w,b,t,col in [(.493,.098,.211,'665f5b'),(.424,.309,.103,'737074'),
                              (.338,.412,1.93,'525159'),(.404,2.342,.161,'6c6770'),
                              (.483,2.503,.115,'55535c')]:
                f.block(u,d,b,w,w,t,col,CLAD)
            for base in (.463,2.221):
                f.block(u,d,base,.36,.36,.035,'908674',CLAD)
        f.block(u,0,.476,.414,2.71,.077,'995f37',TIMBER)
        for d in (-.9,.9):
            f.block(u,d,.082,.321,.215,.401,'655e59',CLAD)
    f.block(0,0,2.618,4.22,4.22,.122,'945734',TIMBER)
    f.block(0,0,2.74,4.58,4.58,.103,'b78b40',TIMBER)
    f.block(0,0,2.843,4.67,4.67,.098,'404c65',CLAD)
    # A hipped roof under a shallow ridge cap. Model the pronounced bands
    # and raised joints of the tiles, as they catch the light from the road.
    for k in range(4):
        q=Face(m,x,y,h,k*pi*.5)
        def tile(i,t):
            a=2.352*(1.-.95*t)
            return q.xyz(i*a,a,2.938+1.151*t+.077*t*t)
        for j in range(10):
            a,b=j*.1,(j+1)*.1
            m.quad(tile(-1,a),tile(1,a),tile(1,b),tile(-1,b),
                   '5a657f' if j%2 else '536079',CLAD)
            m.beam(tile(-1,a),tile(1,a),.022,'75829a',5,CLAD)
            for i in range(1,23):
                m.beam(tile(i/11.-1,a),tile(i/11.-1,b),.012,'687692',3,CLAD)
        m.beam(tile(-1,0),tile(-1,1),.05,'455672',6,CLAD)
    f.block(0,0,4.147,.301,.301,.128,'485875',CLAD)
    m.col(x,y,h+4.254,.121,.19,'42516b',8,.054,CLAD)


def _mobile_base(q,side):
    """Blue wedge-shaped ballast behind each of the two upright posts."""
    a,b=side*3.05,side*3.716
    q.block(.5*(a+b),0,.023,.667,.342,.081,'284f8b',METAL)
    for d in (-.167,.167):
        q.m.quad(q.xyz(a,d,.103),q.xyz(b,d,.103),q.xyz(b,d,.18),q.xyz(a,d,.308),'337eca',METAL)
        q.block(b,d,.022,.074,.041,.061,'303844',METAL)
    for u,t in ((a,.308),(b,.18)):
        q.block(u,0,.103,.015,.334,t-.103,'2f70ba',METAL)
    q.m.quad(q.xyz(a,-.167,.308),q.xyz(b,-.167,.18),
             q.xyz(b,.167,.18),q.xyz(a,.167,.308),'579ee1',METAL)


def _yard_light(m,x,y,h):
    q=Face(m,x,y,h,0.)
    m.col(x,y,h-.025,.092,6.94,'d8dddc',7,.053,METAL)
    m.col(x,y,h-.02,.113,2.15,'387864',7,m=METAL)
    q.block(0,0,.0,.31,.31,.122,'51746a',METAL)
    for i in (-1,0,1):
        q.beam((0,0,6.62),(.389*i,0,6.91+.123*(i==0)),.034,'e0e3e4',5)
        q.block(.389*i,0,6.89+.123*(i==0),.36,.534,.075,'e0e4e6',METAL)
        q.block(.389*i,0,6.882+.123*(i==0),.334,.489,.015,'fbe9cb',LIGHT)


def _mural_courts(m):
    import wenxin
    m.group('03f · 闻韶楼西 / 羽毛球与乒乓球')
    site,h=_slab(m,MURAL_SITE)
    m.mural_courts=list(MURAL_COURTS)
    mats=[]
    for x,y,a in m.mural_courts:
        q=wenxin._Frame(m,x,y,h,a)
        wenxin._paint(q)
        wenxin._net(q)
        for s in (-1,1):
            _mobile_base(q,s)
        mats.append(q.plan(rect(-3.60,-7.25,3.60,7.25)))
    m.roof(site.difference(unary_union(mats)),h,'af4f48',SPORT)
    for x,y in MURAL_TABLES:
        _table_tennis(m,x,y,h)
    _shelter(m,*MURAL_GAZEBO,h)
    for x in (420.91,434.34,456.52):
        for y in (-381.84,-409.16):
            _yard_light(m,x,y,h)
    # The photo shows a low, pale return behind the net posts rather than
    # a tall perimeter screen. Stop the edging at all three open approaches.
    for a,b in [(418.75,426.60),(429.4,452.2),(455.,457.25)]:
        m.box((a+b)*.5,-376.02,h-.049,b-a,.152,.158,'b8aaa0',m=CLAD)
    for a,b in [(-414.88,-397.1),(-393.9,-376.12)]:
        high=.624 if a < -400. else .245
        m.box(457.25,(a+b)*.5,h-.06,.181,b-a,high+.06,'c8caca',m=CLAD,cap='e0ded5')
    m.box(438.,-414.98,h-.062,38.7,.182,.69,'c8caca',m=CLAD,cap='e0ded5')
    m.box(418.75,-395.5,h-.046,.158,38.80,.151,'b8aaa0',m=CLAD)
    for x in (428.,453.6):
        _join_walk(m,site,rect(x-1.4,-375.6,x+1.4,-369.))
    _join_walk(m,site,rect(457.6,-397.1,466.4,-393.9))
