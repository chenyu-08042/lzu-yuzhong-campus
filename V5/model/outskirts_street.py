"""Low-rise frontage, anonymous shop signs and a street-market scene.

The gate snow flight anchors the two west corners. An early panorama supplies
additional massing cues only. Shop categories, bus livery, stop placement,
stall positions and road furniture are scenic.
"""
from common import *
from outskirts_roads import drape, avenue, east, ribbon
from outskirts_type import load

GLAZING=('405c68','3b545c','506d73','53727e','344c5a','617a81')
BOARDS=('245477','af4430','336762','994736','34495b','a17c3e','732f27','205f8a')
SHOP_NAMES=('兰州牛肉面','便利店','药房','烧烤','小吃','文印','鲜果','面食',
            '早点','书店','火锅','茶馆','饺子','水果','花店','超市','酸奶','豆花')


def shell(D,f,w,d,h,color,roof='a49c90',trim='ded4be',mat=CLAD,flat=True):
    pg=D.keep(f,0,-d*.5,w,d)
    xy=np.asarray(pg.exterior.coords)
    footing=min(float(D.ground(*xy.T).min())-f.z-.62,-1.1)
    f.block(0,-d*.5,footing,w,d,h-footing,color,mat)
    f.block(0,-d*.5,h,w+.42,d+.42,.26,trim,CLAD,roof)
    if w>15. and flat:
        f.block(-.22*w,-.56*d,h+.26,4.7,3.7,1.36,tone(color,.89),CLAD,'cac3b7')
        f.block(.22*w,-.65*d,h+.27,2.36,1.45,.69,'777e7a',METAL,'a3a69c')
    for s in (-1,1):
        # Side returns keep alley-facing views from ending in a blank rectangle.
        g=Face(D.m,*f.xyz(s*w*.5,-d*.5),f.a+s*pi*.5)
        for k in range(max(0,int(h/3.4)-1)):
            for v in (-.26,.02,.29):
                g.plate(v*d,.045,4.14+k*3.4,1.4,1.65,'516878',GLASS)


def arch(f,u,h,w,c):
    # Shallow plaster surrounds and arched upper lights on the warm facade.
    m=f.m
    f.plate(u,.054,h,w,1.43,c,GLASS)
    for s in (-1,1):
        f.plate(u+s*(w+.13)/2,.078,h,.13,1.46,'e3d6bf',CLAD)
    f.plate(u,.081,h,w+.32,.11,'decdb7',CLAD)
    f.plate(u,.082,h,w*.034,1.43,'bfb6aa',METAL)
    top=h+1.42
    for i in range(7):
        a=i*pi/7;b=(i+1)*pi/7
        def tip(t,r):
            return f.xyz(u+cos(t)*r,.061,top+sin(t)*r*.82)
        p,q=tip(a,w/2),tip(b,w/2)
        m.surface([f.xyz(u,.061,top),p,q],[(0,1,2)],c,GLASS)
        m.quad(p,tip(a,w/2+.137),tip(b,w/2+.137),q,'ebdcc7',CLAD)


def window(f,u,b,w,c,style):
    f.plate(u,.047,b,w,1.78,c,GLASS)
    f.plate(u,.069,b+.02,w,.068,'d8d3c4',METAL)
    f.plate(u,.066,b+1.27,w,.056,'b7b7ac',METAL)
    f.plate(u-w*.12,.068,b,.071,1.78,'c6c7b8',METAL)
    if style%4==1:
        f.plate(u+w*.26,.061,b+.11,w*.34,1.04,'91a5a1',GLASS)
    if style%5==1:
        f.block(u+w*.23,.28,b-.49,.83,.54,.46,'dfd5c3',METAL)
        f.plate(u+w*.31,.556,b-.427,.45,.33,'717d7b',METAL)


