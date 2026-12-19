"""Independent study of the memorial group. Figures are anonymous, not scanned portraits."""
from common import *
from landmarks import relief_letters
from cast import cast

def sculpture(m):
    z0=z(611,-105.7)+.113
    F=Face(m,611.,-105.7,z0,pi/2)
    m.group('18b · 坚守·奋斗 / 花岗岩基座')
    F.block(0,0,-.56,13,13,1.46,'bdaea3',CLAD,cap='dbcabc')
    F.block(0,0,.827,13.1,13.1,.092,'d9cab9',CLAD)
    F.block(0,0,.068,13.07,13.07,.105,'998575',CLAD)
    F.block(0,0,.918,10.33,9.73,.089,'c9baac',CLAD)
    for j in range(6):
        F.block(0,8.809-j*.419,-.69,9.47,.42,.84+j*.149,'bdb1a6',CLAD,cap='e4d7c7')
    for s in (-1,1):
        for j in range(6):
            F.block(s*4.95,8.809-j*.419,-.69,.417,.42,1.021+j*.148,'bfad9f',CLAD,cap='d0c2b2')
        for x in [-5.66,5.66]:
            F.block(x,s*5.57,.916,.532,.336,.126,'3d4244',METAL)
            F.block(x,s*5.57,1.042,.45,.27,.034,'f6dfab',LIGHT)
    r=random.Random(424)
    # Angular bedding with overlapping stone ledges, keeping soles in contact.
    def stone(x,y,rx,ry,t,c,n=15):
        V=[];fs=[]
        R=[r.uniform(.84,1.12) for _ in range(n)]
        for j,(f,off,sc) in enumerate([(0,0,1),(.46,.06,1.053),(.94,.11,.956),(1,.12,.81)]):
            for i in range(n):
                a=i*2*pi/n+off
                h=.953+(t-.953)*f+(r.uniform(-.12,.081) if j in (1,2) else 0)
                V.append(F.xyz(x+rx*R[i]*cos(a)*sc,y+ry*R[i]*sin(a)*sc,h))
                if j:
                    u,v=(j-1)*n+i,(j-1)*n+(i+1)%n
                    fs.extend([(u,v+n,v),(u,u+n,v+n)])
        for i in range(1,n-1):fs.append((3*n,3*n+i+1,3*n+i))
        m.surface(V,fs,c,ROCK)
        for i in range(-len(fs),0):m.c[i]=tone(c,r.uniform(.9,1.049))
    stone(0,.17,4.73,3.64,1.78,'c9b6a7',24)
    stone(-.12,2.54,3.58,1.29,1.65,'dfcdba')
    stone(-.32,-2.32,3.42,1.91,2.08,'d4c0ab')
    for i in range(17):
        a=pi*i/8.5
        stone(4.31*cos(a),3.44*sin(a),r.uniform(.61,1.17),r.uniform(.55,1.23),r.uniform(1.21,1.67),r.choice(['e0cfbc','d5c2b2','c1ac99']),9)
    stone(-3.42,3.41,1.69,1.15,2.32,'e1ccba')
    F.block(-3.41,4.382,1.38,2.17,.27,.791,'d9c5b0',CLAD)
    relief_letters(F,'坚守·奋斗',-3.41,4.531,1.791,.344,.382,'295574','344354',.026)
    for i in (-1,0,1):
        m.col(*F.xyz(i*4.8,-10.82,-.32),.13,15.47 if i else 17.86,'b2b7b5',9,.066,METAL)
        m.col(*F.xyz(i*4.8,-10.82,-.27),.4,.61,'868486',12,.34,METAL)
        m.col(*F.xyz(i*4.8,-10.82,.34),.31,.14,'ac9b83',12,.21,METAL)
    # Composition based on the previous arrangement, varied weight-bearing poses and offsets.
    persons=[(-3.71,.72,1.94,2.68,-.26,.25,.23),(-2.24,1.46,2.01,2.85,.16,.28,-.18),
        (-.66,2.03,2.04,2.99,-.11,-.25,.17),(.84,1.57,2.18,3.33,.04,.12,-.23),
        (2.22,.44,2.04,2.85,.29,-.24,.19),(3.52,-.36,1.96,2.72,.41,.38,.21),
        (1.77,-2.24,2.35,2.65,1.94,-.44,-.16),(-1.37,-2.35,2.37,2.48,-1.96,.19,.13)]
    for k,(xx,dd,b,h,a,turn,stride) in enumerate(persons):
        stone(xx,dd,1.16,.986,b+.017,'c9b7a5',12)
    for k,(xx,dd,b,h,a,turn,stride) in enumerate(persons):
        m.group('18c · 群雕人物 %02d / 意象铜像'%(k+1))
        study=Model()
        figure(study,F,xx,dd,b,h,a,turn,stride,k)
        cast(m,study,h,k+1)
