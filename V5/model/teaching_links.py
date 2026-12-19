"""Front brick arch and open-pier rear gallery between Qinling and Longshan."""
from math import pi, sqrt
from common import z, Face, tone, rect, PATH, CLAD, BRICK, METAL, LIGHT
from teaching import QIN, LONG, paving, guard
from teaching_detail import curtain
from teaching_qin import sconce, court_wall

FRONT = (75.7,-197.7)
BACK = (73.2,-281.9)
WING = 18.97
CLEAR = 15.97
DEPTH = 5.53
DECK = 10.511
CROWN = 6.89
BRICK_RED = 'aa5543'


def arch(x,outer=False):
    # A segment of a large-radius circular arch, not a stretched semicircle.
    rise = CROWN-.318
    radius = .5*(CLEAR*CLEAR/rise+rise)
    top = radius+(.641 if outer else 0.)
    return CROWN-radius+sqrt(max(0.,top*top-x*x))


def gate(m):
    cx,cy = FRONT
    base = z(cx,cy)+.114
    half = DEPTH
    n = 52
    F = Face(m,cx,cy,base,pi)
    p = F.xyz
    for i in range(n):
        a = CLEAR*(2.*i/n-1.)
        b = CLEAR*(2.*(i+1)/n-1.)
        u,v = arch(a),arch(b)
        # Real soffit depth, with a warm, recessed border at the spring line.
        m.quad(p(a,-half,u),p(b,-half,v),p(b,half,v),p(a,half,u),
               tone('805142',.965+.014*(i%4)),BRICK)
        for s in (-1.,1.):
            d = half*s
            l,r = (a,b) if s>0 else (b,a)
            m.quad(p(l,d,arch(l)),p(r,d,arch(r)),
                   p(r,d,DECK),p(l,d,DECK),BRICK_RED,BRICK)
            edge = d+.112*s
            m.quad(p(l,edge,arch(l)),p(r,edge,arch(r)),
                   p(r,edge,arch(r,True)),p(l,edge,arch(l,True)),
                   tone('c3785c',.953+.026*(i%4)),BRICK)
            m.quad(p(l,d,arch(l)),p(r,d,arch(r)),
                   p(r,edge,arch(r)),p(l,edge,arch(l)),'9a5945',BRICK)
            m.quad(p(l,edge,arch(l,True)),p(r,edge,arch(r,True)),
                   p(r,d,arch(r,True)),p(l,d,arch(l,True)),'cc8b6b',BRICK)
    solid = []
    for s in (-1.,1.):
        x = s*.5*(CLEAR+WING)
        F.block(x,.0,-2.5,WING-CLEAR,2.*half,DECK+2.5,BRICK_RED,BRICK)
        X = cx-x
        solid.append(rect(X-(WING-CLEAR)*.5,cy-half,X+(WING-CLEAR)*.5,cy+half))
        F.block(x,half+.041,-.812,WING-CLEAR+.064,.093,1.31,'915041',BRICK)
    F.block(0.,.0,DECK-.093,2.*WING,half*2.,.179,'9c5145',BRICK,cap='beb5a4')
    # Upper, set-back strip of glazing. The street can be seen beneath the arch.
    F.block(0.,-.364,DECK+.085,27.371,8.169,2.679,'616e72',METAL)
    F.block(0.,-.383,DECK+2.752,28.097,8.735,.343,'d5cfbd',CLAD,cap='c0c0b8')
    for x1,x2,y0,y1 in [(44.,cx-WING,-204.327,-191.817),
                        (cx+WING,104.,-203.86,-191.221)]:
        w,b = x2-x1,y1-y0
        x,y = .5*(x1+x2),.5*(y0+y1)
        m.box(x,y,base+8.235,w,b,1.228,'a65a45',m=BRICK,cap='beb6a0')
        m.box(x,y,base+9.463,w+.15,b+.183,.244,'d8cab1',m=CLAD)
        for u in (x1+.961,x2-.961):
            for v in (y1-.855,y0+.855):
                m.box(u,v,base-1.962,1.342,1.569,10.385,'a45442',m=BRICK)
                solid.append(rect(u-.671,v-.785,u+.671,v+.785))
    return solid


