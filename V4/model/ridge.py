"""Cuiying Shan. Preserve the Copernicus skyline, model the smaller erosion and planting bands."""
from common import *
from ground import GRADE_X,GRADE_Y
import streets

def smooth(x):
    t=np.clip(x,0.,1.)
    return t*t*(3.-2.*t)

def grids():
    # Keep lane profile changes on triangle edges. Extra resolution only on the facing slopes.
    xs=np.unique(np.r_[np.arange(-4560,-1850,65.),np.arange(-1850,-1370,21.),
        np.arange(-1370,-768,4.3),np.arange(-768,-467,11.),np.arange(-467,815,17.5),
        np.arange(815,1881,34.),np.arange(1881,4500,85.),GRADE_X,[-470.,755.]])
    ys=np.unique(np.r_[np.arange(-4480,-1412,84.),np.arange(-1412,-710,28.),
        np.arange(-710,745,4.95),np.arange(745,1597,27.),np.arange(1597,4500,74.),
        GRADE_Y,[-510.,440.]])
    return xs,ys

class GroundSurface:
    def __init__(self,x,y,h): self.x,self.y,self.h=x,y,h
    def __call__(self,x,y):
        u,v=self.x,self.y
        i=np.maximum(0,np.minimum(np.searchsorted(u,x)-1,len(u)-2))
        j=np.maximum(0,np.minimum(np.searchsorted(v,y)-1,len(v)-2))
        a=(x-u[i])/(u[i+1]-u[i]); b=(y-v[j])/(v[j+1]-v[j])
        A,B=self.h[j,i],self.h[j,i+1]; C,D=self.h[j+1,i+1],self.h[j+1,i]
        z=A+(D-A)*b+(B-A)*a+(C-D-B+A)*np.minimum(a,b)
        return float(z) if np.ndim(z)==0 else z

