"""South red residences. Pair spacing and handedness from two different shots.

The doublets in the winter sweep (099746 ~15 s) frame a pair of much lower
connectors. The white vertical light slots move left/right/left/right in the
image. In the mural shot (173139 ~12.5 s) only the circular sign "53" is
legible. It is probably the third building from the west. Names 1..4 are the
old editing slots and do not represent the numbers on the actual buildings.
"""
from common import *
from landmarks import plain_roof

BLOCKS=((347.,-1),(418.,1),(504.,-1),(578.,1))
CLAY='ae5144'
WHITE='f4f1e8'
WELL='a34537'
BLUE='435265'
H=42.81
FLOORS=12

def entries():
    return [x+s*17.5 for x,s in BLOCKS]

def bay(F,pos,zz,floor,side=False):
    width=1.82 if side else 2.17
    c=F.m.rng.choice(['3c5061','44536a','516571','434e5c','394b60'])
    F.plate(pos,.034,zz,width,1.65,'53433e',CLAD)
    F.plate(pos,.065,zz+.082,width-.16,1.48,c,GLASS)
    F.plate(pos-.26,.076,zz+.082,.044,1.49,'909492',METAL)
    if floor in (0,1,2):
        F.block(pos,.067,zz-.05,width+.12,.18,.058,'ad998d',CLAD)
    if floor < 4 and F.m.rng.random()<.34:
        F.plate(pos+.52,.081,zz+.14,.52,1.31,'958984',TIMBER)

def lightwell(F,x,plaque):
    """North gable, recessed stair slit, small balcony placed before it."""
    for k in (-1,1):
        F.block(x+1.267*k,.102,-.37,.307,.31,H+.38,WHITE,CLAD)
    for i in range(1,FLOORS):
        F.pane(x,.08,1.08+i*3.53,2.19,2.04,'3a495e',2,False)
        F.block(x,.069,1.022+i*3.53,2.72,.22,.146,WHITE,CLAD)
    F.block(x,.969,3.03,6.44,2.15,1.12,WHITE,CLAD)
    F.grid(x,.104,.012,4.89,3.02,6,2,BLUE,'716b64',.064,True)
    F.block(x,1.67,2.975,10.96,3.53,.228,'d7d7cf',METAL,cap='ededdf')
    for d in (-1,1):
        F.block(x+4.98*d,2.8,-.46,.214,.26,3.48,'837a71',CLAD)
        F.block(x+d*.129,.312,.77,.048,.058,1.06,'d8d6cf',METAL)
        F.block(x+d*4.71,1.36,-.49,.26,2.76,3.51,'ae9b92',CLAD)
        for j in range(4):
            F.block(x+d*3.34,.44+j*.66,1.05,.035,.074,1.72,'cdcfc9',METAL)
        F.plate(x+d*3.49,.093,.07,2.01,2.83,'465663',GLASS)
    for j in range(3):
        d=(.9,2.23,2.69)[j];w=(1.92,.81,.42)[j]
        F.block(x,d,-1.,10.32,w,1.-.138*j,'c2bdb4',PATH)
    if plaque:
        # Located on the camera-left brick pier in the user-supplied telephoto shot.
        mid=x-6.56
        F.beam((mid,.018,8.1),(mid,.166,8.1),.87,'d1d1c9',36,CLAD)
        F.beam((mid,.165,8.1),(mid,.183,8.1),.802,'faf8f0',36,CLAD)
        F.type('53',mid,.20,8.10,.69,.59,'27778d')