def figure(m,F,x0,d0,z0,H,ang,turn,stride,k):
    rng=random.Random(742+k)
    base=['665041','705c47','66513e','634f3e','715d4a','574539','5e503e','5b5441'][k]
    hc=tone(base,1.26); dark=tone(base,.66); tint=tone(base,1.13)
    def pos(x,y,z):
        return F.xyz(x0+(x*cos(ang)+y*sin(ang))*H,d0+(y*cos(ang)-x*sin(ang))*H,z0+H*z)
    def hp(x,y,z):
        return pos(x*cos(turn)+y*sin(turn),.036+y*cos(turn)-x*sin(turn),z)
    def route(P,R,c=base,n=9,fn=pos,facet=0):
        sweep(m,[fn(*p) for p in P],[r*H if np.isscalar(r) else (r[0]*H,r[1]*H) for r in R],c,BRONZE,n,True,facet)
    def oval(x,y,z,rx,ry,rz,c=base,fn=pos,n=10):
        ball(m,fn(x,y,z),(rx*H,ry*H,rz*H),c,BRONZE,n,6,F.a+ang+(turn if fn==hp else 0))
    def plane(pts,c):
        m.surface([pos(*p) for p in pts],[(0,i+1,i+2) for i in range(len(pts)-2)],c,BRONZE)
    def block(x,y,z,w,d,h,c=base):
        m.box(*pos(x,y,z),w*H,d*H,h*H,c,F.a+ang,BRONZE)
    def loft(rows,c=base,n=16,fn=pos,rough=.04):
        v=[];f=[]
        for j,(z,x,y,rx,ry) in enumerate(rows):
            for i in range(n):
                a=pi*2*i/n
                k1=1.+rough*(.4*sin(a*4.12+j*.74)+.6*cos(a*6.38+.52*j))
                v.append(fn(x+cos(a)*rx*k1,y+sin(a)*ry*k1,z))
                if j:
                    aa,bb=(j-1)*n+i,(j-1)*n+(i+1)%n
                    f.extend([(aa,bb+n,bb),(aa,aa+n,bb+n)])
        idx=len(v)-n
        for i in range(1,n-1):f.extend([(0,i,i+1),(idx,idx+i+1,idx+i)])
        m.surface(v,f,c,BRONZE)
    # Laced shoes, bias folds in the trouser and a distinct knee on the load-bearing leg.
    for s in (-1,1):
        off=s*(.079 if k!=3 else .067)
        step=stride*s*.49
        oval(off,step+.033,.032,.041,.089,.034,dark)
        oval(off,step+.006,.049,.037,.053,.044,base)
        block(off,step+.014,.0,.071,.102,.016,dark)
        for t in range(3):
            route([(off-.018,step+.047+t*.009,.075-.005*t),(off+.019,step+.048+t*.009,.075-.005*t)],[.003,.003],tint,4)
        K=step*.45+.026
        route([(off,step,.055),(off+s*.002,step,.078),(off,step*.57,.167),(off*.91,K,.245),
            (off*.97,K-.004,.276),(off*.85,.015,.361),(off*.76,-.006,.48),(off*.71,-.004,.515)],
            [.047,.045,.048,.045,.05,.063,.069,.067],base,12,facet=.09)
        for t in [.014,.038,.064]:
            route([(off-.031,K+.037,.239+t),(off+.012,K+.046,.22+t),(off+.043,K+.025,.202+t)],
                  [.002,.007,.001],tint,5)
        for t in [0,.012,.029]:
            route([(off-.031,step+.024,.092+t),(off+.003,step+.047,.071+t),(off+.035,step+.028,.084+t)],
                  [.002,.0051,.001],tint,4)
    # Coat pattern: flaring hem, fitted waist, shoulder slope, lapels and buttons.
    hem=[.354,.438,.441,.298,.455,.425,.32,.464][k]
    loft([(hem,0,-.011,.158 if hem<.4 else .131,.104),(hem+.009,0,-.011,.159 if hem<.4 else .13,.106),
          (.497,0,-.003,.121,.088),(.573,.001,.004,.106,.081),(.646,-.005,.008,.116,.089),
          (.724,.001,.02,.131,.092),(.781,.002,.018,.143,.077),(.802,0,.018,.123,.066),
          (.825,0,.022,.059,.053)],base,22,rough=.065)
    loft([(.79,0,.021,.046,.048),(.849,0,.029,.038,.041),(.891,0,.028,.034,.041)],hc,12)
    for s in (-1,1):
        plane([(s*.059,.048,.824),(s*.098,.085,.774),(s*.047,.101,.772),
               (s*.068,.11,.75),(.0,.116,.668),(s*.022,.103,.774)],tint)
        route([(0,.118,.667),(s*.071,.112,.751),(s*.051,.103,.772)],[.002,.004,.002],hc,5)
        if k in [0,1,3,6]:
            block(.079*s,.082,.531,.056,.012,.058)
            block(.079*s,.086,.581,.066,.014,.012,tint)
        for j in range(3):
            v=.47+j*.038
            route([(s*.065,.071,v+.05),(s*.089,.071,v+.016),(s*.107,.05,v)],
                  [.002,.008,.002],tint,5)
        if hem<.401:
            route([(s*.035,.077,.556),(s*.057,.093,.459),(s*.093,.075,hem)],[.003,.01,.002],tint,5)
        for u in (.57,.605,.68,.719):
            route([(s*.022,.094,u),(s*.073,.08,u-.013),(s*.097,.058,u-.04)],
                  [.001,.007,.002],tint,6)
        for i in [1,2,3,4]:
            xs=(i/5-.5)*.194
            route([(xs,-.065,.722),(xs+s*.006,-.079,.653),(xs+s*.015,-.071,.541)],
                  [.002,.009,.003],base,6)
    for i in range(5):
        oval(.003,.113-.0047*i,.683-.039*i,.006,.005,.006,hc,n=7)
    if k in [2,4,5]:
        route([(-.081,.017,.815),(-.077,.108,.754),(-.014,.124,.658),(.075,.105,.548),(.123,.03,.453)],
              [.013,.012,.016,.014,.01],dark,6)
        block(.136,.008,.357,.075,.142,.134,dark)
        block(.143,.003,.435,.076,.144,.033,tint)
    # Forehead, cheekbones, brows, lips, hairlines and ears, all part of the casting.
    loft([(.84,0,.024,.019,.021),(.86,0,.021,.032,.035),(.894,0,.008,.045,.056),
           (.925,0,.002,.052,.061),(.954,0,-.002,.051,.057),(.976,0,-.009,.043,.046),
           (.99,0,-.01,.025,.026)],hc,17,hp,.026)
    for s in [-1,1]:
        oval(.049*s,0,.898,.008,.013,.021,tint,hp,8)
        route([(s*.007,.061,.927),(s*.022,.058,.929),(s*.038,.046,.923)],
               [.0047,.006,.0025],tint,6,hp)
        route([(s*.008,.062,.914),(s*.021,.059,.913),(s*.031,.054,.915)],
               [.002,.003,.001],dark,6,hp)
        if k in (1,3,6):
            P=[(s*.022+.019*cos(i*pi/7),.066-.004*s*cos(i*pi/7),.912+.014*sin(i*pi/7)) for i in range(15)]
            route(P,[.0021]*len(P),dark,4,hp)
            route([(s*.04,.063,.918),(s*.055,0,.911)],[.002,.0026],dark,4,hp)
    route([(0,.056,.926),(0,.072,.899),(0,.075,.895),(0,.062,.891)],[.005,.008,.011,.009],hc,7,hp)
    route([(-.014,.057,.879),(0,.063,.881),(.014,.057,.88)],[.001,.0028,.001],dark,5,hp)
    loft([(.935,0,-.023,.053,.049),(.956,0,-.012,.055,.066),(.978,.002,-.006,.048,.055),
          (.994,.008,-.008,.033,.036),(1.0,.011,-.004,.013,.013)],dark,17,hp,.114)
    for i in range(9):
        x=(i-4)*.0105
        route([(x,.047,.956-.004*cos(i)),(x+.004,.039,.978),(x+.018,-.005,.996),(x+.012,-.046,.971)],
              [.002,.005,.005,.002],base,5,hp)
    if k in (0,4,7):
        oval(.004,-.054,.895,.046,.035,.059,dark,hp)
        if k!=4:oval(0,-.085,.916,.03,.034,.031,base,hp)
    elif k==5:
        oval(0,.039,.947,.057,.066,.009,dark,hp)
        oval(0,-.015,.971,.057,.067,.034,base,hp)
    if k==3:
        route([(-.055,.016,.808),(-.04,.091,.781),(.039,.106,.768),(.109,.084,.789),(.189,-.01,.752),(.249,-.113,.771)],
              [.021,.026,.028,.021,.017,.011],tint,8)
    for s in (-1,1):
        E=(s*.155,.041+.11*s*stride,.619)
        D=(s*.121,.101-s*stride*.16,.492)
        if k==0 and s==-1:E=(-.214,.117,.746);D=(-.077,.156,.891)
        elif k in (1,2,4):E=(s*.162,.084,.633);D=(s*.079,.19,.545 if k!=4 else .611)
        elif k==3 and s==-1:E=(-.168,.094,.637);D=(-.066,.19,.613)
        elif k==5 and s==1:E=(.208,.147,.677);D=(.185,.249,.749)
        elif k==7 and s==1:E=(.162,.087,.679);D=(.04,.179,.741)
        S=(s*.119,.021,.772)
        a,b,c=[np.array(q) for q in (S,E,D)]
        oval(*S,.047,.055,.047,base)
        route([a,.63*a+.37*b,.24*a+.76*b,b,.81*b+.19*c,.26*b+.74*c,c],
              [.046,.05,.045,.046,.043,.037,.034],base,11,facet=.077)
        route([b*.1+c*.9,c],[.036,.036],tint,8)
        for fi in [.17,.27,.418,.79]:
            o=b*(1-fi)+c*fi
            route([o+[s*.021,.024,.021],o+[s*.041,.016,.007],o+[s*.041,-.011,-.017]],
                [.004,.009,.004],tint,6)
        sign=-1 if D[2]<.61 else 1
        hand=c+[0,.009,.02*sign]
        oval(*hand,.024,.025,.034,hc,n=9)
        route([hand+[-s*.011,.011,0],hand+[-s*.023,.012,.013*sign],
               hand+[-s*.021,.019,.026*sign]],[.013,.009,.005],tint,7)
        for j in range(4):
            tip=hand+[s*(.011-j*.007),.014,.018*sign]
            route([tip,tip+[0,.006,.015*sign],tip+[-s*.007,.004,.024*sign]],[.005,.005,.003],tint,5)
    if k==5:
        route([(.185,.249,.788),(.182,.25,.666),(.164,.271,.051)],[.008,.008,.009],dark,8)
    if k in [1,2,4]:
        b=.551 if k!=4 else .61
        if k==2:
            for side in [-1,1]:
                plane([(0,.202,b),(side*.117,.161,b+.041),(side*.114,.151,b+.153),(0,.202,b+.115)],tint)
                route([(0,.205,b),(side*.117,.163,b+.04)],[.005,.006],dark,5)
        else:
            for i in range(2):
                block(0,.167,b-.005+.032*i,.194,.1,.027,base if i else dark)
                block(0,.169,b+.001+.032*i,.187,.102,.016,hc)
