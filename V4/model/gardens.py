"""Planting ledger, flower borders, furniture and roadside details, shared by all four seasons."""
from common import *
from landscape import bench, lamp, twin_lamp, bicycle, planter
from streets import at
import landscape as v3
import streets
from collections import Counter

class Ledger:
    """Record individual plants at the survey's original points instead of baking faceted crowns."""
    def __init__(self,m):
        self.m=m;self.rng=random.Random(41026);self.n=0
    def finish(self):pass
    def tree(self,x,y,h,t,detail=0,c=None):
        m=self.m
        x,y,h=float(x),float(y),float(h)
        if m.no_trunk.contains(Point(x,y)):return
        near=m.G.split(' /')[0][0:3].strip()
        r=random.Random(round(x*2143.3+y*2198.65))
        if t=='plane':
            t=r.choices(['locust','ginkgo','maple','blossom'],[.64,.15,.12,.09])[0]
            if near.startswith('40'):
                if -201<y<-158:t=r.choice(['ginkgo','ginkgo','locust','locust','locust'])
                if -68<y<-32:t=r.choice(['locust','locust','ginkgo'])
        if t=='pop':
            t='poplar'
            if -68<x<54 and -160<y<-79:t='ginkgo' if r.random()<.73 else 'poplar'
            if x>415 and y<-58 and y>-155 and r.random()<.69:
                t='maple'
        if t=='fir':
            t='spruce' if h>7. and r.random()<.64 else 'juniper'
        if t=='blossom':h*=.72
        if t=='maple' and h>11:h*=.825
        if m.tree_clear.contains(Point(x,y)):return
        h*=r.uniform(.966,1.046)
        m.plants.append([t,x,y,m.ground_z(x,y)-.105,h,r.uniform(.87,1.12),near])
        self.n+=1
    def tuft(self,p,rad,c,hi=0):
        x,y,h=[float(k) for k in p]
        m=self.m
        if m.G.startswith('44'):return
        t='barberry' if colour(c)[0]>colour(c)[1] else 'box'
        ht=max(.21,h+rad[2]*.91-m.ground_z(x,y))
        bottom=m.ground_z(x,y)-.05
        if h-bottom>rad[2]+.32 and m.G.startswith(('41','43')):
            bottom=h-rad[2]*.98
            ht=rad[2]*1.95
        if m.road_mask.contains(Point(x,y)) and not m.G.startswith(('41','43')):return
        m.plants.append([t,x,y,bottom,ht,1.78*max(rad[0],rad[1])/ht,m.G[:2]])

def willow(m,g,x,y,h):g.tree(x,y,h,'willow',1)
def clipped(m,g,x,y,h=2.45,r=2.35):
    m.plants.append(['topiary',x,y,m.ground_z(x,y)-.082,h+.79,2*r/(h+.79),'修剪木'])
def overlay(m,p,w,col,offset=.071,mat=PATH):
    m.path(p,w,lambda x,y:z(x,y)+offset,col,mat,1.69)
def guide_sign(m,x,y,a,name,en,dest,eng):
    F=Face(m,x,y,z(x,y),a)
    blue='21467d';ivory='f2f2ec'
    F.block(0,.0,-.32,.251,.25,3.73,blue,METAL)
    for h in [.28,.372,2.52,2.61,3.31]:F.block(0,.0,h,.28,.284,.07,ivory,METAL)
    F.block(-.53,0,2.81,2.32,.189,.54,blue,METAL)
    F.plate(-.53,.101,2.819,2.31,.192,ivory,METAL)
    F.type(name,-.48,.119,3.167,.178,.33,ivory)
    F.type(en,-.49,.121,2.921,.091,.071,blue)
    for s in (-1,1):
        F.type(('东' if s==1 else '西'),-.53+s*.966,.124,3.164,.127,.19,ivory)
        F.type(('E' if s==1 else 'W'),-.53+s*.966,.124,2.912,.094,.137,blue)
    F.block(-1.12,0,2.08,2.11,.185,.551,ivory,METAL)
    F.type(dest,-1.09,.115,2.461,.136,.217,blue)
    F.type(eng,-1.09,.12,2.263,.074,.054,blue)
    F.block(-1.768,.119,2.349,.313,.041,.028,blue)
    for s in (-1,1):
        F.beam((-1.927,.114,2.36),(-1.82,.114,2.36+s*.095),.015,blue,4)
    for i in range(5):F.block(-.529+i*.053,.114,2.287,.027,.028,.129,blue)
    F.block(-.42,.114,2.257,.287,.033,.027,blue)
    for s in (-1,1):F.beam((-.42,.114,2.488),(-.42+.143*s,.114,2.423),.014,blue,4)