def stallfront(f,x,width,k,name):
    m=f.m
    # Storefronts are in relief. Shop names indicate categories, never tenancies.
    z0=float(m.ground_z(*f.xyz(x,0)[:2]))-f.z+.17
    c=BOARDS[k%len(BOARDS)]
    f.block(x,.14,z0-.13,width,.36,.235,'b3a393',CLAD,'d0c4ad')
    f.plate(x,.036,z0+.08,width-.24,2.84-z0,'393d3c',METAL)
    n=4 if width>5.5 else 3
    bay=(width-.47)/n
    for i in range(n):
        u=x+(i-(n-1)*.5)*bay
        col=GLAZING[(i+k)%len(GLAZING)]
        if i==1:col='293e48'
        f.plate(u,.067,z0+.132,bay-.066,2.674-z0,col,GLASS)
        f.plate(u,.08,2.33,bay-.05,.061,'c2c3b9',METAL)
        if i==1:
            f.plate(u+bay*.29,.08,z0+.92,.042,.5,'d8cfad',METAL)
        else:
            f.plate(u,.08,z0+.286,bay-.06,.38,c,METAL)
            if (k+i)%3==1:f.plate(u+.17,.088,z0+1.25,.39,.49,'d8b172',TYPE)
    f.block(x,.215,2.93,width-.139,.405,1.07,c,METAL,tone(c,1.16))
    f.plate(x,.433,3.,width-.27,.051,'e8d4b4',METAL)
    if name:
        hh=min(.697,(width-.61)/(len(name)*1.12))
        f.type(name,x,.459,3.492,hh,min(1.08,(width-.51)/len(name)),'fff2cb')
    else:
        f.plate(x,.451,3.3,width*.49,.31,tone(c,1.43),METAL)
    # Angled fabric canopy, valance and alternate stripes.
    if k%3==1:
        for j in range(7):
            u=x+(width-.22)*(j/7-.5)
            v=u+(width-.22)/7
            q=c if j%2==0 else 'ead6b1'
            m.quad(f.xyz(u,.15,2.93),f.xyz(u,1.38,2.59),
                   f.xyz(v,1.38,2.59),f.xyz(v,.15,2.93),q,FLAG)
            f.plate((u+v)*.5,1.383,2.4,v-u,.192,q,FLAG)


