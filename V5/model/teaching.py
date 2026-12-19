"""Shared pedestrian geometry for the four teaching halls.

Distances are in metres in the campus frame. Each entrance also has a small
local frame: x increases to the reader's right, d towards the road, h up from
the entrance floor. Access alignments are part of the artwork. See 教学楼依据.md.
"""
from dataclasses import dataclass
from math import atan2, ceil, cos, sin, pi
from common import (Face, Polygon, LineString, rect, unary_union,
                    z, tone, sweep, CLAD, PATH, METAL)
import streets


@dataclass(frozen=True)
class Front:
    name: str
    x: float
    y: float
    angle: float
    half: float             # half width of the upper stairs
    foot: float             # half width of the lower stairs
    depth: float            # level forecourt before the first tread
    count: int
    tread: float
    side: int               # ramp side in local coordinates
    inner: float            # offset of the back edge of the ramp
    door: float             # test point outside the doors

    def xy(self, x, d):
        co, si = cos(self.angle), sin(self.angle)
        return self.x+co*x+si*d, self.y+si*x-co*d

    def polygon(self, x1, x2, back, front):
        return Polygon([self.xy(x, d) for x, d in
                        ((x1, back), (x2, back), (x2, front), (x1, front))])

    @property
    def end(self):
        return self.depth+self.count*self.tread

    @property
    def floor(self):
        return float(z(*self.xy(0, self.end)))+.114+.15*self.count

    def face(self, m):
        return Face(m, self.x, self.y, self.floor, self.angle)

    @property
    def ramp(self):
        # A level 2.16 m return connects two 2.12 m lanes. Split longer rises.
        start = self.foot+2.55
        run = self.count*.075*13.2
        rest = 1.96 if self.count>10 else 0.
        turn = start+run+rest
        return start, run, rest, turn, turn+2.16

    def road(self, x):
        line = streets.ANT if self.name in ('秦岭堂','陇山堂') else streets.SHU
        ray = LineString([self.xy(x, 0.), self.xy(x, 26.)])
        p = ray.intersection(LineString(line))
        return p.x, p.y


TIAN = Front('天山堂', 169.15, -41.67+(169.15-97.35)*4.4/108.25, atan2(4.4,108.25),
             10.64, 10.64, 4.40, 6, .39, -1, .52, 1.64)
HELAN = Front('贺兰堂', -34.3, -39.37+16.46*1.21/27.73, atan2(1.21,27.73),
              5.94, 5.94, 7.08, 6, .4, 1, 4.66, 3.20)
QIN = Front('秦岭堂', 164.5, -192.5, pi, 8.46, 15.93, 6.2, 12, .39, -1, 4.075, 4.83)
LONG = Front('陇山堂', -26.44, -198.5, pi, 8.46, 15.93, 6.2, 12, .39, 1, 4.075, 4.83)
FRONTS = (TIAN, HELAN, QIN, LONG)
LANE = 2.12


def reserved():
    """Planting and furniture exclusions, separate from solid building footprints."""
    return unary_union([
        TIAN.polygon(-72.3, 36.16, -.4, 8.6),
        HELAN.polygon(-16.83, 75.56, -.45, 11.78),
        QIN.polygon(-36., 60.5, -.54, 11.96),
        LONG.polygon(-71., 36., -.54, 14.78),
        rect(93.15,-256.,104.56,-233.),
        rect(43.61,-256.,54.72,-233.),
        rect(42.,-207.,106.,-185.),
        rect(42.,-288.,106.,-273.),
        rect(182.73,-224.,251.7,-182.),
        rect(208.8,-269.,251.7,-224.),
        rect(92.,-184.1,242.3,-163.),
        rect(92.83,-20.,122.44,-6.),
        rect(18.,-22.,46.2,-11.),
        rect(-1.,16.,11.,24.),
    ])


