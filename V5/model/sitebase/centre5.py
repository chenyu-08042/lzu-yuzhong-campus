"""Library court, at the transition from Shuzhi Avenue to the high lawn."""
import math
import numpy as np
from shapely.geometry import Polygon, Point
from mesh import MASON, ROAD
from paving5 import pave
from terrain5 import z

# The circular court and lower terrace are constrained in terrain5.py.
COURT = Point(75.,-118.).buffer(27.75,quad_segs=36)
RISE = .125
FLIGHTS = 8
INTERVAL = 16.25/FLIGHTS
HALF = 3.76
N = 8


def point(u,s):
    """Walk along the axis from the north. Each step follows a short arc."""
    r=44.-s
    return 74.28+.016*s+u,-118.+math.sqrt(r*r-u*u)


def edge(s):
    return [point(u,s) for u in np.linspace(-HALF,HALF,N+1)]


FOOTPRINT = Polygon(edge(0.)+list(reversed(edge(FLIGHTS*INTERVAL))))
CHECKER = Polygon([(x,-74.) for x in (70.56,78.0)]+[(77.79,-59.58),(70.35,-59.58)])


def stair(m):
    from common import PATH
    lower=z(74.,-71.)+.114
    for i in range(FLIGHTS):
        for j in range(3):
            # Broad resting courses between groups of three risers.
            s=i*INTERVAL+j*.347
            e=s+.347 if j<2 else (i+1)*INTERVAL
            h=lower+(i*3+j+1)*RISE
            a,b,c=edge(s),edge(s+.054),edge(e)
            for k in range(N):
                m.quad((*a[k+1],h-RISE),(*a[k],h-RISE),(*a[k],h),(*a[k+1],h),'8e8c86',PATH)
                m.quad((*a[k+1],h),(*a[k],h),(*b[k],h),(*b[k+1],h),'d6d2c7',PATH)
                m.quad((*b[k+1],h),(*b[k],h),(*c[k],h),(*c[k+1],h),
                       ['c3bfb8','c0bdb7','bfbbb3'][(i*4+j+k)%3],PATH)
    # Raking cheek walls reach from beneath the deepest riser to the coping.
    for sign in (-1.,1.):
        def section(s):
            a=point(sign*HALF,s)
            b=point(sign*(HALF+.215),s)
            h=lower+.39+3*RISE*s/INTERVAL
            return (*a,h),(*b,h),(*a,h-.79),(*b,h-.79)
        for i in range(FLIGHTS):
            a,b,c,d=section(i*INTERVAL)
            A,B,C,D=section((i+1)*INTERVAL)
            def quad(p,q,r,t,col):
                m.quad(*( (p,q,r,t) if sign>0 else (t,r,q,p) ),col,MASON)
            quad(a,A,B,b,'9d9b92')
            quad(b,B,D,d,'888579')
            quad(a,c,C,A,'938f84')
            if i==0:quad(a,b,d,c,'838174')
            if i==FLIGHTS-1:quad(A,C,D,B,'838174')
    # Recessed warm chequer paving on the lower terrace.
    for i in range(7):
        for j in range(12):
            def corner(k,n):
                return 70.56+7.44*k/7.-.21*n/12.,-74.+14.42*n/12.
            corners=[corner(i,j),corner(i+1,j),corner(i+1,j+1),corner(i,j+1)]
            p=Polygon(corners)
            pave(m,p,.114,['c69082','d3c6a6'][(i+j)%2])
    for j in range(1,12):
        y=-74.+14.42*j/12.
        x=70.56-.21*j/12.
        m.path([(x,y),(x+7.44,y)],.018,lambda x,y:z(x,y)+.119,'a89883',ROAD,.9)


def trim(m):
    """Pale stone apron around a quieter aggregate circle."""
    base=z(75.,-118.)+.114
    circle=Point(75,-118)
    inside=circle.buffer(16.6,quad_segs=36)
    m.roof(inside,base+.009,'c6bcac',ROAD)
    for r,w,c in [(17.14,.54,'d8d2c6'),(17.27,.107,'b4aea3'),(27.60,.29,'afa99d')]:
        band=circle.buffer(r,quad_segs=36).difference(circle.buffer(r-w,quad_segs=36))
        m.roof(band,base+.012,c,ROAD)
    # Fine joints are restricted to the stone annulus.
    for i in range(96):
        a=i*math.pi/48.
        path=[(75+r*math.cos(a),-118+r*math.sin(a)) for r in (17.31,27.27)]
        m.path(path,.026,lambda x,y:base+.006,'b4afa6',ROAD)
    for angle in (-47.,-29.,-11.,11.,29.,47.):
        r=math.radians(angle)
        x,y=75.+24.35*math.cos(r),-118.+24.35*math.sin(r)
        m.box(x,y,base-.034,1.86,1.86,.45,'908c7e',r)
        m.box(x,y,base+.416,1.95,1.95,.09,'d1cabb',r)
        m.box(x,y,base+.506,1.66,1.66,.023,'746344',r)
        if hasattr(m,'plants'):
            m.plants.append(['willow',x,y,base+.489,4.25,1.04,'教学前庭 · 中心广场树池'])
            m.plants.append(['box',x,y,base+.455,.39,3.87,'教学前庭 · 中心广场树池'])
    # Low curved sitting ledges stop short of the library forecourt.
    for a0,a1 in [(103.,132.),(228.,257.)]:
        for a in np.linspace(a0,a1-2.89,10):
            t=math.radians(a+1.445)
            x,y=75.+27.22*math.cos(t),-118.+27.22*math.sin(t)
            m.box(x,y,base-.02,.49,1.337,.391,'a99f90',t)
            m.box(x,y,base+.371,.57,1.343,.085,'d2cabc',t)


