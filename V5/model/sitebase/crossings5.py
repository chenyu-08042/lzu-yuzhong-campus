"""Street-level details. Positions are modelled from the paths and entrances."""
import math
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from terrain5 import z
from paving5 import pave, sidewalls

# Several correspond to an existing axial footway. Where a junction would
# interrupt a landing, place the crossing back from that junction.
CROSSINGS = [
    (-126.4,-183.4),(-25.7,-180.6),(75.93,-177.7),(164.5,-175.22),
    (252.3,-172.9),(-33.55,-55.77),(74,-53.35),(145,-51.6),(169.65,-51.05),
    (198,-50.4),(422.6,-21.2),(-125.8,56.8),(70.,62.),(284.,68.),
    (76.,-368.),(249.,-363.),(577.8,57.8),(616.,58.3),(420.7,-191.9),(543.5,-190.74),(632.6,-130.2),(632.1,-81.55),
    (413.08,-109.4),(296.52,-111.67),(213.5,7.4),(-67.,4.2),
]


def road_profiles(records, surface=z):
    """Downsample the completed model, including the junctions, at 10 m intervals."""
    for row in records:
        if row['category']=='walk' or len(row['points'])<2:
            continue
        line=LineString(row['points'])
        if line.length<.1:continue
        s=np.r_[np.arange(0.,line.length-.1,10.),line.length]
        a,b=np.maximum(0.,s-2.5),np.minimum(line.length,s+2.5)
        def points(d):
            return shapely.get_coordinates(shapely.line_interpolate_point(line,d))
        p,q,xy=points(a),points(b),points(s)
        d=q-p
        normal=np.column_stack((-d[:,1],d[:,0]))/np.maximum(1.e-8,np.linalg.norm(d,axis=1)[:,None])
        delta=normal*row['width']*.5
        along=(surface(*q.T)-surface(*p.T))*100./(b-a)
        left=(surface(*(xy+delta).T)-surface(*(xy-delta).T))*100./row['width']
        row['profile']=np.round(np.column_stack((s,surface(*xy.T),along,left)),3).tolist()


def align(paths,at,rows=()):
    result=[]
    for x,y in CROSSINGS:
        p=Point(x,y)
        line,w=min(paths,key=lambda t:t[0].distance(p))
        s=line.project(p)
        xx,yy,angle=at(line,s)
        result.append((line,w,s,xx,yy,angle))
    extra={'馆前岔道':(-149.,-236.1),'人文社科组团东路':(193.5,-397.25),'南侧连接':(357.,-362.7)}
    for row in rows:
        if row['name'] not in extra:continue
        line=LineString(row['points'])
        s=line.project(Point(*extra[row['name']]))
        result.append((line,row['width'],s,*at(line,s)))
    return result


class Drop:
    """A 1.55 m sloping apron and flared sides meet both the road and its verge."""
    def __init__(self,x,y,angle,sign,width):
        a,b=math.cos(angle),math.sin(angle)
        self.axis=np.array([a,b])
        self.normal=np.array([-sign*b,sign*a])
        self.origin=np.array([x,y])+self.normal*(width*.5)
        self.mask=self.poly([(-2.79,-.11),(2.79,-.11),(2.79,1.55),(-2.79,1.55)])
        self.pieces=[self.poly([(-1.91,-.11),(1.91,-.11),(1.91,0.),(2.79,1.55),
                               (-2.79,1.55),(-1.91,0.)])]
        for r in (-1,1):
            self.pieces.append(self.poly([(r*1.91,-.11),(r*2.79,-.11),(r*2.79,1.55),(r*1.91,0.)]))

    def poly(self,points):
        return Polygon([self.origin+u*self.axis+v*self.normal for u,v in points])

    def offsets(self,x,y):
        dx,dy=x-self.origin[0],y-self.origin[1]
        u=dx*self.axis[0]+dy*self.axis[1]
        v=dx*self.normal[0]+dy*self.normal[1]
        flare=np.clip((np.abs(u)-1.91)/.88,0.,1.)
        return .004+.110*np.clip(np.maximum(flare,v/1.55),0.,1.),flare

    def walking(self,x,y):
        return self.offsets(x,y)[0]

    def edge(self,x,y):
        h,f=self.offsets(x,y)
        return h+.022*f

    def render(self,m,walk,kerb,side):
        # Clip locally. The entire, unbroken walk and road polygons are
        # retained separately for planting, collisions and map generation.
        pad=shapely.set_precision(self.mask,0.)
        p=walk.intersection(pad)
        q=kerb.intersection(pad)
        wall=side.intersection(pad)
        for part in self.pieces:
            pave(m,p.intersection(part),self.walking,'c8b9a5')
            pave(m,q.intersection(part),self.edge,'bdb7aa')
            sidewalls(m,wall.intersection(part),-.012,self.edge,'aca596')
        # Warning slabs across the mouth above the ramp. The flush pitch
        # changes at v=1.55, independently of the local roadway crossfall.
        for i in range(9):
            u=.405*(i-4)
            tile=self.poly([(u-.196,1.602),(u+.196,1.602),(u+.196,1.965),(u-.196,1.965)])
            if walk.covers(tile):
                pave(m,tile,.121,'d4ad6f')


def aprons(aligned,kerb):
    out=[]
    for _,w,_,x,y,a in aligned:
        for sign in (-1,1):
            drop=Drop(x,y,a,sign,w)
            # Avoid isolated triangles at a service-way junction.
            if kerb.intersection(drop.mask).area>.57:
                out.append(drop)
    return out,unary_union([r.mask for r in out])