def row(D,x,y,a,w,d,levels,paint,k,shops=0,style=''):
    # Coordinates specify the front wall. Building depths go away from the pavement.
    b=D.ground(x,y)+.17
    f=Face(D.m,x,y,b,a)
    h=4.11+(levels-1)*3.46
    shell(D,f,w,d,h,paint,mat=BRICK if style in ('arch','dark') else CLAD,
          flat=style!='arch')
    n=max(2,int(w/3.45))
    span=(w-1.45)/n
    for i in range(n):
        u=(i-(n-1)*.5)*span
        for j in range(1 if shops else 0,levels):
            z0=4.76+(j-1)*3.46
            c=GLAZING[(k+i*3+j+j*i)%len(GLAZING)]
            if style=='arch' and j>1:
                arch(f,u,z0,span*.56,c)
            elif style=='dark' and j>2:
                f.plate(u,.054,z0,span*.52,1.93,c,GLASS)
                f.plate(u,.083,z0+1.48,span*.58,.089,'c8af91',CLAD)
            else:window(f,u,z0,span*(.89 if style=='pink' else .66),c,i+j*2)
        if style in ('arch','dark','pink') and (i%2==0 or i==n-1):
            f.block(u+span*.492,.113,4.04,.209,.32,h-3.84,
                    'eee0c7' if style!='dark' else 'a58160',CLAD)
    for i in range(shops):
        name=SHOP_NAMES[(k+i)%len(SHOP_NAMES)] if k+i<26 else ''
        stallfront(f,(i-(shops-1)*.5)*w/shops,w/shops,k+i,name)
    for j in range(1,levels):
        if style=='arch' and j>1:continue
        f.plate(0,.077,4.05+(j-1)*3.46,w,.17,tone(paint,1.15),CLAD)
    if style=='arch':
        # The snow-flight shows a pale sheet roof above the line of windows,
        # with a recessed dark band and shallow transverse gable returns.
        f.block(0,-d*.5,h+.25,w-.81,d-1.09,1.36,'b8a8a1',CLAD)
        f.plate(0,-.536,h+.47,w-1.31,.96,'53626b',GLASS)
        for u in np.linspace(-w*.47,w*.47,15):
            f.plate(u,-.497,h+.27,.137,1.41,'ddd8ce',METAL)
        ridge=h+2.97
        for lo,hi,hl,hh in ((.19,-d*.5,h+1.62,ridge),
                            (-d*.5,-d-.19,ridge,h+1.62)):
            e=w*.5+.19
            D.m.quad(f.xyz(-e,lo,hl),f.xyz(e,lo,hl),f.xyz(e,hi,hh),f.xyz(-e,hi,hh),
                     'b1babc',METAL)
        for s in (-1,1):
            u=s*(w*.5-.4)
            D.m.surface([f.xyz(u,-.48,h+1.6),f.xyz(u,-d+.48,h+1.6),f.xyz(u,-d*.5,ridge)],
                        [(0,1,2)],'c9c4bf',CLAD)
        for u in (-w*.34,w*.34):
            f.block(u,-2.61,h,5.52,6.08,1.16,paint,CLAD)
            for d0 in (.45,-5.75):
                D.m.surface([f.xyz(u-2.8,d0,h+1.16),f.xyz(u+2.8,d0,h+1.16),
                             f.xyz(u,d0,h+2.72)],[(0,1,2)],'ecd6b8',CLAD)
            for s in (-1,1):
                p=sorted([(u,h+2.82),(u+s*3.39,h+1.13)])
                (l,r),(v,t)=p
                D.m.quad(f.xyz(l,.67,r),f.xyz(v,.67,t),f.xyz(v,-6.,t),f.xyz(l,-6.,r),'aa5843',TILE)
            f.plate(u,.48,h-.13,1.97,1.12,'617378',GLASS)
    return f


def corner(D):
    """Pale chamfered four-storey corner opposite the entrance."""
    m=D.m
    points=[(824.,-35.),(824.,-69.),(834.,-79.),(869.,-78.36),
            (869.,-63.),(840.,-63.),(840.,-35.)]
    pg=Polygon(points)
    b=D.ground(834,-72)+.17
    D.objects.append(pg)
    m.extrude(pg,b-2.,16.28,'d6d1c2',CLAD,roof='9d9a8d')
    m.extrude(pg.buffer(.23,join_style=2),b+14.28,.27,'ebe4cf',CLAD,'a29f94')
    m.box(832.,-49.,b+14.5,6.9,9.73,1.65,'aea89b',cap='d1c7b6')
    for i,(p,q) in enumerate(zip(points,points[1:])):
        x,y=(np.array(p)+q)*.5
        dx,dy=np.array(q)-p
        w=hypot(dx,dy)
        f=Face(m,x,y,b,atan2(dy,dx))
        n=max(2,round(w/3.95))
        for j in range(3):
            for k in range(n):
                u=(k-(n-1)*.5)*w/n
                c=GLAZING[(i+j+k*5)%6]
                if i<=2:window(f,u,4.56+j*3.37,w/n*.693,c,k+2*j)
                else:f.plate(u,.04,4.56+j*3.37,w/n*.624,1.82,c,GLASS)
        if i<=2:
            count=round(w/7.)
            for k in range(count):
                name=SHOP_NAMES[(i*5+k+3)%len(SHOP_NAMES)]
                stallfront(f,(k-(count-1)*.5)*w/count,w/count,k+i*5+4,name)
            for j in range(3):
                f.block(0,.27,4.06+3.37*j,w,.59,.24,'e6dfcf',CLAD)


