"""闻欣堂 · 现场雪景照片校订。沿用地籍平面，局部 x 向东、d 向南、h 向上，单位米。

可见的六根圆柱、立体屋面字、菱形窗、两侧阶边、红石花池和通信服务窗
以正面、斜侧及两翼照片为准。踏级数、尺寸、花池背面与西翼内的折返坡道系推定。
看不清的后场和屋面沿用原有低坡瓦顶及疏窗处理，未把临时积雪烘焙进建筑。
"""
from common import *
from landmarks import relief_letters

# One source of truth for the geometry, the exported footpath graph and guided walks.
LANDING, RISERS, TREAD = 1.748, 11, .34
HEAD, FOOT = 3.08, 3.08 + (RISERS - 1)*TREAD
TOP_W, TOE_W = 11.40, 13.80
BED, CROSS = 2.255, 7.35
NEAR, FAR, CEILING = 2.04, 8.76, 4.62
LANES = (-24.36, -21.77, -19.20, -16.59)
WALL, RETURN = LANES[-1], -14.35
MOUTH, MIDDLE, LAST = [(a+b)*.5 for a,b in zip(LANES,LANES[1:])]
EXIT = (WALL+RETURN)/2
ENTRY = [(0.,CROSS),(0.,FOOT),(0.,HEAD),(0.,1.15)]
WEST = [(0.,CROSS),(-26.39,CROSS),(-26.39,-12.30),(MOUTH,-12.30),
        (MOUTH,-FAR),(MOUTH,-NEAR),(MOUTH,-1.11),(MIDDLE,-1.11),
        (MIDDLE,-NEAR),(MIDDLE,-FAR),(MIDDLE,-9.68),(LAST,-9.68),
        (LAST,-FAR),(LAST,-NEAR),(LAST,-1.145),(EXIT,-1.052),(EXIT,1.29),
        (-14.1,1.33),(-12.,1.39),(-10.5,1.12),(-5.8,1.01),(-3.,1.07),(0.,1.15)]
IVORY, BONE, SAND, SHADE = 'eeeae2', 'f3e7d0', 'dfcbac', 'b59e7d'
FRAME, STEEL, SLATE = 'f5f2ea', '99a2a2', '555c64'
GLAZE = ('395771','62819b','3e617f','517491','41658a','466581')


def access_routes():
    """Return the two LONGJI → door routes in plan (E, N), before nav rasterization."""
    from wenxin import _hall, LONGJI
    H = _hall()
    def project(line):
        return [LONGJI]+[tuple(round(float(v),4) for v in H.xy(x,-d)) for x,d in line]
    return project(ENTRY), project(WEST)


def _face(H, points, c, mat=PATH):
    H.m.quad(*(H.xyz(*p) for p in points),c,mat)


def _steps(H):
    # Each return is a true tread. Fit the lower edges to the crossfall under the
    # first stone. Fade out both slopes over the flight to meet the level portico.
    from wenxin import PAVING
    def grade(x):
        return float(getattr(H.m,'ground_z',z)(*H.xy(x,-FOOT)))-H.z+PAVING
    west, east = grade(-TOE_W), grade(TOE_W)
    def height(i,x,d):
        front = west+(east-west)*(.5+.5*x/TOE_W)
        # Keep the main walking surfaces level in the direction of travel.
        # Only the returns pick up the longitudinal grade along their side edges.
        span = FOOT-i*TREAD-HEAD
        k = min(1.,max(0.,(d-HEAD)/span)) if span>.001 else 1.
        base = PAVING+(front-PAVING)*k
        return base+(LANDING-base)*i/RISERS
    def point(i,x,d,offset=0.):
        return x,d,height(i,x,d)+offset
    for i in range(1,RISERS+1):
        d = FOOT-(i-1)*TREAD
        w = TOP_W+(TOE_W-TOP_W)*(RISERS-i)/(RISERS-1)
        back = d-TREAD if i<RISERS else BED
        wn = w-(TOE_W-TOP_W)/(RISERS-1)
        # Granite slabs, separately faced nosings and a recessed drip groove.
        n = round(2*w/1.11)
        drop = -.20 if i==1 else 0.
        for j in range(n):
            a,b = w*(2*j/n-1),w*(2*(j+1)/n-1)
            k = .985+.022*cos(4.13*j+1.47*i)
            _face(H,[point(i,a,d),point(i,b,d),point(i,b,back),point(i,a,back)],
                  tone('ddd6c8',k))
            _face(H,[point(i-1,a,d,drop),point(i-1,b,d,drop),
                     point(i,b,d,-.033),point(i,a,d,-.033)],tone('bcb2a2',k))
        _face(H,[point(i,-w,d+.014,-.033),point(i,w,d+.014,-.033),point(i,w,d+.014),point(i,-w,d+.014)],
              'edc339' if i==1 else 'e6ddcc')
        _face(H,[point(i,-w,d,-.033),point(i,w,d,-.033),
                 point(i,w,d+.014,-.033),point(i,-w,d+.014,-.033)],'71614e')
        _face(H,[point(i,-w,d+.014),point(i,w,d+.014),
                 point(i,w,d),point(i,-w,d)],'efe3d0')
        if i==RISERS:
            continue
        for s in (-1,1):
            lo,hi = sorted((s*wn,s*w))
            if back>HEAD+.0001:
                _face(H,[point(i,lo,back),point(i,hi,back),point(i,hi,HEAD),point(i,lo,HEAD)],
                      'dbd3c3')
            cuts = [d,back,HEAD] if back>HEAD+.0001 else [d,HEAD]
            if s<0:
                cuts.reverse()
            for d0,d1 in zip(cuts,cuts[1:]):
                _face(H,[point(i-1,s*w,d0,drop),point(i-1,s*w,d1,drop),
                         point(i,s*w,d1),point(i,s*w,d0)],'bfb7ac')
    # Solid platform and both returns, without extending the level deck under the steps.
    H.block((WALL+TOP_W)*.5,BED*.5,-.32,TOP_W-WALL,BED,LANDING+.32,
            'c8bcaa',PATH,cap='e2d9c7')


