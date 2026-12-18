"""Compact scene mesh writer. Right handed +X east, +Y north, +Z up, metres. All colours sRGB."""
import numpy as np, json, os, math, random, sys
from pathlib import Path
from math import sin,cos,pi,sqrt,atan2,hypot
from functools import lru_cache
from shapely.geometry import Polygon,LineString,Point,box as rect,MultiPolygon
from shapely.geometry.polygon import orient
import mapbox_earcut
D=Path(__file__).resolve().parent
O=D.parent/'out'
O.mkdir(exist_ok=True)
MASON,GLASS,WATER,LEAF,TERRAIN,LIGHT,ROAD,METAL,TYPE,SPORT=range(10)
@lru_cache(4096)
def colour(c):
 if isinstance(c,str): return tuple(bytes.fromhex(c.strip('#')))
 return c
def tone(c,q):
 return tuple(min(255,int(max(0,x*q))) for x in colour(c))
def blend(a,b,t):
 return tuple(int(x*(1-t)+z*t) for x,z in zip(colour(a),colour(b)))
def vec(a,b):
 return cos(a),sin(a)
def pts(poly):
 if poly.is_empty: return
 if poly.geom_type=='Polygon':
  if poly.area>1e-4: yield orient(poly,1.)
 elif hasattr(poly,'geoms'):
  for q in poly.geoms: yield from pts(q)
def tri(poly):
 rings=[list(k.coords)[:-1] for k in [poly.exterior,*poly.interiors]]
 p=np.array([v for r in rings for v in r],dtype=np.float64)
 f=mapbox_earcut.triangulate_float64(p,np.cumsum([len(k) for k in rings],dtype=np.uint32)).reshape(-1,3)
 return p,f,rings
def densify(path,step):
 res=[]
 for a,b in zip(path[:-1],path[1:]):
  n=max(1,math.ceil(hypot(b[0]-a[0],b[1]-a[1])/step))
  for i in range(n):res.append((a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n))
 return res+[path[-1]]
def ring(x,y,rx,ry,n=32):
 return [(x+rx*cos(a*2*pi/n),y+ry*sin(a*2*pi/n)) for a in range(n)]
