"""Planted groves, transit edges, benches, bikes, courtyards. Individual planting is illustrative."""
from landmarks import *
from scipy.spatial import ConvexHull
from collections import defaultdict
class Grove:
 def __init__(self,m):
  self.m=m;self.buf=defaultdict(list);self.n=0;self.rng=random.Random(41026)
 def tuft(self,p,rad,c,hi=0):
  self.buf[(self.m.gid,int(hi))].append([*p,*rad,*colour(c)])
 def finish(self):
  m=self.m;r=np.random.default_rng(52)
  lat=1.618033989
  for (group,q),rows in self.buf.items():
   base=[]
   for s in [-1,1]:
    for t in [-lat,lat]:base += [(0,s,t),(s,t,0),(t,0,s)]
   base=np.asarray(base);base=base/np.linalg.norm(base,axis=1)[:,None]
   if q:
    ff=ConvexHull(base).simplices
    edges=np.unique(np.sort(np.vstack([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]]),axis=1),axis=0)
    base=np.vstack([base,base[edges].mean(1)]);base/=np.linalg.norm(base,axis=1)[:,None]
   topo=ConvexHull(base).simplices.copy()
   pts0=base[topo];a=np.cross(pts0[:,1]-pts0[:,0],pts0[:,2]-pts0[:,0])
   rev=(a*pts0[:,0]).sum(1)<0
   topo[rev]=topo[rev,::-1]
   for k in range(0,len(rows),750):
    a=np.asarray(rows[k:k+750]).astype('f4');n=len(a)
    c=a[:,:3];scale=a[:,3:6];clr=a[:,6:]
    ang=r.random(n)*2*pi;u=np.cos(ang)[:,None];v=np.sin(ang)[:,None]
    P=np.zeros((n,len(base),3),np.float32)
    P[:,:,0]=base[:,0]*u-base[:,1]*v;P[:,:,1]=base[:,0]*v+base[:,1]*u;P[:,:,2]=base[:,2]
    P*=r.uniform(.82,1.19,(n,len(base),1))
    shade=np.clip(1+P[:,:,2][:,topo].mean(2)*.105+r.normal(0,.067,(n,len(topo))),.77,1.27)
    F=(np.arange(n)[:,None,None]*len(base)+topo).reshape(-1,3).astype('i4')
    V=(P*scale[:,None,:]+c[:,None,:]).reshape(-1,3).astype('f4')
    C=np.clip((clr[:,None,:]*shade[:,:,None]).reshape(-1,3),0,255).astype('u1')
    m.blocks.append((V,F,C,np.full(len(F),group,'i4'),np.full(len(F),LEAF,'u1')))
  print('woody plant instances',self.n,'crown meshes',sum(map(len,self.buf.values())),flush=True)
 def tree(self,x,y,h,t,detail=0,c=None):
  if hasattr(self.m,'no_trunk') and self.m.no_trunk.contains(Point(x,y)):return
  self.n+=1
  if self.n%110==0:self.m.flush()
  m=self.m;R=self.rng;U=R.uniform;b=z(x,y)-.34
  if (x< -470 or x>755 or y< -510 or y>440) and hasattr(m,'ground_z'):
   b=m.ground_z(x,y)-.275
  if t=='fir':
   c=c or R.choice(['3a633c','486f51','41583a','688045','386048','376647','4b6843','5b753f'])
   rr=h*U(.13,.20)
   m.col(x,y,b,.015*h,h*.6,'735842',6,.008*h)
   if not detail:
    for j in range(3):m.col(x,y,b+h*(.12+j*.19),rr*(1-j*.20),h*(.38-j*.03),tone(c,.85+j*.093),7,.016,LEAF,j*.2)
   else:
    self.tuft((x,y,b+h*.46),(rr*.81,rr*.81,h*.35),c,1)
    for j in range(7):
     a=R.random()*6.28;rr0=rr*(1-j*.104)
     m.col(x,y,b+h*(.12+j*.105),rr0,h*(.33-.014*j),tone(c,.84+j*.049),9,.04,LEAF,a)
     for k in range(5):
      v=a+2*pi*k/5;w=rr0*U(.46,.81)
      self.tuft((x+w*cos(v),y+w*sin(v),b+h*(.164+j*.105+U(-.03,.03))),(rr0*.36,rr0*.34,.09*h),tone(c,U(.82,1.12)))
   return
  pop=t=='pop'; maple=t=='maple'
  c=c or R.choice(['9ca349','b4af46','838c3e','6f893c','99a43d','6f8c46','c3a642','dda63d','d99a34','7e8d3e','759240','b28c3c','568449','809b45'])
  if maple:c=R.choice(['b45128','bd6736','d88235','d48a35','c95f31'])
  trunk=R.choice(['65543e','705b47','645241','6d543e'])
  r=h*U(.011,.016)
  v=h*U(.016,.045); a=R.random()*pi*2
  cx,cy=x+v*cos(a),y+v*sin(a)
  w=h*(U(.13,.177) if pop else U(.359,.435) if detail==3 else U(.24,.34))
  ch=h*(.36 if pop else .305 if detail==3 else .27);cz=b+h-ch
  if detail:
   m.col(x,y,b,r,1.52,'e3dfcd',8,r*.91)
   m.beam((x,y,b+1.52),(cx,cy,cz),r*.92,trunk,7,0,r*.31)
  else:m.col(x,y,b,r,h*.69,trunk,5,r*.36)
  if not detail:
   self.tuft((x,y,cz),(w,w*.94,ch),c)
   for j in range(3 if h>7.5 else 1):
    d=a+2*pi*j/3
    self.tuft((x+w*.49*cos(d),y+w*.49*sin(d),cz+ch*U(-.32,.33)),(w*.72,w*.67,ch*.73),tone(c,U(.86,1.098)))
   return
  # Tiered canopy, visible bifurcating branches and sun-touched grape-like leaf tips.
  self.tuft((cx,cy,cz),(w*.86,w*.74,ch*.96),tone(c,.77),1)
  for j in range(6):
   d=a+2*pi*j/6+U(-.25,.25)
   rad=w*U(.56,.85);xx=cx+rad*cos(d);yy=cy+rad*sin(d);zz=cz+U(-.4,.46)*ch
   px=x+(cx-x)*.4;py=y+(cy-y)*.4;pz=b+h*U(.26,.48)
   junction=((px+xx)*.5,(py+yy)*.5,pz+(zz-pz)*.37)
   m.beam((px,py,pz),junction,r*.65,trunk,6,0,r*.35)
   m.beam(junction,(xx,yy,zz),r*.38,trunk,5,0,r*.14)
   self.tuft((xx,yy,zz),(w*U(.52,.77),w*.62,ch*U(.48,.7)),tone(c,U(.86,1.08)),1)
   for k in range(5 if detail>=2 else 2):
    v=d+U(-1.36,1.36);rr=w*U(.28,.61)
    hit=(xx+rr*cos(v),yy+rr*sin(v),zz+U(-.53,.52)*ch)
    if k==0:m.beam(junction,hit,r*.22,trunk,4,0,r*.09)
    self.tuft(hit,(w*U(.22,.38),w*.31,ch*U(.23,.43)),tone(c,U(.82,1.2)))
    if detail>=2:
     for i in range(3):
      sid=U(-1.5,1.5);dr=w*.3
      self.tuft((hit[0]+dr*cos(v+sid),hit[1]+dr*sin(v+sid),hit[2]+dr*U(-.92,.82)),(dr*U(.31,.58),dr*.43,dr*.6),tone(c,U(.9,1.21)))