def rear(m):
    # Regular red-brick piers leave a full-width pedestrian opening at x≈73.2.
    c,y = BACK
    base = z(c,y)+.114
    m.box(74.,y,base+4.614,60.29,7.384,.637,'a85c48',m=BRICK)
    m.box(74.,y,base+5.251,60.143,6.87,3.957,'9c5244',m=BRICK)
    m.box(74.,y,base+9.208,60.49,7.483,.753,'ac5945',m=BRICK)
    m.box(74.,y,base+9.961,60.76,7.735,.187,'e0d3bc',m=CLAD,cap='baa994')
    solid = []
    for x in piers():
        m.box(x,y,base-2.341,.957,7.017,7.118,'af5b48',m=BRICK)
        solid.append(rect(x-.48,y-3.511,x+.48,y+3.511))
    # The final bay returns into the east wing, which ends north of the court.
    m.box(106.291,-280.16,base-3.513,4.738,9.961,13.577,'a75843',m=BRICK)
    m.box(106.291,-280.16,base+10.064,5.121,10.255,.188,'ddcfb8',m=CLAD)
    solid.append(rect(103.923,-285.14,108.66,-275.179))
    return solid


def piers():
    return (45.173,53.195,61.216,69.237,77.262,85.284,93.306,101.327)


def landing(m):
    """Broad, shallow approach under the arch, blending back into the garden.

    Use the same gridded sampler as streets and add the stair rise locally.
    The two narrow outer bays provide a continuous grade-level alternative.
    """
    cx,cy = FRONT
    toe = -185.876
    top = toe-6*.39
    fall = -203.565
    end = -216.527
    width = 29.74
    def xyz(x,y,h):
        return x,y,z(x,y)+.114+h
    n = 18
    for j in range(n):
        l = cx+width*(j/n-.5)
        r = cx+width*((j+1)/n-.5)
        def strip(y1,y2,h1,h2,c):
            m.quad(xyz(l,y2,h2),xyz(r,y2,h2),xyz(r,y1,h1),xyz(l,y1,h1),c,PATH)
        for k in range(6):
            y = toe-.39*k
            h = (k+1)*.15
            c = tone('c7c4b8',.97+.013*((j*2+k*3)%6))
            strip(y,y-.038,h,h,'e2dbcc')
            strip(y-.038,y-.066,h,h,'978e84')
            strip(y-.066,y-.39,h,h,c)
            m.quad(xyz(r,y,h-.15),xyz(l,y,h-.15),xyz(l,y,h),xyz(r,y,h),
                   'b6ac9c',CLAD)
        for a,b,h1,h2,count in [(top,fall,.9,.9,14),(fall,end,.9,0.,13)]:
            for k in range(count):
                d,e = k/count,(k+1)/count
                Y,V = a+d*(b-a),a+e*(b-a)
                H,W = h1+(h2-h1)*d,h1+(h2-h1)*e
                strip(Y,V,H,W,tone('c3b6a7',.983+.009*((j*3+k*7)%5)))
    for s in (-1.,1.):
        x = cx+s*width*.5
        F = Face(m,0.,0.,0.,0.)
        points = []
        for a,b,h1,h2,count in [(toe,top,.0,.9,6),(top,fall,.9,.9,11),
                                (fall,end,.9,.0,9)]:
            for j in range(count):
                y = a+(b-a)*j/count
                v = a+(b-a)*(j+1)/count
                h = h1+(h2-h1)*j/count
                k = h1+(h2-h1)*(j+1)/count
                points.append((x-s*.083,-y,xyz(x,y,h+.062)[2]))
                m.quad(xyz(x,y,-.34),xyz(x,v,-.34),xyz(x,v,k+.109),
                       xyz(x,y,h+.109),'c7b9a2',CLAD)
                u = x-s*.167
                m.quad(xyz(x,y,h+.109),xyz(x,v,k+.109),
                       xyz(u,v,k+.109),xyz(u,y,h+.109),'e1d9c9',CLAD)
        points.append((x-s*.083,-end,xyz(x,end,.062)[2]))
        guard(F,points)
    paving(m,rect(44.,-207.119,104.,-182.244))
    paving(m,rect(44.,-287.73,104.,-274.229))