class Model:
 def __init__(self):
  self.v=[];self.f=[];self.c=[];self.g=[];self.m=[];self.labels=[];self.blocks=[];self.rng=random.Random(123457);self.glyph={};self.G='';self.group('Landscape')
  if (D/'glyphs.json').exists():self.glyph=json.load(open(D/'glyphs.json',encoding='utf8'))
 def group(self,name):
  if len(self.f)>18000:self.flush()
  if name not in self.labels:self.labels.append(name)
  self.gid=self.labels.index(name);self.G=name
 def flush(self):
  if not self.f:return
  self.blocks.append(tuple(np.asarray(a,dtype=d) for a,d in zip((self.v,self.f,self.c,self.g,self.m),('f4','i4','u1','i4','u1'))))
  self.v=[];self.f=[];self.c=[];self.g=[];self.m=[]
 def surface(self,p,fs,c,m=0):
  idx=len(self.v); self.v.extend(p)
  self.f.extend((idx+i,idx+j,idx+k) for i,j,k in fs)
  self.c.extend([colour(c)]*len(fs));self.g.extend([self.gid]*len(fs)); self.m.extend([m]*len(fs))
 def quad(self,a,b,c,d,t,m=0):
  k=len(self.v);self.v.extend((a,b,c,d));self.f.extend(((k,k+1,k+2),(k,k+2,k+3))); t=colour(t)
  self.c.extend((t,t));self.g.extend((self.gid,self.gid));self.m.extend((m,m))
 def box(self,x,y,z,w,d,h,c,a=0,m=0,cap=None):
  co,si=cos(a),sin(a); dx,dy=.5*w*co,.5*w*si;ex,ey=-.5*d*si,.5*d*co
  p=[(x-dx-ex,y-dy-ey,z),(x+dx-ex,y+dy-ey,z),(x+dx+ex,y+dy+ey,z),(x-dx+ex,y-dy+ey,z)]
  self.surface(p+[(xx,yy,z+h) for xx,yy,_ in p],BOX,c,m)
  if cap:self.c[-2:]=[colour(cap)]*2
 def col(self,x,y,z,r,h,c,n=10,rtop=None,m=0,a=0):
  r2=r if rtop is None else rtop
  p=[(cos(i*2*pi/n+a),sin(i*2*pi/n+a)) for i in range(n)]
  self.surface([(x+dx*r,y+dy*r,z) for dx,dy in p]+[(x+dx*r2,y+dy*r2,z+h) for dx,dy in p],cyl(n),c,m)
 def beam(self,p,q,r,c,n=6,m=0,r2=None):
  x,y,z=p;X,Y,Z=q;dx=X-x;dy=Y-y;dz=Z-z;l=sqrt(dx*dx+dy*dy+dz*dz)
  if l<1e-5:return
  d=hypot(dx,dy);ex,ey=(-dy/d,dx/d) if d>1e-5 else (1,0)
  bx,by,bz=-dz*ey/l,dz*ex/l,(dx*ey-dy*ex)/l
  rots=[(ex*u+bx*v,ey*u+by*v,bz*v) for u,v in circle(n)]
  if r2 is None:r2=r
  self.surface([(x+a*r,y+b*r,z+t*r) for a,b,t in rots]+[(X+a*r2,Y+b*r2,Z+t*r2) for a,b,t in rots],cyl(n),c,m)
 def roof(self,poly,z,c,m=0):
  for pg in pts(poly):
   p,f,_=tri(pg)
   self.surface([(x,y,z(x,y) if callable(z) else z) for x,y in p],f.tolist(),c,m)
 def extrude(self,poly,z,h,c,m=0,roof=None):
  for pg in pts(poly):
   p,f,r=tri(pg); n=len(p)
   self.surface([(a,b,z) for a,b in p]+[(a,b,z+h) for a,b in p],f[:,::-1].tolist()+(f+n).tolist(),c,m)
   if roof and len(f): self.c[-len(f):]=[colour(roof)]*len(f)
   for ring in r:
    for (x,y),(u,v) in zip(ring,ring[1:]+ring[:1]):self.quad((x,y,z),(u,v,z),(u,v,z+h),(x,y,z+h),c,m)
 def path(self,points,w,z,c,m=ROAD,step=0):
  p=densify(points,step) if step else points
  ends=[]
  for i,(x,y) in enumerate(p):
   a,b=p[max(0,i-1)],p[min(i+1,len(p)-1)]
   l=hypot(b[0]-a[0],b[1]-a[1]) or 1
   dx,dy=-(b[1]-a[1])/l*w*.5,(b[0]-a[0])/l*w*.5
   q=[(x+k*dx,y+k*dy,z(x+k*dx,y+k*dy) if callable(z) else z) for k in [-1,1]]
   if ends:self.quad(ends[0],q[0],q[1],ends[1],c,m)
   ends=q
 def letters(self,txt,center,direction,size,advance,c,m=TYPE):
  # direction is horizontal reading direction. Facing -y if direction=0; +x if pi/2.
  x,y,z=center; dx,dy=cos(direction),sin(direction)
  for j,ch in enumerate(txt):
   if ch==' ':continue
   if ch not in self.glyph:
    self.glyph[ch]=glyph(ch)
   for p,f in self.glyph[ch]:
    shift=(j-.5*len(txt)+.5)*advance
    self.surface([(x+dx*(a*size+shift),y+dy*(a*size+shift),z+b*size) for a,b in p],f,c,m)
 def arrays(self):
  self.flush(); offset=0;buf=[]
  for V,F,C,G,M in self.blocks:
   buf.append((V,F+offset,C,G,M));offset+=len(V)
  V,F,C,G,M=[np.concatenate(a) for a in zip(*buf)]
  ok=np.empty(len(F),bool)
  for i in range(0,len(F),160000):
   p=V[F[i:i+160000]]
   ok[i:i+160000]=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)>1e-8
  return dict(vertices=V,faces=F[ok],colors=C[ok],groups=G[ok],materials=M[ok],labels=np.asarray(self.labels))
 def save(self,name='campus'):
  v=self.arrays()
  tower_palette(v)
  target=O/(name+'.npz')
  with open(str(target)+'.tmp','wb') as f:np.savez(f,**v)
  os.replace(str(target)+'.tmp',target)
  with open(D/'glyphs.json','w',encoding='utf8') as f:json.dump(self.glyph,f,ensure_ascii=False,separators=(',',':'))
  print(target,len(v['vertices']),'vertices,',len(v['faces']),'triangles,',len(self.labels),'groups',flush=True)
