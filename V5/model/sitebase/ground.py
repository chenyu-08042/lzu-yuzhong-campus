"""Ground, planting beds, reference-aligned roads, athletics. No image textures."""
from mesh import *
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import gaussian_filter
from shapely.ops import unary_union
import shapely
layout=json.load(open(D/'layout.json',encoding='utf8'))
fields={k:(n,t,v) for k,n,r,t,v in layout}
border=Polygon(fields[464554875][2])
from terrain5 import z, blendmask, grids
# Grade is one shared, continuous triangulated surface. Keep legacy call sites
# (landmarks, vegetation, driveways, camera code) on the same interpolation.
roadz=topo=z
def sl(d=0):
 return lambda x,y:z(x,y)+d

def stamp(m,pg,c,d=0,mat=ROAD):
 from streets import pave
 return pave(m,pg,d,c,mat)

def terrain(m):
 from ridge import terrain as build
 return build(m)

def roads(m):
 from streets import build
 return build(m)

WEST_VOLLEY=[(x,y) for x in (-375,-357) for y in (272,296,320,344)]
WEST_BASKET=[(x,y) for x in (-375,-357) for y in (376,409)]

def athletics(m):
 from sports import south_ground, east_grounds
 ob=[]
 def slot(x,y,w,h):
  t=LineString([(x,y-(h-w)/2),(x,y+(h-w)/2)]).buffer(w/2,quad_segs=24)
  return t
 def paint(path,width=.15,d=.076,c='f8ecd5'):m.path(path,width,sl(d),c,SPORT)
 def court(x,y,w,h):
  return [(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2),(x-w/2,y-h/2)]
 for name,x,y,w,h in [('东区田径场',607,180,96,176),('西区田径场',-446,341.5,94,168),('南部运动场',249,-436,105,122)]:
  m.group('03 · '+name+' / athletics')
  ob.append(rect(x-w/2-6,y-h/2-5,x+w/2+6,y+h/2+5))
  if name=='南部运动场':
   south_ground(m)
   continue
  m.roof(slot(x,y,w+4,h+4),sl(.018),'dec9a7',SPORT)
  m.roof(slot(x,y,w,h),sl(.024),'be6045',SPORT)
  for a in range(9):
   path=list(slot(x,y,w-a*2.3,h-a*2.3).exterior.coords)
   paint(path,.085,.041,'f3c6ac')
  m.roof(slot(x,y,w-19,h-19),sl(.045),'5f9d6a',SPORT)
  W,H=64,min(102,h-51)
  for i in range(0,10,2):
   yy=y-H*.5+H*.1*i; m.roof(rect(x-W/2,yy,x+W/2,yy+H*.1),sl(.055),'6ca470',SPORT)
  paint(court(x,y,W,H));paint([(x-W/2,y),(x+W/2,y)])
  p=ring(x,y,8.8,8.8,36);paint(p+[p[0]])
  for a in [-1,1]:
   y0=y+a*H/2
   for wid,dep in [(39,15.9),(17,5.7)]:
    paint([(x-wid/2,y0),(x-wid/2,y0-a*dep),(x+wid/2,y0-a*dep),(x+wid/2,y0)])
   for u in [-3.6,3.6]:m.col(x+u,y0,z(x+u,y0)+.06,.085,2.44,'fff8e2',6,m=METAL)
   m.box(x,y0,z(x,y0)+2.5,7.36,.15,.15,'fff6de',m=METAL)
  if name!='南部运动场':
   side=1 if x>0 else -1
   xx=x+side*(w*.5+4.5); yy=y;Z=z(xx,y)
   ob.append(rect(xx-13,y-74,xx+13,y+74))
   for a in range(11):
    pos=xx+side*a*.95
    m.box(pos,y,Z-2.3,1.1,129,2.8+.55*a,'a4a79f',cap='d9cfbe')
   for k in range(-6,7):
    m.col(xx+side*10,yy+k*10,Z+5.8,.22,6.7,'c4c9bf',7,m=METAL)
    m.beam((xx+side*10,yy+k*10,Z+9),(xx-side*4,yy+k*10,Z+13),.17,'9aa6a2',5,METAL)
   m.box(xx+side*4,yy,Z+13,17.5,132,.62,'b3c5c1',cap='e3e0d1')
  for sx in [-1,1]:
   for sy in [-1,1]:
    xx,yy=x+(w/2-1)*sx,y+(h/2-18)*sy;zz=z(xx,yy)
    m.col(xx,yy,zz,.25,21,'a9a99c',7,.13,METAL);m.box(xx,yy,zz+21,2.9,1.3,.85,'707b7c',m=METAL)
    for off in [-1.,0,1.]:m.box(xx+off,yy-sy*.72,zz+21.1,.82,.08,.62,'fff5ca',m=LIGHT)
 # Retain the western complex. East and south follow the video layouts.
 m.group('03 · 西区篮排球场')
 ob.append(rect(-385,258.5,-347,427.5))
 m.roof(ob[-1],sl(.015),'638b86',SPORT)
 for X,Y in WEST_VOLLEY:
  m.roof(rect(X-7.5,Y-11.8,X+7.5,Y+11.8),sl(.024),'609289',SPORT)
  m.roof(rect(X-4.5,Y-9,X+4.5,Y+9),sl(.036),'b46e59',SPORT)
  paint(court(X,Y,9,18),.067)
  for q in (-3,0,3):paint([(X-4.5,Y+q),(X+4.5,Y+q)],.067)
 for X,Y in WEST_BASKET:
  m.roof(Polygon(court(X,Y,14,28)),sl(.03),'b16c50',SPORT)
  paint(court(X,Y,14,28),.095);paint([(X-7,Y),(X+7,Y)],.095)
  p=ring(X,Y,1.92,1.92,20);paint(p+[p[0]],.08)
  for a in [-1,1]:
   Q=Y+a*14
   paint(court(X,Q-a*2.8,4.7,5.6),.095)
   m.col(X,Q+a,z(X,Q),.11,3.7,'427363',6,m=METAL)
   m.box(X,Q,z(X,Q)+2.9,1.8,.12,1.24,'f9ead2',m=SPORT)
 for xx in (-384,-348):
  # Leave a real gate at the approach between basketball and volleyball.
  runs=[(260.5,356.),(360.,425.5)] if xx==-384 else [(260.5,425.5)]
  for low,high in runs:
   for yy in np.linspace(low,high,round((high-low)*7/33)+1):
    m.col(xx,yy,z(xx,yy),.074,3.5,'485f4f',5,m=METAL)
   m.beam((xx,low,z(xx,low)+3.5),(xx,high,z(xx,high)+3.5),.078,'485f4f',4,METAL)
 ob.extend(east_grounds(m))
 m.group('03 · 简易足球场')
 ob.append(rect(-172,-14,-78,44));m.roof(ob[-1],sl(.025),'b59966',SPORT)
 paint(court(-125,15,90,52),.19);paint([(-125,-11),(-125,41)])
 p=ring(-125,15,7,7);paint(p+[p[0]])
 return unary_union(ob)
