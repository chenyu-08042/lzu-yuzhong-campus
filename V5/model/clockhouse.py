"""Roof and podium details from the supplied oblique and frontal aerial shots."""
from common import *

def lantern(m,b):
    # Looking east across the atrium the roof is a half-cone with a straight ridge
    # behind it. The surrounding red metal roof continues down both long sides.
    x0,y0=338.,-111.
    def point(a,r,h):return x0+r*cos(a),y0+r*sin(a),b+h
    def metal(a,k):
        return point(a,31.44-10.82*k,18.72+1.76*k)
    def glass(a,k):
        return point(a,17.27*(1-k)+.072,20.52+6.1*k)
    def wrap(a):
        return (pi*.5+pi*a)
    def roof(u,v,z):return x0+u,y0+v,b+z
    c='b93e43';rib='d46262';frame='a2b8b8';rim='a35253'
    R=random.Random(1337)
    colors=['366577','467987','4d7584','467382','3a697e']
    def pane(p,q,r,s):
        m.quad(p,q,r,s,R.choice(colors),GLASS)
        m.beam(p,q,.051,frame,4,METAL)
    for j in range(96):
        a,d=wrap(j/96.),wrap((j+1)/96.)
        m.quad(metal(a,0),metal(d,0),metal(d,1),metal(a,1),c,TILE)
        m.beam(metal(a,0),metal(a,1),.043,rib,4,METAL)
        m.quad(metal(a,1),metal(d,1),point(d,20.62,18.42),point(a,20.62,18.42),rim,METAL)
        m.quad(metal(a,0),point(a,31.44,18.24),point(d,31.44,18.24),metal(d,0),rim,METAL)
        m.beam(metal(a,0),metal(d,0),.109,rim,4,METAL)
        m.beam(metal(a,1),metal(d,1),.101,'c9cdca',4,METAL)
    for j in range(32):
        a,d=wrap(j/32.),wrap((j+1)/32.)
        m.quad(point(a,17.34,18.44),point(d,17.34,18.44),glass(d,0),glass(a,0),'2c4655',GLASS)
        m.beam(point(a,17.34,18.44),glass(a,0),.067,'6d7778',5,METAL)
        m.beam(glass(a,0),glass(a,1),.073,frame,5,METAL)
        for i in range(5):
            t,u=i/5,(i+1)/5
            pane(glass(a,t),glass(d,t),glass(d,u),glass(a,u))
    for sign in [-1,1]:
        a=pi*.5 if sign==1 else pi*1.5
        def extend(p,dist):return p[0]+dist,p[1],p[2]
        m.quad(metal(a,0),extend(metal(a,0),28.),extend(metal(a,1),28.),metal(a,1),c,TILE)
        m.quad(metal(a,0),extend(metal(a,0),28.),roof(28.,sign*31.44,18.1),roof(0,sign*31.44,18.1),rim,METAL)
        m.quad(metal(a,1),extend(metal(a,1),28.),roof(28.,sign*20.62,15.1),roof(0,sign*20.62,18.43),rim,METAL)
        for t in np.arange(.38,28.,.77):m.beam(extend(metal(a,0),t),extend(metal(a,1),t),.039,rib,4,METAL)
        for j in range(9):
            l,r=14.4*j/9,14.4*(j+1)/9
            m.quad(roof(l,sign*17.34,18.49),roof(r,sign*17.34,18.49),extend(glass(a,0),r),extend(glass(a,0),l),'344856',GLASS)
            for i in range(5):
                u,v=i/5,(i+1)/5
                pane(extend(glass(a,u),l),extend(glass(a,u),r),extend(glass(a,v),r),extend(glass(a,v),l))
            m.beam(extend(glass(a,0),l),extend(glass(a,1),l),.056,frame,4,METAL)
            m.beam(roof(l,sign*17.34,18.49),extend(glass(a,0),l),.049,'8a9e9f',4,METAL)
        # Behind the rectangular pane bank a brick-red pitched ridge meets the clock base.
        def back(u,v):return roof(u,sign*(17.342-v*17.342),20.51+6.11*v)
        for l,r in [(14.4,19.),(19.,26.),(26.,39.)]:
            for u,v in [(0.,.22),(.22,.68),(.68,1.)]:
                if l==19 and u==.22:
                    m.quad(back(l,u),back(r,u),back(r,v),back(l,v),'314354',GLASS)
                    for a0,a1 in [(back(l,u),back(r,u)),(back(l,v),back(r,v)),
                                  (back(l,u),back(l,v)),(back(r,u),back(r,v))]:
                        m.beam(a0,a1,.242,'edf1ea',4,CLAD)
                else:m.quad(back(l,u),back(r,u),back(r,v),back(l,v),c,TILE)
            for q in np.arange(l+.28,r,.59):
                for u,v in ([(0,.22),(.68,1)] if l==19 else [(0,1)]):
                    m.beam(back(q,u),back(q,v),.038,rib,4,METAL)
        m.quad(back(14.4,0),back(39,0),roof(39,sign*17.342,12.),roof(14.4,sign*17.342,13.2),rim,CLAD)
        m.box(351.62,y0+sign*25.6,b+13.6,27.59,10.8,5.05,'d7d1c3')
        for i in range(6):
            x=345.6+1.5*i
            m.box(x,y0+sign*18.77,b+18.67,1.25,1.27,1.94,'ceccc1',cap='d6d9da')
            for j in range(6):m.box(x,y0+sign*19.43,b+19.18+.153*j,.84,.061,.077,'697c7f',m=METAL)
    m.beam((338.,y0,b+26.62),(377.2,y0,b+26.62),.132,'879698',8,METAL)