def willow(m,G,x,y,h):
 R=G.rng;U=R.uniform;G.n+=1
 b=z(x,y)-.33;dx=U(-.63,.63);dy=U(-.64,.74)
 r=.39*h;top=(x+dx,y+dy,b+.55*h)
 trunk='655846';cc=R.choice(['466942','547244','527249','607b4c','6d803b','708548'])
 m.col(x,y,b,h*.021,1.54,'e1dfcb',7,h*.019)
 m.beam((x,y,b+1.52),top,h*.019,trunk,7,0,h*.012)
 G.tuft((x+dx,y+dy,b+h*.72),(r*.76,r*.81,.30*h),tone(cc,.83),1)
 for j in range(8):
  a=j*pi/4+U(-.21,.21)
  x1,y1=x+dx+r*.42*cos(a),y+dy+r*.42*sin(a)
  cx=x+dx+r*U(.64,.86)*cos(a);cy=y+dy+r*U(.64,.86)*sin(a);cz=b+h*U(.62,.83)
  knot=(x1,y1,cz-1.22)
  m.beam((x+dx*.61,y+dy*.61,b+h*.375),knot,.146,trunk,6,0,.073)
  m.beam(knot,(cx,cy,cz),.075,trunk,4,0,.033)
  v=tone(cc,U(.9,1.19))
  G.tuft((cx,cy,cz),(r*.44,r*.43,h*.171),v,1)
  for draw in range(8):
   a1=a+U(-1.10,1.10)
   rad=r*U(.27,.51);disp=U(.18,.81)
   tx=cx+cos(a1)*rad;ty=cy+sin(a1)*rad
   hz=cz+h*U(-.09,.075)
   length=h*U(.21,.514)
   length=min(length,hz-b-1.56)
   sw=U(.46,.87); shade=tone(v,U(.79,1.19))
   G.tuft((tx,ty,hz-length*.19),(sw,sw*.82,length*.41),shade)
   def pt(t,side):
    q=t/4
    rr=disp*math.sin(pi*q*.81)+sw*.4
    band=side*(sw*(.74-q*.61))
    return (tx+cos(a1)*rr-sin(a1)*band+.21*q,ty+sin(a1)*rr+cos(a1)*band+.57*q*q,hz+.47-length*q)
   for t in range(4):
    m.quad(pt(t,-1),pt(t+1,-1),pt(t+1,1),pt(t,1),tone(shade,1.05-.062*t),LEAF)
   if draw%2:
    G.tuft(pt(3.11,0),(.26,.24,length*.165),tone(shade,.89))