def _mass(H):
    # Keep the exterior outline. Form a real 2.24 m wide passage at the SW
    # shoulder so the upper landing of the ramp opens onto the portico floor.
    H.block(0,-(60.74+NEAR)/2,-.8,33.18,60.74-NEAR,11.38,IVORY,BRICK)
    H.block((16.59+RETURN)/2,-NEAR/2,-.8,16.59-RETURN,NEAR,11.38,IVORY,BRICK)
    H.block(EXIT,-NEAR/2,CEILING,RETURN-WALL,NEAR,10.58-CEILING,IVORY,BRICK)


def _wing_shell(H):
    # Only the ground storey of the western shoulder is hollow. Above the
    # courtyard entrance a lintel separates it from the upper storey.
    H.block(-20.575,-5.4,CEILING,7.97,10.8,9.477-CEILING,IVORY,BRICK)
    H.block(-20.575,-.09,-.77,7.97,.18,CEILING+.77,IVORY,BRICK)
    H.block(-24.46,-5.39,-.77,.2,10.42,CEILING+.77,IVORY,BRICK)
    for a,b in ((-24.56,MOUTH-1.125),(MOUTH+1.125,WALL)):
        H.block((a+b)/2,-10.7,-.77,b-a,.20,CEILING+.77,IVORY,BRICK)
        _plinth(H.at((a+b)/2,10.8,pi),0,b-a)
    H.block(MOUTH,-10.7,3.065,2.25,.20,CEILING-3.065,IVORY,BRICK)
    F = H.at(MOUTH,10.8,pi)
    for s in (-1,1):
        F.block(s*1.121,.045,.063,.093,.365,2.997,SAND,CLAD)
    F.block(0,.397,3.036,2.828,1.051,.146,'c6b9a7',CLAD,cap='a09688')
    F.block(0,.359,2.956,1.602,.123,.08,'ffebc7',LIGHT)
    F.block(0,.052,2.598,2.159,.164,.427,'1c5878',METAL)
    F.type('闻欣堂',0,.148,2.81,.283,.399,'f4f3df')
    F.block(0,.098,2.98,2.214,.131,.054,FRAME,METAL)