def frontage(D):
    # The two shopfronts flanking the gate are visible in 099746, 23–25 s.
    row(D,744.5,-168.63,pi,49.,15.,4,'cf9788',5,7,'arch')
    row(D,782.7,-168.62,pi,26.3,14.52,3,'d5c9b9',2,4)
    row(D,795.88,-204.55,pi/2,39.4,18.3,4,'c6b7a3',12,6)
    row(D,799.94,-268.,pi/2+.0368,62.,13.,3,'c3a382',29,9)
    row(D,753.,-21.,0.,44.,15.8,3,'cf9285',31,0,'pink')
    f=row(D,723.45,-21.04,0.,13.4,12.3,1,'e2dfd2',30,3)
    f.block(0,.38,3.87,13.74,1.08,.46,'e3ded2',CLAD)
    f.plate(0,.937,4.,13.72,.18,'a44d35',METAL)
    # Low roll-up units near the north frontage.
    f=row(D,787.65,-20.7,0.,24.1,13.5,1,'a3a493',20)
    for j in range(6):
        u=(j-2.5)*3.91
        f.plate(u,.07,.13,3.64,2.91,'898e83',METAL)
        for k in range(3):f.plate(u,.081,.74+k*.8,3.63,.048,'757b71',METAL)
        for k in range(4):
            def pt(t,q):return f.xyz(u+1.97*cos(t*pi/4),q,4.32+.72*sin(t*pi/4))
            D.m.quad(pt(k+1,.26),pt(k,.26),pt(k,-13.7),pt(k+1,-13.7),'a6a896',TILE)
    corner(D)
    # Deep red-brown returns at the south-east corner and a stepped roofline.
    row(D,841.9,-120.6,pi+.018,33.5,18.7,6,'975d4a',0,5,'dark')
    row(D,862.8,-119.9,pi+.018,8.,18.7,7,'874c3b',3,1,'dark')
    row(D,826.9,-169.3,-pi/2+.0368,54.,18.,3,'a2705b',14,8,'dark')
    row(D,830.7,-234.,-pi/2+.0368,53.3,15.,3,'d1bea5',31,8)
    row(D,833.6,-311.4,-pi/2+.0368,66.,13.8,3,'bd9475',34,9)
    row(D,915.,east(915.)+16.6,.017,43.,15.2,3,'d5c6ab',9,6)
    row(D,966.,east(966.)+16.2,.0235,42.,13.1,3,'bfa18b',27,6)
    row(D,902.,east(902.)-18.6,pi+.017,55.,15.6,4,'ac725a',21,7)
    row(D,961.,east(961.)-17.65,pi+.0235,48.,14.,3,'c49e80',33,7)


def canopy(D,f,c,k):
    """Pitched cloth, unconnected tent legs and the edge of a produce counter."""
    m=D.m
    for i in range(4):
        def p(i,r,h):
            u,v=((-1,1),(1,1),(1,-1),(-1,-1))[i%4]
            return f.xyz(u*1.91*r,v*1.66*r,h)
        a,b=p(i,1.,2.24),p(i+1,1.,2.24)
        d,e=p(i,.32,2.77),p(i+1,.32,2.77)
        m.quad(a,b,e,d,c,FLAG)
        m.surface([d,e,f.xyz(0.,0.,3.19)],[(0,1,2)],tone(c,1.08),FLAG)
        m.quad(p(i,1.,2.038),p(i+1,1.,2.038),b,a,tone(c,.88),FLAG)
        x,y,h=p(i,.94,2.26)
        z0=D.ground(x,y)+.121
        m.box(x,y,z0,.055,.055,h-z0,'d4cec3',f.a,METAL)
    f.block(0,.43,.71,3.24,1.15,.17,'c68455',TIMBER,'e0ba88')
    f.plate(0,1.02,.041,3.26,.796,c,FLAG)
    for u in (-1.41,1.41):
        x,y,b=f.xyz(u,.015,.756)
        z0=D.ground(x,y)+.13
        m.box(x,y,z0,.085,.104,b-z0,'59534d',f.a,TIMBER)
    for j in range(3):
        u=(j-1)*.97
        hue=('d8b340','a5b34b','b84225','638947','ea8244','e2c16e')[(k+2*j)%6]
        f.block(u,.51,.89,.9,.78,.19,'a76c40',TIMBER,hue)
        if k%3:continue
        for d in (-1,1):
            for s in (-1,1):
                m.col(*f.xyz(u+s*.176,.49+d*.147,1.066),.147,.151,
                      tone(hue,1.+.08*s),5,.074,MASON)
    D.keep(f,0,.23,3.66,1.89)


