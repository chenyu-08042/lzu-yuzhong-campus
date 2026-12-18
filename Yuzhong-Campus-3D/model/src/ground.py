"""Ground, planting beds, reference-aligned roads, athletics. No image textures."""
from mesh import *
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import gaussian_filter
from shapely.ops import unary_union
import shapely
layout=json.load(open(D/'layout.json',encoding='utf8'))
fields={k:(n,t,v) for k,n,r,t,v in layout}
border=Polygon(fields[464554875][2])
rel=np.load(D/'relief.npz')
# Relative vertical datum: ~1739m. Flatten the central campus under building footprints
# against an inclined plane derived from general DEM trend (not under individual trees).
relief=RegularGridInterpolator((rel['y'][::-1],rel['x']),gaussian_filter(rel['height'][::-1].copy(),.62)-1739,bounds_error=False,fill_value=12.)
# Robust grade fit to the Copernicus DSM. Roads and plazas break at the same knots.
GRADE_X=[-550.,-429.,-70.,256.,735.]
GRADE_H=[25.24,18.83,13.37,10.71,7.54]
GRADE_Y=[-510.,-176.,-49.,445.]
GRADE_D=[4.72,.25,-.30,-6.61]
def roadz(x,y):
 return np.interp(x,GRADE_X,GRADE_H)+np.interp(y,GRADE_Y,GRADE_D)

def blendmask(x,y):
 b=np.maximum(np.maximum((-470-x)/310.,(x-755)/350.),np.maximum((y-440)/290.,(-510-y)/320.))
 b=np.clip(b,0,1);return b*b*(3-2*b)
def topo(x,y):
 b=blendmask(x,y)
 return roadz(x,y)*(1-b)+relief((y,x))*b
def z(x,y):
 if -470<=x<=755 and -510<=y<=440:return roadz(x,y)
 return float(topo(x,y))
def sl(d=0):
 return lambda x,y:z(x,y)+d
def stamp(m,pg,c,d=0,mat=ROAD):
 # split flat interiors over west ridge into smaller continuous fitted triangles
 if pg.is_empty:return
 if pg.bounds[0]<-470 or pg.bounds[2]>755 or pg.bounds[1]<-510 or pg.bounds[3]>440:
  for poly in pts(pg):
   ext=poly.bounds
   if max(ext[2]-ext[0],ext[3]-ext[1])>20:
    x,y,w,h=ext; nx=math.ceil((w-x)/18);ny=math.ceil((h-y)/18)
    for i in range(nx):
     for j in range(ny):
      ll=poly.intersection(rect(x+(w-x)*i/nx,y+(h-y)*j/ny,x+(w-x)*(i+1)/nx,y+(h-y)*(j+1)/ny))
      m.roof(ll,sl(d),c,mat)
   else:m.roof(poly,sl(d),c,mat)
 else:m.roof(pg,sl(d),c,mat)
