"""Deterministic multi-level branch prototypes. Each plant stores an individual transform and palette."""
from common import *
from atlas import atlas
from collections import Counter
from PIL import Image
from scipy.spatial import ConvexHull
# Material IDs shared with GLSL and film/shading.hpp
WOOD,DECIDUOUS,NEEDLE,FINE,SPRING,HEDGE,FALL,FLOWER,HERB,CORE=range(30,40)
# Palettes in display sRGB, before illumination. Winter sheds deciduous leaves and retains only the twigs.
SPECIES={
 'poplar': ('白杨',0, .173,'699341','f4ba39','948568','92b952'),
 'locust': ('国槐',1,.341,'598332','a3a032','8d7557','88af4b'),
 'ginkgo': ('银杏',2,.254,'799d39','ffbc1c','ae9467','9cbf51'),
 'maple': ('槭树',3,.364,'59883d','d54221','8a6546','93b34f'),
 'willow': ('垂柳',4,.376,'719b46','b79537','916735','acd353'),
 'blossom': ('观花小乔木',8,.414,'5b813e','d8752a','835f42','f8b2ad'),
 'spruce': ('云杉和松类',5,.194,'356344','3b5e3e','335343','457747'),
 'juniper': ('圆柏',6,.151,'37663c','455e2c','284839','538247'),
 'box': ('黄杨绿篱',9,.5,'689134','838c35','476044','81aa44'),
 'topiary': ('修剪木',9,.52,'498039','698932','33633a','5c9237'),
 'barberry': ('紫叶灌木',9,.5,'853833','ae3022','482f2b','a35253'),
 'gold': ('金黄花带',10,.5,'ffd047','ffae26','778282','ffd767'),
 'scarlet': ('朱红花带',10,.5,'ef3524','e85720','9f8882','ff7272'),
 'pink': ('粉紫花带',10,.5,'da6588','b64a84','818882','ffb0ce'),
 'litter': ('路缘落叶',12,1.75,'997239','df8833','b38b53','968338'),
 'sward': ('草坪草',14,.5,'68953e','a89e43','795531','89ab42')
}
SPEC=list(SPECIES)
TREES=SPEC[:8]
FLOWERS=['gold','scarlet','pink']
BUSHES=['box','barberry','topiary']
Z=np.array([0.,0.,1.])
def horiz(a): return np.array([cos(a),sin(a),0.])
def sh(t): return tuple(np.clip(np.round(np.array([t,t,t])*255),0,255).astype(int))
def normalized(p):return p/(np.linalg.norm(p)+1e-14)
class Plant(Model):
    def __init__(self,species,index,level):
        # No glyph table/large Model groups needed.
        self.v=[];self.f=[];self.c=[];self.g=[];self.m=[];self.gid=0;self.uv={}
        self.detail=level
        self.s=species;self.si=SPEC.index(species)
        self.rng=random.Random(62351+index*99993+4583*self.si)
        _,self.tile,self.radius,*pal=SPECIES[species]
        self.bark=self.rng.choice(['63503e','70563f','635341','594737','685642']) if species!='poplar' else '847762'
        if species in TREES[:6]:self.broad()
        elif species=='spruce' and index>=2:self.chinese_pine()
        elif species in ('spruce','juniper'):self.pine()
        elif species in BUSHES:self.hedge()
        elif species in FLOWERS:self.bloom()
        elif species=="sward":self.sward()
        else:self.litter()
    def array(self):
        V=np.asarray(self.v,'f4');F=np.asarray(self.f,'i4');C=np.asarray(self.c,'u1');M=np.asarray(self.m,'u1')
        uv=np.zeros((len(V),2),'f4')
        for i,d in self.uv.items():uv[i:i+4]=d
        return V,F,C,M,uv
    def branch(self,p,q,r,end,c=None,n=5):
        # Open ended limbs for interior branch joints, closed at thick visible cuts.
        if r==0:return
        if self.detail>=1 and n<6:n=3
        x,y,z=p;X,Y,W=q;a=X-x;b=Y-y;d=W-z
        h=math.hypot(a,b);l=math.sqrt(a*a+b*b+d*d)
        if l<1.e-6:return
        u,v=(-b/h,a/h) if h>1.e-7 else (1.,0.)
        w=(-d*v/l,d*u/l,(a*v-b*u)/l)
        c=c or self.bark
        P=[]
        for A,B in [(p,r),(q,end)]:
            for j in range(n):
                k=cos(j*2*pi/n)*B;t=sin(j*2*pi/n)*B
                P.append((A[0]+u*k+w[0]*t,A[1]+v*k+w[1]*t,A[2]+w[2]*t))
        f=[]
        for i in range(n):
            t=(i+1)%n;f.extend([(i,t,n+t),(i,n+t,n+i)])
        self.surface(P,f,c,WOOD)
    def branchlet(self,p,width,vec,a,level,illum=1,tile=None,center=False):
        if tile is None:tile=self.tile
        tangent=normalized(vec)
        u=horiz(a)
        # Avoid edge-on cards along the growth axis.
        q=np.dot(tangent,u)
        if abs(q)>.88:u=horiz(a+1.28);q=np.dot(tangent,u)
        U=normalized(u-q*tangent)*(.5*width)
        pp=p-.5*vec if center else p
        self.card(pp-U,pp+U,pp+vec+U,pp+vec-U,tile,sh(illum),level)
    def card(self,a,b,c,d,tile,v,kind):
        ii=len(self.v)
        self.quad(tuple(a),tuple(b),tuple(c),tuple(d),v,kind)
        u=(tile%4)*.25;d0=(tile//4)*.25
        self.uv[ii]=[(u+.001,d0+.249),(u+.249,d0+.249),(u+.249,d0+.001),(u+.001,d0+.001)]
    def dense_core(self,p,rr,level=CORE,shade=.72,res=0):
        a=[]
        for i in range(28 if res else 14):
            t=1-(i+.5)*2/(28 if res else 14)
            r=math.sqrt(max(0.,1-t*t))
            a.append(np.array([cos(i*2.4)*r,sin(i*2.4)*r,t])*np.array(rr)*self.rng.uniform(.924,1.06)+p)
        a=np.array(a);f=ConvexHull(a).simplices.copy()
        P=a[f];flip=(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])*(P[:,0]-p)).sum(1)<0
        f[flip]=f[flip,::-1]
        self.surface(a.tolist(),f.tolist(),sh(shade),level)
    def stem(self,H,r0,r1,white=True):
        R=self.rng;U=R.uniform
        a=U(-pi,pi);dir=horiz(a);ort=horiz(a+pi/2)
        low=.117 if self.s!='willow' else .091
        N=10 if self.detail==0 else 6
        off=U(.011,.031) if self.s!='willow' else U(.036,.08)
        def p(t):return t*Z+dir*(t*t*off)+ort*(.006*sin(t*14))
        h=[0.,.032,low,.179,.256,.354,.476,.618,.774,.891,.96]
        h=[t for t in h if t<H-.013]+[H]
        for a,b in zip(h,h[1:]):
            r=lambda t:(r0+(r1-r0)*(t/H))*(1.+.44*max(0.,1.-t/.046))
            self.branch(p(a),p(b),r(a),r(b),'ddd8c7' if a<low and white else self.bark,N)
        if self.detail==0:
            for j in range(5):
                v=horiz(j*2.4+.4)
                self.branch(p(.084)+v*r(.063)*.5,v*r0*2.03,.006,.008,'d9d2ba' if white else self.bark,5)
        return p
    def broad(self):
        s=self.s;R=self.rng;U=R.uniform
        slender=s=='poplar'
        willow=s=='willow'
        ginkgo=s=='ginkgo'
        cherry=s=='blossom'
        radius=self.radius
        thin=self.detail
        H=.937 if slender or ginkgo else .727 if not willow else .62
        stem=self.stem(H,.018 if willow else .0145,.0038,not cherry)
        count=21 if slender else 15 if ginkgo else 13
        yaw=U(0.,6.28)
        # Four levels, including true forks and a fine tracery of terminal branches for winter.
        knots=[]
        for j in range(count):
            s1=j/(count-1);a=yaw+j*2.397+U(-.174,.174)
            v=horiz(a);u=horiz(a+pi/2.)
            origin=.228+s1*(H-.27) if slender else .234+s1*(H-.286)
            if willow:origin*=.86
            h=(.432 if slender else .498)+s1*(.49 if slender else .406)
            if willow:h=.59+s1*.236
            if cherry:h-=.034
            width=radius*(.46+.54*(sin((.38+.61*s1)*pi)**.65)) if ginkgo else radius*(1-.51*s1**2.4)
            if slender:width=radius*(.73+.27*sin(s1*pi))*(1.-.48*s1**4)
            d=width*U(.62,.886);p=stem(origin)
            q=p+v*d*.31+u*U(-.016,.016)+Z*((h-origin)*U(.38,.62))
            r=(v*d+u*U(-.015,.015))+Z*(h+U(-.035,.03))
            if willow:r+=v*.024
            knots.append((a,p,q,r,v,u,width,s1))
        for j,(a,p,q,r,v,u,width,t) in enumerate(knots):
            rw=(.0083 if not slender else .0057)*(1.-.47*t)
            self.branch(p,q,rw,rw*.68,n=6)
            self.branch(q,r,rw*.71,rw*.36,n=5)
            leaves=5 if thin==0 else 3 if thin==1 else 2
            for k in range(leaves):
                sign=(-1 if k%2 else 1)
                ang=a+sign*U(.34,1.8)
                v1=horiz(ang)
                length=(.116 if not slender else .073)*U(.7,1.37)
                src=q+(r-q)*(k+1)/(leaves+.6)
                end=src+v1*length*.76+Z*U(.053,.147)
                if end[2]>.972:end[2]=U(.888,.976)
                bend=src+(end-src)*.49+u*U(-.026,.026)
                if thin==0:
                    self.branch(src,bend,rw*.42,rw*.216,n=4)
                    self.branch(bend,end,rw*.225,.00098,n=4)
                elif thin<2:self.branch(src,end,.00321,.00123,n=3)
                if thin<2 or k==0:
                    self.branchlet(end-Z*.04,.139 if not slender else .093,
                                   .043*v1+Z*U(.082,.167),ang+pi/2+.39,FINE,1.,7)
                if willow:
                    for l in range(6 if thin==0 else 3):
                        v2=horiz(ang+U(-1.4,1.4))
                        B=end+v2*U(.024,.113)
                        C=B+v2*.046-Z*U(.218,.466)
                        if thin==0:
                            self.branch(end,B,.002,.00081,n=3)
                            self.branch(B,C,.00092,.00033,n=3)
                        self.branchlet(B,.117 if not thin else .147,C-B,ang+l*.783,DECIDUOUS,U(.74,1.14))
                    continue
                for i in range([4,3,2][thin]):
                    av=ang+i*2.3995+U(-.47,.47)
                    side=horiz(av)
                    l1=U(.032,.102)*(.72 if slender else 1.)
                    tip=end+side*l1+Z*U(-.028,.062)
                    if thin==0:
                        src1=bend if i==1 else end
                        self.branch(src1,tip,.00157,.00054,n=3)
                        if i%2==0:self.branchlet(tip-Z*.022,.074,side*.049+Z*.065,av+pi/2,FINE,1.,7)
                    w=(.114 if slender else .152 if not ginkgo else .144)*U(.88,1.25)*[1.,1.57,2.15][thin]
                    main=tip
                    n=4 if thin==0 else 3 if thin==1 else 3
                    for h in range(n):
                        turn=av+2.17*h
                        hv=horiz(turn)
                        off=hv*.012+Z*U(-.018,.021)
                        center=main+off
                        T=normalized(hv*U(.28,.87)+Z*U(.09,.98))*w*U(.74,1.19)
                        intensity=(.52+.49*min(.92,main[2]))*U(.84,1.19)
                        self.branchlet(center,w*U(.9,1.19),T,turn+1.57+U(-.66,.66),DECIDUOUS,intensity,center=True)
                    if cherry and i<2:
                        self.branchlet(main-Z*.002,w*.97,side*w*.37+Z*w*.91,av+1.36,SPRING,.99,1,True)
        if willow:
            for j in range(47 if thin==0 else 29):
                a=j*2.398
                self.branchlet(horiz(a)*.151+Z*.734,.267,horiz(a)*.228+Z*.23,a+1.43,DECIDUOUS,.912,1,True)
    def pine(self):
        jun=self.s=='juniper';R=self.rng;U=R.uniform;thin=self.detail
        stem=self.stem(.967,.0134,.0017,False)
        # Branch whorls are offset each tier. No conical solids in the crown.
        layers=14 if not thin else 9 if thin==1 else 6
        for j in range(layers):
            t=(j+.21)/layers
            h=.088+.842*t
            wo=self.radius*((1.-t)**.38*(.76+.24*sin(pi*t)) if jun else (1-t)**.88)
            n=(10 if not thin else 8 if thin==1 else 6)
            for k in range(n):
                a=j*1.674+k*pi*2/n+U(-.21,.21)
                v=horiz(a);u=horiz(a+pi/2)
                p=stem(h)
                r=wo*U(.91,1.22)
                d=v*r+Z*(U(.034,.148) if jun else U(-.079,.001)*(1.-t)+.036*t)
                branch=p+d*.87
                if thin==0:self.branch(p,branch,.0038*(1.-.74*t),.00065,n=4)
                width=(.125 if jun else .146)*(.97-.55*t)*[1.,1.37,1.86][thin]
                for i in range([3,2,2][thin]):
                    side=(i-1 if not thin else i*2-1)
                    vec=d+u*(side*width*.28)+Z*((.127 if jun else .072)*U(.64,1.45))
                    start=p+v*.011+Z*U(-.036,.024)
                    if thin==2:vec*=1.24
                    self.branchlet(start,width,vec,a+1.57+side*1.07,NEEDLE,U(.7,1.16)*(.8+.21*t))
                if thin<2:
                    self.branchlet(branch-Z*.039,width*.5,Z*U(.045,.105)+v*.028,a,NEEDLE,.97)
        for j in range(7):
            self.branchlet(stem(.828),.093,Z*U(.136,.217),j*2.394,NEEDLE,1.)
    def chinese_pine(self):
        # Open whorls and swept terminal sprays as seen in front of
        # Tianshan Hall. Use the same needle atlas and snow response.
        R=self.rng;u=R.uniform;d=self.detail
        stem=self.stem(.941,.0173,.0037)
        tiers=(8,6,5)[d];arms=(5,5,4)[d]
        turn=u(0,2*pi)
        for i in range(tiers):
            t=(i+.16)/tiers
            h=.287+.642*t
            for k in range(arms):
                a=turn+i*2.43+2*pi*k/arms+u(-.28,.21)
                v=horiz(a);w=horiz(a+pi/2.)
                p=stem(h+u(-.038,.024))
                radius=(.234+.061*sin(pi*t)-.144*t**2)*u(.73,1.19)
                rise=u(-.059,.049)*(1-t)+.068*t
                q=p+v*(radius*.54)+Z*(rise*.68-.026)
                tip=q+v*radius*.49+w*u(-.028,.042)+Z*(rise*.32+.061)
                if d<2:
                    self.branch(p,q,.0076*(1.-.51*t),.0041,n=5)
                    self.branch(q,tip,.0041,.00132,n=4)
                for j in range((5,4,3)[d]):
                    frac=j/((5,4,3)[d]-1)
                    sign=1. if j%2 else -1.
                    end=q+(tip-q)*frac+w*sign*u(.042,.102)+Z*u(.004,.034)
                    if d==0:self.branch(q+(tip-q)*(.71*frac),end,.00252,.00085,n=3)
                    for l in range((4,3,2)[d]):
                        turn1=a+1.67*l+.746*j
                        width=(.136,.165,.239)[d]*(1-.27*t)
                        vec=horiz(turn1)*(.126,.144,.201)[d]+Z*u(.059,.126)
                        self.branchlet(end-Z*.016,width,vec,turn1+1.18,NEEDLE,u(.68,1.21),center=True)
                if d==0:
                    self.branchlet(tip,.122,Z*.113+v*.081,a+1.41,NEEDLE,1.08)
        for k in range(11):
            a=k*2.4
            self.branchlet(stem(.877),.154,Z*u(.094,.175)+horiz(a)*.075,a+1.413,NEEDLE,1.02)
    def hedge(self):
        R=self.rng;U=R.uniform
        t=self.s=='topiary'
        if t:
            self.stem(.715,.026,.014,False)
            for j in range(7):self.branch(Z*.486,horiz(j*2.399)*.31+Z*.714,.017,.006)
        p=Z*(.746 if t else .418)
        dz=.23 if t else .48
        rr=.491
        self.dense_core(p,(rr*.81,rr*.79,dz*.863),shade=.53,res=1)
        N=[49 if t else 32,18,9][self.detail]
        for j in range(N):
            a=j*2.399+U(-.27,.27)
            q=2*(j+.5)/N-1
            v=horiz(a)
            pt=p+v*rr*math.sqrt(1-q*q)*.772+Z*(q*dz*.74)
            w=U(.29,.61) if not self.detail else U(.439,.71)
            self.branchlet(pt,w,Z*w*(.69 if t else 1)+v*U(.02,.25),a+1.57,HEDGE,U(.751,1.14),center=True)
            if not self.detail:self.branchlet(pt,w,v*w*.98+Z*w*.23,a+1.27,HEDGE,U(.813,1.11),center=True)
    def bloom(self):
        R=self.rng;U=R.uniform;thin=self.detail
        for j in range([14,8,4][thin]):
            a=j*2.399
            p=horiz(a)*U(.075,.368)
            self.branchlet(p,.59,Z*U(.43,.876)+horiz(a)*.09,a+1.57,HERB,U(.78,1.21),11)
        for j in range([21,12,6][thin]):
            a=j*2.399
            v=horiz(a)
            p=v*U(.049,.47)+Z*U(.51,1.117)
            size=U(.119,.235)*[1.,1.28,1.68][thin]
            if thin==0:self.branch(p*.5,p,.009,.006,'466036',3)
            self.branchlet(p,size,horiz(a)*size+.07*Z,a+pi/2,FLOWER,U(.831,1.13),10,True)
            if thin!=2:self.branchlet(p,size,Z*size*.86,a,FLOWER,U(.864,1.16),10,True)
    def sward(self):
        U=self.rng.uniform
        for j in range((31,13,5)[self.detail]):
            a=U(0,2*pi)
            center=horiz(a)*U(.07,.54)
            u=horiz(a+.86)*U(.102,.213)*(1.+self.detail*.19)
            height=U(.54,1.23)
            v=Z*height+horiz(a-.75)*U(.011,.034)
            self.card(center-u,center+u,center+u+v,center-u+v,14+j%2,sh(U(.85,1.08)),40)
    def litter(self):
        r=self.rng
        for _ in range([24,12,5][self.detail]):
            a=r.random()*pi*2
            v=horiz(a)
            s=r.uniform(.124,.256)
            self.branchlet(horiz(r.random()*pi*2)*r.uniform(.12,1.88)+Z*r.uniform(.008,.025),
                           s,v*s+Z*r.uniform(-.008,.018),a+pi/2,FALL,r.uniform(.78,1.12),r.choice([12,13]),True)

