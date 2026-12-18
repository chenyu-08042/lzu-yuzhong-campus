"""Yuzhong / 03 · A single planar road graph over a piecewise graded site.
OSM centrelines, interpreted finishes. See SOURCES.md for independent constraints."""
from ground import *
from shapely.affinity import rotate, translate
FILL='566169'; STONE='d2c7b5'; PAINT='f6f0d9'
ANT=[(-514.49,-189.41),(-428.79,-189.52),(-300.9,-185.7),(-279.91,-184.91),(-159.85,-184.54),(-111.28,-183.13),(75.93,-177.70),(260.87,-172.51)]
SHU=[(-65.51,-56.49),(73.96,-53.35),(150,-51.5),(217.28,-49.95),(244.62,-49.51),(262.04,-45.87),(276.75,-36.35),(290.28,-24.73),(410.23,-21.44),(630.6,-17.37)]
DIS=fields[231918816][2][2:]
SOUTH=[(408.6,-191.68),(434.,-192.07),(496,-191.36),(554.,-190.61),(634.82,-189.16)]
BEND=[(260.87,-172.51),(273.59,-175.4),(282.33,-181.9),(289.5,-192.12),(294.,-196.),(300.32,-197.92)]
DRIVE=[(632.59,-101.68),(632.45,-145.68),(634.82,-189.16)]
NORTH=[(296.06,-101.87),(292.97,-24.59)]
GEX=[(612.1,-105.8),(627.9,-105.36)]
GRID_X=np.unique(np.r_[np.arange(-846,-470,13.),-470,GRADE_X,755.,np.arange(760.,883.,13.)])
GRID_Y=np.unique(np.r_[np.arange(-557,-510,13.),GRADE_Y,440.,np.arange(449.,565.,13.)])
def at(line,s,lateral=0):
 p=line.interpolate(s); u=line.interpolate(max(0,s-.22)); v=line.interpolate(min(line.length,s+.22))
 a=atan2(v.y-u.y,v.x-u.x)
 return p.x-lateral*sin(a),p.y+lateral*cos(a),a
def smooth(p,r=3.):
 # Blend at bends but keep all survey keypoints inside carriageway.
 pp=np.asarray(p,dtype='d');ans=[tuple(pp[0])]
 for a,b,c in zip(pp,pp[1:],pp[2:]):
  v,w=a-b,c-b;l=math.hypot(*v);n=math.hypot(*w)
  if min(l,n)<.02:continue
  if v@w<-.9995*l*n:ans.append(tuple(b));continue
  d=min(.38*l,.38*n,r)
  for t in np.arange(7)/6:ans.append(tuple(b+d*((1-t)**2*v/l+t*t*w/n)))
 ans.append(tuple(pp[-1]));return ans
def pts_lines(f):
 if f.is_empty:return
 if f.geom_type=='LineString':yield f
 elif hasattr(f,'geoms'):
  for g in f.geoms:yield from pts_lines(g)
def gradeclip(pg):
 for p in pts(pg):
  x,y,w,h=p.bounds
  xs=np.r_[x-.02,GRID_X[(GRID_X>x+.0001)&(GRID_X<w-.0001)],w+.02]
  ys=np.r_[y-.02,GRID_Y[(GRID_Y>y+.0001)&(GRID_Y<h-.0001)],h+.02]
  if len(xs)==len(ys)==2:yield p;continue
  shapely.prepare(p)
  for x1,x2 in zip(xs,xs[1:]):
   for y1,y2 in zip(ys,ys[1:]):
    tile=rect(x1,y1,x2,y2)
    if not p.intersects(tile):continue
    yield from pts(p.intersection(tile))
def pave(m,pg,top,color,mat=ROAD):
 for p in gradeclip(pg):m.roof(p,sl(top),color,mat)
def shape(q,rad=0.,eps=.014):
 q=shapely.set_precision(q,.004)
 if rad:q=q.buffer(rad,quad_segs=5).buffer(-rad,quad_segs=5)
 return shapely.set_precision(q.simplify(eps),.002)
