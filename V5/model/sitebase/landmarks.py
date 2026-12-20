"""Individually art-directed exterior meshes in a shared public-plan coordinate frame."""
from ground import *
from shapely import affinity
from math import radians
IVORY='e6dec9'; BONE='f5eddf';BRICK='ab6048'; LATTE='c3ae93'; WINDOW='365064'; TEAL='4f7e83'; FRAME='daceb9'; TRIM='ebdfc7'
class Face:
 """Coordinates along the readable horizontal, out from wall, and up."""
 def __init__(self,m,x,y,base,ang):
  self.m=m;self.x=x;self.y=y;self.z=base;self.a=ang;self.u=cos(ang);self.v=sin(ang)
 def xyz(self,l=0,d=0,h=0):
  return self.x+self.u*l+self.v*d,self.y+self.v*l-self.u*d,self.z+h
 def block(self,x,d,z,w,b,h,c,mat=0,cap=None):
  self.m.box(*self.xyz(x,d,z),w,b,h,c,self.a,mat,cap)
 def plate(self,x,d,z,w,h,c,mat=0):
  a,b=x-w/2,x+w/2
  self.m.quad(self.xyz(a,d,z),self.xyz(b,d,z),self.xyz(b,d,z+h),self.xyz(a,d,z+h),c,mat)
 def beam(self,a,b,r,c,n=5,mat=METAL):
  self.m.beam(self.xyz(*a),self.xyz(*b),r,c,n,mat)
 def type(self,t,x,d,z,h,step,c):self.m.letters(t,self.xyz(x,d,z),self.a,h,step,c)
 def pane(self,x,d,z,w,h,c=None,count=3,bars=True,shade=False,detail=1):
  m=self.m
  if c is None:c=m.rng.choice([WINDOW,'536f7b','3e6370','4d6974','505f66'])
  frame='a8bab8'
  self.plate(x,d,z,w,h,'384344',0)
  self.plate(x,d+.025,z+.07,w-.13,h-.13,c,GLASS)
  if detail>=2:
   self.block(x,d+.055,z-.052,w+.18,.19,.085,'ebdfca',0)
   self.plate(x,d+.048,z+h-.17,w-.1,.11,'263c47',GLASS)
  if shade:
   width=m.rng.uniform(.19,.81)
   if m.rng.random()<.12:width=.018
   for s in [-1,1]:
    self.plate(x+s*(w/2-.088-.25*w*width),d+.066,z+.118,w*width*.5-.05 if w*width>.12 else .06,h-.27,m.rng.choice(['8bb7b5','6d9e9e','739f9e','76aeae']),GLASS)
    if detail>=2:
     for j in range(max(0,int(width*w/.39))):self.plate(x+s*(w*.5-.18-j*.18),d+.076,z+.16,.035,h-.37,'bed4c5',GLASS)
  if bars:self.plate(x,d+.088,z+h*.71,w-.05,.056,frame,METAL)
  for k in range(1,count):self.plate(x+w*(k/count-.5),d+.09,z,.052,h,frame,METAL)
  if detail>=2:
   for k in [-1,1]:
    self.block(x+k*w*.5,d+.054,z,.062,.13,h,'ece2d3',METAL)
 def grid(self,x,d,z,w,h,nx,ny,c,frame='a1afb0',r=.08,detail=False):
  self.plate(x,d,z,w,h,c,GLASS)
  for i in range(nx):
   for j in range(ny):
    self.plate(x-w*.5+(i+.5)*w/nx,d+.022,z+j*h/ny+.02,w/nx-.04,h/ny-.04,tone(c,self.m.rng.uniform(.86,1.16)),GLASS)
  for i in range(nx+1):
   xc=x-w*.5+i*w/nx
   if detail:self.block(xc,d+.064,z,r,.15,h,frame,METAL)
   else:self.plate(xc,d+.045,z,r,h,frame,METAL)
  for i in range(ny+1): self.plate(x,d+.144,z+i*h/ny,w,r,frame,METAL)
 def portal(self,x,d,z,w,h,depth,th,finish):
  for s in [-1,1]:self.block(x+s*(w-th)*.5,d,z,th,depth,h-th,finish)
  self.block(x,d,z+h-th,w,depth,th,finish)
def plain_roof(m,pg,base,h,c,roof='b3ae9f',trim='e8e1cc',kick=3):
 m.extrude(pg,base-kick,h+kick,c,roof=roof)
 ed=pg.buffer(.205,join_style=2)
 m.extrude(ed,base+h,.22,trim,roof=roof)
 m.extrude(ed.difference(pg.buffer(-.19,join_style=2)),base+h+.22,.35,trim)