def market(D):
    """Two rows spaced around a broad open aisle. Stall colours from 2025 photos."""
    m=D.m
    R=random.Random(230916)
    a=atan2(3.,130.)
    for side in (-1,1):
        for k in range(21):
            if k in ((3,11,18) if side==-1 else (4,12,19)):continue
            x=1383.+k*5.77+R.uniform(-.38,.38)
            y=227.+(x-1375.)*3./130.+side*R.uniform(6.7,7.32)
            if side<0 and k==0:y-=1.19
            f=Face(m,x,y,D.ground(x,y)+.173,a+(0. if side==1 else pi)+R.uniform(-.04,.04))
            c=R.choice(('ba3936','c94e47','cc5152','ad323a','2b6795','dda974','507d67'))
            canopy(D,f,c,k+(side==1))
        for k in range(13):
            x=1380.+10.*k
            y=227.+(x-1375.)*3./130.+side*12.7
            D.plant('willow' if k%4==1 else 'locust',x,y,R.uniform(8.,13.),.92,'集市街树')
    # A short two-colour barrier behind the stands, with gaps for side access.
    for i in range(3):
        start=1391.+i*37.
        for j in range(14):
            x=start+1.66*j
            y=227.+(x-1375.)*3./130.-10.64
            h=D.ground(x,y)+.142
            m.col(x,y,h,.049,1.13,'ddd9c6',5,m=METAL)
            if j%3==0:m.col(x,y,h+.41,.054,.354,'be4236',5,m=METAL)
            if j:
                for u in (.35,1.02):
                    px,py,ph=prev
                    m.beam((px,py,ph+u),(x,y,h+u),.039,'d6d4cb',4,METAL)
            prev=(x,y,h)