def hongyuan(m,b):
    # White colonnade, two deep trabeated blocks flanking a triangular portico.
    F=Face(m,552.,-207.,b,pi)
    pier='ebeae2';warm='cfcec4'
    F.grid(0,-17.91,.55,25.2,20.64,18,6,'375069','a6b2b6',.085)
    # Preserve a through view above the colonnade. The rear classroom
    # fenestration and the sky between joists are visible through this strip.
    F.block(0,-8.85,20.06,90.66,17.74,.845,'d6d2c5',CLAD,cap='dbd9cf')
    F.block(0,-16.55,20.98,90.28,.73,.285,'8c3939',TILE)
    F.block(0,-4.27,20.91,90.66,.41,.43,'f2eee3',CLAD)
    for side in (-1,1):
        for u in np.linspace(14.28,41.08,8):
            F.block(side*u,-9.41,16.93,.33,16.76,.43,'d4d3cb',CLAD)
        # Open lattice spines run back from the outside cores to each wing.
        for u in (42.52,48.03):
            F.block(side*u,-26.41,21.55,.38,51.77,.47,'e5dfd3',CLAD)
            F.block(side*u,-26.41,21.91,.49,51.77,.109,'9d4139',TILE)
        for v in np.arange(-52.1,-1.7,3.35):
            F.block(45.27*side,v,21.62,5.86,.31,.26,'dddbd1',CLAD)
            if -43.<=v<-19.:
                for u in (42.73,47.88):
                    F.block(side*u,v,-2.17,.46,.49,23.93,'dedbd3',CLAD)
        for k in range(4):
            u=side*(20.68+k*6.5)
            F.block(u,-1.42,20.89,2.34,1.51,.22,'afaba2',METAL)
            F.block(u,-1.42,21.11,2.51,1.69,.095,'c9c6be',METAL)
    F.block(0,-7.83,-1.58,91.42,18.21,1.57,'c5c0b6',PATH,cap='dedbd4')
    F.block(0,-.1,15.27,25.22,3.52,4.2,pier,CLAD)
    for s in (-1,1):
        # Eight full-height piers each side plus a continuous shallow transom.
        for k in range(8):
            x=s*(14.28+k*26.8/7.)
            F.block(x,-.86,-1.39,1.16,1.41,18.58,pier,CLAD)
            F.block(x,-.76,17.13,.66,1.17,2.97,pier,CLAD)
            F.block(x,-.8,-.02,1.5,1.75,.27,warm,CLAD)
        for x0 in [4.11,11.35]:
            x=x0*s
            F.block(x,.695,-.16,1.73,2.07,16.93,'ededeb',CLAD)
            F.block(x,.68,15.18,2.21,2.33,.45,'e2e0dc',CLAD)
        for u,h,w,c in [(16.91,.39,1.54,pier),(19.91,.52,2.27,pier),(20.41,.51,2.57,'a94438'),
                         (20.96,.33,2.33,'873a31'),(21.29,.28,2.71,'ae4237')]:
            F.block(s*27.67,-.84,u,30.43,w,h,c,CLAD)
        # The projecting service cores have tall T-shaped dark windows.
        F.block(45.31*s,-7.7,-1.74,6.64,16.49,23.47,'e2e1dc',CLAD)
        F.grid(45.31*s,.57,.04,3.63,3.17,4,2,'435364','879697',.073)
        F.plate(45.31*s,.59,5.01,.56,11.75,'445567',GLASS)
        F.grid(45.31*s,.59,16.67,3.85,3.28,6,3,'435564')
        F.block(45.31*s,-7.63,20.97,7.16,16.89,.33,'a64b41',TILE)
        for i in range(3):
            F.block(45.24*s,1.01+i*.44,-.76,5.04,.46,.8-i*.167,'cdc8bd',PATH)
        # Flank lawns sit one course above the sidewalk.
        F.block(s*18.72,3.28,-.92,9.3,4.54,.68,'bdbcaf',CLAD,cap='9a7951')
        for j in range(8):
            x,y,_=F.xyz(s*(14.81+j*1.14),3.16,0)
            m.plants.append(['barberry',x,y,b-.271,.773,2.21,'教学前庭 · 宏远楼'])
    for i in range(5):
        F.block(0,3.69-i*.52,-1.38,24.31,.544,.848+.128*i,'cbcbc1',PATH,cap='dfdfd7')
    F.block(0,1.38,-.478,24.31,.58,.47,'d8d6cf',PATH)
    F.type('宏远楼',0,1.729,17.24,1.72,4.71,'464547')
    # Triangular recessed glazing inside three stepped reveals.
    for width,z0,rise,d,c in [(13.24,19.12,6.86,1.48,pier),(11.79,19.34,5.94,1.67,warm),(10.41,19.38,4.92,1.76,'354e60')]:
        m.surface([F.xyz(-width,d,z0),F.xyz(width,d,z0),F.xyz(0,d,z0+rise)],[(0,1,2)],c,GLASS if width==10.41 else CLAD)
    for s in (-1,1):
        m.quad(F.xyz(0,2.2,26.02),F.xyz(s*13.58,2.2,19.89),F.xyz(s*13.58,-45.8,19.89),F.xyz(0,-45.8,26.02),'bb4f45',TILE)
        for w,x0,y0,t in [(13.64,19.79,26.02,.38),(12.49,19.37,25.12,.22),(10.43,19.33,24.36,.18)]:
            F.beam((s*w,1.98,x0),(0,1.98,y0),t,'ebeae5',4,CLAD)
        for j in range(1,9):
            u=1.14*j
            F.block(s*u,1.799,19.431,.067,.059,4.83*(1-u/10.39),'788892',METAL)
        F.beam((s*13.58,2.21,19.96),(0,2.21,26.1),.23,'a93834',4,METAL)
        F.beam((s*13.56,2.17,20.0),(s*13.56,-45.8,20.0),.17,'8f3e39',4,METAL)
        for v in np.arange(-45.,1.9,.63):
            F.beam((s*13.59,v,19.93),(0,v,26.06),.035,'da7465',4,METAL)
        # Open, full-height return jambs stand either side of the entrance.
        F.block(s*12.62,.72,-.16,.84,2.32,20.31,'deded6',CLAD)
        F.block(s*19.27,6.82,-1.74,12.1,3.07,1.11,'b9b7b0',CLAD,cap='988478')
        for u in [13.24,25.21]:F.block(s*u,6.82,-1.38,.31,3.41,.93,'d1cec6',CLAD)
        F.block(s*19.27,8.44,-1.47,12.46,.29,.93,'d5d1c9',CLAD)
        for j in range(10):
            x,y,_=F.xyz(s*(13.98+1.18*j),6.94,0)
            m.plants.append(['box',x,y,b-.681,.878,1.87,'教学前庭 · 宏远楼'])
    F.block(0,1.873,19.18,22.68,.64,.28,'dddcd8',CLAD)