def _ramp(H):
    # Both photographed south elevations are left clear down to the parking.
    # The step-free route is a design assumption inside the west wing, starting
    # at the back walk. There is no evidence for its exact course or dimensions.
    from wenxin import PAVING
    h = np.linspace(PAVING,LANDING,4)
    def slab(x0,x1,y0,y1,z0,z1):
        corners = [(x0,-y0,z0),(x1,-y0,z0),(x1,-y1,z1),(x0,-y1,z1)]
        _face(H,corners,'d9d1c3')
        for a,b in zip(corners,corners[1:]+corners[:1]):
            _face(H,[(*a[:2],-.2),(*b[:2],-.2),b,a],'c5b79f')
    for i,(x0,x1) in enumerate(zip(LANES,LANES[1:])):
        low,hi = h[i],h[i+1]
        slab(x0,x1,NEAR,FAR,low if i%2 else hi,hi if i%2 else low)
    slab(LANES[0],LANES[1],FAR,10.8,h[0],h[0])
    slab(LANES[0],LANES[2],.18,NEAR,h[1],h[1])
    slab(LANES[1],LANES[3],FAR,10.6,h[2],h[2])
    slab(LANES[2],WALL,.18,NEAR,h[3],h[3])
    slab(WALL,RETURN,0.,NEAR,h[3],h[3])
    def rail(p,q,continuation=False):
        for rise,r in ((.91,.027),(.58,.019)):
            H.beam((*p[:2],p[2]+rise),(*q[:2],q[2]+rise),r,STEEL,6)
        n = max(1,math.ceil(hypot(q[0]-p[0],q[1]-p[1])/1.73))
        for t in np.linspace(0,1,n+1)[int(continuation):]:
            x,d,h0 = (a+t*(b-a) for a,b in zip(p,q))
            H.beam((x,d,h0-.01),(x,d,h0+.91),.026,'818786',6)
    for i,(x0,x1) in enumerate(zip(LANES,LANES[1:])):
        a,b = (h[i],h[i+1]) if i%2 else (h[i+1],h[i])
        for x in (x0+.1,x1-.1):
            rail((x,-NEAR,a),(x,-FAR,b))
        # Two flush brass strips mark each change of pitch.
        for y,level,sign in ((NEAR,a,-1),(FAR,b,1)):
            for j in (1,2):
                d = -y-sign*j*.062
                _face(H,[(x0+.16,d+.014,level+.003),(x1-.16,d+.014,level+.003),
                         (x1-.16,d-.014,level+.003),(x0+.16,d-.014,level+.003)],
                      'd29d48',METAL)
    rail((LANES[1]+.10,-FAR,h[2]),(LANES[1]+.10,-10.48,h[2]),continuation=True)
    rail((LANES[2]+.10,-NEAR,h[3]),(LANES[2]+.10,-.30,h[3]),continuation=True)
    rail((WALL+.119,.275,LANDING),(WALL+.119,BED-.068,LANDING))
    # High side windows, matte sill and warm light strips on the inner face.
    for F,centres in ((H.at(LANES[0],5.40,pi/2),(-3.6,0.,3.6)),
                      (H.at(-20.575,.18,pi),(-1.536,1.536))):
        for u in centres:
            F.plate(u,.012,1.825,1.897,2.68,'a4c1d9',SCREEN)
            F.block(u,.036,1.755,2.043,.136,.078,'d1c4b1',CLAD)
            for a in (-.925,-.413,.413,.925):
                F.plate(u+a,.026,1.825,.057,2.68,FRAME,METAL)
            for z in (1.828,2.486,3.144,3.796,4.453):
                F.plate(u,.026,z,1.897,.053,FRAME,METAL)
            _diamond(F,u,.039,3.827,.802,.634)
    for x in (MOUTH,MIDDLE,LAST,EXIT):
        for y in ((1.08,) if x==EXIT else (1.51,5.4,9.29)):
            H.block(x,-y,CEILING-.066,.224,1.346,.058,'ffedd0',LIGHT)
    H.block(EXIT,.178,CEILING-.091,1.397,.22,.083,'ffedc8',LIGHT)
    # Small direction arrows for the inferred route, above the brushed rails.
    for F,dz,turn in ((H.at(-23.71,.18,pi),h[1],-1),
                      (H.at(MIDDLE,10.6),h[2],1),
                      (H.at(-17.35,.18,pi),h[3],-1),
                      (H.at(RETURN,1.,-pi/2),h[3],1)):
        zz = dz+1.472
        F.block(0,.017,zz-.201,.774,.047,.402,'245f83',METAL)
        _stroke(F,.053,(-.221*turn,zz),(.216*turn,zz),.044,FRAME)
        for s in (-1,1):
            _stroke(F,.054,(.083*turn,zz+s*.12),(.225*turn,zz),.044,FRAME)
    for F,x,w in ((H.at(LANES[0],5.39,pi/2),0.,10.42),
                  (H.at(-20.575,.18,pi),0.,7.97),
                  (H.at(WALL,(10.6+NEAR)*.5,-pi/2),0.,10.6-NEAR),
                  (H.at((MOUTH+1.125+WALL)*.5,10.6),0.,WALL-MOUTH-1.125)):
        F.plate(x,.009,.083,w,1.624,'cdbb9f',CLAD)
        F.block(x,.014,1.698,w,.058,.053,'b6a283',CLAD)
        F.block(x,.021,CEILING-.15,w,.069,.131,'e1d1b3',CLAD)


def _stroke(F,d,a,b,width,c,mat=METAL):
    """A ribbon in the local façade plane, facing out."""
    x,z = a
    u,v = b
    r = .5*width/hypot(u-x,v-z)
    dx,dz = (z-v)*r,(u-x)*r
    _face(F,[(x-dx,d,z-dz),(u-dx,d,v-dz),(u+dx,d,v+dz),(x+dx,d,z+dz)],c,mat)


def _diamond(F,x,d,z,w,h):
    p = [(x-w*.5,z+h*.5),(x,z),(x+w*.5,z+h*.5),(x,z+h)]
    for a,b in zip(p,p[1:]+p[:1]):
        _stroke(F,d,a,b,.071,FRAME)


