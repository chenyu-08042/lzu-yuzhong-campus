"""Two entrance gardens and northeast single-storey service court.

Local measurements from the road-facing winter aerial, 099746, at 25.067 s,
and the 173139 macro view. Beds follow the visible paths, not a symmetric copy
of the central parterre. The lettering on the small red banner is not legible.
"""
from common import *

def walks():
    from streets import smooth
    return [
        ('东门北园弯径',1.9,smooth([(541,-18),(544.17,-30),(548.82,-39.8),
              (558.9,-47.2),(569.45,-45.24),(580.8,-50.3),(588.52,-58.8),
              (599.6,-60.3),(611.25,-60.4),(627.4,-55.81)],9.5)),
        ('北园林下路',1.54,smooth([(561,-73),(560.14,-62),(562.8,-52.4),(573.76,-46.88)],6.)),
        ('宏远楼北小径',2.78,smooth([(573,-138),(573,-154.3),(570.6,-167.9),(567.21,-179.5),(567.24,-190)],7.3)),
        ('东门南园弯径',1.94,smooth([(626.6,-144.54),(611.46,-149.13),(602.38,-157),
              (591.42,-163.73),(581.7,-165.2),(571.24,-165.2),(557.8,-163.14),(547.83,-158.16),
              (537.7,-152),(528.7,-156.9),(524.1,-166.5),(522.08,-178.1),(520.,-186.7)],9.5)),
        ('东门北院通道',4.64,smooth([(631.,-31.),(648.4,-30.5),(663.22,-23.7),
              (670.5,-15.1),(670.8,.49),(671.1,11.7)],6.5)),
        ('东门北院前场',12.83,[(670.9,-13.4),(670.9,10.47)])]

def service_court(m):
    # In the axial frame (1140,504)-(1250,506) lands at x=665, y=-10 to 11.
    # The old east-west OSM polygon had been populated with a 4-storey block.
    from outskirts_street import car
    from landmarks import panes,plain_roof
    m.group('32 · 校园配套 · 4907')
    obs=[]
    for bounds,h,n,door in [
        ((652.40,-9.55,664.28,10.85),4.12,7,-3.21),
        ((653.20,11.16,688.50,21.41),4.56,10,2.4),
        ((680.01,-5.42,690.16,10.68),3.83,4,1.1),
        ((677.87,-34.42,682.03,-28.42),3.01,2,0.)]:
        x0,y0,x1,y1=bounds
        pg=rect(*bounds);obs.append(pg)
        x,y=.5*(x0+x1),.5*(y0+y1)
        b=float(z(x,y))+.14
        plain_roof(m,pg,b,h,'dddcd3','a5a397','dfded3',2.02)
        if n==10:f=Face(m,x,y0,b,0);L=x1-x0
        else:f=Face(m,x1 if n==7 else x0,y,b,pi*.5 if n==7 else -pi*.5);L=y1-y0
        f.block(0.,.138,h-.26,L+.39,.49,.183,'b0b4b1',METAL)
        f.block(0.,.05,-.35,L,.16,.66,'959592',CLAD)
        pitch=(L-.43)/n
        for k in range(n):
            u=pitch*(k-(n-1)*.5)
            if abs(u-door)<pitch*.55:
                f.grid(u,.156,.06,1.76,2.58,2,2,'485667','abb6b0',.071)
                f.block(u,.46,2.79,pitch+.32,1.56,.165,'e2e5d9',METAL)
                f.block(u,.51,-.28,2.33,1.09,.36,'a4a9a5',CLAD)
            elif n==10 and k>5:
                f.block(u,.019,.03,pitch-.27,.17,3.56,'818886',METAL)
                for j in range(13):f.block(u,.116,.24+j*.25,pitch-.28,.06,.065,'a1a59c',METAL)
            else:f.pane(u,.099,.92,pitch*.665,1.75,'4c6165',2,True,False,2)
        if n>3:
            for u in [-.34,.25]:
                f.block(u*L,-4.41,h+.18,.83,.83,.77,'c6ccc4',METAL)
                f.block(u*L,-4.41,h+.95,.935,.935,.093,'909597',METAL)
    class Parking:
        # Reuse the same wheel geometry and local ground samples as the offsite cars.
        def keep(self,f,u,d,w,l):obs.append(Polygon([f.xyz(u+s*w/2,d+t*l/2)[:2] for s,t in [(-1,-1),(-1,1),(1,1),(1,-1)]]))
        def ground(self,x,y):return float(z(x,y))+.007
    lot=Parking();lot.m=m
    for x,y,ang,c,van in [(674,-4.71,.12,'d1d5d3',True),(673.87,-8.35,.104,'486077',False),
                           (673.23,-11.87,.061,'939696',False),(659.06,-15.35,-.08,'883638',False)]:
        car(lot,x,y,ang,c,van,walk=x>670)
    return obs