def bus(D,x,y,a,paint):
    """A low-floor urban bus. Its right side faces the kerb."""
    m=D.m
    b=D.ground(x,y)+.054
    f=Face(m,x,y,b,a)
    D.keep(f,0,0,10.54,2.53)
    for h,w,d,ht,c,t in [
        (.29,10.21,2.34,.22,'445151',METAL),(.44,10.49,2.46,.84,paint,METAL),
        (1.28,10.54,2.48,1.62,'263941',GLASS),(2.90,10.47,2.45,.24,'e2e2d6',METAL),
        (3.14,9.9,2.27,.133,'f4f0df',METAL),(3.27,3.12,1.87,.33,'adafa7',METAL)]:
        f.block(0,0,h,w,d,ht,c,t)
    f.block(0,0,.96,10.52,2.49,.203,'e9eadc',METAL)
    for s in (-1,1):
        q=Face(m,x,y,b,a+(pi if s==-1 else 0.))
        for i in range(8):
            u=(i-3.5)*1.267
            q.plate(u,1.252,1.388,1.19,1.345,GLAZING[(i*5)%len(GLAZING)],GLASS)
            q.plate(u,1.267,2.497,1.19,.064,'303f43',METAL)
            q.plate(u-.337,1.263,1.44,.181,1.04,'7d979e',GLASS)
        if s==1:
            for d in (4.25,-.47):
                q.plate(d,1.288,.343,1.462,2.46,'1f282a',METAL)
                for k in (-1,1):
                    q.plate(d+k*.344,1.30,.618,.534,1.865,'42606c',GLASS)
                    q.plate(d+k*.344,1.307,1.12,.534,.046,'111b21',METAL)
        q.plate(-1.99,1.28,.71,.64,.044,'c7d0c8',METAL)
        for d in (-3.22,3.06):
            u=d*s
            bx,by,_=q.xyz(u,1.23,0.)
            h=D.ground(bx,by)+.054-b+.516
            q.beam((u,1.067,h),(u,1.361,h),.519,'24292a',12,METAL)
            q.beam((u,1.361,h),(u,1.385,h),.298,'a5aba9',9,METAL)
            q.beam((u,1.38,h),(u,1.401,h),.146,'556362',8,METAL)
        q.beam((5.06*s,1.17,2.81),(5.28*s,1.49,2.64),.046,'283234')
        q.block(5.28*s,1.50,2.27,.153,.22,.411,'334043',METAL)
        q.plate(4.76,1.28,.719,.17,.067,'edb542',LIGHT)
    g=Face(m,x,y,b,a+pi/2)
    g.plate(0,5.288,1.29,2.294,1.27,'405e6b',GLASS)
    g.plate(0,5.288,2.563,2.291,.31,'171e20',METAL)
    g.type('榆中',0.,5.31,2.728,.22,.32,'ffc465')
    g.plate(0.,5.27,.616,.64,.213,'bfad61',METAL)
    for s in (-1,1):
        g.plate(.913*s,5.273,.783,.413,.182,'fff5cf',LIGHT)
        f.block(-5.28,s*.955,.774,.09,.192,.474,'bc402c',LIGHT)


def stop(D,x,y,a):
    m=D.m
    b=D.ground(x,y)+.173
    f=Face(m,x,y,b,a)
    for u in (-3.1,0.,3.1):
        f.block(u,0,-.36,.116,.149,3.34,'385452',METAL)
        f.beam((u,.02,2.31),(u,1.12,2.92),.042,'55807a',5)
    f.block(0,.47,2.91,7.24,2.14,.18,'38665f',METAL,'94aaa0')
    f.block(0,1.54,2.945,7.23,.071,.168,'bbd2c7',METAL)
    f.block(0,.03,.77,6.06,.126,1.693,'315859',METAL)
    f.plate(0.,.102,.82,5.91,1.58,'e5dfc9',MASON)
    f.plate(.0,.113,1.984,5.89,.41,'2d645d',METAL)
    f.type('兰州大学',0.,.128,2.19,.297,.644,'fff3d7')
    for i in range(3):
        u=-1.92+1.91*i
        f.plate(u,.122,1.63,1.61,.15,'486878',METAL)
        f.plate(u,.122,1.337,1.61,.028,'355d62',METAL)
        for j in range(6):
            f.plate(u+(j-2.5)*.285,.129,1.253,.052,.18,'b25337' if j==i+2 else '54806d',METAL)
    f.block(0,.438,.426,4.78,.425,.093,'926943',TIMBER)
    for u in (-2.,0.,2.):f.block(u,.439,-.183,.19,.284,.62,'486962',METAL)
    D.keep(f,0,.28,6.31,.76)
    f.block(3.99,.44,-.29,.115,.115,3.07,'70816e',METAL)
    f.block(3.99,.44,1.64,.919,.127,.973,'2a6158',METAL)
    f.type('公交',3.99,.517,2.09,.312,.38,'fff3da')
    D.keep(f,3.99,.44,.23,.24)