def _sash(F,x,d,z,w,h,seed,tall=False,sign=False,ajar=False):
    """White metal three-light unit with the characteristic diamond transom."""
    F.plate(x,d,z-.045,w+.09,h+.09,'635b4e',CLAD)
    F.plate(x,d+.018,z,w,h,GLAZE[seed%6],GLASS)
    for s in (-1,1):
        F.block(x+s*w*.5,d+.073,z,.062,.163,h,FRAME,METAL)
        F.plate(x+s*w*.218,d+.13,z,.051,h,FRAME,METAL)
    y = d+.137
    n = 5 if tall else 1
    for j in range(n):
        a = z+j*h/n
        b = a+h/n
        q = b-min(.732,(b-a)*.422)
        for k in (-1,0,1):
            u = x+k*w*.359
            r = w*(.282 if k else .436)-.042
            F.plate(u,d+.046,a+.026,r,b-a-.052,GLAZE[(seed+j+3*k)%6],GLASS)
        _diamond(F,x,y+.008,q,w*.436,b-q)
        for v in (a,q):
            F.plate(x,y,v-.026,w,.052,FRAME,METAL)
        if not tall:
            for k in (1,2):
                F.plate(x,y,a+(q-a)*k/3-.026,w,.052,FRAME,METAL)
            if ajar:
                # Propped central hopper, showing the triangular gap at each end.
                u = w*.215
                l = q-(q-a)/3
                dt = y+.19
                F.plate(x,d+.075,l,u*2,q-l,'162734',GLASS)
                _face(F,[(x-u,dt,l+.041),(x+u,dt,l+.041),(x+u,y,q),(x-u,y,q)],
                      '364c5f',GLASS)
                F.block(x,dt,l+.02,2*u,.034,.048,STEEL,METAL)
                for s in (-1,1):
                    F.beam((x+s*u,dt,l+.04),(x+s*u,y,q),.026,FRAME,4)
        if sign:
            for s,t in ((-1,'中国移动'),(1,'电脑维修')):
                u = x+s*w*.357
                F.plate(u,d+.079,z+.018,w*.25,h-.036,'eeeade',CLAD)
                for k,ch in enumerate(t):
                    F.type(ch,u,y+.014,z+h*(.878-.25*k),.38,.44,'165991')
    F.plate(x,y,z+h-.024,w,.048,FRAME,METAL)
    F.block(x,d+.068,z-.103,w+.19,.224,.076,'d7c8b4',CLAD)
    F.block(x,d+.055,z+h+.027,w+.18,.206,.08,'c7b9a3',CLAD)


def _panel(F,x,d,z,w,h):
    # Ochre aggregate panel with chamfered corners and a raised stone surround.
    F.plate(x,d,z,w,h,'c2a989',CLAD)
    a,b = w/2-.091,h/2-.087
    r = min(a,b)*.17
    pts = [(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r)]
    v = [(x+u,z+h/2+t) for u,t in pts]
    F.m.surface([F.xyz(u,d+.017,t) for u,t in v],[(0,i,i+1) for i in range(1,7)],
                'd1b899',MASON)
    for a,b in zip(v, v[1:]+v[:1]):
        _stroke(F,d+.035,a,b,.038,'ead8bb',CLAD)


def _shop(H):
    # Lean sign next to the eastern column, with the matching lettering in the
    # window on the outer shoulder. The posted services change over time.
    x,d = 10.932,2.409
    H.block(x,d,LANDING,.811,.273,1.99,'17639a',METAL)
    H.block(x,d+.123,LANDING+.011,.776,.073,1.972,'0b86be',METAL)
    for j,ch in enumerate('中国移动'):
        H.type(ch,x-.177,d+.187,LANDING+1.473-.389*j,.226,.23,'f8faf6')
    H.plate(x+.008,d+.175,LANDING+.18,.013,1.476,'79c8db',METAL)
    for j,ch in enumerate('电脑维修'):
        H.type(ch,x+.186,d+.187,LANDING+1.473-.389*j,.224,.23,'f5f4ed')
    for j in range(3):
        xx = x+(j-1)*.143
        zz = LANDING+1.817
        _stroke(H,d+.185,(xx-.071,zz-.077),(xx+.071,zz+.077),.048,'f6f7f4')
    H.block(x,d,LANDING,.844,.325,.067,'40546a',METAL)
    # Red emergency call point visible behind the freestanding board.
    H.block(11.41,.468,3.54,.423,.124,.471,'a93128',METAL)
    H.plate(11.41,.536,3.634,.286,.26,'812321',METAL)
    H.beam((11.41,.539,3.768),(11.41,.565,3.768),.069,'fee9c6',9)
    H.beam((11.41,.431,4.),(11.41,.431,6.02),.015,SHADE,4)