def terrain(m):
    m.group('00 · 萃英山与榆中盆地 / Copernicus')
    xs,ys=grids()
    X,Y=np.meshgrid(xs,ys)
    R=np.random.default_rng(417)
    Z=topo(X,Y)-.054
    H,W=X.shape
    # Rills branch into larger gullies. Lower the high frequencies along terraces and around road cuts.
    west=smooth((-735-X)/120)*smooth((X+1550)/240)*smooth((860-np.abs(Y+20))/230)
    slope=np.hypot(*np.gradient(Z,ys,xs))
    edge=blendmask(X,Y)
    erosion=smooth((slope-.051)/.39)
    t=Y+.22*(X+950)+19*np.sin((X-Y)/68)+8*np.sin(.022*X+.036*Y)+4.3*np.sin(.083*Y-.011*X)
    rib=(np.abs(np.sin(t/39))**.53-.76)*21+(np.abs(np.cos(t/13-.014*X))**.62-.74)*8.1
    cuts=(np.abs(np.sin(t/6.1+.025*X))-.64)*2.4
    rough=west*(.23+.77*erosion)*(rib+cuts)
    rough+=smooth((Z-31)/39)*edge*(.7*np.sin(.11*Y-.005*X)+.45*R.standard_normal(X.shape)+
                    (1-west)*2.5*np.sin(.013*Y+.021*X))
    lanes=unary_union([LineString(s['points']).buffer(20.+s['width']/2,quad_segs=3)
                       for s in m.street_controls if any(x<-440 or x>722 or y<-473 or y>407 for x,y in s['points'])])
    shapely.prepare(lanes)
    disturbed=shapely.contains_xy(lanes,X,Y)
    Z+=rough*(~disturbed)
    Z-=(.084+.25*np.sqrt(edge))*disturbed*(edge>0)
    Z-=.18*np.exp(-((X+570)/33.)**2-((Y-197)/34.)**2)*disturbed
    # Subtle benching of the hillside catches snow and alternating light in grazing sun.
    bench=smooth((Z-57)/32.)*smooth((232-Z)/56)*west
    Z+=.49*bench*np.sin(Z*.92+np.sin(Y/29.)*.6)
    m.ground_z=GroundSurface(xs,ys,Z)
    np.savez(WORK/'surface.npz',xs=xs,ys=ys,z=Z)
    V=np.stack([X,Y,Z],-1).reshape(-1,3)
    p=np.arange(H*W).reshape(H,W)[:-1,:-1].ravel()
    F=np.vstack((np.c_[p,p+1,p+W+1],np.c_[p+W+1,p+W,p]))
    x,y,h=V[F].mean(1).T
    def avg(a): return a.ravel()[F].mean(1)
    w=avg(west)
    steep=avg(np.hypot(*np.gradient(Z,ys,xs)))
    strength=avg(erosion)
    # Composite masks for exposed loess, scrub, rows and mesa grassland.
    variation=(np.cos(x/53.+y/23.)+np.sin(y/31.-x/82)+.5*np.sin(x/16.+y/8.))/2
    patches=np.sin(.037*y+.01*x)+.7*np.sin(.019*x-.012*y)+.32*np.sin(.13*y-.032*x)
    vegetation=smooth(.72+.38*patches-.63*(steep-.36)+.21*np.cos(h*1.12)+.16*variation)
    green=np.stack([84+8*variation,103+10*variation,59+7*variation],1)
    pale=np.stack([180+14*variation,148+13*variation,106+14*variation],1)
    grass=np.stack([163+17*variation,151+8*variation,96+11*variation],1)
    distant=grass*(1-strength[:,None])+pale*strength[:,None]
    distant+=(green-distant)*(vegetation*(.38+.60*w))[:,None]
    distant*=np.clip(1+avg(rough)*.009+.023*R.standard_normal(len(x)),.83,1.16)[:,None]
    for yc,hc in [(-145.,119.),(217.,130.)]:
        a=w*smooth(3.5*(1.-np.maximum(np.abs(y-yc)/80,np.abs(h-hc)/62)))
        distant+=a[:,None]*(np.array([157.,150.,96.])-distant)*.62
    t=smooth(np.maximum.reduce([(-540-x)/208,(x-723)/165,(y-443)/134,(-512-y)/130]))
    lawn=np.stack([108+variation*5,145+variation*5,64+variation*4],1)
    C=np.clip(lawn+(distant-lawn)*t[:,None],0,255)
    write_block(m,V,F,C,np.where(t>.35,RIDGE,TERRAIN))
    draw_letters(m)
    ridge_detail(m)

def draw_letters(m):
    # Read westwards from the teaching area. Work in a vertical projection but drape onto actual triangles.
    m.group('00a · 萃英山 / 兰大植被字')
    R=random.Random(113)
    bands=[
      [[(-22,35),(-14,22)],[(20,35),(12,22)],[(-36,12),(36,12)],[(-31,-7),(31,-7)],[(-43,-29),(43,-29)]],
      [[(-35,11),(35,11)],[(2,36),(1,14),(-2,0),(-12,-16),(-29,-27),(-38,-31)],
       [(1,11),(7,-3),(19,-18),(35,-31)]]]
    for k,(cy,cz,xmin) in enumerate([(-145.,119.,-1238.),(217.,130.,-1120.)]):
        area=unary_union([LineString(seg).buffer(5.48,quad_segs=3) for seg in bands[k]])
        bounds=np.arange(-56,57)
        scan=np.linspace(-775,xmin,260)
        hmap=m.ground_z(scan[None,:],cy+bounds[:,None])
        hmap=np.maximum.accumulate(gaussian_filter(hmap,[1.15,1.72]),axis=1)
        xs=gaussian_filter(np.array([np.interp(cz+bounds,row,scan) for row in hmap]),[2.5,1.6])
        def at(a,b):
            x=xs[round(a)+56,round(b)+56]
            return x,cy+a,m.ground_z(x,cy+a)
        for u in range(-50,50,2):
            for v in range(-40,42,2):
                if not area.intersects(rect(u+.68,v+.68,u+1.32,v+1.32)): continue
                top=[]
                for a,b in [(u,v),(u+2,v),(u+2,v+2),(u,v+2)]:
                    x,y,h=at(a,b); top.append((x+.81,y,h+1.19))
                m.quad(*top,R.choice(['163f26','173923','143928','1c3d22']),PLANTING)
                x,y,h=at(u+1,v+1)
                m.col(x+.45,y,h-1.15,R.uniform(1.7,2.2),R.uniform(3.1,4.22),
                      R.choice(['183d23','193b27','1d4b2d','163820']),6,.49,PLANTING,R.uniform(0,6))
                m.plants.append(['juniper',x+.15,y,h-.58,R.uniform(3.4,4.8),1.28,'字林'])