def clipped(m,G,x,y,h=2.45,r=2.35):
 base=z(x,y)
 m.col(x,y,base-.45,.093,h+.47,'6e5440',6,.076)
 c=G.rng.choice(['526935','576d3a','46643b','647b37'])
 G.tuft((x,y,base+h),(r,r*.93,.73),c,1)
 for j in range(7):
  a=j*2*pi/7
  G.tuft((x+.61*r*cos(a),y+.61*r*sin(a),base+h-.055),(.46*r,.46*r,.56),tone(c,G.rng.uniform(.86,1.19)))

def twin_lamp(m,x,y,h=6.4,yaw=0):
 F=Face(m,x,y,z(x,y),yaw)
 m.col(x,y,F.z-.17,.168,.78,'9fada9',7,.118,METAL)
 m.col(x,y,F.z+.54,.103,h-.61,'d5d9d7',8,.075,METAL)
 for sg in [-1,1]:
  F.beam((0,0,h-.95),(sg*.71,0,h+.01),.059,'cad1cb')
  F.beam((0,0,h-.21),(sg*1.65,0,h+.26),.06,'d4d9d4')
  F.block(sg*1.54,0,h+.155,.62,.367,.113,'ced5ce',METAL)
  F.block(sg*1.54,0,h+.139,.58,.325,.07,'fff3cb',LIGHT)

def planter(m,G,x,y,w,d,c='cbbda4',base=None):
 b=z(x,y) if base is None else base
 m.box(x,y,b-.56,w,d,.93,c,cap='e0d4be')
 m.box(x,y,b+.36,w+.16,d+.16,.12,'deceb3')
 m.box(x,y,b+.467,w-.22,d-.22,.09,'796044')
 for i in range(max(1,int(w/.91))):
  for j in range(max(1,int(d/1.1))):
   xx=x-.5*w+(i+.5)*w/max(1,int(w/.91));yy=y-.5*d+(j+.5)*d/max(1,int(d/1.1))
   G.tuft((xx,yy,b+.77),(.75,.73,G.rng.uniform(.42,.61)),G.rng.choice(['668035','728836','869237','5f7538']),1)
def lamp(m,x,y,h=6.5,yaw=0):
 b=z(x,y)
 F=Face(m,x,y,b,yaw)
 # Historic fixtures are bi-colour steel: a slender ivory head on a green or ochre lower pole.
 shaft='378475' if y< -148 else 'b6a164'
 for z1,w,d,col in [(-.28,.154,.57,shaft),(.22,.099,2.34,shaft),(2.54,.083,h-2.57,'dfded5')]:
  m.col(x,y,b+z1,w,d,col,8,w*.84,METAL)
 F.beam((0,0,h-.87),(0,.19,h-.38),.047,'e5e1d7')
 F.beam((0,.19,h-.38),(0,.61,h-.058),.049,'e5e1d7')
 F.beam((0,.61,h-.058),(0,1.31,h+.051),.051,'d4d6cf')
 F.block(0,1.43,h-.076,.334,.79,.146,'daddd7',METAL)
 F.block(0,1.44,h-.116,.293,.68,.075,'fff2ca',LIGHT)
 F.block(.06,.02,.68,.047,.148,.076,'bebcae')
def avenue_blade(m,x,y,a,name,en):
 # Photo-based sign silhouette. The disk is a simplified geometric medallion, not a seal or university logo.
 F=Face(m,x,y,z(x,y)+.114,a)
 B='156baf';T='283038';I='e1e5df'
 F.block(0,0,-.162,.211,.19,.241,'bdbaaa',METAL)
 F.block(0,0,.015,.109,.105,2.628,B,METAL)
 F.block(0,0,2.63,.138,.129,.069,'eace68',METAL)
 F.block(-.39,.077,2.103,1.36,.076,.356,B,METAL)
 F.plate(-.39,.119,2.134,1.31,.303,I,METAL)
 F.type(name,-.535,.131,2.312,.093,.106,T)
 F.type(en,-.526,.131,2.199,.046,.037,T)
 for k in [-1,1]:
  x0=-.54+k*.394
  F.type(('西' if k<0 else '东') if cos(a)>0 else ('东' if k<0 else '西'),x0,.131,2.325,.048,.06,T)
  F.type(('W' if k<0 else 'E') if cos(a)>0 else ('E' if k<0 else 'W'),x0,.131,2.216,.045,.06,T)
  x1=x0-k*.041
  m.surface([F.xyz(x1,.134,2.272),F.xyz(x1-k*.049,.134,2.304),F.xyz(x1-k*.049,.134,2.24)],[(0,1,2)],T,METAL)
 for i,(rd,c) in enumerate([(.251,B),(.228,'dfe1d9'),(.188,'78a4bc'),(.179,'e0dfce')]):
  m.beam(F.xyz(.265,.027+i*.037,2.277),F.xyz(.265,.129+i*.012,2.277),rd,c,28,METAL)
 for j in [-2,-1,0,1,2]:F.plate(.265+j*.033,.17,2.241,.014,.073,'5384a9')
 F.beam((.167,.17,2.322),(.265,.17,2.354),.008,'5089b3')
 F.beam((.265,.17,2.354),(.363,.17,2.322),.008,'5089b3')
 F.plate(.265,.17,2.23,.206,.012,'5788ab')