def _planters(H):
    from wenxin import _plant
    for s in (-1,1):
        # To the east the polished red stone wraps the solid return. Keep a
        # separate narrow bed to the west to leave the ramp landing continuous.
        outer,back = (16.53,.39) if s>0 else (16.53,BED)
        x = s*(outer+TOP_W)*.5
        front = HEAD
        mid = (front+back)*.5
        width = outer-TOP_W
        H.block(x,mid,-.31,width,front-back,LANDING+.489,'ad5b4a',CLAD)
        n = round(width/.885)
        for i in range(n):
            for j in range(3):
                H.plate(x+width*((i+.5)/n-.5),front+.014,.146+j*.61,
                        width/n-.011,.596,tone('ae5749',.972+.074*sin(i*5+j*3)),CLAD)
        if s>0:
            side = H.at(outer,-mid,pi/2)
            for i in (-1,0,1):
                for j in range(3):
                    side.plate(i*(front-back)/3,.012,.146+j*.61,
                               (front-back)/3-.011,.596,tone('ae5749',.96+.073*sin(i*5+j*3)),CLAD)
        H.block(x,mid,LANDING+.169,width+.088,front-back+.106,.171,'c56855',CLAD,
                cap='ce7964')
        H.block(x,mid,LANDING+.335,width-.242,front-back-.13,.021,'574634',SOIL)
        if s<0:
            H.block(WALL+.094,BED*.5,-.284,.24,BED,LANDING+.538,'ad5b4a',CLAD)
            outer_face = H.at(WALL-.026,-BED*.5,-pi/2)
            for i in (-1,0,1):
                for j in range(3):
                    outer_face.plate(i*BED/3,.012,.146+j*.61,
                                     BED/3-.011,.596,tone('ae5749',.96+.073*sin(i*5+j*3)),CLAD)
            H.block(WALL+.094,BED*.5,LANDING+.216,.284,BED,.127,'c56855',CLAD)
            _plant(H.m,'box',*H.xy(x-.18,-mid-.118),2.44,.958,H.z+LANDING+.278)
        else:
            _plant(H.m,'box',*H.xy(x,-mid),2.59,1.15,H.z+LANDING+.278)


PITCH, AXIS, SOFFIT = 3.935, 2.338, 11.553


def _column(H,x):
    """Ring loft with stepped bases, short fluted collars, tapered drums and abacus."""
    def loft(profile,n=18):
        old = None
        for h,r,c,flute in profile:
            ring = [H.xyz(x+(r-flute*(i%2))*cos(2*pi*i/n),
                          AXIS-(r-flute*(i%2))*sin(2*pi*i/n),h) for i in range(n)]
            if old is not None:
                for j in range(n):
                    H.m.quad(old[j-1],old[j],ring[j],ring[j-1],c,MASON)
            old = ring
    base = LANDING
    H.block(x,AXIS,base,1.194,1.194,.116,'c1ab8d',CLAD,cap='e3d2b8')
    # The two fluted sections have twice as many vertices as the shaft.
    # Land alternate vertices exactly at the midpoints of the 18-sided drums.
    inset = 1-cos(pi/18)
    z0, z1 = base+.858, SOFFIT-.977
    foot = [(base+.105,.578,SAND,0),(base+.185,.572,'d0b797',0),
            (base+.251,.545,BONE,0),(base+.291,.506,'b69976',0),
            (base+.318,.525,SAND,.036),(base+.681,.525,'c7aa88',.036),
            (base+.708,.51,SAND,0),(base+.744,.558,BONE,0),
            (base+.806,.556,'c7ad8c',0),(z0,.492,'e8d3b2',.492*inset)]
    loft(foot,36)
    shaft = [(z0,.492,SAND,0)]
    for i in range(1,8):
        h = z0+(z1-z0)*i/7
        r = .492-.046*i/7+.019*sin(i*pi/7)
        shaft.append((h-.017,r,tone('d4bd9a',1+.019*cos(i*4.12)),0))
        shaft.append((h,r,'947f62',0))
    loft(shaft)
    head = [(z1,.446,SAND,.446*inset),(z1+.069,.505,'ecdbbe',0),
            (z1+.113,.505,'b29c7a',0),(z1+.159,.468,SAND,0),
            (z1+.186,.494,BONE,.041),(z1+.588,.515,'d8bf9a',.048),
            (z1+.648,.529,'b8a07f',0),(z1+.698,.584,'ead8b9',0),
            (z1+.742,.603,'b69e7b',0),(z1+.817,.655,BONE,0),
            (z1+.871,.655,'cbb393',0)]
    loft(head,36)
    H.block(x,AXIS,SOFFIT-.113,1.335,1.335,.113,'e4cda8',CLAD)