def side_courts():
    """Narrow transverse bands between the planted beds in front of Kunlun."""
    import shapely
    runs=[]
    for sign in (-1.,1.):
        for x0,x1,a,b in [
                (-61.,45.,16.,18.28),(-61.,45.,35.58,37.53),
                (-30.98,-24.45,17.,36.),(2.41,8.53,17.,36.)]:
            def pt(x,d):return x,-119.1+.023*x+sign*d
            runs.append(Polygon([pt(x0,a),pt(x1,a),pt(x1,b),pt(x0,b)]))
    return shapely.union_all(runs)


def forecourt(m,mask):
    from shapely.geometry import box
    # Darker apron at the foot of the library stairs, with a pale cross band.
    pg=mask.intersection(box(-95.1,-162.7,-59.87,-77.9))
    pave(m,pg,.128,'979993')
    for x in (-93.4,-89.6,-71.3,-64.2,-61.7):
        pave(m,pg.intersection(box(x-.074,-164.,x+.074,-76.)),.14,'d0c9ba')
    for x in (-30.81,-24.67,2.63,8.34):
        pave(m,mask.intersection(box(x-.057,-155.34,x+.057,-82.86)),.138,'a49f93')
    for sign in (-1.,1.):
        for off in (17.89,35.83,37.20):
            path=[(x,-119.1+.023*x+sign*off) for x in (-59.,44.)]
            from shapely.geometry import LineString
            pave(m,mask.intersection(LineString(path).buffer(.061,cap_style=2)),.133,'a9a399')


def flagstaff(m):
    """Octagonal plinth visible in the snow-season overhead panorama."""
    from common import METAL, FLAG
    from math import pi, sin, cos, atan2
    x,y=-11.8,-119.37
    g=z(x,y)+.125
    for r,d,h,c in [(3.46,-.14,.208,'a1998b'),(3.25,.068,.524,'998f81'),
                    (3.32,.592,.082,'d9d3c7'),(3.10,.674,.034,'c8c1b6')]:
        m.col(x,y,g+d,r,h,c,8,m=MASON,a=pi/8)
    for i in range(4):
        a=i*pi*.5
        for j in range(5):
            r=3.04+(.5+j)*.319
            m.box(x+r*cos(a),y+r*sin(a),g-.10,.319,1.64,.808-j*.14,'aba394',a,MASON,cap='e3ded3')
    b=g+.708
    m.col(x,y,b,.43,.26,'c3beb4',12,m=METAL)
    m.col(x,y,b+.26,.19,1.02,'8c9494',12,.164,METAL)
    m.col(x,y,b+1.28,.155,21.08,'b8c1bc',12,.064,METAL)
    m.col(x,y,b+22.36,.093,.148,'ddb858',10,m=METAL)
    # 30 by 20 construction grid for the five gold stars, including the
    # individual orientations of the four satellite stars.
    def cloth(u,v,lift=0.):
        t=u/30.
        d=(.29*sin(13.1*t+.053*v)+.092*sin(22.3*t-.1*v))*t
        return x+.123*u+.50*d,y-.051*u+.87*d+lift,b+22.23-v*.131-.32*t*t
    for i in range(15):
        for j in range(5):
            u,v=2*i,4*j
            m.quad(cloth(u,v),cloth(u,v+4),cloth(u+2,v+4),cloth(u+2,v),'c62b29',FLAG)
    for cx,cy,r in [(5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)]:
        angle=-pi*.5 if r==3 else atan2(5-cy,5-cx)
        for sign in (-1,1):
            def tip(j):
                radius=r if j%2==0 else r*.381966
                a=angle+pi*j/5.
                return cloth(cx+radius*cos(a),cy+radius*sin(a),.018*sign)
            m.surface([cloth(cx,cy,.018*sign)]+[tip(j) for j in range(10)],
                      [(0,j+1,(j+1)%10+1) for j in range(10)],'f7d15e',FLAG)