def ridge_detail(m):
    R=np.random.default_rng(31)
    # Quantised belts follow contours, with genuinely irregular gaps around the dry channels.
    X,Y=np.meshgrid(np.arange(-1348,-784,6.9),np.arange(-635,658,6.3))
    x=X.ravel()+R.uniform(-2.9,2.9,X.size); y=Y.ravel()+R.uniform(-2.4,2.4,X.size)
    h=m.ground_z(x,y)
    patch=np.sin(y*.042+x*.015)+.7*np.cos(x*.06-y*.016)+.46*np.sin(y*.1+x*.19)
    chance=smooth((patch+.52)*.56)*(.47+.32*np.cos(h*.88+y*.017))
    good=(h>50)&(R.random(len(h))<chance)&(h<233)
    for yc,zc in [(-145,119),(217,130)]:
        good&=~((np.abs(y-yc)<64)&(np.abs(h-zc)<53))
    for xx,yy,zz in zip(x[good],y[good],h[good]):
        t='juniper' if R.random()<.56 else 'spruce'
        m.plants.append([t,xx,yy,zz-.53,R.uniform(3.4,7.2),R.uniform(1.1,1.75),'萃英山'])
    # Interpret the hillside path as a narrow, graded traverse with compact rest areas.
    m.group('00c · 萃英山 / 登高小径（走向推定）')
    stops=[(-797,-139),(-833,-146),(-845,-86),(-907,-6),(-918,-91),(-945,-62),
           (-952,10),(-998,-39),(-1025,32),(-1048,-51),(-1070,-18),(-1092,-9),
           (-1134,-65),(-1164,-36),(-1199,-73),(-1230,-21),(-1258,34),(-1277,-13),(-1310,50),(-1342,76)]
    path=streets.smooth(stops,7.5)
    m.path(path,2.3,lambda x,y:m.ground_z(x,y)+.18,'ac8a5c',PATH,.95)
    m.path(path,1.8,lambda x,y:m.ground_z(x,y)+.19,'c6ab84',PATH,.91)
    for a,b in [stops[k] for k in (2,6,12,19)]:
        top=m.ground_z(a,b)+.27
        m.col(a,b,top-3.7,2.75,3.72,'aa916e',13,m=MASON)
        for i in range(11):
            x=a+2.55*cos(-1.61+i*.322);y=b+2.55*sin(-1.61+i*.322)
            m.col(x,y,top,.049,.97,'715339',6,m=TIMBER)
            if i: m.beam(prev,(x,y,top+.95),.069,'876044',6,TIMBER)
            prev=x,y,top+.95
    # Slender lattice towers visible along the skyline in the west track and Yushu views.
    m.group('00d · 萃英山 / 山脊桁架')
    for xx,yy,h in [(-1177,220,18),(-1109,438,15),(-954,603,16),(-1349,54,19),(-1221,-118,14)]:
        base=m.ground_z(xx,yy)
        def pt(t,a):
            r=1.85/(1.+3.5*t)
            return xx+r*cos(a),yy+r*sin(a),base+t*h
        for i in range(4):
            a=i*pi*.5
            for j in range(7):
                A=pt(j/7,a);B=pt((j+1)/7,a)
                m.beam(A,B,.076,'656460',4,METAL)
                m.beam(A,pt((j+1)/7,a+pi*.5),.049,'777872',4,METAL)
                m.beam(B,pt(j/7,a+pi*.5),.043,'898b84',4,METAL)
        for d in (.72,.84,.95):m.box(xx,yy,base+h*d,.19,4.96,.23,'757975',m=METAL)