def terrain(m):
 m.group('00 · 萃英山与榆中盆地 | DEM / terrain')
 R=np.random.default_rng(8)
 def grid(q):
  return np.r_[np.arange(-4500,-2300,90),np.arange(-2300,-1300,45),np.arange(-1300,-800,19),np.arange(-800,820,q),np.arange(820,1800,34),np.arange(1800,4500,90)]
 xs,ys=np.unique(np.r_[grid(17),GRADE_X]),np.unique(np.r_[grid(18),GRADE_Y])
 xs=np.r_[xs[xs<-1356],np.arange(-1356,-768,6),xs[xs>-768]]
 ys=np.unique(np.r_[ys[ys<-348],np.arange(-348,456,5),ys[ys>456],GRADE_Y])
 X,Y=np.meshgrid(xs,ys)
 Z=topo(X,Y)-.05;H,W=Z.shape
 # Loess ridges. Base signal is Copernicus, sub-grid shading suggests planted and raw slopes.
 steep=np.hypot(*np.gradient(Z,ys,xs))
 ridge=blendmask(X,Y)*np.clip((Z-28)*.008+steep*.9,0,1)
 Z+=ridge*(1.5*np.sin(X/36+Y/14)+1.9*np.sin((X-Y)/38)+R.normal(0,1,X.shape))
 # Hand-interpreted eroded ribs on the Copernicus surface; deliberately taper out
 # at its foot, keeping the access terraces at the same grade.
 west=np.clip((-780-X)/127,0,1)*np.clip((X+1470)/176,0,1)*np.clip((588-np.abs(Y-20))/160,0,1)
 wv=Y+.187*X+17*np.sin(.016*X-.012*Y)+6*np.cos(.022*X+.043*Y)
 draw=np.abs(np.sin(wv/29.7))**.49*.68+np.abs(np.cos(wv/10.7+.014*X))**.58*.32
 Z+=west*(draw-.765)*38.0
 # Peripheral service cuts are graded after erosion. Suppress the procedural
 # gullies around the route network, also on the approach to the hillside.
 from streets import street_geometry
 routes=street_geometry()
 allpaths=unary_union([LineString(r['points']).buffer(26.3+r['width']/2,quad_segs=4) for r in routes if any(x< -443 or x>725 or y< -485 or y>417 for x,y in r['points'])])
 shapely.prepare(allpaths)
 cut=shapely.contains_xy(allpaths,X,Y)&(blendmask(X,Y)>0.)
 Z[cut]=topo(X[cut],Y[cut])-.10-.227*np.sqrt(blendmask(X[cut],Y[cut]))
 Z[cut]-=.16*np.exp(-((X[cut]+569.74)/33.)**2-((Y[cut]-197.06)/34.)**2)
 v=np.c_[X.ravel(),Y.ravel(),Z.ravel()]
 base=np.arange(H*W).reshape(H,W)[:-1,:-1].ravel()
 f=np.vstack([np.c_[base,base+1,base+W+1],np.c_[base+W+1,base+W,base]])
 xc,yc,zc=v[f].mean(1).T
 dark=np.sqrt((xc+60)**2+(yc+30)**2)
 variation=np.sin(xc/36+.2)*np.cos(yc/18)+np.sin(xc/44+yc/71)+R.normal(0,.35,len(f))
 t=np.clip(ridge.ravel()[f].mean(1)+.12*variation,0,1)
 earth=np.c_[176+15*variation,141+12*variation,98+8*variation]
 scrub=np.c_[98+10*variation,119+8*variation,78+7*variation]
 distal=np.where((t<.45)[:,None],np.array([153,149,100]),earth)
 distant=np.where(((np.sin(yc/44)+np.sin(xc/116)+np.cos(yc/12)+variation*.7>1.4)&(xc<-620))[:,None],scrub,distal)
 # Narrow patches of silver loess cut across dark planted fan slopes.
 west2=west.ravel()[f].mean(1)
 cf=draw.ravel()[f].mean(1)
 slopeveg=np.sin(yc/18.8+.012*xc)+.55*np.sin(yc/4.4+.008*xc)+.33*np.sin(zc/1.65)
 margin=1.18*np.sin(yc/41+xc/156)+.58*np.cos(yc/19.3-.010*xc)
 intensity=np.clip(.43+.69*slopeveg+.42*margin+.94*(1.-cf)+R.normal(0,.13,len(f)),0,1)
 tex=R.uniform(.87,1.16,len(f))[:,None]
 pale=np.c_[157+27*cf,135+24*cf,108+22*cf]
 grove=np.c_[55+17*variation,83+16*variation,53+13*variation]
 dry=np.c_[94+12*variation,110+10*variation,67+7*variation]
 green=grove*np.clip((zc-44)/150,0,1)[:,None]+dry*(1-np.clip((zc-44)/150,0,1)[:,None])
 westcols=(pale*(1-intensity[:,None])+green*intensity[:,None])*tex
 # A clear, lighter planting field is visible around both dark strokes.
 for yc0,zc0 in [(-145,119),(217,130)]:
  patch0=np.maximum(0.,1.-(np.maximum(abs(yc-yc0)/67.,abs(zc-zc0)/56.)-.72)*2.36)
  patch0=np.clip(patch0,0,1)**1.5
  westcols=westcols*(1-.63*patch0[:,None])+np.array([133.,141.,95.])*.63*patch0[:,None]*tex
 distant=distant*(1-west2[:,None])+westcols*west2[:,None]
 near=np.c_[126+5*variation,153+5*variation,82+4*variation]
 farr=np.clip(np.maximum(np.maximum((-520-xc)/150,(xc-675)/130),np.maximum((yc-435)/100,(-515-yc)/100)),0,1)
 cols=np.clip(near*(1-farr[:,None])+distant*farr[:,None],0,255).astype('u1')
 m.blocks.append((v.astype('f4'),f.astype('i4'),cols,np.full(len(f),m.gid,'i4'),np.full(len(f),TERRAIN,'u1')))
 # Two characters planted into the mountain; camera looking west reads y going from south to north.
 m.group('00a · 萃英山 | 兰大植被字 / interpreted terraces')
 def sample_h(a,b):
  # Fit the actual triangulated western slope, not a vertical, hovering label.
  ix=int(np.searchsorted(xs,a))-1;iy=int(np.searchsorted(ys,b))-1
  fx=(a-xs[ix])/(xs[ix+1]-xs[ix]);fy=(b-ys[iy])/(ys[iy+1]-ys[iy])
  A=Z[iy,ix];B=Z[iy,ix+1];C=Z[iy+1,ix+1];D0=Z[iy+1,ix]
  return A+(B-A)*fx+(C-B)*fy if fx>fy else A+(D0-A)*fy+(C-D0)*fx
 # Fit every outlying tree root to exactly this mesh, including the added eroded ribs.
 m.ground_z=sample_h
 # No font stamp: build the lanes of planted trees then lower each span
 # onto the triangulated hillside. The taper towards the crest is deliberate.
 bands=[
  [[(-21,33),(-14,24)],[(19,33),(13,24)],[(-36,10),(36,10)],[(-33,-6),(33,-6)],[(-43,-27),(43,-27)]],
  [[(-33,10),(33,10)],[(1,33),(1,15),(-2,0),(-13,-16),(-28,-25),(-37,-27)],[(1,9),(8,-4),(20,-17),(36,-28)]]]
 from scipy.interpolate import RegularGridInterpolator as Interp
 rng=random.Random(109)
 for k,(cy,cz,xmin) in enumerate([(-145,119,-1227.),(217,130,-1115.)]):
  stroke=unary_union([LineString(l).buffer((5.66 if not k else 5.59),quad_segs=2,cap_style=1,join_style=1) for l in bands[k]])
  ys0=np.linspace(-53,53,107)
  z0=np.arange(-45,46,1.)
  xtab=np.zeros((len(ys0),len(z0)))
  for i,yy in enumerate(ys0):
   scan=np.linspace(-788,xmin,111);hh=np.array([sample_h(a,yy+cy) for a in scan])
   smoothed=gaussian_filter(hh,2.8);mono=np.maximum.accumulate(smoothed)
   xtab[i]=np.interp(cz+z0,mono,scan)
  xtab=gaussian_filter(xtab,[4.,4.])
  def point(u,v):
   yy=cy+u;cx=xtab[int(np.clip(round(u)+53,0,106)),int(np.clip(round(v)+45,0,90))]
   return cx,yy,sample_h(cx,yy)
  for t in range(-46,46,2):
   for h0 in range(-36,38,2):
    if not stroke.covers(Point(t+1,h0+1)):continue
    # Rows of small clipped shrubs create the full-bodied, irregular planted strokes.
    a,b,c,d=[point(t+u,h0+v) for u,v in [(0,0),(2,0),(2,2),(0,2)]]
    def top(r):return r[0]+1.44,r[1],r[2]+1.41
    m.quad(top(a),top(b),top(c),top(d),rng.choice(['0b2f13','102913','093115','11401e']),LEAF)
    xx,yy,zz=point(t+1,h0+1)
    m.col(xx+1.12,yy,zz-.48,1.67,rng.uniform(2.09,3.18),rng.choice(['0a2e11','092717','09271b','063216']),5,.83,LEAF,rng.random())
 # Additional irregular clumps on ribs. Do not obscure the emblems.
 m.group('00c · 萃英山 / planted ridges')
 xx=-1262.
 for i in range(670):
  xx,yy=rng.uniform(-1288,-813),rng.uniform(-407,523)
  zz=sample_h(xx,yy)
  if zz<49 or zz>217:continue
  if (abs(yy+145)<60 and 71<zz<168) or (abs(yy-217)<60 and 82<zz<178):continue
  clr=rng.choice(['335531','395937','34543a','335431','425f34','526f3f'])
  for n in range(rng.choice([1,2,3,3,5,6,7])):
   ax=xx+rng.uniform(-6.8,6.8);ay=yy+rng.uniform(-4.9,4.9)
   h=rng.uniform(2.65,6.86)
   m.col(ax,ay,sample_h(ax,ay)-1.32,rng.uniform(1.82,3.4),h,clr,6,rng.uniform(.51,1.15),LEAF,rng.random()*3)
 # No speculative parcel overlays outside campus; smooth terrain continues to the horizon.