def outcrop(m,x,y):
    r=random.Random(284)
    def ledge(u,v,rx,ry,h,a):
        n=11; V=[];fs=[]
        b=float(m.ground_z(x+u,y+v))
        fac=[r.uniform(.85,1.09) for _ in range(n)]
        for j,(f,s,off) in enumerate([(-.37,.94,0),(.34,1.07,.07),(.77,.89,-.03),(.965,.64,.04)]):
            for k in range(n):
                q=pi*2*k/n+off
                ax=s*rx*fac[k]*cos(q)
                ay=s*ry*fac[k]*sin(q)
                V.append((x+u+ax*cos(a)-ay*sin(a)+.34*f,y+v+ax*sin(a)+ay*cos(a),
                          b+f*h+ax*.12+r.uniform(-.135,.128)))
                if j:
                    l=(j-1)*n+k;t=(j-1)*n+(k+1)%n
                    fs.extend([(l,t,t+n),(l,t+n,l+n)])
        for i in range(1,n-1):fs.append((3*n,3*n+i,3*n+i+1))
        m.surface(V,fs,'9b9a8a',ROCK)
        for k in range(-len(fs),0):m.c[k]=tone(r.choice(['8f8f83','999589','afb0a5']),r.uniform(.88,1.121))
    ledge(0,0,2.14,1.92,2.57,-.57);ledge(-1.76,1.24,1.48,1.2,1.86,-.22)
    ledge(-.57,-1.13,1.78,1.05,.96,.51);ledge(1.22,.22,1.37,1.23,1.86,-.52)

def banner(m):
    # A continuous folded, scalloped red panel. Avoid making up slogans
    # that cannot be read on either supplied frame.
    x,y=621.23,-154.13
    f=Face(m,x,y,m.ground_z(x,y),-.69)
    f.block(0,0,-.61,9.52,.92,.73,'9a9283',CLAD,cap='cec7b6')
    for j in range(36):
        a,b=(j-18)*.254,(j-17)*.254
        def p(u,s,h):
            high=1.64+.23*cos(1.57*u)+.32*cos(.66*u)
            return f.xyz(u,.11*sin(u*1.38)+.14*s,.1+h*high)
        for k in (-1,1):
            m.quad(p(a,k,0),p(a,k,1),p(b,k,1),p(b,k,0),'aa2428',METAL)
            m.beam(p(a,k,1),p(b,k,1),.029,'e8b465',5,METAL)
            m.beam(p(a,k,.173),p(b,k,.173),.019,'c89147',5,METAL)
        m.quad(p(a,-1,1),p(a,1,1),p(b,1,1),p(b,-1,1),'af2523',METAL)
        if j in (0,35):
            u=a if j==0 else b
            m.quad(p(u,-1,0),p(u,-1,1),p(u,1,1),p(u,1,0),'8f252a',METAL)