def bench(m,x,y,a=0):
 b=z(x,y)
 F=Face(m,x,y,b,a)
 for i in (-1,1):
  for k in [-1,1]:F.block(i*.79,k*.22,-.23,.083,.086,.66,'44514a',METAL)
  F.block(i*.79,0,.35,.092,.57,.08,'495346',METAL)
  F.beam((i*.79,-.22,.05),(i*.79,-.34,1.08),.052,'444f47')
 for j in range(4):
  F.block(0,-.19+j*.13,.427,2.06,.109,.06,'996438')
  if j<3:F.block(0,-.285-j*.021,.62+j*.15,2.06,.092,.124,'a97245')
def sign(m,x,y,a,text):
 b=z(x,y);F=Face(m,x,y,b,a)
 for sx in [-.91,.91]:
  m.col(*F.xyz(sx,0,-.22),.042,2.93,'36504d',6,m=METAL)
  m.col(*F.xyz(sx,0,.0),.075,.24,'49625d',7,m=METAL)
 F.block(0,0,1.87,2.25,.13,.76,'ece4d0',METAL)
 F.block(0,.0,1.899,2.184,.15,.70,'1d565a',METAL)
 F.type(text,0,.091,2.239,.307,.421,'f6ead7')
def bicycle(m,x,y,ang):
 R=m.rng
 F=Face(m,x,y,z(x,y)+.025,ang); metal='344744';frame=R.choice(['b4412e','2e8c92','18778b','333e4c','de9a1e','345d66','e88c2d'])
 for dx in [-.556,.556]:
  for k in range(16):
   a=k*pi/8;d=(k+1)*pi/8
   P=(dx+.3*cos(a),0,.31+.3*sin(a));Q=(dx+.3*cos(d),0,.31+.3*sin(d))
   F.beam(P,Q,.027,'283239',4)
   if k%2==0:F.beam(P,(dx,0,.31),.005,'acb1aa',3)
 for a,b in [((-.556,0,.31),(-.15,0,.76)),((-.556,0,.31),(-.05,0,.29)),((-.05,0,.29),(-.15,0,.8)),((-.05,0,.29),(.35,0,.65)),((-.15,0,.72),(.34,0,.71)),((.556,0,.31),(.34,0,.91))]:F.beam(a,b,.024,frame)
 F.block(-.15,0,.8,.25,.17,.072,metal,METAL)
 F.beam((.33,-.25,.92),(.33,.25,.92),.021,metal)
 F.block(.56,0,.74,.27,.38,.19,'58615a',METAL,cap='35413f')
 F.beam((-.05,0,.29),(-.05,.15,.01),.019,metal)