def roads(m):
 from streets import build
 return build(m)
def athletics(m):
 ob=[]
 def slot(x,y,w,h):
  t=LineString([(x,y-(h-w)/2),(x,y+(h-w)/2)]).buffer(w/2,quad_segs=24)
  return t
 def paint(path,width=.15,d=.076,c='f8ecd5'):m.path(path,width,sl(d),c,SPORT)
 def court(x,y,w,h):
  return [(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2),(x-w/2,y-h/2)]
 for name,x,y,w,h in [('东区田径场',607,180,96,176),('西区田径场',-446,341.5,94,168),('南部运动场',262,-436,105,122)]:
  m.group('03 · '+name+' / athletics')
  ob.append(rect(x-w/2-6,y-h/2-5,x+w/2+6,y+h/2+5))
  if name=='南部运动场':
   m.roof(rect(x-w/2,y-h/2,x+w/2,y+h/2),sl(.018),'bf644c',SPORT)
   m.roof(rect(x-27,y-38,x+27,y+38),sl(.025),'559765',SPORT)
   paint(court(x,y,51,74));paint([(x-25.5,y),(x+25.5,y)])
   g=ring(x,y,6.7,6.7,28);paint(g+[g[0]])
   for dx in [-1,1]:
    for k in range(4):paint(court(x+dx*39.4,y-42+k*28,14.3,23.7),.1)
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
 # north ball courts and simple pitch
 for x,y,nx,ny,w,h,name in [(-366,343,2,5,18,33,'西区篮球场'),(353,154,3,2,19,33,'东区篮球场'),(129,239,6,1,21,34,'网球场'),(579,16,3,1,21,36,'球场')]:
  m.group('03 · '+name)
  ob.append(rect(x-nx*w/2-1,y-ny*h/2-2,x+nx*w/2+1,y+ny*h/2+2))
  m.roof(ob[-1],sl(.015),'638b86',SPORT)
  for i in range(nx):
   for j in range(ny):
    X,Y=x+(i-.5*(nx-1))*w,y+(j-.5*(ny-1))*h
    ww,hh=w-4,h-5
    m.roof(Polygon(court(X,Y,ww,hh)),sl(.03),'b16c50' if '篮球' in name else '57828d',SPORT)
    paint(court(X,Y,ww,hh),.095);paint([(X-ww/2,Y),(X+ww/2,Y)],.095)
    if '篮球' in name:
     p=ring(X,Y,1.92,1.92,20);paint(p+[p[0]],.08)
     for a in [-1,1]:
      Q=Y+a*hh/2
      paint(court(X,Q-a*2.8,4.7,5.6),.095)
      m.col(X,Q+a,z(X,Q),.11,3.7,'427363',6,m=METAL)
      m.box(X,Q,z(X,Q)+2.9,1.8,.12,1.24,'f9ead2',m=SPORT)
  for dx in [-1,1]:
   for dy in range(ny*7+1):
    xx=x+dx*nx*w/2; yy=y+(dy/7-ny*.5)*h
    m.col(xx,yy,z(xx,yy),.074,3.5,'485f4f',5,m=METAL)
   m.beam((xx,y-ny*h/2,z(xx,y-ny*h/2)+3.5),(xx,y+ny*h/2,z(xx,y+ny*h/2)+3.5),.078,'485f4f',4,METAL)
 m.group('03 · 简易足球场')
 ob.append(rect(-172,-14,-78,44));m.roof(ob[-1],sl(.025),'b59966',SPORT)
 paint(court(-125,15,90,52),.19);paint([(-125,-11),(-125,41)])
 p=ring(-125,15,7,7);paint(p+[p[0]])
 return unary_union(ob)