def panes(m,pg,base,h,levels,skip=None,blocked=(),kind='school',detail=0):
 for part in pts(pg):
  ring=list(part.exterior.coords)
  for (x,y),(u,v) in zip(ring[:-1],ring[1:]):
   l=hypot(u-x,v-y)
   if l<4.0:continue
   a=atan2(v-y,u-x)
   if skip is not None and skip(.5*(x+u),.5*(y+v),a):continue
   F=Face(m,.5*(x+u),.5*(y+v),base,a)
   n=max(1,int((l-1.2)/(3.9 if kind=='dorm' else 4.5)))
   pitch=(l-1.7)/n;dz=(h-.45)/levels
   if l>4:F.plate(0,.04,-1.55,l,1.72,'9e907e')
   if l>15 and detail>=1:
    for h0 in (.22,h-.66):F.block(0,.09,h0,l,.26,.18,'f1ead9')
   for j in range(levels):
    y0=j*dz+.24*dz+.24
    for k in range(n):
     X=pitch*(k-(n-1)*.5)
     if blocked and blocked[0]<X<blocked[1]:continue
     c=m.rng.choice(['37505c','516973','536a71','4d626b','607c81','415869','405869','354a58','697d80'])
     width=min(pitch*(.61 if kind=='dorm' else .70),4.1)
     height=dz*.56
     if detail>=1:
      F.pane(X,.05,y0,width,height,c,3,True,False,detail)
     else:
      F.plate(X,.055,y0,width,height,c,GLASS)
      if n>2 and l>15:F.plate(X,.084,y0,.07,height,'c1c6bc',METAL)
   if kind=='dorm' and l>35:
    for k in range(-n//2+1,n//2):
     F.plate(k*pitch+(0 if n%2==0 else .5*pitch),.036,.5,.34,h-.55,'ddcbac')
def pitched(m,x,y,d,w,h,c,base,trim,a=0):
 # Hipped roof with broad folded eaves.
 F=Face(m,x,y,base,a)
 x1,x2=-w*.5,w*.5;y1,y2=-d*.5,d*.5
 inset=min(w*.45,d*.52)
 A=F.xyz(x1,y2,0); B=F.xyz(x2,y2,0); C=F.xyz(x2,y1,0); E=F.xyz(x1,y1,0); P=F.xyz(x1+inset,0,h); Q=F.xyz(x2-inset,0,h)
 m.surface([A,B,C,E,P,Q],[(0,1,5),(0,5,4),(1,2,5),(4,5,2),(4,2,3),(0,4,3)],c)
 m.c[-3:]=[tone(c,.88)]*3
 F.block(0,0,-.29,w+.12,d+.12,.29,trim);m.beam(P,Q,.12,tone(c,1.18),5)
def arc_roof(m,F,x,dep,z1,w,d,h,c,n=20,beam='e7e3d7',cap_ends=True):
 arc=[(-.5*w+i*w/n,h*math.sin(pi*i/n)+z1) for i in range(n+1)]
 for i,((a,b),(u,v)) in enumerate(zip(arc,arc[1:])):
  A=F.xyz(x+a,dep+d*.5,b);B=F.xyz(x+u,dep+d*.5,v)
  C=F.xyz(x+u,dep-d*.5,v);E=F.xyz(x+a,dep-d*.5,b)
  m.quad(A,B,C,E,tone(c,.94+.06*cos(i*.4)))
  m.beam(A,B,.12,beam,5,METAL)
  if cap_ends:
   for s in [-1,1]:
    dd=dep+d*.5*s
    m.quad(F.xyz(x+a,dd,z1),F.xyz(x+u,dd,z1),F.xyz(x+u,dd,v),F.xyz(x+a,dd,b),tone(c,.8),GLASS)
def shroud(m,F,x,d,z,w,h,d0,col):
 for s in [-1,1]:F.block(x+s*w*.5,d,z,.3,d0,h,col)
 F.block(x,d,z+h,w+.3,d0,.26,col)
def lobby(F,d0,d1,w,h,school=True):
 """Three-dimensional entrance foyer. No private room has been reconstructed."""
 # A tiled floor extends through the open leaves into a warm, illuminated entrance.
 m=F.m; midpoint=.5*(d0+d1);length=d0-d1
 F.block(0,midpoint,-.209,w,length,.209,'d9c9ad',cap='d6c4a3')
 for i in range(-int(w/1.61),int(w/1.61)+1):
  F.block(.8*i,midpoint,.004,.012,length,.005,'aa9b80')
 for i in range(1,int(length/.8)+1):
  F.block(0,d0-.8*i,.004,w,.012,.005,'a99b82')
 F.block(0,midpoint,h,w,length,.089,'d9c5a7')
 F.block(0,d1-.045,0,w,.09,h,'cea884')
 # Narrow end-wall window slats and a central illuminated panel.
 for k in range(-3,4):
  x=k*w/8.35
  F.plate(x,d1+.03,.71,w*.11,h-1.17,'72553f')
  F.plate(x,d1+.053,.79,w*.11-.09,h-1.35,'ffe0a2' if k in (-3,-1,2,3) else 'f4c58b',LIGHT)
  for j in range(2):
   F.plate(x,d1+.063,.8+(h-1.35)*(.32+.34*j),w*.11-.065,.038,'c3ac89')
 F.block(0,d1+.08,.66,w*.95,.21,.066,'eed7be')
 for side in [-1,1]:
  x=side*w*.5
  F.block(x,midpoint,0,.115,length,h,'ede3cd')
  F.block(x-side*.063,midpoint,0,.06,length,1.03,'bc754f')
  F.block(x-side*.09,midpoint,.974,.107,length,.092,'e8b888')
  F.block(x-side*.12,midpoint,0,.12,length,.113,'916247')
  for j in range(1,5):
   d=d0-length*j/4.94
   F.block(x-side*.135,d,0,.17,.161,h,'e0b588')
   F.block(x-side*.164,d,0,.21,.175,1.4,'b88561')
   F.block(x-side*.186,d,1.26,.225,.212,.096,'f0c293')
   F.block(x-side*.212,d,h*.8,.20,.132,.48,'ffe6b5',LIGHT)
  # Poster cabinet with geometric colour-block inserts.
  px=x-side*.09
  for j in range(2):
   pos=d0-length*(.31+.4*j)
   F.block(px,pos,1.28,.13,length*.159,1.29 if school else .81,'85553d')
   for n,col in enumerate(['a74732','ffeac4','527476']):
    F.block(px-side*.08,pos+length*.044*(n-1),1.39,.053,length*.038,1.08 if school else .58,col)
  # Paired ceiling lights and recessed edge tracks.
  F.block(x*.74,midpoint,h-.028,.122,length,.039,'987257')
  for i in range(5):
   d=d0-.47-length*i/5
   F.block(.403*x,d,h-.085,w*.173,.53,.088,'b09078')
   F.block(.403*x,d,h-.096,w*.16,.47,.018,'fff2c4',LIGHT)
  if school:
   F.block(x*.813,d1+1.31,.07,1.13,.77,1.07,'b27047')
   F.block(x*.813,d1+1.31,1.14,1.25,.86,.091,'eed4ac')
 # Door sill band and runner rug with discrete border.
 F.block(0,d0-.16,.006,w,.076,.016,'ae8966',METAL)
 F.block(0,d0-.92,.014,min(3.4,w*.74),1.38,.008,'794431')
 F.block(0,d0-.92,.023,min(3.27,w*.71),1.27,.005,'90513f')

def relief_letters(F,s,x,d,z,h,step,c,edge,depth=.09):
 # Cast letters on standoffs, not billboard labels.
 F.type(s,x+.012,d-.008,z-.025,h*1.04,step,'2c2f32')
 m=F.m
 for j,ch in enumerate(s):
  if ch==' ':continue
  for p,f in m.glyph[ch]:
   P=[F.xyz(x+(j-(len(s)-1)/2)*step+u*h,d,z+v*h) for u,v in p]
   Q=[F.xyz(x+(j-(len(s)-1)/2)*step+u*h,d+depth,z+v*h) for u,v in p]
   edges={}
   for tri0 in f:
    for a,b in zip(tri0,tri0[1:]+tri0[:1]):
     if (b,a) in edges:del edges[b,a]
     else:edges[a,b]=True
   for a,b in edges:m.quad(P[a],P[b],Q[b],Q[a],edge,METAL)
   m.surface(Q,f,c,TYPE)
def classroom_window(F,x,z,w,h,seed):
 # Folded cyan drapes behind two levels of pale aluminium frames and dark transoms.
 R=random.Random(seed);c=R.choice(['2f445b','2d4253','344d5a','314856'])
 F.plate(x,.074,z,w,h,'262f36')
 F.plate(x,.108,z+.086,w-.13,h-.13,c,GLASS)
 F.block(x,.124,z-.063,w+.12,.22,.097,'c9c9c1')
 F.block(x,.11,z+h-.04,w+.07,.21,.106,'ccccc9')
 fold=R.choice(['60a1ad','4d97a8','60a6b6','5697a9','65a2ad'])
 for k in [-1,1]:
  open_ratio=R.uniform(.03,.46) if R.random()>.16 else R.uniform(.59,.96)
  wid=w*(1.-open_ratio)*.475
  n=int(wid/.135)+1
  for j in range(n):
   xx=x+k*(w*.479-(j+.5)*wid/n)
   F.plate(xx,.139,z+.093,wid/n+.002,h-.23,tone(fold,R.uniform(.64,.99)+.22*(j%2)),MASON)
 for j in range(6):
  F.plate(x-w/2+j*w/5,.164,z,.075 if j in (0,5) else .053,h,'b6bcb9',METAL)
 F.plate(x,.178,z+h*.713,w,.061,'a3aeae',METAL)
 if seed%7==0:
  F.block(x+w*.27,.249,z+h*.71,w*.19,.23,.06,'707c7f',METAL)
def tian(m):
 from teaching_white import tian as make_hall
 return make_hall(m)

def front_width(m,start):
 """Fit the library corners to the two aerials, keeping the
 portal and each flight on axis. Stop this range before drawing steps.
 Only the two wings taper in, leaving the reading rooms full width."""
 for i in range(start,len(m.v)):
  x,y,u=m.v[i]
  d=y+120.
  if abs(d)<=19.276 or x< -152:continue
  inset=(abs(d)-19.276)*.178
  m.v[i]=(x,y-(inset if d>0 else -inset),u)

def kun(m):
 m.group('11 · 昆仑堂 / Kunlun Library')
 # Facade orientation follows campus guide. Western reading-room end forms a shallow curve.
 base=z(-96,-120)+4.41
 F=Face(m,-111,-120,base,pi/2)
 body=rect(-206,-154,-147,-82).union(Point(-194,-118).buffer(36,quad_segs=16))
 body=body.union(rect(-202,-160,-156,-74))
 plain_roof(m,body,base,25.95,'ded5bd','aeaa97','ebe2cc',7.15)
 panes(m,body,base,25.4,6,skip=lambda x,y,a:x> -148,detail=0)
 # Repeating arced reading-room spandrels; these facets face the running lane.
 for ii in range(27,45):
  a=(ii+.5)*pi/32
  side=Face(m,-194+35.955*cos(a),-118+35.955*sin(a),base,a+pi/2)
  for j in range(6):
   h0=.91+4.223*j
   side.pane(0,.081,h0,2.64,2.29,'4b7179',3,True,False,1)
   side.block(0,.091,h0-.35,3.528,.261,.28,'f3e8c9')
   side.plate(0,.079,h0+2.37,3.455,.42,'c9b085')
  side.block(-1.645,.109,-.14,.241,.39,25.74,'f1e3c7')
  side.plate(0,.09,-1.44,3.52,1.53,'b7a180')
 wing_start=len(m.v)
 # Lattice above reading rooms.
 F.block(0,-32,25.9,29,18,.64,'bfc1b3',cap='cdd0c2')
 for j in range(10):F.block(-12.6+2.8*j,-32,26.53,2.35,15.4,.27,'7a9799',GLASS)
 for side in (-1,1):
  # Recessed loggias at ground level; 3 bays beyond each portal cheek.
  cx=side*31.22; cc=side*28.62
  F.block(cc,-19,4.35,28.8,38,24.,'dfdcd1',cap='bab6a6')
  F.block(cc,-21.88,-6.6,28.8,32.24,10.95,'cdc8b9',cap='bab6a6')
  F.block(cc,-19,28.35,29.16,38.5,.32,'efeadb')
  for j in range(4):
   by=6.91+j*5.51
   for i in range(3):
    F.grid(cx+side*((-9.88,-2.29,6.93)[i]),.097,by,(3.17,6.49,6.51)[i],2.23,2 if not i else 4,2,'244263','526474',.069)
   F.grid(cx,.081,by+2.75,22.63,.84,15,1,'2c4d6c','6e818a',.042)
   for edge in (-.139,2.38,3.67):
    F.block(cx,.403,by+edge,22.93,1.11,.18,'ebe6dc',cap='f4f2df')
  F.grid(cx,-5.719,-.68,22.78,4.63,13,3,'182b3f','66787d',.12)
  F.block(cx,-2.18,-6.97,22.95,7.32,6.09,'c9c4b9',cap='d5d0bb')
  for x0 in (-11.12,-3.7,4.4,11.02):F.block(cx+x0,.09,-1.08,1.48,.94,5.49,'dfdcd1')
  F.block(cc,.12,4.32,28.96,.32,2.53,'e5e2db')
  # Flush joints remain on the stone, never across an air opening.
  for j in range(18):
   F.plate(cc,.014,4.59+j*1.389,28.8,.015,'bbb8af')
  fy=-120+side*43.02
  S=Face(m,-130,fy,base,pi if side>0 else 0)
  for j in range(6):
   for i in range(8):
    if not j and ((side<0 and i==7) or (side>0 and i==0)):continue
    S.pane(-16.3+i*4.65,.064,.77+j*4.59,2.26,2.7,'566c72',2,False,False,1)
  for i in range(8):
   F.plate(cc-12.42+i*3.54,.026,4.48,.022,23.88,'b5b6a5')
 # Real open monumental portal with nested recessed lintel.
 for x in [-16.65,16.65]:F.block(x,-3.75,-7.6,5.2,9.1,36.38,'e8e1cd')
 F.block(0,-4.05,21.75,33.4,9.68,7.05,'e7dfcb')
 F.block(0,.84,21.87,27.94,.46,.38,'bdb5a2')
 for side in (-1,1):
  for i in range(5):F.plate(side*(3.69+2.19*i),.831,23.06,.45,3.44,'304452',GLASS)
 for r in [1.62,1.39]:
  pts0=[(r*cos(a*pi/18),.902,24.99+r*sin(a*pi/18)) for a in range(37)]
  for p,q in zip(pts0,pts0[1:]):F.beam(p,q,.067,'b4a27f',5,MASON)
 F.type('兰大',0,.939,24.95,1.02,1.05,'a18f6e')
 F.block(0,-5.21,9.53,28.5,3.57,3.71,'7d8995')
 relief_letters(F,'崐崘堂',0,-3.33,11.375,3.26,5.81,'fbf9eb','3b3b39',.23)
 F.block(0,-12.5,-1.2,28.36,17.55,1.23,'cfc4ae')
 for x in [-6.28,6.28]:
  F.block(x,-5.2,.02,1.67,3.86,9.52,'e1d8c4')
  F.block(x,-3.159,.18,.18,.18,9.18,'555955')
 F.grid(0,-11.75,.032,28.44,9.77,18,7,'284969','819aa5',.104,True)
 # Recessed doors, shadow pockets and glass windbreak.
 F.block(0,-11.5,-.19,8.24,3.51,2.98,'18323d',METAL)
 F.grid(0,-9.737,.014,7.89,2.6,7,1,'294659','829292',.094,True)
 for x in (-3.2,1.91,2.62):F.plate(x,-9.532,.11,.096,1.44,'a8b2a6',METAL)
 for sg in [-1,1]:
  F.block(sg*12.57,-5.5,-1.7,3.27,7.64,2.48,'aaa897')
  for i in (0,1,2):
   F.block(sg*12.53,-5.74,.83+i*.17,3.03,6.49,.029,'727875',METAL)
  for j in range(5):F.block(sg*11.1,-8.71+j*1.56,.75,.056,.07,.81,'7c8079',METAL)
 F.grid(0,-22.63,11.96,28.5,8.33,20,7,'254369','8da1a8',.116)
 for x in (-5.56,5.56):F.block(x,-22.417,10.44,.87,.51,10.06,'d8d9cf')
 F.block(0,-22.2,20.22,28.45,1.23,4.72,'dddcd3')
 for j in range(3):F.plate(0,-21.55,20.93+j*1.26,28.,.027,'adafa8')
 F.block(0,-13.32,24.35,28.89,15.8,.61,'b0b5ae')
 F.block(0,-12.89,12.41,27.97,17.19,.21,'929b8c')
 for x in (-13.95,13.95):F.block(x,-15.47,9.1,.52,14.81,15.56,'e7dfce')
 for j in range(5):
  F.block((j-2)*1.11,-22.482,18.51,.987,.24,.86,'213340',GLASS)
 F.block(0,-28,0,28.9,10.65,24.97,'e1d8c6')
 for i in range(7):F.block(-11.56+i*3.88,-21.29,24.97,1.21,19.68,.46,'f1ecdc')
 # The raised outer library wings and rear crown are visible over the portal from the central axis.
 for side in (-1,1):
  cx=side*42.74
  F.block(cx,-55.23,-1.66,8.98,23.81,29.24,'ded6c1',cap='bcb8ae')
  F.block(cx,-55.2,27.54,9.24,24.04,.43,'e4dbcb')
  for k in range(4):
   F.plate(cx-3.5+2.34*k,-43.23,20,1.0,5.72,'464d53',GLASS)
  for i in range(12):
   xx=side*(13.705)
   hi=13.49+(i%3)*.028;dep=-7.6-i*1.51
   F.block(xx,dep,hi,.28,.67,2.72,'394f54',GLASS)
   F.block(xx,dep,hi+3.38,.28,.67,2.64,'394f54',GLASS)
 # Set-back parapet above the two wings and a deep rectangular clerestory,
 # visible in the snow views 173139-04 and 099746-03.
 A=Face(m,-152.31,-120.,base,pi/2)
 # A north-south beam, a genuine central opening, and two arrays of
 # recessed vertical slots. Front corner returns screen the roof plant.
 ash='deddd6'
 A.block(0,-5.5,25.23,88.4,11.64,4.23,ash,cap='b6b4ac')
 A.block(0,-.28,29.23,88.4,1.22,.61,ash)
 A.block(0,-.34,34.65,88.4,1.39,1.56,ash)
 A.block(0,-.34,36.19,88.79,1.49,.26,'efece3')
 A.block(0,.995,34.91,23.18,2.63,.55,'f1ecdf')
 A.block(0,-6.04,29.33,15.8,12.79,.57,'9d9f98')
 for sg in (-1,1):
  A.block(sg*11.93,-.28,29.84,7.94,1.22,4.81,ash)
  A.block(sg*40.12,-.28,29.84,8.16,1.22,4.81,ash)
  A.block(sg*43.66,-6.13,29.39,1.07,11.4,6.89,ash)
  A.block(sg*43.66,-6.13,36.28,1.29,11.49,.19,'eeede8')
  A.block(sg*19.07,-10.52,29.42,7.58,1.03,4.36,'c4c8c5')
  A.grid(sg*19.07,-9.98,30.24,6.89,3.21,5,2,'47586a')
  for j in range(9):
   A.block(sg*(16.56+2.35*j),-.28,29.84,1.34,1.22,4.81,ash)
  for j in range(7):
   A.plate(25.75*sg,.344,29.87+j*.748,18.46,.021,'bdbdb4')
  A.block(sg*24.12,15.24,28.19,3.57,4.05,3.17,'d8d9cf')
  A.block(sg*24.12,15.24,31.36,3.81,4.29,.21,'e5e4de')
  A.grid(sg*24.12,17.29,30.17,2.98,.84,9,1,'747d80')
 for d in [-7.66,-8.99,-10.44,-12.01,-13.52,-15.04,-16.62,-18.1,-19.61,-21.12]:
  F.block(0,d,24.97,27.8,.21,.47,'ede6d3')
 F.block(0,-64.7,25.94,90.4,5.83,2.29,'e2dbc9',cap='b1aa9b')
 for i in range(10):
  F.block(-20.3+4.5*i,-65.5,28.13,2.11,4.75,.31,'f3ebda')
 # Tiled underside of arch; longitudinal returns of the projecting front stone beam.
 for j in range(16):
  F.block((j-7.5)*1.64,-4.06,21.71,.032,9.45,.04,'aea997')
 for j in range(6):F.block(0,.3-j*1.65,21.708,27.84,.026,.042,'b5ad9b')
 front_width(m,wing_start)
 # Raked central return and its light guard above the title. The paired
 # obliques show the short parapet above the glazing behind this void.
 for s in (-1,1):
  F.block(11.72*s,-14.,13.14,4.8,14.93,.47,'cbc6b7')
  for t in range(4):
   F.pane(s*min(12.87,9.39+t*.94),-22.518,14.54,.78,2.17,'556975',1,True)
 m.quad(F.xyz(-9.38,-6.9,13.12),F.xyz(9.38,-6.9,13.12),
        F.xyz(9.38,-19.64,18.03),F.xyz(-9.38,-19.64,18.03),'a69e90')
 for k in range(18):
  d=-6.9-12.74*k/18
  F.block(0,d,13.11+4.91*k/18,18.83,.093,.105,'b8b5aa')
 for d,h in [(-4.12,13.25),(-19.29,18.13)]:
  for k in range(13):F.block((k-6)*1.52,d,h,.038,.042,.75,'5b6467',METAL)
  F.block(0,d,h+.73,18.5,.043,.054,'62686b',METAL)
 # Kunlun's three successive flights, stepped parterres and low perimeter railing.
 # Rise and run below are scaled from frontal/oblique photographs, not surveyed.
 F.block(0,-7.,-6.5,29.,9.51,6.52,'ada99e',cap='d0cbbb')
 F.block(0,-3.63,-6.45,86,7.22,5.287,'96998d',cap='b7b6ad')
 F.block(0,1.79,-6.41,86,3.66,5.267,'a6a79e',cap='c4c2ba')
 F.block(0,6.15,-6.41,86,6.53,3.761,'9c9d92',cap='c4c2ba')
 F.block(0,12.3,-6.41,86,4.45,2.075,'abab9e')
 def flight(d,n,h,tread,start,w):
  for i in range(n):
   hi=start+h*(i+1)
   F.block(0,d-(i+.5)*tread,-6.04,w,tread,6.04+hi,'8d8e89',cap='c6c6bd')
   F.block(0,d-.038-i*tread,hi-.04,w+.025,.079,.042,'cfcfc3')
   for sg in [-1,1]:
    F.block(sg*(w*.5+.19),d-(i+.5)*tread,-6.05,.41,tread,6.21+hi,'a2a399',cap='ded9ca')
  for sg in [-1,1]:
   x=sg*(w*.5+.178)
   F.beam((x,d,start+.26),(x,d-n*tread,start+n*h+.26),.159,'dcdad2',4,MASON)
 flight(15.3,10,.166,.45,-4.30,56.27)
 F.block(0,10.15,-6.38,56.27,1.3,3.74,'95978e',cap='c4c2b5')
 flight(9.51,10,.15,.447,-2.64,31.56)
 F.block(0,4.32,-6.46,31.56,1.45,5.32,'a8a89e',cap='c4c2b5')
 flight(2.41,8,.145,.565,-1.14,19.76)
 F.block(0,-3.12,-6.61,20.92,2.16,6.63,'a7a79b',cap='c4c4b7')
 for sg in [-1,1]:
  # Pale benches step through low clipped ground cover.
  for i in range(4):
   q=16.37+i*1.73; depth=4.01+i*2.72
   F.block(sg*(q+43.29)/2,depth-1.36,-6.1,43.29-q,2.74,5.16-i*.5,'9d9d97',cap='c7c5bb')
   F.block(sg*(q+43.29)/2,depth-1.31,-.94-i*.5,43.19-q,1.78,.26,'758343',LEAF,cap='7c964f')
   F.block(sg*(q+43.29)/2,depth-.15,-1.03-i*.5,43.31-q,.35,.16,'c7c1ac')
  for i in range(2):
   F.block(sg*36.5,13.52+i*2.01,-6.16,16.,2.14,3.17-.72*i,'8b9190',cap='bfbdaf')
   F.block(sg*36.5,13.21+i*2.01,-2.99-.72*i,15.76,1.26,.26,'70874a',LEAF)
  for i in range(16):F.block(sg*(17.54+1.68*i),1.96,-1.02,.059,.067,1.36,'6f7166',METAL)
  for i in range(3):F.block(sg*30.16,1.96,-.51+.415*i,25.27,.073,.073,'71776f',METAL)
 # A folded white-metal volume loosely representing the freestanding marker.
 F.block(21.04,11.98,-5.8,3.09,1.26,4.11,'e8e9dd')
 F.block(21.04,11.98,-1.69,2.88,.97,.21,'f0ece3')
 rib=[(21.7,12,-1.55),(20.48,12.56,.27),(19.82,11.75,2.07),(21.06,12.11,3.63),(22.4,11.39,2.49),(21.65,11.76,1.36)]
 for i,(a,b) in enumerate(zip(rib,rib[1:])):
  def tip(t,side):return F.xyz(t[0]+side*.385,t[1]+side*.34,t[2])
  m.quad(tip(a,-1),tip(a,1),tip(b,1),tip(b,-1),'f7f3e8')
  F.beam(a,b,.28,'e9f0e8',5,MASON)
 from library_return import add
 return [body.union(rect(-153,-163,-95,-77)).union(add(m))]
def residence_end(m,x,y,b,L,B,h,full=True):
 # Roof family from the southwest paired groups in LZU's axial drone image.
 # Separately modeled service bay at east ends (not identical to northern flats).
 white='f6ebda';terra='ad5140';R=random.Random(round(x))
 z0=b+h+.41; pitch=3.62
 stop=x+L*.5-(.1 if full else 6.81)
 x1=x-L*.5-.33;x2=stop+.31;r=B/2+.26
 for d in [-1,1]:
  A=(x1,y,z0+pitch);B0=(x2,y,z0+pitch);C=(x2,y+d*r,z0);E=(x1,y+d*r,z0)
  clr='465363' if d>0 else '576778'
  if d==1:m.quad(A,B0,C,E,clr)
  else:m.quad(E,C,B0,A,clr)
  m.beam(C,E,.14,'9eaaaf',6,METAL)
  for off in np.arange(x1,x2,2.07):m.beam((off,y,z0+pitch+.025),(off,y+r*d,z0+.021),.027,'657682',4,METAL)
  for k in range(5):
   xx=x1+(x2-x1)*(.09+.2*k)
   yy=y+d*r*.53
   m.box(xx,yy,z0+1.435,.72,.57,1.4,'e3dccb')
   m.box(xx,yy,z0+2.835,.93,.68,.115,'a2a297')
 m.beam((x1,y,z0+pitch),(x2,y,z0+pitch),.153,'b3b6af',6,METAL)
 for d in [-1,1]:
  xx=x+L*.5*d;end=x1 if d<0 else x2
  F=Face(m,xx,y,b,pi/2*d)
  tri=[(end,y-r,z0-.04),(end,y+r,z0-.04),(end,y,z0+pitch)]
  m.surface(tri,[(0,1,2) if d==1 else (0,2,1)],terra)
  for k in (-1,1):m.beam(tri[2],(end,y+k*r,z0-.04),.22,white,6)
  F.block(0,.214,-1.4,B+.2,.48,h+1.96,terra)
  F.block(0,.54,-1.4,3.05,.42,h+1.91,'e4ded1')
  for a in (-1,1):
   F.block(a*(B*.5-.14),.59,-1.07,.51,.71,h+1.74,white)
   F.block(a*1.56,.71,.05,.31,.53,h+.55,white)
  for k in range(6):
   F.grid(0,.785,.83+k*h/6.,2.45,1.84,2,2,'536870','c3c0b1',.068)
   F.block(0,.921,.68+k*h/6.,2.87,.53,.146,'e8e2d5')
  if full or d<0:
   F.block(0,.556,h+.43,2.89,.41,2.48,'e3ddd0')
   F.grid(0,.798,h+.78,1.78,1.56,2,2,'667882','ded9cb',.074)
  else:
   F.block(0,-2.89,h+.55,B-1.26,7.44,1.07,'ad5846')
   F.block(0,-3.07,h+1.61,B+.68,7.91,.26,'f2e9d6',cap='8c9ba0')
   F.block(0,-3.11,h+1.86,8.67,6.03,1.78,'b8624b')
   F.block(0,-3.11,h+3.63,9.12,6.33,.29,'ebe4cd')
   for j in range(3):F.plate((j-1)*2.51,.02,h+2.02,1.87,1.3,'556366',GLASS)
def dorm24(m):
 m.group('12 · 学24 / Student residence (interpreted frontage)')
 base=roadz(-370,-205)+.145
 F=Face(m,-370,-206,base,pi)
 F.block(0,-9.2,3.85,88.7,18.4,16.56,'af543a')
 for side in (-1,1):
  F.block(side*23.765,-9.2,-3.3,41.17,18.4,7.15,'af543a')
 F.block(0,-11.47,-3.3,6.36,13.86,7.15,'af543a')
 F.block(0,-9.2,20.407,89.8,19.5,.36,'ebe1c8',cap='778582')
 F.block(0,-9.2,20.762,89.3,18.95,.23,'dfd7bc',cap='8f9287')
 for side in (-1,1):F.block(side*23.82,.15,-1.3,41.16,.58,1.83,'938876')
 # Recessed blue glass strips and projecting brick stair cores.
 for side in (-1,1):
  for i in range(9):
   x=side*(6.19+4.34*i)
   if i==5:continue
   F.block(x+side*2.22,.072,.61,.29,.44,19.71,'dfd8c1')
   for j in range(6):
    y0=.97+j*3.33
    F.pane(x,.04,y0,3.65,1.94,None,4,True,True,2)
    F.plate(x,.071,y0+2.03,4.19,.14,'e7c6ae')
  xx=side*27.91
  F.block(xx,.78,-1.6,5.68,1.69,23.32,'9d4d37')
  F.block(xx,.71,21.71,6.78,3.73,.43,'dfd8c3')
  for j in range(6):F.pane(xx,1.63,1.2+j*3.26,1.14,.97,'537480',2,False,False,2)
  for i in range(7):
   F.plate(side*(7.3+i*5.3),.028,.66,.032,19.12,'edbca1')
 F.block(0,.23,3.76,8.3,.98,17.01,'8c4937')
 for j in range(1,6):
  F.grid(0,.79,.87+j*3.33,5.2,2.09,5,2,'4e7079','a4b5ae',.08)
 F.block(0,.68,20.76,9.45,3.55,.47,'eae2ce')
 for side in (-1,1):F.block(side*3.186,1.27,-.1,.763,2.62,3.98,'eee3cb')
 F.block(0,1.74,3.78,9.98,4.04,.42,'e6dac5',cap='9fa097')
 rng=m.rng.getstate()
 lobby(F,2.646,-4.291,5.42,3.01,False)
 for side in (-1,1):
  F.grid(side*2.036,2.62,.04,1.785,2.97,2,2,'344b59','8ca19f',.069,True)
  F.block(side*1.164,2.141,0,.074,.996,2.52,'415f6a',GLASS)
  for h0 in (.01,.91,2.45):
   F.block(side*1.16,2.141,h0,.091,1.03,.078,'b1bbad',METAL)
  for k in (1.635,2.636):F.block(side*1.15,k,0,.099,.085,2.52,'94a69e',METAL)
  F.beam((side*1.071,1.71,.86),(side*1.071,1.71,1.59),.028,'d7bf86')
 F.grid(0,2.61,2.54,2.28,.42,3,1,'4a6772','b1b9ac',.063)
 m.rng.setstate(rng)
 for _ in range(10):m.rng.random()
 F.block(0,2.659,2.48,2.4,.114,.095,'a2a790',METAL)
 for x in [-2.78,2.78]:
  F.block(x,2.81,-.25,.3,.53,3.95,'c5baa6')
  F.block(x,2.89,1.34,.48,.62,.56,'684d3f')
 F.block(0,2.73,2.92,6.55,.43,.70,'674332')
 for x in [-3.09,3.09]:F.block(x,2.6,.0,.12,.65,3.77,'978369')
 F.block(0,3.336,-.64,8.73,1.40,.64,'cabcab')
 F.block(0,4.13,-.47,8.79,.36,.41,'d6c9b0')
 for x in (44.35,-44.35):
  S=Face(m,-370-x,-215.2,base,(1 if x<0 else -1)*pi/2)
  for j in range(6):
   for k in range(3):S.pane(-4.69+4.69*k,.06,1.05+j*3.33,1.42,1.92,None,2)
 S=Face(m,-370,-224.4,base,0)
 for j in range(6):
  for k in range(21):S.pane(-41.4+4.14*k,.035,1.05+j*3.33,2.6,1.84,None,2)
 residence_end(m,-370,-215.2,base,88.7,18.4,20.49,False)
 return [rect(-414.4,-224.4,-325.6,-206),rect(-377,-206,-363,-202)]
def architecture(m):
 obs=[]
 for fn in [tian,kun,dorm24]:
  obs.extend(fn(m));print(fn.__name__,flush=True)
 if 'more' in globals():obs.extend(more(m))
 return unary_union(obs)
def helan(m):
 from teaching_white import helan as make_hall
 return make_hall(m)

def museum(m):
 m.group('14 · 校史馆博物馆 / History Museum')
 pg=Polygon(fields[232146083][2]);b=z(-225,-233)+.68
 plain_roof(m,pg,b,14.97,'d9cfbd','c4bba8','e9dfce',3.5)
 # Main front looks south-east down D'sheng Avenue. Its ochre tower is at
 # screen left and the library is seen on the right when viewed head on.
 panes(m,pg,b,14.3,3,skip=lambda x,y,a:abs(atan2(sin(a-.824),cos(a-.824)))<.2,detail=1)
 m.col(-230,-252,b-3,12.57,19.47,'c99f68',44,11.24)
 m.col(-230,-252,b+16.45,11.38,.41,'d6ac73',44)
 m.col(-230,-252,b+16.84,8.71,.43,'7f9da0',36,m=GLASS)
 for j in range(30):
  a=-1.75+j*.12
  def curve(u,t):return (-230+11.67*cos(u),-252+11.67*sin(u),b+13.58+t+sin(10*u)*.37)
  for d in [0,.23]:m.beam(curve(a,d),curve(a+.12,d),.058,'af814f',5)
 F=Face(m,-187.83,-234.82,b,.824)
 F.block(0,.69,-1.41,79.44,1.65,16.43,'e3dbcc')
 F.block(-14.83,1.83,4.75,44.15,1.05,10.44,'e8e0d1')
 F.grid(-14.83,2.39,5.71,43.23,8.58,24,7,'183746','394f5e',.063,True)
 F.block(-14.83,2.6,4.44,44.31,1.37,.47,'ebe5db')
 # The illuminated strip changes with the exhibition. Use the building's
 # own name here and leave the message as a replaceable mesh.
 F.block(-15.73,2.543,3.91,16.01,.369,.57,'53242b',METAL)
 F.type('兰州大学博物馆',-15.73,2.743,4.192,.424,.903,'ed4032')
 F.block(30.42,1.619,5.49,3.48,.28,7.64,'d4d4ce')
 F.block(30.42,1.831,5.47,3.81,.326,.174,'e3e4e2')
 F.grid(-15.22,1.60,.16,29.51,4.11,18,3,'304453','494d48',.096)
 for i in range(6):F.block(-31.+i*5.66,2.36,.02,.88,1.65,4.41,'e4daca')
 for j in range(9):
  F.plate(22.95,1.59,4.87+j*1.128,32.51,.027,'bcb4a2')
 for j in range(22):
  F.plate(7.38+j*1.52,1.61,4.85,.024,10.14,'bcb4a2')
 for j in range(10):
  F.grid(4.51+j*3.52,1.555,2.96,2.84,1.22,3,1,'586975','959691',.061)
 relief_letters(F,'兰州大学博物馆',17.8,1.69,11.35,1.73,2.41,'695d4d','6e6655',.15)
 for j in range(5):F.block(-15.4,5.91-.43*j,-2.,29,.431,1.35+.16*j,'d4c6ae',cap='eadfc9')
 for x in (29.7,31.15):
  for y in (6.5,9.67):F.pane(x,1.811,y,1.09,2.54,'526577',1,False,False,1)
 F.block(22,-6.,15.18,15,4.9,1.75,'b4bcb4')
 for k in range(15):F.block(15.1+k,-3.52,15.29,.16,3.95,1.89,'d6d5c6')
 return [pg,Point(-230,-252).buffer(13)]
def modern(m):
 from teaching_qin import long, qin
 from teaching_links import links
 return long(m) + qin(m) + links(m)

def gable(m,x,y,depth,width,base,rise,c,a=0):
 Q=Face(m,x,y,base,a);w=width*.5;d=depth*.5
 m.box(x,y,base-.18,width,depth,.19,'ebe4d5',a)
 for sg in [-1,1]:
  pts0=[Q.xyz(-sg*w,sg*d,0),Q.xyz(sg*w,sg*d,0),Q.xyz(sg*w,0,rise),Q.xyz(-sg*w,0,rise)]
  m.quad(*pts0,c)
  m.surface([Q.xyz(sg*w,sg*d,0),Q.xyz(sg*w,-sg*d,0),Q.xyz(sg*w,0,rise)],[(0,1,2)],'e7e0cf')
  Q.beam((sg*w,-d,.02),(sg*w,0,rise+.02),.087,'f1e6db',4,MASON)
  Q.beam((sg*w,d,.02),(sg*w,0,rise+.02),.087,'f1e6db',4,MASON)
  for i in np.arange(-w+.47,w,.78):
   Q.beam((i,sg*d,.03),(i,0,rise+.03),.039,tone(c,1.13),4,MASON)
 Q.beam((-w,0,rise),(w,0,rise),.096,tone(c,1.12),5,MASON)
def admin(m):
 m.group('16 · 至公楼 / clock tower & circular west atrium')
 b=z(348,-111)+.5
 polys=[rect(330,-55.41,397,-39.59),rect(330,-182.41,402,-166.59),rect(368,-171,382,-47.4),rect(335,-170,347,-47.8),rect(341,-125,383,-97)]
 pg=unary_union(polys);out=[pg]

 plain_roof(m,pg,b,14.76,'ddd9ca','b1afa8','efdec0')
 panes(m,pg,b,14.52,4,skip=lambda x,y,a: abs(x-382)<.08 and abs(y+111)<56.,detail=1)
 for y,edge in [(-47.5,397.),(-174.5,402.)]:
  gable(m,(330+edge)*.5,y,16.52,edge-329.,b+15.34,3.09,'bf473e')
  P=Face(m,edge,y,b,pi/2)
  for ix in range(3):
   P.block((ix-1)*2.57,.087,.97,1.91,.27,13.66,'e2e1d6')
   P.grid((ix-1)*2.57,.243,1.16,1.54,13.19,2,11,'34475a','cbc8ba',.081)
  for j in range(4):
   P.block(0.,.258,.27+3.52*j,9.01,.116,.18,'e7e4dc')
  # Four-storey west cloister; pale limestone fins frame narrower dark bays.
  W=Face(m,335.,y+(-24.6 if y>-111 else 24.6),b,-pi/2)
  for k in range(-2,3):
   W.block(k*5.85,.43,-.95,2.17,1.35,15.69,'eae5d9')
  W.block(0,.51,14.57,29.2,1.71,.74,'ede6d5')
  pitched(m,341.,y+(-23.86 if y>-111 else 23.86),14.2,34.,3.2,'bc3d34',b+15.34,'ecdcca',pi/2)
 # Transverse spine, above both projecting wings. The higher ridge and
 # straight gable ends are visible in the frontal and two oblique views.
 # Leave a clear slot for the clock plinth and its west-facing roof.
 for s in (-1,1):
  m.box(375.52,-111+s*27.4,b+14.74,14.74,51.61,3.82,'e3e0d4',cap='d8d6ce')
  m.box(382.45,-111+s*33.28,b-2.52,1.02,40.62,21.04,'e6e2d8')
  m.box(375.46,-111+s*53.12,b+15.24,14.85,.69,3.36,'e1e1d8')
  gable(m,375.64,-111+s*29.795,15.91,47.33,b+18.62,3.38,'ba3f3d',pi/2)
  Q=Face(m,382.96,-111+s*33.74,b,pi/2)
  W=Face(m,368.05,-111+s*35.2,b,-pi/2)
  for j in range(4):
   for k in range(8):
    u=(k-3.5)*4.836
    c=['344453','46545e','374853','495969'][(k+3*j+s)%4]
    Q.pane(u,.055,1.03+j*4.36,2.079,2.46,c,2,True,False,2)
    Q.plate(u,.048,.67+j*4.36,2.22,.23,'ccccc6')
    if j==3 and k not in (0,7):
     W.pane(u,.125,15.84,2.22,1.91,'425358',2,True)
  Q.block(0,.085,-.39,39.52,.33,.64,'a69f92')
  Q.block(0,.11,17.96,39.66,.37,.48,'ebe9e3')
  Q.block(0,.31,18.41,39.66,.95,.22,'eee8de')
  for u in range(-4,5):
   Q.block(4.836*u,.078,.27,.56,.38,17.69,'eae7e0')
   for i in range(14):Q.plate(4.836*u,.277,.39+i*1.239,.567,.024,'c4bfb7')

 # West: 3 dark horizontal bays behind full-height paired piers, narrower clerestory, low metal crown.
 cx,cy=338.,-111.;r=29.96
 out.append(Point(cx,cy).buffer(r+1.))
 m.col(cx,cy,b-2.81,r,20.61,'172d35',96,m=GLASS)
 for h,w,off,col in [(0,.75,.85,'ccc5b5'),(4.12,1.73,.50,'cfbea5'),(8.53,1.77,.49,'cfbea5'),(13.28,.35,.91,'bab09f'),(13.65,.66,1.18,'f3ecdf'),(17.65,.44,1.04,'d9d4c5')]:
  m.col(cx,cy,b+h,r+off,w,col,96)
 for j in range(37):
  a=pi*.5+j*pi/36
  Q=Face(m,cx+r*cos(a),cy+r*sin(a),b,a+pi*.5)
  if not j%2:
   Q.block(0,.38,-1.1,1.95,1.78,14.72,'eae5d7')
   Q.block(0,.57,13.19,2.21,1.86,.43,'f0ebdb')
   for iz in range(1,14):Q.plate(0,1.287,iz*.973,2.01,.026,'bbb5a7')
  else:Q.block(0,.075,0,.13,.53,13.46,'413d38',METAL)
  Q.block(0,.33,14.24,.98,1.62,3.64,'e8e5d8')
  for h in (3.17,7.79,12.23,16.75):Q.block(1.28,.12,h,2.73,.19,.087,'747a76',METAL)
  for h in (.78,5.68,10.15):
   Q.block(1.34,.16,h,.084,.34,3.16,'3d413d',METAL)
 m.col(cx,cy,b+17.98,r+1.08,.38,'e5dfd0',96)
 m.col(cx,cy,b+18.36,r+1.21,.26,'a53d32',96)
 # West portico with paired stone lintels and shadows under the projecting eave.
 W=Face(m,308.01,-111,b,-pi/2)
 for s in [-1,1]:
  for i in (3.46,8.38):
   W.block(s*i,3.15,-1.5,1.46,1.48,10.03,'e2dfd3')
   W.block(s*i,3.15,8.26,1.78,1.75,.41,'e9e3d6')
 W.block(0,1.51,8.49,19.54,5.57,.34,'b7aa96')
 W.block(0,1.5,8.82,20.18,5.85,1.27,'e8ddca')
 W.block(0,1.57,10.08,20.64,6.17,.43,'f3ebdb')
 W.grid(0,.13,.03,11.7,4.6,7,2,'263942','a1927e',.093)
 W.block(0,2.85,-.48,19.15,6.52,.57,'d4cbbd')
 for j in range(3):W.block(0,5.12+.46*j,-.8,19.15,.46,.94-.13*j,'b7ad9c',cap='e9e0cd')
 # East entrance: four storeys, three stone arcade bays, raised square clock and a needle spire.
 F=Face(m,384.,-111,b,pi/2)
 F.block(0,-2,-2.41,27.7,7.5,21.52,'e1dfcf')
 F.grid(0,1.83,.16,15.37,14.34,10,8,'2e4352','918c85',.095)
 for k in range(4):
  F.block(-7.87+5.245*k,2.93,-.13,1.47,2.63,14.65,'ece5d7')
 for si in [-1,1]:
  F.block(si*11.33,2.36,-1.71,5.64,4.55,21.31,'dfdccc')
  F.block(si*11.33,2.46,19.5,5.81,4.82,.46,'ebe5d7')
 for k in range(3):
  xc=(k-1)*5.245
  ar=[(xc+cos(j*pi/14)*1.89,13.17+sin(j*pi/14)*1.95) for j in range(15)]
  for (u,v),(l,h) in zip(ar,ar[1:]):m.quad(F.xyz(u,4.213,v),F.xyz(u,4.213,15.61),F.xyz(l,4.213,15.61),F.xyz(l,4.213,h),'e6e1d4')
 F.block(0,3.2,15.45,17.8,2.11,3.81,'e8e2d4')
 F.type('至公楼',0,4.354,16.86,1.32,2.69,'494441')
 F.block(0,4.9,4.14,17.3,6.9,.39,'747d78',METAL)
 for k in range(37):F.block(-13.35+k*.74,3.67,19.52,.29,.48,1.46,'e2ded1')
 F.block(0,3.73,19.34,27.2,.64,.28,'f3eadf')
 F.block(0,3.73,20.92,27.3,.73,.22,'efe9d7')
 for w,zz,h in [(12.3,16.23,11.92),(6.64,28.15,10.76),(3.52,38.91,6.58)]:
  F.block(0,-4.25,zz,w,w,h,'a85e4f')
  F.block(0,-4.25,zz+h-.23,w+.45,w+.45,.36,'c58f77')
  for k in range(7):
   F.block((k-3)*w/8,-4.24+w*.5,zz,.059,.11,h,'83453b')
   F.block((k-3)*w/8,-4.26-w*.5,zz,.059,.11,h,'83453b')
 F.block(0,-4.25,27.59,12.88,12.88,.77,'a46c55')
 for sa in (0,pi/2,pi,-pi/2):
  Q=Face(m,379.75,-111,b,sa)
  for i in range(-5,6):Q.block(i*1.14,5.77,27.98,.47,.59,1.67,'bb7962')
  Q.block(0,5.82,29.58,12.09,.74,.33,'c58567')

  C=Face(m,379.75,-111,b+1.96,sa)
  C.block(0,3.45,31.22,3.93,.22,3.93,'ede4d2')
  C.block(0,3.57,31.36,3.65,.07,3.65,'645d53')
  C.block(0,3.62,31.44,3.49,.05,3.49,'f7ead6')
  for k in range(12):
   u=sin(k*pi/6);v=cos(k*pi/6)
   C.beam((1.23*u,3.68,33.18+1.23*v),(1.55*u,3.68,33.18+1.55*v),.072,'5f5347')
  for hand,deg in [(1.,-119),(1.46,-24)]:
   C.beam((0,3.71,33.18),(hand*sin(deg*pi/180),3.71,33.18+hand*cos(deg*pi/180)),.074,'413c32')
 F.block(0,-4.25,45.50,1.43,1.43,2.91,'d7c39e')
 m.col(*F.xyz(0,-4.25,48.38),.18,5.85,'ad9d87',7,.054,METAL)
 return out
def science(m):
 m.group('17 · 明远楼·数理核学组团 / 2025 west extension')
 # Comb-shaped teaching wings end at a terracotta curved screen. W side corresponds
 # to four pitched fingers discernible on 2026 Sentinel; heights and bays inferred.
 out=[];b=z(-660,100)+1.51
 pts0=[]
 for i,(y0,y1) in enumerate([(-33,-62),(31,-1),(96,60),(166,119)]):
  x0=[-770,-748,-717,-680][i];x1=[-647,-625,-600,-565][i]
  pg=LineString([(x0,y0),(x1,y1)]).buffer(12.5,cap_style='flat')
  ground=z(.5*(x0+x1),.5*(y0+y1))
  plain_roof(m,pg,ground,30.6,'d9d2bf','d8d2c1','e9dfcd',kick=12)
  panes(m,pg,ground,29.8,7,detail=0)
  for j in range(4):
   t=.12+j*.24;xx=x0*(1.-t)+x1*t;yy=y0*(1.-t)+y1*t
   m.box(xx,yy,ground+30.96,8.4,6.1,1.24,'d9d9cd',atan2(y1-y0,x1-x0),cap='97a6a0')
  out.append(pg);pts0.append((x1,y1))
 strip=LineString(pts0).buffer(8.7,cap_style='square')
 plain_roof(m,strip,b,30.3,'cabba5','bdb7aa','eee3cc',kick=10)
 panes(m,strip,b,29.5,7,detail=0)
 out.append(strip)
 def east(y):return -624.+.424*(y+44)-.00101*(y-32)**2
 p=[(east(y),y) for y in np.linspace(-62,157,25)]
 wall=LineString(p).buffer(4.3,cap_style='flat')
 plain_roof(m,wall,b,31.1,'843f30','af9076','b69071',kick=8)
 out.append(wall)
 for (x1,y1),(x2,y2) in zip(p,p[1:]):
  a=atan2(y2-y1,x2-x1);ll=hypot(x2-x1,y2-y1)
  F=Face(m,(x1+x2)*.5,(y1+y2)*.5,b,a)
  # Very narrow, blue-grey window reveals behind brown-red masonry ribs.
  # The ground colonnade opens only after the first part of the bend.
  upper=y1>-16.
  start=4.72 if upper else .05
  F.grid(0,4.41,start,ll,30.64-start,4,7,'152537','48505c',.112)
  for j in range(1,7):
   z0=start+j*(30.64-start)/7
   F.block(0,4.864,z0,ll,.773,.143,'8c6658')
  for k in range(4):
   xx=(k-1.5)*ll/4
   red=tone('744034',1+.054*math.sin(2.1*k+y1))
   F.block(xx,4.92,start,.491,1.26,31.11-start,red)
   F.block(xx,5.56,start,.449,.077,31.10-start,tone(red,1.14))
  F.block(0,4.65,31.05,ll+.09,1.19,.17,'d0c5b7')
  if upper:
   F.plate(0,4.39,-3.86,ll,8.71,'25415a',GLASS)
   F.block(0,4.57,4.41,ll+.16,.83,.48,'d6d2c5')
   for xx in (-.25*ll,.25*ll):
    F.block(xx,4.58,-3.83,.57,1.02,8.34,'e9ddc9')
  if -39.<y1<-28.:
   for zz in (6.26,11.64,17.44,23.29):F.block(0,5.67,zz,4.01,.69,.939,'d1d4ca')
  elif y1<-60:
   F.block(0,5.12,-3.5,ll+.19,1.46,34.65,'764538')
  if y1>7.:
   F.block(0,4.27,31.23,ll,.63,.44,'e2dfd4')
 # Long white roof fins flank the plant housings.
 for i in range(18):
  yy=-47.+i*10.33
  m.box(east(yy)-1.86,yy,b+31.71,2.56,7.16,.78,'8c9b9d',-.42,cap='586a71')
 return out
def more(m):
 obs=[]
 for fn in [helan,museum,modern,admin,science]:
  obs.extend(fn(m));print(fn.__name__,flush=True)
 if 'periphery' in globals():obs.extend(periphery(m))
 return obs
def gateway(m):
 # The memorial group is constructed once in bronze.py. Its foundations don't block both lanes.
 from east_gate import gateway as build_gate
 return build_gate(m)

def hongyuan(m):
 m.group('19 · 宏远楼 / Hongyuan Hall')
 b=z(547,-229)+.68
 out=[]
 for side in (-1,1):
  x=552+side*77
  from clockhouse import front_wing
  out.append(front_wing(m,b,side))
  for yy in [-273]:
   pg=rect(x-39,yy-10,x+39,yy+10)
   plain_roof(m,pg,b,21.57,'e7e7df','cca27c','e8e9e3')
   panes(m,pg,b,21.3,4,detail=1)
   pitched(m,x,yy,21.2,79.8,4.57,'b64f40',b+22.03,'e2ceae')
   out.append(pg)
  for xx in [x+side*28.5,x-side*20.2]:
   pg=rect(xx-8.75,-263,xx+8.75,-236.5)
   plain_roof(m,pg,b,21.54,'e4e5df','d6c7ac','eddddb')
   panes(m,pg,b,21.4,4)
   pitched(m,xx,-249.75,18.4,28.15,3.64,'b95241',b+21.96,'e2cea8',pi/2)
   out.append(pg)
 pg=rect(513,-248,591,-225);plain_roof(m,pg,b,21.57,'eadfce','bca98b','eddecb')
 panes(m,pg,b,21.4,4,detail=0);out.append(pg)
 pitched(m,552,-236.5,24.2,79.6,4.1,'bb5139',b+22.03,'efdeca')
 from clockhouse import hongyuan as add_portico
 add_portico(m,b)
 out.append(rect(505,-236,599,-203))
 return out
def west_hall(m):
 m.group('20 · 游泳馆 / floating sinusoidal roof')
 b=z(-489,170)+.42
 pg=Polygon(fields[232146127][2])
 m.extrude(pg,b-5,15.87,'d8d0b9',roof='99a8a2')
 F=Face(m,-493,147,b,0)
 F.grid(0,.6,.51,65,10.11,22,4,'518394','98a39f',.16)
 for i in range(7):F.block(19+i*2.65,2.65,.1,.69,5.,15.21,'e9dfc5')
 def roof_h(i):return 14.9+2.1*cos((i-11)*.13)
 for i in range(40):
  a=-38+i*1.91;d=a+1.91
  A=F.xyz(a,1.83,roof_h(i));B=F.xyz(d,1.83,roof_h(i+1))
  C=F.xyz(d,-90,roof_h(i+1));E=F.xyz(a,-90,roof_h(i))
  m.quad(A,B,C,E,'b36f52');m.beam(A,B,.27,'efe4d1',5)
  m.quad(F.xyz(a,.12,10.7),F.xyz(d,.12,10.7),B,A,'849f9e',GLASS)
  if i%3==0: m.beam(A,E,.16,'e4cab1',5)
 for i,c in enumerate(['30729d','d69d3d','b85439']):
  x=-28.+4.5*i
  m.quad(F.xyz(x,2.65,2.92),F.xyz(x+4.64,2.65,2.92),F.xyz(x-.91,2.65,12.2),F.xyz(x-5.5,2.65,12.2),c)
 return [pg]
def old_buildings(m):
 obs=[]
 # arch-covered sports halls
 for nm,x,y,w,d,h in [('体育馆',299,112,38,50,8.7),('穹顶',347,228,65,58,5.5)]:
  m.group('21 · '+nm)
  b=z(x,y);F=Face(m,x,y-d/2,b,0)
  F.block(0,-d/2,-2,w,d,h+2,'e8dcc1' if nm=='体育馆' else 'ddd9cd')
  arc_roof(m,F,0,-d/2,h,w+1.8,d+1.1,5.41 if nm=='体育馆' else 12,'dfdaca',26)
  if nm=='体育馆':
   F.block(0,1.6,4.,w+2.8,3.6,.47,'c6b79b')
   for i in range(5):
    x1=(i-2)*6.15
    F.grid(x1,.04,4.8,5.3,5.3,4,3,'7c979d','bbc4b4',.147)
    for s in [-1,1]:F.beam((x1,1.,10.86),(x1+s*3.15,1,9.75),.21,'f4e8d2',5,0)
    F.grid(x1,.04,.05,4.9,3.7,3,2,'344d58','d1c6ab',.11)
  else:
   F.block(0,1.3,-1,11,4.5,6.53,'efeadb')
   F.grid(0,3.65,.0,7.7,4.73,4,2,'283a41')
   F.type('穹顶',0,1.57,7.46,2.83,3.12,'a44732')
  obs.append(rect(x-w/2,y-d/2,x+w/2,y+d/2))
 from generals import villas
 obs.extend(villas(m))
 from wenxin import auditorium
 obs.extend(auditorium(m))
 return obs
def common(m,poly,name,height,levels,colour,kind='school',detail=0,roof='aaa89b',special=None):
 if poly.is_empty:return []
 p=poly.centroid;x,y=p.x,p.y
 b=z(x,y)+.44
 m.group(name)
 ll=poly.bounds
 kick=max(2.6,1.5+z(ll[2],ll[3])*-1.+z(ll[0],ll[1]))
 plain_roof(m,poly,b,height,colour,roof,trim='dfd4bd',kick=kick)
 panes(m,poly,b,height-.27,levels,kind=kind,detail=detail)
 if poly.area>410:
  for k in [-1,1]:
   tx=x+k*min((ll[2]-ll[0])*.18,12);ty=y+k*min((ll[3]-ll[1])*.19,8)
   if poly.buffer(-2.3).contains(Point(tx,ty)):
    m.box(tx,ty,b+height+.17,4.82,3.33,1.14,'b3b1a1',cap='d4ccb7')
 if special is not None:special(m,b)
 return [poly]
def periphery(m):
 from faculty_lane import REPLACE,building as faculty_building
 obs=gateway(m)+hongyuan(m)+west_hall(m)+old_buildings(m)+northblock(m)
 all200=set([232146076,232146068,232146104,232146122,232146083,232146108,232146127,346918609,232146075,232121245,464554874,464554876,464554926,232146106,232146117,649497115])
 # OSM '院办' is now given as 学24 / 学25 by LZU; the old administrative name is not preserved.
 for i,n,k,t,p in layout:
  if k!='building' or i in all200 or i in (232146067,1454844056,1454844057):continue
  pg=Polygon(p).buffer(0)
  if pg.area<10:continue
  if i==232146119:pg=affinity.translate(pg,0,1.42)
  if i==464554886:pg=affinity.translate(pg,1.42,0)
  if i==232146126:pg=pg.intersection(rect(-600,40,-440,141.17))
  x,y=pg.centroid.coords[0]
  if x>686 or not border.buffer(3).covers(pg.centroid): continue
  if i in REPLACE:
   obs.extend(faculty_building(m,i,pg));continue
  if i==232146099:
   from dorm_winter import residence
   obs.extend(residence(m,pg));continue
  if x < -612 and -66<y<205:continue
  # The three low eastern rows are seen beyond the east garden in two
  # different seasons. Their long pale roofs face the camera in the snow.
  if i==464554907:
   from arrival_garden import service_court
   obs.extend(service_court(m));continue
  if i==245935387:
   obs.extend(common(m,pg,'32 · 校园配套 · 5387',5.82,2,'d9ccbb',roof='898d8a'));continue
  if 464554890<=i<=464554899:
   low=i in (464554890,464554891,464554892,464554893,464554894,464554896)
   h,levels=(6.5,2) if i==464554890 else (9.45,3) if low else (12.96,4)
   # The old footprint 4898 is highly occluded. The October view across
   # the red trees leaves the area clear above a line of low structures.
   if i==464554898:h,levels,low=3.43,1,True
   c='e2c4b4' if low else 'e2d4c2'
   nm='31 · '+(n or '教师住宅')+' · '+str(i)[-4:]
   obs.extend(common(m,pg,nm,h,levels,c,'dorm',
                     roof='949697' if low else '9a9995',detail=1))
   continue
  if i in [232146096]:
   # The mapped west link of the music complex spans the service road. Headroom is illustrative.
   pg=pg.difference(rect(496.,-370.,504.,-357.))
   def yue(m,b):
    m.box(500.17,-363.50,b+5.31,4.88,13.08,10.69,'c6bdad',cap='b5ad96')
    for side in (-1,1):
     F=Face(m,500.17+side*2.44,-363.50,b,side*pi/2)
     F.block(0,.07,5.28,13.16,.42,.38,'e7dfd3')
     for h in [6.48,9.88,13.27]:F.grid(0,.11,h,11.65,1.87,8,1,'51626a','b5b4aa',.09)

    F=Face(m,494.7,-429.85,b,0)
    F.block(-1,.49,-1.42,30.7,1.07,17.99,'b3aca4')
    F.grid(3,.99,.2,11.4,3.3,5,2,'827459')
    for j,s in enumerate('闻韶楼'):F.type(s,-11.4,1.054,13.98-2.72*j,2.06,2.41,'ebe2d4')
   obs.extend(common(m,pg,'23 · 闻韶楼',16,4,'c6bdad',special=yue)); continue
  if i in [232146053,232146095,346918607,802892579]:
   col='b2684b' if i in (232146053,802892579) else 'd6c2a1'
   obs.extend(common(m,pg,'24 · '+n,13.5,3,col,detail=1))
   u,v,xh,yh=pg.bounds
   F=Face(m,x,v+2.79 if i==232146053 else v-.21,z(x,y),0)
   F.block(0,.75,-.48,27.,4.74,11.63,col)
   F.grid(0,3.17,.61,20.7,7.86,12,4,'42656b','c9cdba',.13)
   for ix in [-10.4,-3.47,3.47,10.4]:F.block(ix,3.3,.45,.82,.61,8.11,'a56347')
   F.block(0,3.21,8.4,23.,1.76,2.06,'e9dcc4')
   F.type(n,0,4.16,9.48,1.38,2.41,'675143')
   continue
  if i in (232146054,232146118):
   obs.extend(common(m,pg,'32 · '+('望远楼' if i==232146054 else '宁远楼'),15.04,4,'dbbfa2'));continue
  if i in [232146098]:n='高远楼'
  if i in [232146060,232146092]:n='综合用房'
  if n.startswith('学') and not n.startswith('学生综合'):
   c=['b06952','d79b77','bd7860','ca9371'][int(i)%4]
   obs.extend(common(m,pg,'30 · '+n,19.5,6,c,'dorm',roof='6d8790' if y<140 else 'a79e8c'));continue
  if n.startswith('教') or (-60<x<62 and 64<y<229):
   obs.extend(common(m,pg,'31 · '+(n or '教师住宅')+' · '+str(i)[-4:],16.04,5,m.rng.choice(['d0b794','ba9174','d7bfa5','ddc49e']),'dorm'));continue
  if not n:n='校园配套'
  h=7.05 if pg.area<380 or x< -595 else 14.21 if pg.area<1200 else 16.29
  if n=='高远楼':h=19.6
  if n=='实验室' or pg.area<220:h=4.85
  obs.extend(common(m,pg,'32 · '+n+' · '+str(i)[-4:],h,max(1,int(round(h/3.74))),m.rng.choice(['ddceb1','bd957b','d8c8b4','cfb79e','c7b39a']),detail=1 if n in ['高远楼'] else 0,roof=m.rng.choice(['aaa38f','839199','bfae95','ada89b'])))
 # South and SW blocks in campus plan. Eight individual south residence wings.
 dorms=[(-366.5,-253.3,97.7),(-352,-302,60),(-347,-344,68.5),(-472,-213,66),(-466,-254,59),(-452,-307,72),(-443,-347,68)]
 for j,(xx,yy,L) in enumerate(dorms,25):
  pg=rect(xx-L/2,yy-9.55,xx+L/2,yy+9.55)
  obs.extend(common(m,pg,'30 · 学'+str(j),19.95,6,'b76a53','dorm',roof='9a998c'))
  F=Face(m,xx,yy+9.55,z(xx,yy),pi)
  for x0 in [-L*.27,L*.27]:
   F.block(x0,.88,-1.82,5.58,1.91,22.45,'a8553b')
   F.block(x0,.68,20.63,7.4,3.14,.59,'ecdfc4')
   for j0 in range(6):F.plate(x0,1.88,1.07+j0*3.28,1.02,1.27,'466272',GLASS)
  residence_end(m,xx,yy,z(xx,yy)+.44,L,19.1,19.95,j not in (25,))
 m.group('30b · 公寓连廊')
 for x,y,l in [(-400.,-233.,19),(-332,-323,22),(-449,-235,22),(-433,-328,22)]:
  m.box(x,y,z(x,y)+3.,5.51,l,14.,'b77352',cap='b9a688');obs.append(rect(x-2.85,y-l*.5,x+2.85,y+l*.5))
 from academic import exchange,history
 obs.extend(exchange(m));obs.extend(history(m))
 for j,(x,y,L,d) in enumerate([(-689,-234,62,29),(-738,-277,58,20),(-752,-335,63,21),(-671,-318,54,23),(-612,-416,69,21)]):
  pg=affinity.rotate(rect(x-L/2,y-d/2,x+L/2,y+d/2),16 if j<3 else 24)
  obs.extend(common(m,pg,'35 · 西南建筑群 '+str(j+1),16.+j,5,'c2b196','school',roof='ada998'))
 return obs

def northblock(m):
 from academic import zhiyuan
 return zhiyuan(m)