def bollards(m,x,y,a,count,step):
    F=Face(m,x,y,z(x,y),a)
    for j in range(count):
        u=(j-(count-1)/2)*step
        xx,yy,_=F.xyz(u,0,0)
        if not m.road_mask.contains(Point(xx,yy)):
            h=z(xx,yy)
            m.col(xx,yy,h-.19,.097,.89,'515f62',10,.082,METAL)
            m.col(xx,yy,h+.54,.091,.064,'efc15c',10,m=METAL)
            m.col(xx,yy,h+.71,.096,.047,'c8c9bc',10,m=METAL)
def litter_bin(m,x,y,a):
    F=Face(m,x,y,z(x,y),a)
    F.block(0,0,-.09,1.19,.54,.26,'565e59',METAL)
    for s,c in [(-1,'3e6469'),(1,'395483')]:
        F.block(.284*s,0,.17,.527,.43,.81,c,METAL)
        F.block(.284*s,.222,.71,.38,.049,.17,'243837',METAL)
        F.block(.284*s,.222,.48,.14,.038,.115,'e5eadf',METAL)
        F.block(.566*s,0,.1,.053,.52,1.04,'485349',METAL)
    F.block(0,0,1.103,1.35,.7,.117,'888873',METAL)
def garden(m,buildings,roads,sports):
    m.tree_clear=unary_union([rect(118.,-79.,183.,-35.),rect(197.,-139,304,-84),rect(-107,-144,52,-99),
                                rect(-176,-206,-134,-187),rect(180,-202,213,-172),
                                rect(318,-50,397,-29),rect(-413,86,-351,117),rect(-194,139,-71,158),
                                rect(411,-118,631,-99),rect(631,-112.3,677,-100),rect(-174,-12,-79,41)])
    shapely.prepare(m.tree_clear)
    # Keep the centre of the main stair clear: use a rank on each side of the approach.
    def racks(m,x,y,ang):
        if m.G.startswith('42 ') and -95.<x<-93.:
            k=round((y+126.4)/1.64)
            y=-120.+(-1 if k<12 else 1)*(8.74+1.62*(k%12))
        bicycle(m,x,y,ang)
    oldBike=v3.bicycle
    v3.bicycle=racks
    prev=v3.Grove,v3.willow,v3.clipped
    v3.Grove,v3.willow,v3.clipped=Ledger,willow,clipped
    try:v3.plant(m,buildings,roads,sports)
    finally:
        v3.Grove,v3.willow,v3.clipped=prev
        v3.bicycle=oldBike
    R=random.Random(5023)
    # Keep trunks off accessible paving, and reserve planting wells around the museum.
    def put(t,x,y,h,w=1,zone='园林',base=None):
        g=m.ground_z(x,y)
        m.plants.append([t,x,y,g-.07 if base is None else base,h,w,zone])
    def shrub(x,y,h,w,t='box'):put(t,x,y,h,w/h)
    def flowerband(track,width,t,step=.81,height=.47,offset=.24,edged=True,bed=True):
        l=LineString(track)
        if bed:
            pg=l.buffer(width*.5,quad_segs=4,cap_style=1)
            streets.pave(m,pg,offset-.082,'73513b',SOIL)
            if edged:
                for s in [-1,1]:
                    r=l.offset_curve(s*(width*.5+.07))
                    if r.geom_type=='LineString':
                        overlay(m,list(r.coords),.168,'cbbba1',offset-.014,CLAD)
        rows=max(1,round(width/.66))
        for j in range(rows):
            for d in np.arange(.13+.31*(j%2),l.length,step):
                x,y,a=at(l,d,(j-(rows-1)/2)*width/rows+R.uniform(-.072,.072))
                f=t[j%len(t)] if type(t)==list else t
                put(f,x,y,height*R.uniform(.79,1.13),step*1.32/height,'花带',z(x,y)+offset-.086)
    def roses(x,y,w,d,palette):
        # Alternating flowers and low box edging form the entrance parterres.
        for j in range(3):
            xx=x+(j-1)*w*.29
            flowerband([(xx,y-d/2),(xx,y+d/2)],w*.27,palette[j%len(palette)],.77,.51,.192,False)
        for j in range(2):
            for i in np.arange(-d*.5,d*.5,1.16):
                shrub(x+(j-.5)*w,y+i,.59,1.31)
    m.group('48a · 中轴花境 / 连续绿篱与花带')
    # Entrance and memorial court, curved flower bands under a double line of maples.
    for sg in (-1,1):
        flowerband([(688.2,-105+sg*.36),(688.2,-105+sg*9.02)],1.05,['scarlet','gold'],.65,.34,1.34,False,False)
        roses(610.86,-105.7+sg*8.58,14.51,2.1,['scarlet','gold','scarlet'])
        flowerband([(603.34,-105.7+sg*12.3),(609.1,-105.7+sg*14.2),(617.66,-105.7+sg*18.1)],2.68,
            ['scarlet','gold','pink','gold'],.78,.58,.24)
        flowerband([(587.3,-105.5+sg*8.31),(593.,-105.5+sg*6.53),(598.67,-105.5+sg*8.12)],
                   1.63,['pink','gold'],.72,.47)
        for j in range(7):
            xx=441.+j*17.05
            coords=[(x,-109.2+sg*(12.27+3.11*sin(x*.067))+(.021*(x-411))) for x in np.linspace(xx,xx+15.73,9)]
            flowerband(coords,1.78,['gold','scarlet','gold'] if j%3 else ['pink','pink','scarlet'],.81,.49,.22,False)
            if j%2==0:
                put('blossom',xx+4.,coords[2][1]+sg*3.32,5.89,1.08)
                put('juniper',xx+12.,coords[6][1]+sg*3.02,6.,.96)
        for xi in np.arange(434.,563.,3.05):
            yy=-109.2+sg*23.88+.019*(xi-416.)
            shrub(xi,yy,.67,2.47,'barberry' if int(xi/19)%3==0 else 'box')
        for xx in (418.,525.,580.,641.):
            yy=-108.+sg*24.1
            if not m.road_mask.contains(Point(xx,yy)):bench(m,xx,yy,pi if sg<0 else 0)
        for v in range(7):
            xx=643.7+v*3.26
            cy=-106+sg*(6.66+1.93*cos(v*.82))
            if not m.road_mask.contains(Point(xx,cy)):shrub(xx,cy,1.32,2.76,'barberry')
        # Limit tall trees on the rotunda lawn. Leave the central sight line open.
        for xx,yy,kind,h in [(285,15,'juniper',6.8),(285,20.5,'juniper',7.7),(269,25,'locust',7.34),
                             (260,19,'topiary',3.41),(252,23,'blossom',5.27),(228,25,'spruce',9.3),
                             (217,18,'ginkgo',7.6),(238,17,'topiary',3.5),(206,24,'poplar',13.2)]:
            y=-112+yy*sg
            if not roads.contains(Point(xx,y)):put(kind,xx,y,h,R.uniform(.89,1.22))
        for j in range(14):
            xx=199+j*6.13;yy=-112+sg*(31.6+3.1*cos(j*1.16))
            if roads.contains(Point(xx,yy)):continue
            shrub(xx,yy,R.uniform(1.45,2.88),R.uniform(2.91,4.85),'box' if j%4 else 'barberry')
        for x in (212,235.,263.,275):
            y=-111.+sg*8.5
            if not roads.contains(Point(x,y)):
                for dx in (-.92,.92):put('scarlet',x+dx,y,.5,3.5)
        # Low flowers along the curved edges of the granite disk, clear of cardinal crossings.
        for ex in [-1,1]:
            a=np.linspace(19.,67.,22)*pi/180
            p=[(75.+ex*cos(t)*28.89,-118.+sg*sin(t)*28.89) for t in a]
            flowerband(p,1.63,['gold','scarlet'],.75,.49,.218)
        for i in range(13):
            x=113+i*8.66;y=axial(x)+sg*3.7
            if not roads.contains(Point(x,y)) and abs(x-165)>8:
                put('blossom' if i%3 else 'ginkgo',x,y,R.uniform(5.7,8.28),1.09)
                for dx in (-2.,0.,2.):shrub(x+dx,y+sg*.57,.75,1.97,'barberry' if i%2 else 'box')
        # Library colonnade slopes and planting trays on the actual stair tiers.
        for i in range(4):
            q=16.37+i*1.73
            x=-111.+2.7+i*2.72
            for j in np.arange(q+.27,42.9,1.05):
                put('box',x,-120.+sg*j,.52,2.96,'昆仑堂绿篱',z(-96,-120)+4.41-.99-i*.5)
        for j in range(2):
            for q in np.arange(29.,44.,.92):
                put('box',-97.79+j*2.01,-120.+sg*q,.545,2.55,'昆仑堂绿篱',z(-96,-120)+4.41-3.05-.72*j)
        for a,b in [(-57,-32),(-22,.8),(11.,44.)]:
            y=axial(a)+sg*19.27
            flow='gold' if a<0 else 'pink'
            flowerband([(a,y),(b,axial(b)+sg*19.27)],1.01,[flow,'scarlet'],.81,.44,.25,True)
        for x in [-75.,-66.,-45.,-32.,-15.,10.,23.,34.]:
            y=axial(x)+sg*(22.11-.029*x)
            if x<-60:put('topiary',x,y,3.311,1.58,'昆仑堂前')
            if not roads.contains(Point(x,y)) and x>-55:put('ginkgo',x+1.33,y+sg*3.52,R.uniform(10.5,13.2))
    m.group('48b · 组团园艺 / 景观石、植树穴与踏步')
    for s in [-1,1]:
        for j in range(3):
            put('juniper',150.+s*(9.86+j*6.49),-64.+R.uniform(-1.3,1.3),R.uniform(5.3,8.44),1.21)
        flowerband([(150+s*8,-59.5),(150+s*27,-59.21)],1.48,['pink','gold'],.66,.42)
    # Stepping stones and rows of conifers opposite the museum, source: museum view.
    F=Face(m,-187.83,-234.82,0,.824)
    for j in range(14):
        x,y,_=F.xyz(-33.+j*5.33,10.39)
        if -31<(-33+j*5.33)<2.:continue
        if not roads.contains(Point(x,y)):
            put('juniper' if j%2 else 'spruce',x,y,R.uniform(5.2,9.14),1.39)
    for j in range(13):
        x,y,_=F.xyz(-32.+j*5.08,17.23)
        if not roads.contains(Point(x,y)):
            put('ginkgo',x,y,R.uniform(5.3,7.55),.87)
            m.col(x,y,z(x,y)-.09,.93,.103,'c39658',17,m=SOIL)
    for j in range(31):
        a=j/30
        q=-29+56*a
        x,y,_=F.xyz(q,27.+24*a+6.*sin(a*3.14))
        if not roads.contains(Point(x,y)):
            m.box(x,y,z(x,y)-.09,.83,1.42,.19,'dfd2b6',.36,CLAD)
            if j%3==2:put('ginkgo',x+4.,y-3.2,R.uniform(4.5,6.9),1.)
    # Five dining forecourts and a sweep of orchard planting between the residences.
    for x,y in [(-103,152.94),(-162,154.31),(-383,98.8),(-284,-12.85),(357,-374)]:
        for s in [-1,1]:
            xx=x+s*12.83
            if not m.road_mask.contains(Point(xx,y)):
                put('juniper',xx,y,6.89,1.36)
        for j in range(6):
            xx=x-16+j*.83
            if not m.road_mask.contains(Point(xx,y-1.7)):bicycle(m,xx,y-1.7,R.uniform(1.07,1.52))
    for i in range(4):
        for j in range(6):
            x=-164+8.97*j+R.uniform(-.58,.58);y=302+i*8.64+R.uniform(-.52,.52)
            if not buildings.contains(Point(x,y)) and not roads.contains(Point(x,y)):put('blossom',x,y,R.uniform(4.86,7.92),1.17,'梅园')
    # Buildings in the southwest retain smaller flowering garden trees and residential hedges.
    for i in range(3):
        for j in range(4):
            if i==1 and j==0:continue
            x=(94.-j*.97,138.7-.45*j,179.7-.42*j)[i];y=89+j*32.6-2.3*i
            for side in (-1,1):
                p=x+side*8.18;q=y-10.32
                if roads.contains(Point(p,q)):continue
                put('maple' if side>0 else 'blossom',p,q,R.uniform(5.4,7.82))
                for d in range(5):shrub(x+side*(3.5+d*1.56),y-8.56,.96,1.73)
    m.group('48c · 路旁小品 / 蓝白指路牌与休憩设施')
    guide_sign(m,-78.,58.2,0,'隆基路','Longji Road','闻欣堂','Wenxin Hall')
    guide_sign(m,68.59,-58.27,0,'树帜大道','Shuzhi Avenue','贺兰堂','Helan Hall')
    guide_sign(m,81.74,-171.46,pi,'安亭大道','Anting Avenue','秦岭堂','Qinling Hall')
    guide_sign(m,408.76,-101.02,pi/2,'隆基路','Longji Road','至公楼','Zhigong Hall')
    for xx,yy,aa,n in [(-70,-119,pi/2,6),(192,-178,0,5),(157,-57,0,5),(681,-116,pi/2,3),(421,-109,pi/2,5)]:
        bollards(m,xx,yy,aa,n,2.2)
    for xx,yy,aa in [(-88.,-95.,0),(-65,-142.,pi),(127.,-44.,0),(189.,-44.,0),(-383.,98.,pi),(207.,-181.,pi),
             (412.,-94.,.85),(584.,-134.,pi),(306.,-120.,pi),(112.,-109.,0),(-167.,145.,0),(-398.,259.,pi/2),(-338.,-180.,pi)]:
        litter_bin(m,xx,yy,aa)
    for xx in [125.,148.,201.,225.,248.]:
        yy=axial(xx)
        if not m.road_mask.contains(Point(xx,yy-2.65)):
            bench(m,xx,yy-2.73,pi)
    # Extra bicycle ranks at lecture hall and north dining pad.
    for x,y,num,angle in [(125,-43.8,8,.53),(167,-44.3,6,.96),(174,-181.5,8,1.29),(-402.,91.,13,1.18),(-282.,-12.6,8,1.43)]:
        for j in range(num):
            xx=x+j*.88
            if not m.road_mask.contains(Point(xx,y)):bicycle(m,xx,y+R.uniform(-.19,.19),angle+R.uniform(-.21,.25))
    clean(m,buildings,sports)

