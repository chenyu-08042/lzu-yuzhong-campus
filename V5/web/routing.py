"""Generate a navigable two-metre graph from the same clearance samples used by the player."""
import numpy as np
from PIL import Image, ImageDraw
import shapely
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

def network(folder,raw,clearance,floor):
    w,h,r,x0,y0=raw
    x,y,step=-1382,-526,2
    shape=((486-y)//step+1,(1518-x)//step+1)
    height,width=shape
    stride=step*r
    iy,ix=(y-y0)*r,(x-x0)*r
    def field(layer,dx=0,dy=0):
        return layer[iy+dy:iy+dy+stride*height:stride,ix+dx:ix+dx+stride*width:stride]
    available=field(clearance)>=48
    z=field(floor).astype('f4')*.02
    links=np.zeros(shape,'u1')
    ori=np.arange(links.size,dtype='i4').reshape(shape)
    starts=[];ends=[]
    for k,(dx,dy) in enumerate([(1,0),(1,1),(0,1),(-1,1)]):
        ok=available.copy()
        # Diagonals also test the bilinear midpoint inside each traversed pixel.
        # The local pilot still sweeps its body every 12.5 cm on the finished walk.
        prev=field(floor).astype('i4')
        for n in range(1,stride+1):
            a,b=dx*n,dy*n
            ok&=field(clearance,a,b)>=47
            f=field(floor,a,b).astype('i4')
            ok&=np.abs(f-prev)<=(21 if dx*dy else 17)
            prev=f
            if dx*dy:
                mid=field(clearance,a,b).astype('i4')+field(clearance,a-dx,b-dy)
                mid+=field(clearance,a-dx,b).astype('i4')+field(clearance,a,b-dy)
                ok&=mid>=47*4
        ok&=np.abs(z-field(floor,dx*stride,dy*stride)*.02)<=(1.12 if dx*dy else .87)
        if dy:ok[-1]=False
        if dx:ok[:,(-1 if dx>0 else 0)]=False
        p=ori[ok];q=p+dx+width*dy
        links.flat[p]|=1<<k
        links.flat[q]|=1<<(k+4)
        starts.append(p);ends.append(q)
    a=np.concatenate(starts);b=np.concatenate(ends)
    graph=csr_matrix((np.ones(len(a),'u1'),(a,b)),shape=(links.size,links.size))
    _,labels=connected_components(graph,directed=False)
    keep=np.argmax(np.bincount(labels))
    links[labels.reshape(shape)!=keep]=0
    # Prefer paths and sidewalks over roads, and roads over crossing lawns or slopes.
    mask=Image.new('L',(width,height),0)
    def trace(points):
        return [(round((a-x)/step),round((b-y)/step)) for a,b in points]
    def paint(geometry,value):
        layer=Image.new('L',mask.size,0);m=ImageDraw.Draw(layer)
        for p in shapely.get_parts(geometry):
            if p.geom_type!='Polygon' or p.is_empty:continue
            m.polygon(trace(p.exterior.coords),fill=255)
            for ring in p.interiors:m.polygon(trace(ring.coords),fill=0)
        mask.paste(value,(0,0,width,height),layer)
    for file,cost in [('roads',12),('walks',10)]:
        paint(shapely.from_wkb((folder/(file+'.wkb')).read_bytes()),cost)
    # Follow the graded switchbacks and their rest landings. Otherwise
    # the broad DEM mesh offers a false shortcut straight up the scree.
    from terrain5 import trail_points
    trail=shapely.LineString(trail_points())
    paint(trail.buffer(1.15),8)
    cost=np.asarray(mask).copy()
    cost[cost==0]=23
    # Favour the trail within its corridor. The field just outside it is
    # still reachable manually and can be used as a walking destination.
    rr,cc=np.where((links!=0)&(np.arange(width)*step+x<-807))
    d=shapely.distance(shapely.points(x+cc*step,y+rr*step),trail)
    cost[rr,cc]+=((d>1.3)&(d<12.)).astype('u1')*50
    dy,dx=np.gradient(z,step)
    cost+=np.minimum(np.rint(45*np.hypot(dx,dy)),25).astype('u1')
    cost+=((field(clearance)<85)*4).astype('u1')
    cost[links==0]=0
    print('Routing:',np.count_nonzero(links),'connected nodes,',int(np.unpackbits(links).sum()/2),'edges',flush=True)
    return dict(nx=width,ny=height,x=x,y=y,step=step),links,cost