def color(species,idx,R,zone):
    pal=np.array([colour(c) for c in SPECIES[species][3:]],'f4')
    f=R.uniform(.847,1.097)
    tint=R.random()
    if species in TREES[:6]:
        alt=dict(poplar='bc9526',maple='f18d24',ginkgo='fff24c',locust='ecac24',willow='b3b351',blossom='a62829')
        pal[1]+=(np.array(colour(alt[species]))-pal[1])*tint**1.8
        pal[0]+=(np.array([118,157,64])-pal[0])*tint*.38
    if species in ('spruce','juniper') and zone=='字林':f*=.612
    if zone=='东门校徽岛' and species=='box':pal*=np.array([.65,.78,.84])
    if zone=='东草坪红叶':
        pal[0]=colour(R.choice(['835044','91433c','8a4341','75533d']))
        pal[1]=colour(R.choice(['b02739','a62337','c33442','a33447']))
    if zone=='东草坪林冠':pal[1]=colour(R.choice(['577631','758b34','8b913b','668737','768c3c','bc9836']))
    if zone in ('西草坪松带','贺兰堂侧松','庭前油松'):
        pal[:]=np.array([colour(c) for c in ('3c5939','455635','445242','455e3a')])
    if zone=='贺兰堂垂柳':
        pal[:]=np.array([colour(c) for c in ('6b9c45','a9ac40','9e9967','87ad42')])
    if zone=='东草坪银杉':
        pal[:]=np.array([colour(c) for c in ('49665f','435e55','465b56','546e5c')])
    if zone in ('东操西杨林','南操北缘杨树林'):
        pal[1]=colour(R.choice(['9ba830','91a531','84a230','aeab33','c8b435','b1ab40']))
    if zone=='南操北缘红叶':
        pal[0]=colour(R.choice(['b63855','873044','a73649']))
        pal[1]=colour(R.choice(['bc2853','a62e46','a52348']))
    if zone=='东草坪银杏':pal[1]=colour(R.choice(['f2c336','eccf24','e6c73b','ffdb51']))
    if species=='litter':pal[1]=colour(R.choice(['bd5234','cab437','ec9b21','c86524','e8b53c']))
    return np.clip(pal*f,0,255).astype('u1')