def clean(m,buildings,sports):
    rng=random.Random(13)
    building=buildings.buffer(.372)
    paths=m.road_mask.buffer(.39)
    for pg in (building,sports,paths,m.walk_mask):shapely.prepare(pg)
    kept=[]; trees=[]
    grid={}
    for t,x,y,b,h,w,n in m.plants:
        # Shrubs in planters are intentionally allowed above paving; trunks are strictly outside main paths.
        if n in ('字林','萃英山'):
            kept.append([t,x,y,b,h,w,n]);continue
        p=Point(x,y)
        if t in ('gold','pink','scarlet'):
            if not paths.contains(p) or n=='花带' and x>687.:kept.append([t,x,y,b,h,w,n])
            continue
        if t in ('box','barberry'):
            if not paths.contains(p):kept.append([t,x,y,b,h,w,n])
            continue
        if paths.contains(p) or sports.contains(p):continue
        if building.contains(p) and n not in ('43','41','园林'):continue
        if m.walk_mask.contains(p) and n not in ('昆仑堂前','修剪木','园林','43','41'):continue
        ix,iy=math.floor(x/4),math.floor(y/4)
        overlap=False
        for i in range(ix-1,ix+2):
            for j in range(iy-1,iy+2):
                for a,b0,ht in grid.get((i,j),[]):
                    if (a-x)**2+(b0-y)**2<min(3.03,(h+ht)*.113)**2:overlap=True
        if overlap:continue
        grid.setdefault((ix,iy),[]).append((x,y,h))
        plant=[t,x,y,b,h,w,n]
        kept.append(plant);trees.append(plant)
    # Real scattered leaf geometry below the deciduous canopy, winter hides all but branching.
    for t,x,y,b,h,w,n in trees:
        if t in ('juniper','spruce','topiary') or not (-290<y<31 and -459<x<644):continue
        for i in range(1+int(h>11.)):
            a=rng.random()*2*pi
            xx=x+cos(a)*h*.217;yy=y+sin(a)*h*.217
            pv=Point(xx,yy)
            d=.007 if m.road_mask.contains(pv) else .128 if m.walk_mask.contains(pv) else -.036
            kept.append(['litter',xx,yy,z(xx,yy)+d,1.,1.,'秋叶'])
    m.plants=kept
    print('Planting register:',Counter(a[0] for a in kept),flush=True)