def car(D,x,y,a,paint,van=False,walk=False):
    """Folded steel profile with independent glazing, lamps and four wheels."""
    m=D.m
    b=D.ground(x,y)+(.168 if walk else .054)
    f=Face(m,x,y,b,a)
    D.keep(f,0.,0.,4.48,1.91)
    def quad(points,c,t=METAL):
        m.quad(*(f.xyz(*p) for p in points),c,t)
    f.block(0.,0.,.21,4.43,1.79,.62,paint,METAL)
    back=-2.19 if van else -1.59
    top=1.98 if van else 1.49
    rear=-2.16 if van else -1.14
    for s in (-1,1):
        quad([(back,s*.87,.83),(1.52,s*.87,.83),(.85,s*.731,top),(rear,s*.731,top)],
             '455b66',GLASS)
        f.block(-.222,s*.8,.84,.12,.18,top-.84,paint,METAL)
        for u in (-1.42,1.43):
            h=D.ground(*f.xyz(u,s*.94)[:2])+(.168 if walk else .054)-b+.343
            f.beam((u,s*.76,h),(u,s*.957,h),.343,'282e30',8)
            f.beam((u,s*.95,h),(u,s*.974,h),.191,'9fa6a2',6)
        f.block(s*2.224,-.61,.54,.068,.38,.149,'fff2c7' if s==1 else 'a83729',LIGHT)
        f.block(s*2.224,.61,.54,.068,.38,.149,'fff2c7' if s==1 else 'a83729',LIGHT)
    quad([(rear,.731,top),(.85,.731,top),(.85,-.731,top),(rear,-.731,top)],paint)
    for lo,hi in ((back,rear),(1.52,.85)):
        quad([(lo,-.87,.83),(lo,.87,.83),(hi,.731,top),(hi,-.731,top)],'405865',GLASS)


def lamp(D,x,y,a,h=8.96,twin=False):
    m=D.m
    f=Face(m,x,y,D.ground(x,y)+.17,a)
    m.col(x,y,f.z-.37,.123,h+.37,'889694',6,.071,METAL)
    for s in ((-1,1) if twin else (1,)):
        f.beam((0.,0.,h-.84),(0.,1.62*s,h+.16),.061,'939e98',5)
        f.beam((0.,1.62*s,h+.16),(0.,2.55*s,h+.31),.055,'95a09c',5)
        f.block(0.,2.59*s,h+.197,.34,.943,.167,'7c908c',METAL)
        f.block(0.,2.59*s,h+.151,.297,.89,.057,'f6edc8',LIGHT)
    D.keep(f,0.,0.,.23,.23)


def corner_seat(D,x,y,a):
    """Timber slats over stone feet, backed by a low planted strip."""
    f=Face(D.m,x,y,D.ground(x,y)+.169,a)
    for d in (-.14,.04,.22):
        f.block(0,d,.407,2.77,.146,.075,'996044',TIMBER,'b9885a')
    for s in (-1,1):
        f.block(s,-.28,.09,.084,.107,.83,'434945',METAL)
        f.block(s,.04,-.17,.26,.475,.59,'968e80',CLAD)
    for h in (.64,.824):f.block(0.,-.21,h,2.77,.076,.151,'9c6444',TIMBER)
    f.block(0.,-1.,-.18,4.25,1.29,.53,'9b8e81',CLAD,'c2b6a0')
    f.block(0.,-1.,.35,3.94,1.04,.05,'806344',SOIL)
    # Clipped hedge in a raised masonry planter.
    for i in range(5):
        f.block((i-2)*.779,-1.,.39,.762,.94,.48+.074*sin(i),'526737',LEAF,'658744')
    D.keep(f,0.,-.68,4.27,1.96)