def _door(F,x,w,seed):
    # Glazed leaves behind the colonnade are deliberately dark in the recess.
    z0 = LANDING
    F.plate(x,.057,z0,w,3.117,'253844',GLASS)
    F.block(x,.122,z0,w,.151,.063,STEEL,METAL)
    for k in (-1,1):
        a = x+k*w*.25
        F.plate(a,.109,z0+.133,w*.5-.122,2.16,GLAZE[(seed+k)%6],GLASS)
        F.block(a,.153,z0+.038,w*.5-.063,.061,.168,'8f928d',METAL)
        F.block(a,.146,z0+.993,w*.5-.04,.054,.067,FRAME,METAL)
        F.block(x+k*w*.5,.121,z0,.091,.174,3.115,FRAME,METAL)
        for j in (1,2):
            F.plate(x+k*w*(.25*j-.125),.112,z0+2.371,w*.25-.049,.704,
                    GLAZE[(j+k+seed)%6],GLASS)
        F.plate(a,.143,z0+2.318,.055,.791,FRAME,METAL)
        u = x+k*.152
        for y in (.805,1.546):
            F.beam((u,.129,z0+y),(u,.245,z0+y),.021,'c5c8be',5)
        F.beam((u,.245,z0+.714),(u,.245,z0+1.637),.022,'f1e2c8',6)
    F.block(x,.138,z0,.093,.154,3.114,FRAME,METAL)
    for h in (2.314,3.102):
        F.block(x,.159,z0+h-.044,w+.09,.148,.088,FRAME,METAL)


def _portico(H):
    # Wider spandrel at the middle level, upper diamonds and slender transoms.
    for i in range(6):
        x = (i-2.5)*PITCH
        _column(H,x)
        H.block(x,.133,LANDING,.412,.296,SOFFIT-LANDING,'e3d2b4',CLAD)
    for j in range(5):
        u = (j-2)*PITCH
        if j in (1,2,3):
            _door(H,u,2.137,j)
            for s in (-1,1):
                x = u+s*1.434
                H.plate(x,.086,LANDING,.679,3.103,GLAZE[2*j%6],GLASS)
                for h in (1.,2.313,3.111):
                    H.plate(x,.14,LANDING+h,.661,.051,FRAME,METAL)
            # Indicate the red cloth above the doors without preserving a seasonal ad.
            H.block(u,.186,4.963,3.446,.048,.397,'bc3026',FLAG)
            for k in range(2):
                H.plate(u,.22,5.041+k*.216,3.44,.018,'f2bb8a',FLAG)
        else:
            _sash(H,u,.038,LANDING+.185,3.025,3.128,j)
        H.block(u,.133,5.412,PITCH,.326,1.881,'dac5a3',CLAD)
        _panel(H,u,.304,5.596,1.197,1.51)
        for s in (-1,1):
            _sash(H,u+s*.807,.091,7.385,1.565,3.037,j+1+s)
            _diamond(H,u+s*.807,.241,7.402,.661,.726)
        H.block(u,.151,7.275,PITCH,.356,.105,BONE,CLAD)
        H.block(u,1.326,SOFFIT-.062,1.318,.288,.051,'ffe9c1',LIGHT)
    for s in (-1,1):
        edge = RETURN if s<0 else 16.618
        x,w = (edge+s*10.368)*.5, abs(edge)-10.368
        H.block(x,.172,-.25,w,.457,SOFFIT+.25,IVORY,BRICK)
        H.block(x,.266,LANDING-.414,w,.316,.389,'c4b197',CLAD)
        if s<0:
            H.block(EXIT,.172,CEILING,RETURN-WALL,.457,SOFFIT-CEILING,IVORY,BRICK)
            H.block(EXIT,.216,CEILING-.12,RETURN-WALL,.534,.139,SAND,CLAD)
            for u in (WALL+.044,RETURN-.044):
                H.block(u,.229,LANDING,.12,.447,CEILING-LANDING-.11,'d1c1a5',CLAD)
        _sash(H,s*13.173,.417,LANDING+.196,1.722,8.455,7+s,tall=True)
        for dx in (-1.,1.):
            H.block(s*13.173+dx*.988,.414,LANDING+.084,.137,.155,8.63,
                    'c5b497',CLAD)
        H.block(s*10.586,.329,LANDING,.446,.23,SOFFIT-LANDING,
                'dcc8a8',CLAD)
    _planters(H)
    _shop(H)