def meadow(m,buildings,roads,sports):
    # Fine grass tufts are separate geometry so that they can be removed in snow.
    rng=np.random.default_rng(113)
    mask=unary_union([buildings.buffer(.74),roads.buffer(.47),sports.buffer(.6),m.walk_mask.buffer(.57)])
    shapely.prepare(mask)
    for x1,y1,x2,y2,step in [
        (410,-129,606,-88,1.31),(612,-123,678,-80,1.65),
        (108,-159,301,-66,1.52),(-87,-163,47,-78,1.63),
        (53,-297,89,-184,1.46),(-213,-292,-126,-233,1.56),
        (-196,-202,217,-166,1.76),(93,-78,211,-42,1.34)]:
        xx,yy=np.meshgrid(np.arange(x1,x2,step),np.arange(y1,y2,step))
        X=xx.ravel()+rng.uniform(-.49,.49,xx.size)*step
        Y=yy.ravel()+rng.uniform(-.49,.49,yy.size)*step
        ok=~shapely.contains_xy(mask,X,Y)
        ok&=rng.uniform(0,1,xx.size)<np.clip(.52+.26*np.sin(.21*X+.71*Y)+.18*np.cos(Y-.32*X),.26,.93)
        X,Y=X[ok],Y[ok]
        for x,y,g in zip(X,Y,m.ground_z(X,Y)):
            h=rng.uniform(.116,.207)
            m.plants.append(['sward',x,y,g-.026,h,step*1.19/h,'草坪草'])