def front_wing(m,b,side):
    # The narrow red roof terminates on a white triangular gable,
    # particularly clear in DY-768079/02 beside the western road.
    from landmarks import plain_roof
    cx=552.+side*80.5;cy=-227.5
    W,L=67.,18.
    p=rect(cx-W/2,cy-L/2,cx+W/2,cy+L/2)
    base=b+21.43
    plain_roof(m,p,b,20.91,'e8e8e1','cbc2b1','e5e6e2')
    for s in (-1,1):
        F=Face(m,cx,cy+L*.5*s,b,pi if s>0 else 0)
        for j in range(4):
            d=1.11+j*4.916
            n=23 if j else 13
            for k in range(n):
                u=(k-(n-1)/2)*(W-6.62)/(n-1)
                h=2.69 if j else 2.13
                F.pane(u,.079,d,1.44 if j else 2.16,h,'4d6072' if (j+k)%3 else '36475a',
                       2,True,False,1)
            if j:F.block(0,.067,d+3.06,64.15,.21,.111,'dadbd3',CLAD)
        for i in range(22):
            x=2.714*(i-10.5)
            F.block(x,.076,5.59,.21,.253,14.31,'e4e5e2',CLAD)
        for u in (-31.49,31.49):
            F.beam((u,.298,-.9),(u,.298,21.47),.071,'c6cac4',7,METAL)
        F.block(0,.09,-2.53,W+.19,.25,2.772,'999996',CLAD)
        F.block(0,.28,20.86,W+.86,.67,.482,'f2eee7',CLAD)
        F.block(0,.56,21.31,W+1.46,.61,.254,'963634',METAL)
        end=Face(m,cx+s*W/2,cy,b,s*pi/2)
        # A panelled gable goes right out to the drip.
        for yy in (.01,.18):
            m.surface([end.xyz(-9.58,yy,21.27),end.xyz(9.58,yy,21.27),end.xyz(0,yy,25.77)],
                      [(0,1,2)],'eceae1',CLAD)
        for j in range(4):
            for u in (-3.12,0.,3.12):
                end.grid(u,.086,j*4.914+1.36,1.447,2.61,2,2,'465768','818b92',.065)
        for i in (-1,1):
            end.beam((9.53*i,.185,21.36),(0,.185,25.73),.22,'edece4',4,CLAD)
            end.beam((9.63*i,.706,21.47),(0,.706,25.87),.19,'993636',4,METAL)
        def roof(x,t):return cx+x,cy+s*(1-t)*9.71,base+t*4.405
        w=W/2+.682
        m.quad(roof(-w,0),roof(w,0),roof(w,1),roof(-w,1),'b4413e',TILE)
        for xx in np.arange(-w+.32,w,.617):
            m.beam(roof(xx,0),roof(xx,1),.041,'d56d63',4,METAL)
    m.beam((cx-34.25,cy,base+4.41),(cx+34.25,cy,base+4.41),.18,'9a3c39',7,METAL)
    return p