def _cornice(H):
    # A cream, low-profile apron hides the front of the retained hipped roof.
    bands = [(SOFFIT,3.129,33.284,.126,'b69d7d'),
             (SOFFIT+.126,3.044,33.222,.59,'dac6a6'),
             (SOFFIT+.716,3.141,33.354,.073,'b39b79'),
             (SOFFIT+.789,3.255,33.498,.121,'ecdbc2'),
             (SOFFIT+.910,3.333,33.686,.078,'b39b79'),
             (SOFFIT+.988,3.399,33.868,.287,'e4d1b2'),
             (SOFFIT+1.275,3.561,34.168,.153,'f3e9d8'),
             (SOFFIT+1.428,3.575,34.226,.073,'bcb5a6')]
    for h,d,w,dz,c in bands:
        H.block(0,(d-3.439)/2,h,w,d+3.439,dz,c,MASON)
    H.block(0,-1.71,10.445,33.19,3.453,1.136,IVORY,BRICK)
    for side in (-1,1):
        # Successive reveals carry the wider cornice above the brick shoulders.
        H.block(side*13.503,.074,10.985,6.289,1.083,.568,IVORY,BRICK)
        H.block(side*13.503,.538,11.025,6.292,.53,.113,SAND,CLAD)
        H.block(side*13.503,.642,11.138,6.297,.78,.166,'e4d4b6',CLAD)
        H.block(side*13.503,.718,11.304,6.307,1.061,.241,'dfccac',CLAD)
    # Paired fine ribbons on the frieze read as a continuous chain of ovals.
    for i in range(43):
        u = (i-21)*.761
        for s in (-1,1):
            p = [(u+.403*cos(t*pi/6),SOFFIT+.421+s*.166*sin(t*pi/6)) for t in range(7)]
            for a,b in zip(p,p[1:]):
                _stroke(H,3.064,a,b,.026,'b89f7b' if s>0 else 'f2e1bf',MASON)
    # Free-standing silver roof name, with three pairs of visible diagonal stays.
    roof = SOFFIT+1.501
    for k in (-1,0,1):
        x = 2.465*k
        H.block(x,2.805,roof,1.844,.336,.082,'787873',METAL)
        for s in (-1,1):
            u = x+s*.449
            H.beam((u,2.804,roof),(u,2.804,roof+1.104),.037,SLATE,5)
            H.beam((u,2.804,roof+.946),(u,2.124,roof+.019),.033,STEEL,5)
    relief_letters(H,'闻欣堂',0,2.881,roof+.846,1.545,2.465,'fffdf0','837f76',.115)


def _plinth(F,u,w):
    F.block(u,.036,-.36,w,.112,1.974,'caba9e',CLAD)
    F.block(u,.065,.074,w,.166,.241,'b5a58c',CLAD)
    F.block(u,.077,1.488,w,.176,.199,'d2c4a8',CLAD)
    F.block(u,.088,1.638,w,.193,.072,'af9f85',CLAD)
    n = max(1,round(w/1.03))
    for i in range(n):
        F.plate(u+(i+.5-n*.5)*w/n,.106,.362,w/n-.032,1.043,
                tone('d0c1a3',.984+.019*cos(i*3.02)),CLAD)


def _recess(F,x,seed,sign=False):
    # Two separate rows of glazing divided by a stone medallion.
    F.plate(x,.029,1.713,2.224,7.557,'a89376',CLAD)
    F.block(x,.047,4.584,2.069,.168,1.634,'d5c09e',CLAD)
    _panel(F,x,.139,4.62,1.97,1.55)
    for s in (-1,1):
        F.block(x+s*1.037,.084,1.694,.124,.181,7.589,'c4b297',CLAD)
    _sash(F,x,.047,1.812,1.895,2.687,seed,sign=sign)
    _sash(F,x,.047,6.294,1.895,2.841,seed+1,ajar=seed%5==0)