def plant(m,building,roads,sports):
 G=Grove(m);R=G.rng
 # The road/deck exclusion is shared by every planting stage. Never obscure junctions.
 from streets import at, ANT, SHU
 m.no_trunk=unary_union([m.road_mask.buffer(.8),building.buffer(.25),rect(207.,-151.,304.,-83.4)])
 shapely.prepare(m.no_trunk)
 buffer=unary_union([m.road_mask.buffer(1.7),building.buffer(1.04),m.walk_mask.buffer(.22),sports])
 lampavoid=unary_union([m.road_mask.buffer(.84),building.buffer(.69),sports])
 shapely.prepare(buffer);shapely.prepare(lampavoid)
 m.group('40 · 行道树与路灯 / planted boulevards')
 # One set of survey polylines drives lamp spacing, trees and planted borders;
 # verge details are interpreted from the two airborne references, not field-inventoried.
 for r in m.street_controls:
  if r['category']!='main':continue
  l=LineString(r['points']); half=r['width']*.5
  major=r['name'].startswith(('安亭','树帜','迪生','至公楼东南','至公楼西南','励志'))
  full=r['name'].startswith(('安亭','树帜'))
  # Keep both vehicle loops in front of the two gate wings open.
  if r['osm'] in [[1426248343],[1426248344],[1426248342]]:continue
  if not major and not r['name'] and not r['osm']:continue
  for side in [-1,1]:
   for st in np.arange(3.1+R.uniform(0.,3.),l.length-1.4,7.54 if full else 8.48 if major else 9.2):
    x,y,a=at(l,st+R.uniform(-.45,.45),side*(half+R.uniform(2.72,3.53)))
    if buffer.contains(Point(x,y)):continue
    if 124.<x<176 and -74.<y< -25:continue
    if -1.<x<90 and -65.<y<-42 and abs(x-74)<9:continue
    if -150<x<-86 and -184<y<-167 and R.random()<.45:continue
    if -319<x<-289 and -202<y<-177:continue
    if -365<x<-284 and -203<y<-191 and R.random()<.26:continue
    if -392<x<-355 and -202<y<-173 and abs(x+370)<5.95:continue
    if -255<x<-179 and -205<y<-173 and R.random()<.33:continue
    if 394<x<442 and -141<y<-78:continue
    if 266<x<320 and -132<y<-89:continue
    if -1.<x<268 and -69<y<-39:
     h=R.uniform(11.53,15.3);cat='plane' if R.random()<.84 else 'pop'
    else:h=R.uniform(12.6,16.12) if full else R.uniform(9.8,14.96);cat='plane' if R.random()<.73 else 'pop'
    clr=R.choice(['718a3e','718943','7a903e','899431','b7a444','c4a640','b18e2e','a6903e','728f42','5c8242','b1a14a','77943c'])
    detailed=(full and (-405<x<262) or -310<x<-227 and -280<y<-185 or 421<x<600 and -212<y<-176)
    G.tree(x,y,h,cat,3 if detailed and cat=='plane' and st%14.01<4.0 else 1 if detailed or (major and st%20.<9) else 0,clr)
    if major:
     for d in [-2.5,-1.25,0.,1.25,2.5]:
      u,v,b=at(l,st+d,side*(half+3.84))
      if buffer.contains(Point(u,v)) or y> -40:continue
      if 93<x<214 and -72<y<-27 and side>0:continue
      G.tuft((u,v,z(u,v)+.46),(1.23,.92,R.uniform(.57,.83)),R.choice(['6a8135','5a7333','748940','82933b','708e3c']))
   for st in np.arange(6.2+(side+1)*1.93,l.length-2.,24.53 if major else 34.8):
    x,y,a=at(l,st,side*(half+1.92))
    if lampavoid.contains(Point(x,y)) or (124<x<182 and -70<y<-25):continue
    if abs(y+109)<13.2 and 288<x<423:continue
    lamp(m,x,y,R.uniform(6.5,7.48),a+(pi if side<0 else 0))
    if -400<x<180 and -195<y<-170 and st%5.<2.6:
     xx,yy,_=at(l,st+2.86,side*(half+1.87))
     if not lampavoid.contains(Point(xx,yy)):bench(m,xx,yy,a+(pi if side<0 else 0))
 # Blade silhouette from campus photo series; use only named stretches. Local offsets are approximate.
 m.group('40a · 校园路名牌 / interpreted wayfinding')
 from streets import DIS
 for road,xx,sign,n,en in [(ANT,80.9,1,'安亭大道','ANTING AV'),(ANT,-125.6,-1,'安亭大道','ANTING AV'),(SHU,188.,-1,'树帜大道','SHUZHI AV'),(SHU,92.,1,'树帜大道','SHUZHI AV'),(DIS,38.6,1,'迪生大道','DISHENG AV')]:
  L=LineString(road)
  py=float(np.interp(xx,*zip(*road))) if road!=DIS else -369.
  d=L.project(Point(xx,py))
  x,y,a=at(L,d,sign*(4.67 if road!=DIS else 4.45))
  if not m.road_mask.contains(Point(x,y)):avenue_blade(m,x,y,a+(pi if sign==-1 else 0),n,en)
 m.group('40 · 行道树与路灯 / planted boulevards')
 # Additional vegetation behind the two west road verges.
 for x in np.arange(-410,-90,9.52):
  y=-167.+R.uniform(-2.6,2.6)
  if not buffer.contains(Point(x,y)):G.tree(x,y,R.uniform(8.9,14.76),R.choice(['fir','plane','pop','pop']),0,R.choice(['467143','576a37','6f7d32','637b36']))
 m.group('41 · 雨棚与车架 / bicycle pockets')
 for j in range(2):
  x0=-389 if j==0 else -358
  for k in range(8):
   x=x0+k*.83; y=-198.6+R.uniform(-.4,.4)
   bicycle(m,x,y,R.uniform(1.02,1.44))
  for dx in [-.6,3.1,6.7]:m.col(x0+dx,-199.22,z(x0+dx,-199.22)-.1,.044,1.01,'768786',7,m=METAL)
  m.beam((x0-.6,-199.22,z(x0-.6,-199.22)+.9),(x0+6.7,-199.22,z(x0+6.7,-199.22)+.9),.042,'788887',7,METAL)
 for i in range(7):bicycle(m,-340+i*.94,-179.36,1.33+R.uniform(-.16,.18))
 for s in [-1,1]:
  planter(m,G,-370+s*7.11,-203.45,4.74,1.98)
  planter(m,G,-370+s*16.91,-203.8,8.7,1.87)
  for k in range(3):G.tree(-370+s*(10.91+k*5.85),-202.76,R.uniform(3.3,5.66),'fir',1)
  for k in [4.77,7.08,9.37]:
   xx=-370+s*k;yy=-196.2;zz=z(xx,yy)
   m.col(xx,yy,zz-.09,.087,.82,'354c50',8,m=METAL)
   m.col(xx,yy,zz+.56,.093,.091,'f4dc9d',8,m=LIGHT)
   m.col(xx,yy,zz+.68,.105,.07,'56584f',8,m=METAL)
 # Kunlun: pale paving and double bands of golden crowns, seen in the autumn aerial.
 m.group('42 · 昆仑堂前庭 / Kunlun axis')
 for s in [-1,1]:
  for i,x in enumerate(np.arange(-56.7,49,6.16)):
   ax=x+R.uniform(-.42,.43);ay=-119.+.0184*x
   if abs(x+27.1)<3.35 or abs(x-5.55)<3.1:continue
   yy=ay+s*(20.8-x*.024)
   if buffer.contains(Point(ax,yy)):continue
   G.tree(ax,yy,R.uniform(8.87,13.6),'pop',1,R.choice(['e4ae30','d8a125','e4bd25','efbe3c','db9e16','c3a326','e8a931']))
   xx=ax+1.25;yy2=yy+s*7.22
   if not buffer.contains(Point(xx,yy2)):
    G.tree(xx,yy2,R.uniform(10.4,14.2),'pop' if i%5 else 'fir',1,R.choice(['c9a737','d89d25','ebb83f','d7b735']) if i%5 else '465b34')
   for j in range(4):
    px=ax+(j-1.5)*1.5;py=yy+s*.73
    G.tuft((px,py,z(px,py)+.49),(.99,1.27,.83),R.choice(['7f8e32','6a8531','59813c','839435']))
   if i%3==0:
    twin_lamp(m,ax,yy-s*2.44,7.2,0 if s>0 else pi)
    bench(m,ax-.44,yy-s*2.86,0 if s>0 else pi)
   if i%4==1 and not buffer.contains(Point(ax,yy+s*13.5)):
    willow(m,G,ax,yy+s*13.5,R.uniform(13.72,16.5))
  for x in [-90.,-82.3,-74.1]:
   yy=-120+s*R.uniform(34.14,37.91)
   clipped(m,G,x,yy,1.91,2.04)
   m.box(x,yy,z(x,yy)-.226,2.26,2.17,.31,'afaa99',cap='7b7056')
  for y in [-168.1,-157.4,-81,-70.,-62.85]:
   xx=74+s*(9.87+R.uniform(0,.65))
   G.tree(xx,y,R.uniform(4.82,6.9),'fir',1)
   for j in range(4):G.tuft((xx-s*1.43,y-3+j*1.82,z(xx,y)+.44),(1.16,1.65,.77),R.choice(['688636','6f8837','809849']),1)
 for j in range(24):
  ang=R.uniform(.44,1.93)
  yy=-126.4+j*1.64+R.uniform(-.19,.16)
  # Bicycle line is suggested in the reference, not a fixed rack inventory.
  bicycle(m,-94.12+R.uniform(-.31,.26),yy,ang)
 for i in (2,4,7,9,10,16,17,19,20,21,23,25,26,28):
  a=i*pi/15
  if abs(sin(a))<.46 or abs(cos(a))<.26:continue
  x,y=75+33.3*cos(a),-118.+33.3*sin(a)
  if i%4==0:
   twin_lamp(m,x,y,7.96,a-pi/2)
   bench(m,x-cos(a)*3.77,y-sin(a)*3.77,a-pi/2)
  if i in (4,25,26):G.tree(x,y,R.uniform(8.,13.2),'fir',1)
  elif i!=28:G.tree(x,y,R.uniform(4.21,6.66),'plane',1)
  for j in range(5):
   q=a+(j-2)*.0315;xx,yy=75+30.3*cos(q),-118+30.3*sin(q)
   G.tuft((xx,yy,z(xx,yy)+.53),(1.05,.95,.88),R.choice(['718234','728637','5d7739']),1)
 # Four short hedges articulate the eastern disk without occluding its walk.
 for a in np.radians([-33,-23,21,31]):
  x,y=75+30.41*cos(a),-118.+30.41*sin(a)
  if not buffer.contains(Point(x,y)):clipped(m,G,x,y,1.55,2.21)
 # Y-shaped garden paths in the western clock lawn cut diagonally through low shrubs.
 for i in range(14):
  for side in (-1,1):
   x=111.+i*12.43+R.uniform(-1.1,1.1); y=-117.36+(x-98)*.027+side*R.uniform(4.28,6.1)
   if buffer.contains(Point(x,y)):continue
   if i in (1,3,6,8,11,12):G.tree(x,y,R.uniform(7.52,12.97),'fir' if i%2 else 'pop',1)
   if i not in (0,1,4,5):
    for jj in range(5):
     ax=x+1.94*(jj-2)
     if not buffer.contains(Point(ax,y)):G.tuft((ax,y,z(ax,y)+.63),(1.57,1.64,R.uniform(.68,1.23)),R.choice(['7a9849','648343','64813b']))
 for i in range(9):
  for side in (-1,1):
   x=131.+i*17.24+R.uniform(-2.16,2.16); y=-114.1+side*R.uniform(31.8,40.)
   if 131<x<183 and side>0:continue
   if buffer.contains(Point(x,y)):continue
   G.tree(x,y,R.uniform(9.32,16.4),'fir' if i%2 else 'pop',1 if i<3 else 0,R.choice(['4b7648','48693e','567a3b','4b6840']))
   if i%3==0:twin_lamp(m,x,y-side*3.2,7.75,0)
 # Distant round shrubs and low, discontinuous garden edges framing the west rotunda.
 for s in (-1,1):
  for j in range(12):
   px=302.2+((j*3)%7)*.87+(j*.27)**2
   py=-111.6+s*(12.5+j*2.89)
   if lampavoid.contains(Point(px,py)):continue
   h=1.41+((j+2)%4)*.42
   G.tuft((px,py,z(px,py)+h*.7),(h*1.2,h*.93,h),['5b7e36','5b7735','467139','6b8b39'][j%4],1)
  for j in (1,3,7,9):
   px=274.1+(j%4)*.84
   py=-112.3+s*(10.07+j*2.62)
   if not buffer.contains(Point(px,py)):clipped(m,G,px,py,1.74,1.9)
 m.group('43 · 天山堂绿篱 / teaching forecourt')
 for s in [-1,1]:
  if s<0:
   planter(m,G,118.34,-42.4,3.3,2.35)
   G.tree(118.34,-42.4,5.51,'fir',1)
   for i in range(3):planter(m,G,112.-i*5.8,-42.35,5.72,2.35)
  else:
   planter(m,G,167.29,-43.3,2.44,3.76)
   planter(m,G,181.68,-42.35,6.58,2.36)
   G.tree(181.68,-42.35,5.1,'fir',1)
   for j in range(2):
    G.tuft((167.29,-42.44-j*1.61,z(167.29,-43.3)+1.11),(1.26,1.38,.91),'4d702a',1)
 # Side lamps & clipped evergreens on the southern walk, with real forecourt gaps.
 twin_lamp(m,132.26,-45.18,6.42)
 twin_lamp(m,178.87,-45.18,6.42)
 for i in range(3):clipped(m,G,124.32,-61.98-i*5.11,1.98,2.14)
 m.group('44 · 秋日路缘 / leaf accents')
 for xr in [-381,-346,-328,-260,-240,-230,-218,-184,-132,-92,-21,13,36,108,159]:
  for j in range(74):
   xx=xr+R.uniform(-5,5)
   yc=np.interp(xx,[-428.8,-370,-300.9,-279.91,-159.85,76,260.87],[-189.5,-190,-185.7,-184.91,-184.54,-177.7,-172.51])
   yy=yc+R.choice([-1,1])*R.uniform(3.0,4.055); zz=z(xx,yy)+.019
   a=R.uniform(0,2*pi);w=R.uniform(.044,.12)
   def lf(u,v,t):return (xx+(u*cos(a)-v*sin(a))*w,yy+(u*sin(a)+v*cos(a))*w,zz+t)
   m.quad(lf(-1,0,.003),lf(-.12,-.52,.014),lf(1,0,.003),lf(.04,.48,.012),R.choice(['b77a31','ba8d3c','e3b73e','daa842','b26121']),LEAF)
 # Secondary road tree rows and woodland. No stumps on top of buildings/playing fields.
 m.group('45 · 校园乔木 / seasonal campus groves')
 protected=unary_union([Point(-449,-402).buffer(21.3),Point(-459,-385).buffer(13.),building.buffer(2.24),roads,sports,rect(-426,-214,667,-169),rect(-115,-167,117,-46),rect(-415,-225,-319,-169),rect(120,-160,189,-39),rect(410,-152,759,-64),rect(-100,-168,41,-72)])
 shapely.prepare(protected);shapely.prepare(border)
 for i,n,k,t,p in layout:
  if not n or k!='highway' or n in ['树帜大道','安亭大道','迪生大道','励志路','力行西路','力行东路','学府大道','兴隆山大道']:continue
  l=LineString(p)
  for s in [-1,1]:
   walk=l.offset_curve(s*(6.5 if n!='迪生大道' else 7.8))
   for j in np.arange(2.,walk.length,9.3):
    pt=walk.interpolate(j);xx=pt.x;yy=pt.y
    if not border.contains(pt) or protected.contains(pt): continue
    G.tree(xx,yy,R.uniform(6.,11.5),R.choice(['pop','plane','plane','fir']))
 for xx in np.arange(-769,686,14):
  for yy in np.arange(-502,442,14.5):
   x=xx+R.uniform(-6.5,6.5);y=yy+R.uniform(-6,6)
   prob=.70 if (x< -270 or y>75 or x>280) else .46
   if R.random()>prob or not shapely.contains_xy(border,x,y) or shapely.contains_xy(protected,x,y):continue
   if -136<y<-76 and x<630 and x>392:continue
   if -80<y<-49 and 85<x<221:continue
   G.tree(x,y,R.uniform(6.4,13.05),R.choice(['plane','pop','pop','plane','plane','maple','fir']))
 m.group('46 · 东部林荫 / entrance')
 for sg in [-1,1]:
  for i,x in enumerate(range(427,622,6)):
   if abs(x-572)<8.:continue
   yc=-109.5+.0189*(x-419.)+sg*(30.4+(x-419)*.006)
   y=yc+sg*R.uniform(3.6,4.8)
   if not buffer.contains(Point(x,y)):
    G.tree(x,y,R.uniform(10.2,14.9),'pop',1 if x>546 else 0,R.choice(['a43326','8a3e34','b34738','c84938','a44634','b53224','be362d']))
    for k in range(3):G.tuft((x+k*1.93,y,z(x,y)+.54),(1.77,1.41,.93),'55753d')
   if x<602:
    yy=yc-sg*4.37
    if i%4==0 and not lampavoid.contains(Point(x,yy)):lamp(m,x,yy,6.92,pi if sg>0 else 0)
    if i%3!=1 and not buffer.contains(Point(x,yy)):
     G.tree(x,yy,R.uniform(7.3,11.85),'pop' if i%3 else 'plane',1 if i%3 else 0,R.choice(['a63335','98412f','9e4033','8a4934']))
   # Keep an unplanted transverse strip, for the x572 path and the sculpture court.
   if x<563.3:
    yy=-108.+sg*(15.34+2.56*sin(x/17)+R.uniform(-2.1,3.))
    if not buffer.contains(Point(x,yy)):
     if i%3:G.tree(x,yy,R.uniform(6.42,11.59),R.choice(['plane','pop','fir']),0,R.choice(['3d6736','798e34','326140','537949','6f852f','527534','bf9930','777d34']))
     for k in range(3):G.tuft((x+R.uniform(-2.26,2.63),yy-sg*R.uniform(.44,3.3),z(x,yy)+.73),(1.91,1.72,1.12),R.choice(['59814a','704137','709735','596f39']))
  for x in [641.4,647.9,654.,661.1]:
   for d in [28.61,37.61,44.4]:
    yy=-105.+sg*d
    if not buffer.contains(Point(x,yy)):G.tree(x,yy,R.uniform(8.49,12.78),'pop' if x>647 else 'plane',1,R.choice(['a5342f','ba4735','a3342b','bd5b38']))
  for x in np.arange(669,750,7.23):
   y=-104.7+sg*R.uniform(53.4,58.34)
   if not buffer.contains(Point(x,y)):G.tree(x,y,R.uniform(7.72,12.77),'plane',1)
 # Southern small landscaped pond (location only from campus guide)
 m.group('47 · 南区小水面 / interpreted pond')
 pond=Point(-449,-402).buffer(19.4,quad_segs=14).union(Point(-459,-385).buffer(11.56))
 m.roof(pond.buffer(1.31),sl(-.014),'bcac84',TERRAIN)
 m.roof(pond,sl(.002),'4d8991',WATER)
 for a in range(44):
  ang=2*pi*a/44
  x=-449+22.1*cos(ang);y=-402+21.3*sin(ang)
  G.tuft((x,y,z(x,y)+.71),(2.44,2.81,1.64),'6f853e')
 G.finish()
 east_and_west_belts(m,building)
 