def create():
    if not (WORK/'atlas.png').exists():atlas()
    plants=json.loads((WORK/'plants.json').read_text())
    labels=[];assets=[];protos={};R=random.Random(63369)
    for t in SPEC:
        count=3 if t in TREES and t not in ['blossom','willow','spruce','juniper'] else 2 if t in TREES+['box','litter'] else 1
        if t=='spruce':count=4
        if t=='barberry':protos[t]=protos['box'];continue
        if t in ['scarlet','pink']:protos[t]=protos['gold'];continue
        protos[t]=[]
        for k in range(count):
            protos[t].append(len(labels))
            labels.append('pinus_'+str(k-2) if t=='spruce' and k>=2 else t+'_'+str(k))
            for j in range(3):assets.append(Plant(t,k,j).array())
    d={};nv=[]
    for i,asset in enumerate(assets):
        V,F,C,M,U=asset
        assert len(F)==len(C)==len(M) and np.isfinite(V).all()
        assert not (M<30).any()
        nv.append(len(F))
        for tag,data in zip('VFCMU',asset):d[tag+str(i)]=data
    items=[];cols=[];zone=[]
    for i,(t,x,y,base,h,w,n) in enumerate(plants):
        # Deterministic per planting point. Editing a bed must not change
        # the crown shape, colour or collision envelope of every later tree.
        R.seed(63369+(round(x*1000)+4000000)*10000019+round(y*1000))
        choices=protos[t]
        if t=='spruce':choices=choices[2:] if n in ('西草坪松带','贺兰堂侧松','庭前油松') else choices[:2]
        index=R.choice(choices);ang=R.uniform(-pi,pi)
        sx,sy=w*h,w*h*R.uniform(.9,1.09)
        items.append([x,y,base,sx,sy,h,ang,index,SPEC.index(t)])
        cols.append(color(t,index,R,n));zone.append(n)
    a=np.array(items,'f4')
    np.savez(WORK/'kit.npz',**d,instances=a,colors=np.array(cols,'u1'),labels=np.array(labels),zone=np.array(zone))
    print(len(labels),'prototypes, triangle counts per LOD',np.array(nv).reshape(-1,3).sum(0))
    print('Unique / expanded triangles by LOD', [np.sum(np.array(nv)[(a[:,7].astype(int)*3+j)]) for j in range(3)])
    census=Counter(f[0] for f in plants)
    save_json(WORK/'flora.json',[dict(species=t,name=SPECIES[t][0],instances=census[t],palette=SPECIES[t][3:]) for t in SPEC])
def load():
    with np.load(WORK/'kit.npz',allow_pickle=False) as fs:
        assets=[tuple(fs[tag+str(i)] for tag in 'VFCMU') for i in range(len(fs['labels'])*3)]
        return assets,fs['instances'],fs['colors'],fs['labels'],fs['zone']
if __name__=='__main__':create()
