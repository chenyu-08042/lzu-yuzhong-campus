"""天贺两楼之间的人行庭院。OSM 346694253–257 定位，
2017 年 daniao 全景仅用于恢复历史构图。近年的铺装、灌木及雕塑状态待复核。
All dimensions are editable local metres, not a survey.
"""
from common import *

X,Y = 71.16,-12.55
ANGLE = .041
CS,SN = cos(ANGLE),sin(ANGLE)
DEPTH = 6.04
TILE_EDGE = 1.31
AREA = '天贺庭院'


def xy(u,v):
    # Slightly bow the side arms towards the two underpasses.
    v = v - .00318*u*u*max(0.,min(1.,(14.-abs(v))*.16))
    return (X+u*CS-v*SN,Y+u*SN+v*CS)


def reserved():
    return unary_union([rect(44.8,-40.5,94.1,38.),
                        rect(62.2,37.5,79.6,49.5),rect(66.0,-48.5,80.5,-38.)])


def approach(sign,side):
    # Four corner fillets leave grass in the spandrels of the cross.
    a = 2.05 if side==1 else 3.36
    h = 2.36
    ru = 16.25 if sign<0 else 14.75
    rv = 16.19 if side>0 else 17.96
    return [(sign*(a+ru*(1-cos(t))),side*(h+rv*(1-sin(t)))) for t in np.linspace(0,pi/2,30)]


def footprint():
    pieces=[rect(-25.1,-2.36,21.9,2.36),rect(-2.05,0,2.05,60.),rect(-3.36,-34.1,3.36,0)]
    for u in [-1,1]:
        for v in [-1,1]:
            curve=approach(u,v)
            pieces.append(Polygon([(0,0),(0,curve[0][1]),*curve,(curve[-1][0],0)]))
    return unary_union(pieces)