def garden(m,plant,group,rand):
    m.group('46a · 门内南北园 / 假山与曲径')
    outcrop(m,608.83,-169.64)
    banner(m)
    def clump(x,y,q,sy,n):
        for j in range(n):
            u,v=x+rand(-q,q),y+rand(-sy,sy)
            plant('spruce' if j%4==0 else 'juniper',u,v,rand(4.65,7.57),rand(1.42,1.89),'门内松丛')
    for x,y,h in [(551.6,-53.1,13.94),(615.3,-52.0,14.35),(516.4,-29.5,12.58),(589.8,-40.5,10.5),
                  (612.1,-51.5,10.61),(560.1,-34.1,9.8),(607.54,-52.14,6.3),(548.3,-54.76,10.58)]:
        plant('spruce',x,y,h,rand(1.46,1.8),'北园孤植')
        group(x,y,3.4,2.44,1.02,7,'box','北园矮篱')
    for x,y,q,v,n in [(575,-34.88,4.97,3.,7),(530,-173.81,4.49,3.59,7),(589,-174.88,6.64,2.84,9),
                     (612.94,-179.45,7.95,2.81,13),(539.21,-172.82,2.21,3.03,4),(648,-46.9,4.17,5.,6)]:
        clump(x,y,q,v,n)
    for j in range(7):
        for k in range(4):
            x=475.+j*13.46+rand(-3.7,4.25);y=-148.1-k*8.56+rand(-2.,2.)
            if abs(x-552)<8.5 and y<-158:continue
            plant('ginkgo' if j%3==0 else 'maple' if k%2==0 else 'locust',
                  x,y,rand(6.9,11.95),rand(.83,1.6),'宏远北园')
    for j in range(8):
        for k in range(4):
            x=574.9+j*6.88+rand(-2.,2.);y=-150.1-k*8.62+rand(-2.,2.)
            if 614<x<626 and y>-159.3 or 604<x<612 and -174.<y<-166.:continue
            plant('blossom' if j%2==1 else 'locust' if k%2==0 else 'ginkgo',
                  x,y,rand(5.25,10.41),rand(.83,1.13),'群雕南园')
    for x,y in [(586,-172),(612,-164),(605,-174),(588,-157),(621,-146.54),(619,-164),(610,-158.41),
                 (590,-32.74),(571,-33.01),(599,-32.4),(557,-39.7),(553,-63.4),(535,-29.06),
                 (648.,-47.),(656,-42.),(665,-51.),(650,-4.47),(645.,6.),(643,-160.6),(670,-162.1)]:
        group(x,y,2.83,2.17,1.12,7,'box' if y>-110. else 'barberry','曲径矮篱')
        plant('blossom',x+1.27,y,rand(3.7,5.27),1.31,'曲径小乔木')
    # Separation between low teacher flats. Winter shows one unbroken dark
    # band of conifers at their east ends, mixed poplars along the road.
    for y in np.arange(-9.41,70.,4.33):
        if 12.<y<21. or 39.<y<46.:continue
        plant('spruce',529.,y,rand(6.45,10.26),rand(1.18,1.69),'教工区东列')
    for x0 in (447.5,482.42,506.64):
        for y in [-11.3,8.86,40.01,66.42]:
            for i in range(4):
                plant('locust' if i%3 else 'ginkgo',x0+i*6.24,y+rand(-1.33,1.29),
                      rand(7.89,12.83),rand(.95,1.35),'教工区庭荫')
    for x in [493.,515.,535.,566.7,585.,604.,623.]:
        y=-180.42
        b=float(m.ground_z(x,y))
        m.col(x,y,b-.32,.082,5.96,'6f7c78',8,.057,METAL)
        m.beam((x,y,b+5.34),(x-.57,y-.13,b+5.87),.068,'778480',6,METAL)
        m.beam((x-.57,y-.13,b+5.87),(x-1.23,y-.32,b+5.98),.074,'8a9490',6,METAL)
        m.box(x-1.18,y-.32,b+5.88,.65,.27,.071,'f6edc7',.17,LIGHT)
        m.box(x-1.18,y-.32,b+5.94,.72,.31,.105,'7d8481',.17,METAL)