def _wings(H):
    for side,depth in ((-1,10.8),(1,14.4)):
        x = side*20.575
        if side<0:
            _wing_shell(H)
        else:
            H.block(x,-depth/2,-.77,7.97,depth,10.247,IVORY,BRICK)
        for h,o,dz,col in ((9.477,.061,.187,SAND),(9.664,.154,.085,SHADE),
                           (9.749,.279,.212,BONE),(9.961,.294,.071,'bdb6a7')):
            H.block(x,-depth/2,h,7.97+2*o,depth+2*o,dz,col,CLAD)
        front = H.at(x,0)
        outer = H.at(24.56*side,depth*.5,side*pi/2)
        rear = H.at(x,depth,pi)
        _plinth(front,0,7.97)
        _plinth(outer,0,depth)
        if side>0:
            _plinth(rear,0,7.97)
        for j in (-1,1):
            _recess(front,1.536*j,(j+1)*2+(1+side)//2,sign=side==1 and j==1)
        n = 4 if side==1 else 3
        for i in range(n):
            u = side*((i+.5)/n-.5)*depth
            _recess(outer,u,5+i+side)
        if side>0:
            _exit(rear,0)
        _sash(rear,0,.022,6.294,2.18,2.841,12+side)
        # Corner bracket, luminaire and exposed pipe, kept clear of pedestrians.
        a = side*(depth*.5-.44)
        outer.beam((a,.081,.155),(a,.081,9.58),.064,'9f9686',7)
        for h in (1.78,5.11,8.45):
            outer.beam((a,.081,h),(a,.081,h+.088),.082,'7b786d',7)
        u = -side*(depth*.5-.433)
        outer.block(u,.101,4.105,.294,.238,.814,'e6dac3',CLAD)
        outer.block(u,.218,4.294,.247,.142,.48,'f4e6bc',LIGHT)
        outer.beam((u,.026,5.288),(u,.456,5.288),.037,'bfbeb3',6)
        H.m.col(*outer.xyz(u,.456,5.139),.137,.149,'ede9d4',8,.084,METAL)
        H.m.col(*outer.xyz(u,.456,5.033),.069,.108,'35393b',8,.124,GLASS)


def _exit(F,x):
    # Side and rear egress on the earlier plan, not surveyed in the new photos.
    F.plate(x,.203,.171,2.28,3.01,'2d4556',GLASS)
    for s in (-1,1):
        F.plate(x+s*.562,.224,.295,.952,2.013,GLAZE[(s+4)%6],GLASS)
        F.block(x+s*1.149,.178,.144,.102,.291,3.104,FRAME,METAL)
        F.block(x+s*.116,.267,.912,.037,.072,.701,STEEL,METAL)
    F.block(x,.214,.183,.108,.127,3.077,FRAME,METAL)
    for h in (1.16,2.36,3.174):
        F.block(x,.216,h,2.305,.127,.067,FRAME,METAL)
    F.block(x,.563,3.513,3.307,1.334,.142,'cfc6b0',CLAD,cap='9e9687')


def _backstage(H):
    for s,begin in ((-1,10.8),(1,14.4)):
        F = H.at(s*16.59,0,s*pi/2)
        span = 60.74-begin
        mid = s*(begin+span*.5)
        F.block(mid,.05,-.418,span,.151,1.432,'bfb298',CLAD)
        for h in (5.933,10.204):
            F.block(mid,.105,h,span,.307,.142,BONE,CLAD)
        for i in range(9):
            x = s*(17.7+i*4.97)
            F.block(x+s*2.41,.097,.87,.407,.357,9.609,'e3d8bf',CLAD)
            F.grid(x,.057,6.62,2.062,2.797,3,2,GLAZE[(i+s)%6],FRAME,.062)
            if i in (0,4,7):
                _exit(F,x)
            elif i in (2,5,8):
                for j in range(6):
                    F.plate(x,.122,2.361+.102*j,1.107,.064,'82796a',METAL)
        for u in (15.14,40.22,59.84):
            F.beam((s*u,.186,.08),(s*u,.186,10.59),.091,'a49e90',7)
            for h in (1.34,4.54,7.74):
                F.beam((s*u,.186,h),(s*u,.186,h+.094),.118,'837d72',6)
    R = H.at(0,60.74,pi)
    R.block(0,.048,-.51,33.16,.135,1.475,'bfb298',CLAD)
    R.block(0,.088,9.96,33.16,.219,.189,BONE,CLAD)
    for i in range(-3,4):
        R.grid(i*4.505,.063,6.87,2.394,2.396,3,2,GLAZE[i%6],FRAME,.062)
        if i:
            R.grid(i*4.505,.063,1.619,2.394,1.77,3,2,GLAZE[(i+1)%6],FRAME,.062)
        else:
            _exit(R,0)


def auditorium(m):
    """Build the hall at its original slot and return solid building footprints."""
    from wenxin import _hall, _hall_plan, _hall_walks, _join_walk, _route, _hipped, LONGJI, REAR_LINK
    m.group('22 · 闻欣堂 / auditorium')
    H = _hall(m)
    _join_walk(m,H.plan(_hall_walks()))
    _route(H,'闻欣堂门前',3.4,[(x,-d) for x,d in ENTRY],start=LONGJI)
    _route(H,'闻欣堂西翼侧廊坡道',1.77,[(x,-d) for x,d in WEST[3:]])
    _route(H,'闻欣堂侧后便道',3.,[
        (-26.39,-CROSS),(-26.39,12.3),(MOUTH,12.3),(-18.155,12.3),(-18.155,62.42),
        (18.155,62.42),(18.155,15.9),(26.39,15.9),(26.39,-CROSS),
        (0.,-CROSS),(-26.39,-CROSS)])
    _route(H,'闻欣堂后门',3.7,[(0.,62.42)],end=REAR_LINK)
    _mass(H)
    _hipped(H)
    _wings(H)
    _backstage(H)
    _steps(H)
    _ramp(H)
    _portico(H)
    _cornice(H)
    return [H.plan(_hall_plan())]