def paved(m):
    p=footprint()
    w=Polygon([xy(x,y) for x,y in p.exterior.coords])
    m.walk_mask=m.walk_mask.union(w)
    # Mortar courses are shaded in the material. Each panel below is true geometry, so its
    # checked pattern survives in an untextured CAD import as well as the browser.
    tint=('c47e73','d0bd8e','bf7b70','cec39a')
    rr=random.Random(1144)
    field=p.difference(Point(0,0).buffer(DEPTH,quad_segs=24))
    a,b,c,d=p.bounds
    for j in range(math.floor(b/TILE_EDGE),math.ceil(d/TILE_EDGE)):
        for i in range(math.floor(a/TILE_EDGE),math.ceil(c/TILE_EDGE)):
            block=field.intersection(rect(i*TILE_EDGE,j*TILE_EDGE,(i+1)*TILE_EDGE,(j+1)*TILE_EDGE))
            if block.is_empty or block.area<.002:continue
            for piece in pts(block):
                lay=Polygon([xy(x,y) for x,y in piece.exterior.coords])
                base=tint[(i+j)%2+2*((j+26)//8%2)]
                m.roof(lay,sl(.164),tone(base,rr.uniform(.939,1.045)),PATH)
    for sign in (-1,1):
        for side in (-1,1):
            arc=approach(sign,side)
            coords=[xy(*q) for q in arc]
            m.path(coords,.19,sl(.187),'dec6a4',PATH,.66)
            outer=[xy(x+sign*.385,y+side*.36) for x,y in arc]
            m.path(outer,.79,sl(.129),'745941',SOIL,.8)
            l=LineString(outer)
            for t in np.arange(.2,l.length,.65):
                q=l.interpolate(t)
                m.plants.append(['box',q.x,q.y,m.ground_z(q.x,q.y)-.04,.686,.99/.686,AREA])
            for i in (6,17,26):
                x,y=arc[i]
                x,y=xy(x+sign*1.61,y+side*1.62)
                m.plants.append(['juniper',x,y,m.ground_z(x,y)-.068,3.72+rr.random()*.68,.83,AREA])
        for v in np.arange(19.,57.4,.815):
            x,y=xy(sign*2.42,v)
            m.plants.append(['box',x,y,m.ground_z(x,y)-.031,.636,1.51,AREA])
        for v in (21.,31.6,42.4,51.5):
            x,y=xy(sign*10.07,v)
            m.plants.append(['spruce',x,y,m.ground_z(x,y)-.058,rr.uniform(5.06,7.56),1.,AREA])
        for i in range(5):
            x,y=xy(sign*(19.31+i*.12),-6.58+i*8.26)
            m.plants.append(['topiary',x,y,m.ground_z(x,y)-.035,1.83,.93,AREA])
    # Inner compass-shaped ring has four access gaps and planted curved crescents.
    b=z(X,Y)
    m.col(X,Y,b-.14,DEPTH+.071,.327,'c9c1ae',100,m=PATH)
    m.col(X,Y,b+.181,3.94,.016,'d9d2bf',80,m=PATH)
    for j in range(4):
        a0=ANGLE+j*pi/2
        r1=4.11;r2=5.983
        arc=np.linspace(a0+.153,a0+pi/2-.153,25)
        def ringpoints(r):
            return [(X+cos(q)*r,Y+sin(q)*r) for q in arc]
        m.extrude(Polygon(ringpoints(r2)+ringpoints(r1)[::-1]),b+.126,.117,'937559',SOIL)
        for r in [r1,r2]:
            m.path(ringpoints(r),.123,b+.273,'d6c9b6',CLAD)
        for k in (0,-1):
            m.path([ringpoints(r1)[k],ringpoints(r2)[k]],.105,b+.269,'d3c0ab',CLAD)
        for a in np.linspace(arc[0]+.052,arc[-1]-.052,12):
            for r,t,h,w in [(5.49,'box',.64,.86),(4.59,'barberry',.62,.89),
                            (5.05,'gold' if j%2 else 'pink',.59,.67)]:
                m.plants.append([t,X+cos(a)*r,Y+sin(a)*r,b+.202,h*rr.uniform(.93,1.04),w/h,AREA])


def monument(m):
    b=float(z(X,Y))+.193
    def p(u,v,h):
        return (X+u*CS-v*SN,Y+u*SN+v*CS,b+h)
    def slab(w,d,h,depth,c,mat=MASON,cap=None):
        m.box(X,Y,b+h,w,d,depth,c,ANGLE,mat,cap=cap)
    slab(2.62,3.78,-.13,.29,'bfbcb0',cap='e2ded2')
    slab(2.41,3.57,.158,.176,'d5d1c5',cap='f1efdc')
    slab(2.23,3.37,.332,.937,'d2d0c3',CLAD)
    slab(2.27,3.411,1.269,.082,'eceada',CLAD)
    slab(1.91,2.25,1.35,.123,'a19f91',CLAD)
    # A muted low-relief frieze, with no invented text.
    for k in range(15):
        x=(k-7)*.138
        for j in range(4):
            h=.46+j*.18
            u=.021+.045*sin(2.7*k-.87*j)
            v=.041+.063*cos(1.4*k+j)
            m.quad(p(x-.073,-1.687,h-.093),p(x+.068,-1.717-v,h-.088),
                   p(x+.067,-1.742-u,h+.092),p(x-.07,-1.703,h+.074),'e1dece',CLAD)
    # Segmented metal guard surrounding the pedestal.
    corners=[(-1.46,-2.02),(1.46,-2.02),(1.46,2.02),(-1.46,2.02)]
    for a,c in zip(corners,corners[1:]+corners[:1]):
        for height in [.162,.716,.837]:
            m.beam(p(*a,height),p(*c,height),.021,'626769',6,METAL)
        n=round(math.dist(a,c)/.136)
        for i in range(n):
            u,v=[x+(y-x)*i/n for x,y in zip(a,c)]
            m.col(*p(u,v,-.06 if i%5==0 else .14),.032 if i%5==0 else .013,.94 if i%5==0 else .7,'5f6361',5,m=METAL)
    # Fluted stainless steel shaft rising into a folded bronze-green, upswept wing.
    levels=[(1.47,.514),(1.83,.445),(6.48,.23),(8.77,.323),(9.46,.445),(9.82,.286)]
    bands=40
    def section(j,k):
        h,r=levels[j]
        a=k*2*pi/bands
        r*=.912+.112*cos(5*a)
        return p(r*cos(a),r*sin(a),h)
    for i in range(len(levels)-1):
        for k in range(bands):
            m.quad(section(i,k),section(i,k+1),section(i+1,k+1),section(i+1,k),
                   tone('c2c6c1',.9+.1*cos(.81*k)),METAL)
    for i in range(5):
        a=pi*.4*i
        m.beam(p(0,0,9.78),p(cos(a)*.571,sin(a)*.571,9.33),.048,'abb1ac',5,METAL,.122)
    ball(m,p(0,.02,9.97),(.241,.717,.307),'356965',METAL,18,10,ANGLE)
    sweep(m,[p(0,.03,10.02),p(0,-.45,10.39),p(0,-.83,10.46),p(0,-1.11,10.342)],
          [.176,.145,.133,.017],'386965',METAL,n=11)
    for side in (-1,1):
        # Lofting closed sections gives the wing a ridge, camber, and a distinct underside.
        profiles=[(0,9.85,.35,.33,.07),(.32,9.97,.58,.317,.04),(.74,10.067,.69,.271,-.044),
                  (1.22,10.124,.64,.223,-.049),(1.735,10.106,.5,.179,.047),
                  (2.152,10.208,.411,.146,.18),(2.458,10.482,.347,.123,.32),
                  (2.581,10.76,.174,.078,.417),(2.573,10.985,.024,.027,.452)]
        v=[];f=[]
        for k,(x,h,d,t,dy) in enumerate(profiles):
            for i in range(12):
                a=i*pi/6
                v.append(p(side*x,dy+cos(a)*d,h+sin(a)*t+.095*cos(2*a)))
                if k:
                    j=(k-1)*12+i;q=(k-1)*12+(i+1)%12
                    f.extend(((j,q,q+12),(j,q+12,j+12)))
        tip=len(v)-12
        f.extend((tip,tip+k,tip+k+1) for k in range(1,11))
        if side<0:f=[(i,k,j) for i,j,k in f]
        m.surface(v,f,'376965',METAL)
        for k in range(4):
            x=side*(2.35+.13*k)
            sweep(m,[p(side*.12,-.36+k*.13,9.82),p(side*1.46,-.32+k*.137,9.976-.082*k),
                     p(x*.929,-.17+k*.099,10.136-.083*k),p(x,.17+k*.083,10.69-.064*k)],
                  [.051,.096,.095,.014],tone('3e7773',1.06-.064*k),METAL,n=7)


def add(m):
    m.group('49 · 天贺庭院 / 棋盘铺地与四瓣花池')
    paved(m)
    m.group('49a · 天贺庭院 / 展翅雕塑与花岗岩台座')
    monument(m)