def form(p,w):return LineString(p).buffer(w*.5,quad_segs=5,join_style=1)
def street_geometry():
 records=[]
 def add(k,n,way,width,p,basis='OSM',r=0):
  if r:p=smooth(p,r)
  L=LineString(p)
  clip=rect(-807,-530,858,533)
  for line in pts_lines(L.intersection(clip)):
   if line.length<.22:continue
   records.append(dict(category=k,name=n,osm=way,source=basis,width=float(width),points=[[round(x,4),round(y,4)] for x,y in line.coords]))
 add('main','安亭大道及西接段',[232120978,231918816,231918818],8.2,ANT,'OSM+GUIDE+LANE')
 add('main','树帜大道及东接段',[346702568,232120963],8.2,SHU,'OSM+GUIDE+WINTER',5.5)
 add('main','迪生大道·博物馆弯道及南段',[231918816],7.8,DIS,'OSM+GUIDE+LANE',5.)
 add('main','至公楼东南连接',[],7.8,SOUTH,'WINTER+AERIAL+S2',5.)
 add('main','至公楼西南连接',[],7.8,BEND,'WINTER+GUIDE',6.)
 add('main','东侧南北向连接',[245935383],7.05,DRIVE,'OSM+GUIDE+WINTER',4.)
 add('road','西廊连接',[],5.6,NORTH,'WINTER+GUIDE')

 add('road','', [232120978],6.,fields[232120978][2][:2])
 skip={231918816,231918818,232120978,346702568,232120963,346702561,346702562,346702563,231918810,346694256,232120950,232120981,232120984,232120999,245935383,648988054}
 # Service ways predating the western academic cluster; do not pave across post-2025 structures.
 skip|={464554914,464554915,464554918,464554919,464554920,464554921,464554922,464554923,464554925,232120980,232120986,232120997,232120996,232120989}
 # Small west academic services obsolete after 2025; replace overlapping porch stubs by shorter approaches.
 skip|={464554872,232120960,232120965,232120976,232120993,232120953,232120955,232120988}
 for j in range(4):
  for i,x in enumerate((94.-j*.97,138.7-.45*j,179.7-.42*j)):
   if i==1 and j==0:continue
   y=89.+j*32.6-2.3*i
   u=116.26-(y-102.26)*.03346 if i<2 else 161.76-(y-103.7)*.01545
   if j==0:u,v=(121.35,91.9) if i==0 else (157.41,95.03)
   else:v=y-10.55
   add('walk','小院便道',[],2.38,[(x,y-8.57),(x,y-11.86),(u,v)],'OSM vicinity / interpretation',.56)
 mains={346706572:7.8,346706568:7.8,346707839:7.7,346707840:7.5,231918807:7.22,346706570:7.55,346706573:7.8,346706571:7.28,346702567:7.25,231918806:7.1,1426248343:7.65,1426248344:7.65,1455385209:7.0,245935380:7.05,1426248342:5.6}
 for i,n,k,t,p in layout:
  if k!='highway' or i in skip:continue
  if t in ('motorway','primary','trunk'): continue
  basis='OSM'
  if i==232120952:p=[(-546.04,-133.46),(-550.,-10.),(-548.,82.),(-543.65,143.),(-543.9,160.9),(-568.81,184.5),(-571.24,217.19),(-542.69,555.93)]
  if i==346702566:p=[(-70.75,148.51),(-69.38,152.78),(-85.,150.41),(-129.,149.4),(-151.,151.04),(-189.32,149.76)]
  if i==464554942:p=[(470.4,-364.38),(500.,-363.72),(569.,-365.4),(591.,-365.3),(641.14,-360.64)]
  if i==346706576:p=p[:-1]+[(-183.61,-69.02)]
  if i==231922326:p=p[:5]+[(-242.,-529.85),(-165.19,-528.72)]+p[7:]
  if i==231922325:p=[p[0],(48.42,223.08),(48.86,206.5),(50.08,168.92),(51.6,122.1),p[-1]]
  if i==245935916:p=p[:5]+[(144.25,395.34),(144.65,373.76),(102.35,374.51)]
  if i==231922331:p=[p[0],(531.67,43.8),(531.22,73.45)]+p[2:]
  if i in (232120952,231922331,346702566,464554942,346706576,231922326,231922325,245935916):basis='OSM / adjusted at present-day building fronts'
  if i in mains:
   add('main',n or '',[i],mains[i],p,'OSM+WINTER' if i==346706572 else 'OSM',3.75)
  elif t in ('footway','steps','cycleway','pedestrian','path','track'):
   add('walk',n or '',[i],8.35 if i==231918812 else 2.95,p)
  elif t=='tertiary':
   add('outer',n or '',[i],13.,p)
  else:
   w=4.12 if i in (231922325,231922326,231922331,245935916,245935915,346702566) else 6.2 if t in ['unclassified','residential'] else 5.45
   add('road',n or '',[i],w,p,basis)
 # The disk and the library apron are separate from the vehicle graph.
 for n,w,p in [
 ('学舍铺地',7.35,[(-370,-208),(-370,-187)]),
 ('馆前',6.2,[(-227,-186),(-227,-213)]),
 ('南北穿广场',7.66,[(75.93,-177.7),(75,-118),(73.96,-53.35),(72.07,-21.59)]),
 ('图书馆南北侧',3.41,[(-25.67,-180.64),(-26.77,-136.31),(-27.86,-104.21),(-28.65,-55.64)]),
 ('图书馆南北侧',3.41,[(6.6,-179.71),(6.27,-135.98),(4.66,-103.21),(3.37,-54.89)]),
 ('天山堂前场',32.5,[(150,-51.5),(150,-39.2)]),
 ('中轴步道',4.17,[(98.,-117.35),(157.,-115.85),(235.,-113.18),(291,-112)]),
 ('草地斜径',3.82,[(128,-174.5),(140,-145),(165.1,-115.55),(153.4,-79),(144,-52.)]),
 ('东岔',2.86,[(165.1,-115.55),(186.3,-91),(194.7,-70),(198,-50)]),
 ('草地东缘',3.1,[(261,-173),(244,-143),(229,-112.75),(218.11,-82.68)]),
 ('草地东缘',3.4,[(283,-185),(279,-111.78),(280.7,-33.01)]),
 ('至公楼西门',16.6,[(275.5,-112.26),(310.,-111.6)]),
 ('至公楼东门',20.,[(394,-110),(424.,-109.5)]),
 ('东侧横径',5.7,[(425,-171.5),(422.8,-110),(420.5,-45.)]),
 ('东侧横径',10.45,[(573.3,-140),(572.55,-106.62),(571.69,-76.17)]),
 ('主门南侧步道',2.83,[(636,-132),(668,-130.3),(687,-126.6),(719,-131)]),
 ('外围台地',3.28,[(-440,243.),(-454,252.),(-528,251.)]),
 ('西南连廊',2.86,[(-278,-211.8),(-279.91,-184.91)])]:
  add('walk',n,[],w,p,'WINTER+AERIAL' if n in ['中轴步道','草地斜径','草地东缘','东岔','天山堂前场','至公楼西门'] else 'GUIDE+AERIAL (interpretation)',1.3)
 for s in (-1,1):
  add('walk','东侧林荫步道',[],4.08,[(419.,-109.5+s*30.4),(572.55,-106.62+s*31.3),(627.,-105.54+s*32.2)],'AERIAL+WINTER')
 return records