def links(m):
    m.group('15b · 南区连廊 / raised link')
    mask = gate(m)
    mask.extend(rear(m))
    landing(m)
    # Expose the custom pedestrian aprons to the map and planting passes.
    if hasattr(m,'walk_mask') and hasattr(m,'_teaching_aprons'):
        m.walk_mask = m.walk_mask.union(m._teaching_aprons)
    return mask


def gate_details(m):
    x,y = FRONT
    base = z(x,y)+.114
    for s in (-1.,1.):
        F = Face(m,x,y,base,pi if s>0 else 0.)
        C = 3.72 if s>0 else 4.448
        curtain(F,.0,C+.034,DECK+.164,27.296,2.481,12,2,'466775',83+int(s))
        for i in range(7):
            F.block((i-3)*4.54,C+.111,DECK+.098,.114,.183,2.664,'c4beb2',METAL)
        F.block(0.,C+.099,DECK+.044,27.413,.184,.165,'afa999',METAL)
        for k in (-1.,1.):
            sconce(F,k*17.306,DEPTH+.055,3.636)
        for i in range(13):
            u = (i-6)*2.38
            F.plate(u,DEPTH+.024,DECK-.383,2.213,.028,'874433',BRICK)
    F = Face(m,x,y,base,pi)
    for u in (-10.,-5.,.0,5.,10.):
        h = arch(u)
        for d in (-3.48,.0,3.48):
            F.beam((u,d,h+.054),(u,d,h-.357),.036,'6a6861',5)
            F.block(u,d,h-.401,1.251,.42,.137,'686560',METAL)
            F.block(u,d,h-.424,1.144,.302,.038,'fff0c8',LIGHT)
    for X in (50.543,99.734):
        for d in (-4.28,1.227,4.219):
            m.box(X,y+d,base+7.864,9.416,.315,.377,'bc7555',m=BRICK)
            m.box(X,y+d,base+7.772,1.759,.37,.133,'858179',m=METAL)
            m.box(X,y+d,base+7.742,1.582,.289,.046,'f6e9cd',m=LIGHT)


def rear_details(m):
    x,y = BACK
    base = z(x,y)+.114
    for s in (-1.,1.):
        F = Face(m,74.,y,base,pi if s>0 else .0)
        for i,p in enumerate(piers()):
            u = (74.-p)*s
            F.block(u,3.474,-1.723,1.077,.741,11.378,'a85344',BRICK)
            F.block(u,3.474,-1.489,1.265,1.019,1.87,'be9c86',CLAD)
            F.block(u,3.664,4.248,1.185,.574,.392,'ae6250',BRICK)
            if i%2:
                sconce(F,u,3.903,2.823)
            if i+1==len(piers()):
                break
            a = (74.-.5*(p+piers()[i+1]))*s
            curtain(F,a,3.488,5.521,6.843,3.291,5,2,'4c6674',625+i)
            for j in range(-2,3):
                F.block(a+1.358*j,3.556,5.51,.056,.137,3.364,'625755',METAL)
            F.block(a,3.531,5.339,6.977,.323,.184,'be8e70',CLAD)
        F.block(0.,3.744,9.831,60.743,.164,.155,'bf8369',BRICK)
        F.block(0.,3.72,5.014,60.152,.107,.088,'884434',BRICK)
    for i in range(15):
        u = 45.976+i*4.022
        m.box(u,y,base+4.386,.231,7.331,.237,'ab6954',m=BRICK)
        if i%2:
            m.box(u+.489,y,base+4.51,.463,1.479,.121,'696861',m=METAL)
            m.box(u+.489,y,base+4.492,.364,1.346,.03,'ffefc8',m=LIGHT)


def details(m):
    m.group('15d · 南区两座连廊 / 窗格、底板、托梁')
    gate_details(m)
    rear_details(m)
    m.group('15e · 陇山堂与秦岭堂 / 东西侧立面')
    court_wall(m,QIN,104.,82.68,-241.91)
    court_wall(m,LONG,44.,94.11,-242.37)
    if hasattr(m,'walk_mask') and hasattr(m,'_teaching_aprons'):
        m.walk_mask = m.walk_mask.union(m._teaching_aprons)