def east_and_west_belts(m,building):
 # Distant supplementary planting in its own deterministic pass. Never
 # perturb the initial scene's leaf seeds while dressing distant groups.
 W=Grove(m);R=random.Random(3891);W.rng=R; keep=building.buffer(.61);shapely.prepare(keep)
 m.group('46b · 中轴景观 / east lawn and lower-slope groves')
 for sg in [-1,1]:
  for jj in range(59):
   x=421.41+3.115*jj+R.uniform(-1.88,1.88)
   cy=-106.+sg*29+.02*(x-527)
   y=cy+sg*R.uniform(9.81,22.19)
   if x>=426 and abs(x-572.)>8.3 and not keep.contains(Point(x,y)):
    c=R.choice(['3d642d','476539','538147','4c7a3b','5c873a','677737','b69831','567536'])
    W.tree(x,y,R.uniform(10.5,17.15),'plane',1 if jj%4==0 else 0,c)
   if jj%3==1 and 430<x<552:
    xx=x+R.uniform(-1.81,1.72)
    yy=-107+sg*R.uniform(17.87,22.46)
    cc=R.choice(['437139','4b753a','497143','547c40','567643','657739','bd9d33','697637'])
    W.tree(xx,yy,R.uniform(9.85,14.78),'plane',1 if jj%5==0 else 0,cc)
 for i in range(154):
  y=R.uniform(-233,350);x=R.uniform(-833,-781)
  if y>140:x-=17
  W.tree(x,y,R.uniform(6.9,12.92),'fir',0,R.choice(['435e3c','3a533c','344a30','526334']))
 W.finish()