def access_routes():
    """Walking test points, in order from the street onto the entrance landing."""
    result = {}
    for a in FRONTS:
        x1, run, rest, x2, end = a.ramp
        back, mid = a.inner, a.inner+LANE
        down = mid+LANE*.5
        up = back+LANE*.5
        q = x1-1.08
        def step(x, d):
            return a.xy(x, d)
        def path(q, d):
            return a.xy(a.side*q, d)
        tread = [a.road(0.), step(0., a.end+.58)]
        tread.extend(step(0., a.end-(i+.5)*a.tread) for i in range(a.count))
        tread.append(step(0., a.door))
        # Enter over the dropped kerb at the crossing, then turn along the
        # sidewalk. A straight approach to the ramp would cross the raised kerb.
        margin = {TIAN:.63, HELAN:1.36, QIN:.95, LONG:1.11}[a]
        ramp = [tread[0], step(0.,a.end+margin), path(q,a.end+margin),
                path(q,mid+LANE+.49), path(q,down)]
        breaks = [x1, x1+run*.5, x2]
        if rest:
            breaks.insert(2, x1+run*.5+rest)
        ramp += [path(x, down) for x in breaks]
        ramp += [path((x2+end)*.5, down), path((x2+end)*.5, up)]
        ramp += [path(x, up) for x in reversed(breaks)]
        # Finish facing the open doors from either route.
        ramp += [path(q, up), path(a.half-.83, up),
                 step(0.,max(up,a.door+1.08)), tread[-1]]
        result[a.name] = {k:[tuple(round(v,4) for v in xy) for xy in pts]
                          for k,pts in [('steps',tread),('ramp',ramp)]}
    return result


def rental_sites(m):
    """Frames on the north curb of Anting Avenue, shared by pavement and cycles."""
    a,b = streets.ANT[-2:]
    phi = atan2(b[1]-a[1],b[0]-a[0])
    for x,n in ((135.27,11),(151.15,15),(175.41,13),(191.81,10)):
        y = a[1]+(x-a[0])*(b[1]-a[1])/(b[0]-a[0])
        yield Face(m,x,y+5.153,0.,phi),n


def forecourt(m, a):
    """Pave the missing pieces only. The road mesh owns the sidewalk and kerb."""
    if a==TIAN:
        p = a.polygon(-72.18,36.87,-.06,9.16)
    elif a==HELAN:
        p = a.polygon(-16.76,75.16,-.06,11.58)
    elif a==QIN:
        p = a.polygon(-35.28,60.5,-.16,14.21)
        # The parked bicycles take up most of the opposite sidewalk. Widen
        # only the two short occupied stretches, preserving the open lawn.
        for F,n in rental_sites(m):
            w = n*.405+2.35
            paving(m,Polygon([F.xyz(x,d)[:2] for x,d in
                    ((-w-2.71,-.55),(w+2.71,-.55),(w-.20,-3.08),(-w+.20,-3.08))]))
    else:
        p = a.polygon(-70.44,35.26,-.16,15.95)
    paving(m,p)


def paving(m,p):
    if hasattr(m,'road_mask'):
        p = p.difference(m.road_mask)
    if hasattr(m,'walk_mask'):
        p = p.difference(m.walk_mask)
    old = getattr(m,'_teaching_aprons',None)
    if old is not None:
        p = p.difference(old)
    if not p.is_empty:
        from paving5 import sidewalls
        streets.pave(m,p,.114,'ccc4b9',PATH)
        # Close only the pavement edges that do not meet existing walkways.
        lines = p.boundary
        box = rect(*p.bounds).buffer(.021)
        for existing in (old,getattr(m,'road_mask',None),getattr(m,'walk_mask',None)):
            if existing is not None and not lines.is_empty:
                near = box.intersection(existing)
                if not near.is_empty:
                    lines = lines.difference(near.buffer(.009,quad_segs=1))
        sidewalls(m,lines,-.069,.114,'b4ab9b',CLAD)
        m._teaching_aprons = p if old is None else old.union(p)


def skin(F, x1, x2, d1, d2, h1, h2, col, mat=PATH):
    """Inclined sheet, heights at the two x edges. Always faces upward."""
    if ((x2-x1)*(d2-d1)<0.)!=getattr(F,"reverse",False):
        x1,x2,h1,h2 = x2,x1,h2,h1
    p = F.xyz
    F.m.quad(p(x1,d2,h1),p(x2,d2,h2),p(x2,d1,h2),p(x1,d1,h1),col,mat)