def build(m):
 rec=street_geometry()
 m.street_controls=rec
 (O/'road_network.json').write_text(json.dumps(dict(axes='local ENU metres; widths & profiles are estimates; no routing use',credits='© OpenStreetMap contributors, ODbL · auxiliary control: LZU public campus plan, aerial references, modified Copernicus Sentinel data 2026.',grade_X=GRADE_X,profile_X=GRADE_H,grade_Y=GRADE_Y,profile_Y=GRADE_D,segments=rec),ensure_ascii=False,indent=1),encoding='utf8')
 def bands(kind,delta=0.):
  return unary_union([form(r['points'],r['width']+2*delta) for r in rec if r['category'] in kind])
 rp=shape(bands({'road','main','outer'}),2.15,.018);main=bands({'main'},.5)
 core=shape(bands({'main'},2.09).union(rp.buffer(1.18,quad_segs=4)),1.02,.037)
 disk=Point(75,-118).buffer(27.75,quad_segs=36)
 axis=Polygon([(-103.5,-140),(-64,-139.95),(55,-134.3),(55,-100.76),(-64,-100.57),(-103.5,-101.12)])
 apron=rect(-107.2,-164.45,-59.76,-76.1)
 west=rect(282.5,-134.8,309.45,-88.7)
 sign=Polygon([(620.45,-139.92),(632.45,-139.44),(632.65,-73.5),(619.0,-73.79)])
 # Separated vehicle loops and pink entrance aprons, not a carpet joining the gate to the portico.
 gate=unary_union([rect(666.5,-151,712.6,-59.4),Polygon([(707,-131),(739,-137.8),(773,-118),(777,-87),(751,-66.8),(701,-74.51)])])
 walks=bands({'walk'})
 plaza=shape(unary_union([walks,disk,axis,apron,west,sign,gate,rect(411,-143.7,425.16,-75.88)]),.88)
 wp=shape(unary_union([core,plaza]).difference(rp))
 # Keep exact common boundaries, with one vertical curb around each joined road island.
 wp=wp.difference(rp)
 m.road_mask=rp;m.walk_mask=wp;m.plaza_mask=plaza
 m.group('01 · 车行道 / joined asphalt')
 pave(m,rp,.0,FILL)
 m.group('01a · 铺装 / pedestrian courts')
 pale=wp.intersection(plaza)
 pave(m,pale,.114,STONE)
 pave(m,wp.difference(pale),.114,'bd9184')
 # Small, staggered warm rose pavers along the central promenades. Locations interpreted.
 verge=wp.difference(plaza).difference(rp.buffer(.23,quad_segs=3))
 shapely.prepare(verge)
 for row in rec:
  if not row['name'].startswith(('安亭','树帜','迪生')):continue
  line=LineString(row['points'])
  for side in [-1,1]:
   for mark in np.arange(1.06,line.length-1.,2.26):
    x,y,phi=at(line,mark,side*(row['width']*.5+1.098))
    if not (-327<x<244 and -302<y<-44):continue
    xx=x-.49*side*sin(phi);yy=y+.49*side*cos(phi)
    if not verge.covers(Point(xx,yy).buffer(.285,quad_segs=2)):continue
    rot=rotate(rect(xx-.169,yy-.169,xx+.169,yy+.169),phi+pi*.25,use_radians=True)
    pave(m,rot,.119,'d8c3a9')
    if abs(sin(phi))<.174:
     for t in [-1,1]:
      u=xx+t*.293*cos(phi);v=yy+t*.293*sin(phi)
      if verge.covers(Point(u,v).buffer(.11,quad_segs=2)):
       pave(m,rotate(rect(u-.056,v-.056,u+.056,v+.056),phi+pi*.25,use_radians=True),.119,'d5bea5')

 m.group('01b · 路缘 / cast stone kerbs')
 offset=shape(rp.buffer(.171,quad_segs=4),eps=.011)
 pave(m,offset.difference(rp),.136,'d6cfc1')
 for pg in pts(rp):
  for r in [pg.exterior,*pg.interiors]:
   for (x1,y1),(x2,y2) in zip(r.coords,list(r.coords)[1:]):
    if abs(x1-x2)+abs(y1-y2)<.011:continue
    levels=[0.,1.]
    if abs(x2-x1)>1.e-8:levels.extend([t for v in GRID_X if 0.<(t:=(v-x1)/(x2-x1))<1.])
    if abs(y2-y1)>1.e-8:levels.extend([t for v in GRID_Y if 0.<(t:=(v-y1)/(y2-y1))<1.])
    levels=sorted(levels)
    for u,v in zip(levels,levels[1:]):
     a,b=x1+u*(x2-x1),y1+u*(y2-y1);x,y=x1+v*(x2-x1),y1+v*(y2-y1)
     za,zb=z(a,b),z(x,y)
     m.quad((x,y,zb),(a,b,za),(a,b,za+.135),(x,y,zb+.135),'b3ad9f',ROAD)
 m.group('01c · 路面线与过街带 / lane markings')
 # Thin white lines on the east approach from autumn aerial; faded dashes through the west groves.
 zones=main.intersection(rect(401,-235,758,32))
 white=rp.buffer(-.23,quad_segs=4).difference(rp.buffer(-.35,quad_segs=4)).intersection(zones)
 pave(m,white,.014,'dddcd2')
 # White paint, modelled locations: road crossings are not a compliance map.
 crossings=[(-118.8,-183.34),(75.93,-177.7),(252.3,-172.9),
  (74,-53.35),(145.2,-51.6),(422.6,-21.2),(420.7,-191.9),
  (543.5,-190.74),(632.62,-105.65),(413.08,-109.4),(296.52,-111.67)]
 breaks=[]
 paths=[(LineString(r['points']),r['width']) for r in rec if r['category']=='main']
 def tile(x,y,l,w,a):
  return Polygon([(x+u*l*cos(a)-v*w*sin(a),y+u*l*sin(a)+v*w*cos(a)) for u,v in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))])
 for cx,cy in crossings:
  p=Point(cx,cy);l,w=min(paths,key=lambda u:u[0].distance(p))
  s=l.project(p);xx,yy,ang=at(l,s)
  for a in np.arange(-w/2+.56,w/2-.28,.87):
   u=xx-a*sin(ang);v=yy+a*cos(ang)
   pave(m,tile(u,v,3.84,.39,ang),.021,PAINT)
  breaks.append(Point(xx,yy).buffer(4.))
  if l.length>50 and cx>408:
   for sign0 in [-1,1]:
    if s+sign0*12.3<1 or s+sign0*12.3>l.length-1:continue
    x,y,a=at(l,s+sign0*12.3,sign0*w/4.)
    diam=Polygon([(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)) for u,v in [(1.45,0),(0,.58),(-1.45,0),(0,-.58)]])
    pave(m,diam.difference(diam.buffer(-.105)),.021,PAINT)
 gap=unary_union(breaks+[Point(x,y).buffer(4.55) for x,y in [(-301,-185.7),(-111.28,-183.13),(217.3,-49.95),(260.87,-172.51),(410.23,-21.44),(411.49,-189.91),(630.6,-17.37),(634.82,-189.16)]])
 shapely.prepare(gap)
 for (l,w),rr in zip(paths,[q for q in rec if q['category']=='main']):
  if w<7.21 or (rr['osm'] and rr['osm'][0] in (1426248343,1426248344)):continue
  for s in np.arange(3.7,l.length-1.7,7.45):
   x,y,a=at(l,s)
   if gap.contains(Point(x,y)) or x< -467 or x>741:continue
   if x>401. and -235.<y<32.:pave(m,tile(x,y,2.74,.125,a),.012,'e1decd')
   elif rr['name'].startswith(('安亭','树帜','迪生')):pave(m,tile(x,y,1.99,.119,a),.012,'cfb86e')
 # Circular court and axial granite bands. The exact radial paving design is illustrative.
 m.group('02 · 中心广场 / library court')
 for radius,wid,c in [(27.45,.59,'989888'),(26.41,.16,'9c9787'),(22.94,.46,'aca08f'),(15.14,.23,'ae9e8c'),(11.62,.21,'968878'),(3.3,.52,'a69887')]:
  p=Point(75,-118).buffer(radius,quad_segs=36)
  pave(m,p.difference(p.buffer(-wid)),.136,c)
 for j in range(20):
  a=.1*pi*j
  x=75+13.07*cos(a);y=-118+13.07*sin(a)
  pave(m,tile(x,y,19.3,.09,a),.128,'afa08f')
 for s in (-1,1):
  for u,w in [(13.5,.33),(12.7,.13),(5.3,.19)]:
   pave(m,form([(-103,-120.8+s*u),(48,-117.9+s*u)],w),.127,'ad9f90')
 for x in np.arange(-94,43,3.8):
  y=-120.8+.0191*(x+103)
  pave(m,tile(x,y,29.11,.04,pi*.5+.019),.124,'b7ac9a')
 # Clipped walkway corridors and actual junctions reserved for protective vegetation masks.
 reserved=unary_union([wp,rp]).buffer(.65)
 return reserved