def residence(m,j,X,s):
    m.group('34 · 研究生公寓 '+str(j+1))
    b=z(X,-474.)+.405
    # A short north-facing gable projects 23 m from the bar of rooms.
    foot=unary_union([rect(X-27.48,-495.2,X+27.48,-476.76),
                      rect(X+s*17.50-9.98,-477.,X+s*17.50+9.98,-452.55),
                      rect(X-s*15.64-4.16,-477.,X-s*15.64+4.16,-474.82)])
    plain_roof(m,foot,b,H,CLAY,'96877f',WHITE)
    x0=X+s*17.5
    F=Face(m,x0,-452.55,b,pi)
    lightwell(F,0,j==2)
    F.block(0,.091,H-1.34,20.09,.25,.75,'f6f4ed',CLAD)
    for d in (-1,1):
        F.plate(9.61*d,.063,-.82,.43,H+.8,'b2614e',BRICK)
    for i in range(FLOORS):
        zz=.89+i*3.53
        # Window rows on all exposed return faces, with narrow, broken white fins.
        A=Face(m,X,-476.76,b,pi)
        for k in range(10):
            q=s*(k*3.41-5.59)
            if not 11.15<q*s<20.27:bay(A,q,zz,i)
        A.plate(s*6.,.114,zz-.22,.48,2.4,WHITE,CLAD)
        A.plate(s*23.64,.114,zz-.22,.48,2.4,WHITE,CLAD)
        B=Face(m,X-s*15.64,-474.82,b,pi)
        for t in (-1,1):bay(B,t*1.847,zz,i)
        B.plate(0,.11,zz-.332,.41,2.44,WHITE,CLAD)
        C=Face(m,X+s*7.52,-464.65,b,-s*pi/2)
        for q in range(6):bay(C,(q-2.5)*3.53,zz,i,True)
        D=Face(m,X+s*27.48,-473.875,b,s*pi/2)
        for q in range(11):bay(D,(q-5)*3.4,zz,i,True)
        for q in (-3,0,3):D.plate((q+.49)*3.4,.1,zz-.3,.33,2.31,WHITE)
        E=Face(m,X,-495.2,b,0)
        for q in range(15):bay(E,(q-7)*3.5,zz,i,True)
        L=Face(m,X-s*27.48,-485.98,b,-s*pi/2)
        L.plate(0,.069,zz,2.32,1.58,BLUE,GLASS)
    for d in (-1,1):
        D.block(d*20.96,.038,-.94,.344,.14,H+.99,WHITE,CLAD)
        C.block(d*11.72,.04,-.69,.271,.13,H+.7,'b8614b',BRICK)
        B.block(d*4.,.09,-.43,.28,.22,H+.56,WHITE,CLAD)
        E.block(d*26.98,.066,-.83,.29,.184,H+.86,WHITE,CLAD)
        L.block(d*1.29,.16,-.84,.32,.34,H+.89,WHITE,CLAD)
    # Stairhead mass, rails, roof service and the broad, pale drip at each end.
    P=X-s*3.84
    m.box(P,-486.,b+H+.21,14.2,10.4,4.19,WELL,cap='baaea1')
    m.box(P,-486.,b+H+4.4,14.8,10.96,.232,'bd9d89',cap='d3c8be')
    for a in (0,pi):
        F=Face(m,P,-486.-5.2*cos(a),b,a)
        for q in (-4.39,0.,4.39):F.plate(q,.054,H+1.43,1.13,1.42,BLUE,GLASS)
    for i in range(6):
        m.box(x0+4.2,-461.-i*4.67,b+H+.206,1.78,2.09,.64,'a79186',cap='cabfb1')
    for y in (-457.64,-467.4):
        m.box(x0-1.57,y,b+H+.214,5.06,3.91,.74,'838585',cap='adb0ae')
        for i in range(5):
            m.box(x0-1.57,y-1.43+i*.67,b+H+.95,4.72,.23,.045,'777372',m=METAL)
    return foot

def link(m,x1,x2):
    cx=(x1+x2)/2
    w=x2-x1+1.26
    b=z(cx,-485.)+.25
    m.box(cx,-485.12,b-1.86,w,15.28,10.35,'954c40',m=BRICK)
    for i,a in enumerate((0.,pi)):
        F=Face(m,cx,-485.12+(-1 if not i else 1)*7.64,b,a)
        for j in range(3):
            u=(j-1)*w*.307
            F.grid(u,.1,.47,w*.249,2.65,max(3,round(w*.12)),2,BLUE,'84736e')
            F.grid(u,.08,4.67,w*.245,2.72,max(3,round(w*.12)),2,'425570')
            for d in (-1,1):F.block(u+d*w*.132,.26,-1.,.267,.51,9.61,WHITE,CLAD)
        for h in (3.58,7.787):
            F.block(0,.058,h,w,.63,.5,WHITE,CLAD)
    m.box(cx,-485.12,b+8.49,w,15.8,.32,WHITE,cap='968e84')
    return rect(x1,-492.76,x2,-477.48)

def add(m):
    out=[]
    for j,(x,s) in enumerate(BLOCKS):
        out.append(residence(m,j,x,s))
        if j%2:out.append(link(m,BLOCKS[j-1][0]+27.48,x-27.48))
    return out