def fascia(F, x1, d1, x2, d2, h1, h2, b1, b2, col, mat=CLAD):
    """Vertical skirt with a variable-height lower edge. Face is right of segment."""
    p = F.xyz
    if getattr(F,"reverse",False):
        x1,x2,d1,d2,h1,h2,b1,b2 = x2,x1,d2,d1,h2,h1,b2,b1
    F.m.quad(p(x1,d1,b1),p(x2,d2,b2),p(x2,d2,h2),p(x1,d1,h1),col,mat)


def tile_floor(F, x1, x2, d1, d2, h=0., c='d5cec0', step=1.48):
    """Running bond with thin grouted joints under the canopy."""
    nx = max(1,round((x2-x1)/step))
    nd = max(1,round((d2-d1)/(.59*step)))
    for j in range(nd):
        u = d1+j*(d2-d1)/nd
        v = d1+(j+1)*(d2-d1)/nd
        off = .5*(j%2)
        for i in range(nx+(j%2)):
            l = max(x1,x1+(i-off)*(x2-x1)/nx)
            r = min(x2,x1+(i+1-off)*(x2-x1)/nx)
            color = tone(c,.975+.008*((j*71+i*31+j*i)%7))
            skin(F,l,r,u,v,h,h,color)
            if l>x1:
                skin(F,l-.006,l+.006,u,v,h+.002,h+.002,'9e988c')
        if j:
            skin(F,x1,x2,u-.006,u+.006,h+.003,h+.003,'b4ad9f')


def slope_cap(F,x,width,d1,d2,h1,h2,top='e4e2da'):
    p = F.xyz
    l,r = x-width*.5, x+width*.5
    F.m.quad(p(l,d2,h2),p(r,d2,h2),p(r,d1,h1),p(l,d1,h1),top,CLAD)
    fascia(F,l,d1,l,d2,h1,h2,-3.,-3.,'c8c4bb')
    fascia(F,r,d2,r,d1,h2,h1,-3.,-3.,'bab7ae')
    fascia(F,l,d2,r,d2,h2,h2,-3.,-3.,'b1ada4')
    fascia(F,r,d1,l,d1,h1,h1,-3.,-3.,'bbb8b4')