BOX=[(0,2,1),(0,3,2),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7),(4,5,6),(4,6,7)]
@lru_cache(None)
def cyl(n):
 return [(i,(i+1)%n,(i+1)%n+n) for i in range(n)]+[(i,(i+1)%n+n,i+n) for i in range(n)]+[(0,i+1,i) for i in range(1,n-1)]+[(n,n+i,n+i+1) for i in range(1,n-1)]
@lru_cache(None)
def circle(n):
 return [(cos(i*2*pi/n),sin(i*2*pi/n)) for i in range(n)]
@lru_cache(1)
def font():
 from fontTools.ttLib import TTFont
 return TTFont('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc',fontNumber=2)
def glyph(ch):
 from fontTools.pens.basePen import BasePen
 class Pen(BasePen):
  def _moveTo(self,p):self.path=[p]
  def _lineTo(self,p):self.path.append(p)
  def _curveToOne(self,b,c,d):
   a=self._getCurrentPoint()
   for t in [.25,.5,.75,1.]:
    u=1-t; self.path.append(tuple(a[k]*u**3+3*b[k]*u*u*t+3*c[k]*u*t*t+d[k]*t**3 for k in (0,1)))
  def _closePath(self):self.rings.append(self.path)
  def _endPath(self):self._closePath()
 f=font();gs=f.getGlyphSet();pn=Pen(gs);pn.rings=[];gs[f.getBestCmap()[ord(ch)]].draw(pn)
 res=Polygon()
 for p in pn.rings:
  if len(p)>2:res=res.symmetric_difference(Polygon(p).buffer(0))
 out=[]
 for pg in pts(res.simplify(1.4,True)):
  p,t,_=tri(pg);out.append((np.round((p-[500,385])/1000.,5).tolist(),t.tolist()))
 return out
if __name__=='__main__':
 m=Model();m.letters('天山堂昆仑堂兰州大学学24博物馆安亭大道树帜大道秦岭堂陇山堂至公楼兰大',(0,0,0),0,1,1,'ffffff');m.save('glyph_check')

def tower_palette(a):
 # 2025 east aerial: ivory face. West-facing view on the 2026 school page:
 # brick-red face below a slender spire. These are visual cues, not surveyed finish data.
 for i,k in enumerate(a['labels']):
  if not k.startswith('16 · 至公楼'):continue
  g=np.flatnonzero(a['groups']==i); P=a['vertices'][a['faces'][g]]; 
  gi=g[(P[:,:,0].mean(axis=1)>379.75)&(P[:,:,2].mean(axis=1)>25)]
  for mat,cream in [('a85e4f','e2ddd0'),('c58f77','eee9dc'),('83453b','beb7a9'),('a46c55','e5dfce'),('bb7962','ece7d8'),('c58567','f1e9dc')]:
   q=gi[np.all(a['colors'][gi]==colour(mat),axis=1)]
   a['colors'][q]=colour(cream)