def transit(D):
    R=random.Random(543)
    for y,s in ((-144.,1),(-233.,-1)):
        a=pi*.5*s+.03684
        bus(D,avenue(y)+4.76*s,y,a,'638f5a' if s==1 else '337689')
        stop(D,avenue(y)+10.61*s,y-1.84*s,a+pi)
    for y,s in ((-172.,-1),(-261.,1),(-331.,1),(-406.,-1)):
        car(D,avenue(y)+4.51*s,y,pi*.5*s+.03684,
            R.choice(('d0d5d0','425362','9b4337','757f82')))
    car(D,861.,east(861.)-4.45,.017,'abb9b7')
    car(D,934.,east(934.)+4.51,pi+.023,'3a4b54')
    car(D,887.,east(887.)-13.46,.041,'e2dfcd',True,True)
    car(D,840.2,-83.,.012,'bbc2c1',False,True)
    car(D,1398.,239.9,.02,'dbddd4',True,True)
    car(D,1446.,217.5,pi+.026,'c3c8c7',True,True)
    car(D,1490.,239.7,-.046,'a6b4b5',True,True)
    car(D,845.,-111.67,.071,'d1d2ce',False,True)
    car(D,857.,-112.1,-.044,'764637',False,True)
    for x,y,a in ((821.65,-111.5,-pi/2.),(832.8,-111.1,pi+.017),
                  (819.65,-80.46,-pi/2.),(908.,-106.94,pi+.017),
                  (761.6,-159.77,.017)):
        corner_seat(D,x,y,a)
    for s in (-1,1):
        for x in (833.,871.,910.,949.,990.):
            lamp(D,x,east(x)+s*7.53,0. if s==1 else pi)
        for y in (-154.,-197.,-269.,-307.,-347.,-390.,-431.,-466.):
            lamp(D,avenue(y)+s*7.43,y,-pi*.5*s+.037,8.67)
        for x in (1380.,1440.,1499.):
            if s>0:lamp(D,x,227.+(x-1375.)*3./130.+9.61,.023,9.42,True)
    f=Face(D.m,829.,-85.,D.ground(829.,-85.)+.17,-pi*.5+.017)
    f.block(.0,.0,-.33,.139,.148,3.67,'66777c',METAL)
    f.block(0.,0.,2.58,3.26,.17,.769,'275581',METAL)
    f.type('学府大道',0.,.099,2.959,.442,.587,'fef9e3')
    D.keep(f,0.,0.,.18,.18)
    for side in (-1,1):
        for y in np.arange(-461.,-128.,8.79):
            if any(abs(y-q)<10. for q in (-144.,-233.,-255.,-381.)):continue
            if side==-1 and y>-174.:continue
            if min(abs(y-q) for q in (-154.,-197.,-269.,-307.,-347.,-390.,-431.,-466.))<2.1:continue
            x=avenue(y)+side*8.69
            D.plant(R.choice(('locust','poplar','ginkgo')),x,y,R.uniform(7.5,10.8),1.,'学府大道')
        for a,b in ((837.,895.),(911.,952.),(968.,996.)):
            for x in np.arange(a+3.3,b,7.3):
                y=east(x)+9.29*side
                D.plant('locust',x,y,R.uniform(7.,9.54),1.03,'校外商街')
                for u in (-2.,2.):
                    D.plant('box' if x%13.>3. else 'barberry',x+u,y,.91,2.23,'校外商街')
    for x in np.arange(716.,799.,8.1):
        D.plant('spruce',x,-28.41,R.uniform(4.12,5.67),.94,'外街北侧')
    D.plant('willow',750.6,-25.81,13.71,1.02,'外街北侧')
    for x in np.arange(716.,786.,7.43):
        D.plant('locust',x,-157.7,R.uniform(5.38,7.64),1.,'外街南侧')
        for d in (-1.9,2.11):D.plant('box',x+d,-158.13,1.,2.98,'外街南侧')
    for side in (-1,1):
        a,b=(820.2,-117.) if side<0 else (819.7,-62.)
        D.plant('ginkgo',a,b,8.36,1.01,'商街路口')
        drape(D,ribbon([(a,b-.85),(a,b+.85)],1.7),.182,'776648',SOIL)


def street(D):
    load(D.m)
    D.group(61)
    frontage(D)
    market(D)
    D.group(62)
    transit(D)