def flight(F,a):
    """A level landing, independent risers, flush non-slip strips and side copings."""
    d0 = a.depth
    fore = a.end
    n = a.count
    def fall(x):
        return F.z - (z(*a.xy(x,fore))+.114)
    def h(x,j):
        return -j*fall(x)/n
    # A slight slope across each tread meets the varying sidewalk at both cheeks.
    parts = [(-a.half,a.half)]
    for j in range(n):
        d = d0+j*a.tread
        edge = d+a.tread
        if a.foot>a.half and j==n//2:
            parts.extend([(-a.foot,-a.half),(a.half,a.foot)])
        for left,right in parts:
            blocks = max(1,round((right-left)/2.03))
            for k in range(blocks):
                l = left+k*(right-left)/blocks
                r = left+(k+1)*(right-left)/blocks
                y1,y2 = h(l,j),h(r,j)
                c = tone('d8d5ce' if a in (QIN,LONG) else 'd8d0c2',.97+.011*((3*j+5*k)%6))
                skin(F,l,r,d,edge-.071,y1,y2,c)
                skin(F,l,r,edge-.071,edge-.046,y1,y2,'958e80')
                skin(F,l,r,edge-.046,edge,y1,y2,'e7e2d6')
                fascia(F,l,edge,r,edge,y1,y2,h(l,j+1),h(r,j+1),
                       tone('b9b6ae',.97+.008*((3*j+5*k)%7)))
    tile_floor(F,-a.half,a.half,0.,d0,c='dcd9d1' if a in (QIN,LONG) else 'd5cdbf')
    for s in (-1,1):
        if a.half==a.foot:
            slope_cap(F,s*(a.half+.155),.31,d0,fore,.106,-fall(s*a.foot)+.174)
        else:
            mid = d0+a.tread*n*.5
            slope_cap(F,s*(a.half+.16),.32,d0,mid,.085,h(s*a.half,n//2)+.177)
            slope_cap(F,s*(a.foot+.16),.32,mid,fore,h(s*a.foot,n//2)+.25,
                      -fall(s*a.foot)+.15)
        if s!=a.side and a.half==a.foot:
            fascia(F,s*a.half,(d0 if s>0 else 0.),s*a.half,(0. if s>0 else d0),
                   0.,0.,-3.,-3.,'bfb9b0')
    # Close the exposed sides before and after the head of the ramp.
    x = a.side*a.foot
    for p,q in ((0.,a.inner),(a.inner+LANE,d0)):
        if q-p<.015:
            continue
        u,v = (q,p) if a.side>0 else (p,q)
        fascia(F,x,u,x,v,.0,.0,-3.,-3.,'c1baa9')
        if q-p>1.02:
            guard(F,[(x-a.side*.061,p+.083,0.),(x-a.side*.061,q-.109,0.)])
    if a.half<a.foot:
        for sign in (-1,1):
            lo,hi = sorted([sign*a.half, sign*a.foot])
            tile_floor(F,lo,hi,0.,d0,c='dad7cf')
            fascia(F,lo,d0,hi,d0,0.,0.,-3.,-3.,'bcb7ac')
        x = -a.side*a.foot
        d1,d2 = (d0,0.) if x>0 else (0.,d0)
        fascia(F,x,d1,x,d2,0.,0.,-3.,-3.,'c2bcaf')


def guard(F, points, step=1.50, ends=(True,True)):
    """Continuous paired handrails at two heights along a level or inclined run."""
    for i,(a,b) in enumerate(zip(points,points[1:])):
        x,y,h = a
        X,Y,H = b
        n = max(1,ceil(((x-X)**2+(y-Y)**2)**.5/step))
        for j in range(n+(i+2==len(points))):
            if (not ends[0] and i==j==0) or (not ends[1] and i+2==len(points) and j==n):
                continue
            f = j/n
            u,v,w = x+f*(X-x), y+f*(Y-y), h+f*(H-h)
            F.block(u,v,w,.116,.116,.028,'879190',METAL)
            F.beam((u,v,w+.025),(u,v,w+.93),.024,'909c9e',6)
    for offset,r,c in [(.675,.021,'9ca9ab'),(.923,.027,'c0c9c9')]:
        line = [F.xyz(x,y,h+offset) for x,y,h in points]
        sweep(F.m,line,[r]*len(line),c,n=7)


def ramp(F,a):
    """Two lanes with a common switchback, separate upper and street landings."""
    sign = a.side
    x1,run,rest,x2,last = a.ramp
    n = a.count
    d0 = a.inner
    md, d1 = d0+LANE, d0+2.*LANE
    x0 = a.foot+.345
    low = float(z(*a.xy(sign*(x0+x1)*.5,d1))+.114-F.z)
    half = low*.5
    def x(t):
        return sign*t
    def end_wall(u,back,front,h):
        if sign>0:
            back,front = front,back
        fascia(F,x(u),back,x(u),front,h,h,-3.,-3.,'bdb6aa')
    def edge_wall(u,v,d,h,k,front):
        if sign!=(1 if front else -1):
            u,v,h,k = v,u,k,h
        fascia(F,x(u),d,x(v),d,h,k,-3.,-3.,'c5beb2')
    us = [x1,x2]
    if rest:
        us[1:1] = [x1+run*.5,x2-run*.5]
    for b in [0,1]:
        back,front = (d0,md) if b==0 else (md,d1)
        hi,lo = (0.,half) if b==0 else (low,half)
        hs = [hi,lo] if not rest else [hi,.5*(hi+lo),.5*(hi+lo),lo]
        base = a.foot if b==0 else x0
        skin(F,x(base),x(x1),back,front,hi,hi,'d2cbbb')
        if not b:
            edge_wall(base,x1,back,hi,hi,False)
            edge_wall(base,x1,front,hi,hi,True)
        else:
            end_wall(base,back,front,hi)
        for j, (u,v) in enumerate(zip(us,us[1:])):
            h,k = hs[j],hs[j+1]
            skin(F,x(u),x(v),back,front,h,k,'c7c2b8' if h!=k else 'd2cbbb')
            edge_wall(u,v,front if b else back,h,k,b)
            if not b:
                edge_wall(u,v,md,h,k,True)
            # Inlaid lines at panel joints and a contrasting band along the open edges.
            for d in [back+.14,front-.21]:
                skin(F,x(u),x(v),d,d+.07,h+.003,k+.003,'9e998d')
            count = ceil((v-u)/.95)
            for t in range(1,count):
                f = t/count
                mid = u+(v-u)*f
                level = h+(k-h)*f
                skin(F,x(mid-.009),x(mid+.009),back+.22,front-.22,
                     level+.003,level+.003,'9d998e')
        for dd in (back,front):
            outer = dd in (d0,d1)
            d = dd+(.071 if dd==back else -.071)
            start = base+.061 if not outer else (x1-.26 if b else base+.062)
            chain = [(x(start),d,hi)]+[(x(u),d,h) for u,h in zip(us,hs)]
            if outer:
                chain.append((x(last-.076),d,half))
            guard(F,chain)
            for p,q in zip(chain,chain[1:]):
                u,_,h = p
                v,_,k = q
                skin(F,u,v,d-.064,d+.064,h+.077,k+.077,'c2b7a3',CLAD)
                for ds in (-.064,.064):
                    l,r,hl,hr = u,v,h,k
                    if (l>r)==(ds>0):
                        l,r,hl,hr = r,l,hr,hl
                    fascia(F,l,d+ds,r,d+ds,hl+.077,hr+.077,hl,hr,'aaa295')
    skin(F,x(x2),x(last),d0,d1,half,half,'d5cdbf')
    end_wall(last,d0,d1,half)
    edge_wall(x2,last,d0,half,half,False)
    edge_wall(x2,last,d1,half,half,True)
    guard(F,[(x(last-.076),d0+.071,half),(x(last-.076),d1-.071,half)],ends=(False,False))
    # A simple accessible approach marker, repeated at the two flat landings.
    for u,d,h in [(x1-.73,d1-.31,low), (x1-.73,d0+.27,0.)]:
        skin(F,x(u-.31),x(u+.31),d-.09,d+.09,h+.002,h+.002,'b39f72')
        for k in range(7):
            v = u+.08*(k-3)
            skin(F,x(v-.014),x(v+.014),d-.06,d+.06,h+.004,h+.004,'e9cb8b')


def access(m,a):
    forecourt(m,a)
    F = a.face(m)
    flight(F,a)
    ramp(F,a)
    return F


def side_routes():
    """Additional test lines, including the covered passages and gallery stairs."""
    result = {
        '天山堂西廊': [(93.,-13.),TIAN.xy(-69.499,-27.204),TIAN.xy(-42.786,-27.204)],
        '贺兰堂东廊': [(46.,-15.4),HELAN.xy(72.98,-19.6695),HELAN.xy(40.36,-19.6695)],
        '南区双廊': [(75.93,-177.7),(75.7,-185.59),
                    *((75.7,-185.876-.39*(j+.5)) for j in range(6)),
                    (75.7,-197.7),(75.7,-203.565),(75.7,-216.527),
                    (73.2,-277.73),(73.2,-281.9),(73.2,-286.68)],
        '南区平进': [(99.3,-182.95),(99.3,-197.7),(99.3,-206.5)],
    }
    for a in (QIN,LONG):
        def walk(x,d):
            return a.xy(-a.side*x,d)
        result[a.name+'柱廊'] = [
            a.xy(0.,a.door),walk(10.79,a.door),walk(10.79,-2.29),
            walk(15.37,-2.29),*(walk(15.93+.39*(i+.5),-2.29) for i in range(12)),
            walk(22.,-2.29),walk(44.25,-2.29)]
    return {n:[tuple(round(v,4) for v in p) for p in route] for n,route in result.items()}
