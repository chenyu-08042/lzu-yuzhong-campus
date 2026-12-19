"""Two campuses in the compilation: only the identified Yuzhong views enter these meshes.

South courts and the history tower use DY-099746 3.5–10.1 s, DY-173139 4–5.5 s
and DY-768079 21.5–25 s. The white screen of Zhiyuan follows DY-173139 13–14.9 s.
Rear elevations and measurements beyond the photographed sides are interpretive.
"""
from common import *
from landmarks import plain_roof
WHITE='e7e9e7'
DARK='536478'
MULL='778692'
SKIRT='a6afb5'

def perimeter(x0,y0,x1,y1):
    return [((x0+x1)/2,y0,x1-x0,0.),(x1,(y0+y1)/2,y1-y0,pi/2),
            ((x0+x1)/2,y1,x1-x0,pi),(x0,(y0+y1)/2,y1-y0,-pi/2)]

def canopy(F,u,length,depth,base,door_h=3.43):
    F.grid(u,.23,base+.03,length*.86,door_h,max(6,round(length/1.2)),3,'334855','8c9397',.054)
    F.block(u,depth*.48,base+door_h+.02,length,depth,.24,'c8d0d0',METAL,cap='f6f6f3')
    F.block(u,depth*.48,base+door_h+.26,length,depth,.14,'697d86',METAL)
    for d in [-1.,1.]:
        F.beam((u+.365*d*length,.18,base+door_h+1.64),
               (u+.365*d*length,depth-.31,base+door_h+.38),.046,'7c868b',6)
        F.block(u+d*length*.475,.48,base-.06,.24,.85,door_h+.2,'888f92',METAL)
        F.block(u+d*length*.286,depth*.75,base+door_h-.063,1.42,.149,.08,'efe6cd',LIGHT)
        for j in range(3):
            x=u+d*(.2+.47*j)
            F.block(x,.41,base+.88,.031,.075,1.17,'b2bdbb',METAL)
    for i in range(3):
        F.block(u,.3+1.485*(3-i),base-1.26,length+2.2,2.33,.96+i*.15,'c6c6bd',PATH,cap='daddd7')
    F.block(u,1.06,base-.46,length+2.2,2.04,.46,'d2d0c7',PATH,cap='cbc9c0')

def air_plant(m,x,y,z0,size=1.,cols=4):
    """Condensers and pipeway on the non-public roofs."""
    for k in range(cols):
        q=x+k*2.1*size
        m.box(q,y,z0,1.67*size,1.08*size,.88*size,'879499',cap='bdc5c3')
        m.col(q,y,z0+.877*size,.394*size,.058*size,'464e54',8,m=METAL)
        for j in (-1,0,1):
            m.box(q,y+j*.142*size,z0+.937*size,.75*size,.041*size,.025*size,'b6c2c6',m=METAL)
    m.box(x+1.05*(cols-1)*size,y+.72*size,z0+.08,cols*2.1*size,.18,.16,'74888d',m=METAL)

def wing(m,outer,inner,base,levels,offset,entry=1,door=0.,door_width=13.45):
    """Stepped curtain wall, light well and roof plant.

    In the NE snow aerial only the northern east elevation steps westwards.
    The south wing projects over its ground floor. All slabs, reveals
    and roof equipment use separate edges.
    """
    x0,y0,x1,y1=outer
    main=rect(*outer).difference(rect(*inner))
    floor=3.93
    high=floor*levels+.34
    randomizer=random.Random(70+round(y0))
    def edge(r,b,h,roof):
        # A light lip and a dark upper drip line remain visible in snow.
        outer=r.buffer(.107,join_style=2)
        m.extrude(outer.difference(r.buffer(-.135,join_style=2)),b,h,'e2e4e5',m=CLAD,roof=roof)
    for j in range(levels):
        step=[-offset,0.,1.12,2.41,3.78][j]
        if x1>185:step=2.05 if j==0 else 0.
        lo=x0-(offset*.73 if j==0 else 0.)
        bottom=y0-(offset*.78 if j==0 else 0.)
        top=y1+(offset*.74 if j==0 else 0.)
        right=x1-step
        tier=rect(lo,bottom,right,top).difference(rect(*inner))
        z0=floor*j
        z1=floor*(j+1)+(.34 if j==4 else 0.)
        h=z1-z0
        u0=base+z0+(-3.04 if j==0 else .0)
        m.extrude(tier,u0,base+z1-u0,'e2e4e4',m=CLAD,roof='a4aeb1')
        if j==4:
            edge(tier,base+z1,.395,'6a777e')
        elif j and x1<185:
            # East ledge underneath a recessed upper floor.
            m.box(right-.61,(top+bottom)/2,base+z1-.07,1.48,top-bottom+.088,.142,'b2b8b8',m=CLAD,cap='cdd1d0')
            m.box(right+.073,(top+bottom)/2,base+z1+.05,.127,top-bottom+.135,.169,'edf0ec',m=CLAD)
        for face,(x,y,width,ang) in enumerate(perimeter(lo,bottom,right,top)):
            F=Face(m,x,y,base,ang)
            if j==0:
                F.plate(0,.017,-.93,width,1.12,'737b85')
                n=max(4,round(width/3.36))
                for k in range(n):
                    q=(k-(n-1)*.5)*(width-4.26)/(n-1)
                    if face==entry and abs(q-door)<door_width/2+.92:continue
                    F.pane(q,.065,.79,1.48,2.38,'4b606f',2,True)
                if face==entry:canopy(F,door,door_width,2.98,.08)
                F.block(0.,.076,3.79,width+.29,.265,.221,'bcbebd',CLAD,cap='828a8c')
                continue
            w=width-(.04 if j==1 else 3.14)
            offset_x=0.
            if j>=2 and face==2 and x1<185:
                # Solid end return at the north-west corner.
                w-=5.28
                offset_x=-2.64
            if face==1 and j>=2 and x1<185:
                w-=2.18
                offset_x=-1.18
            zz=z0+.96
            n=max(3,round(w/1.52))
            for k in range(n):
                u=offset_x+(k-(n-1)/2)*w/n
                slot=(j>=2 and face==1 and .025<k/n<.606)
                glass=randomizer.choice(['43566c','3d5269','465c72','4e6473'])
                if slot:
                    F.plate(u,.041,zz-.073,w/n*.48,1.93,'919d9e',CLAD)
                    F.plate(u,.059,zz,w/n*.39,1.85,glass,GLASS)
                    F.block(u-w/n*.204,.062,zz,.086,.124,1.86,'81898e',METAL)
                else:
                    F.plate(u,.056,zz,w/n,2.035,glass,GLASS)
                    F.plate(u+w/n*.5,.083,zz,.064,2.035,'26384b',METAL)
                    if k%9 in (3,4):F.plate(u,.094,zz+1.32,w/n,.04,'728187',METAL)
                    if k%5==j%3:F.plate(u-w/n*.31,.087,zz+.023,w/n*.19,1.99,'73868f',GLASS)
                if j==1 and k%4==1:
                    F.block(u,.07,zz,.116,.175,2.035,'495d6c',METAL)
            F.plate(0,.042,z0+.116,width,.039,'b1b9ba')
            F.plate(0,.04,zz+2.76,width,.025,'c1c7c5')
            if j==levels-1:
                F.block(0,.041,high+.405,width+.33,.268,.062,'697980',METAL)
            if n>8 and face!=1:
                for side in (-1,1):
                    F.block(side*(.5*width-1.12),.021,zz-.48,.067,.08,2.99,'c6cdce',CLAD)
        for x,y,width,a in perimeter(*inner):
            F=Face(m,x,y,base,a+pi)
            F.grid(0,.062,1.05+z0,width-1.66,1.86,round(width/2.1),1,'566f7c')
    # Raised light well edge and rooftop inspection paths.
    b=base+high
    rw=rect(*inner).buffer(1.32,join_style=2)
    edge(rw,b,.297,'738690')
    for y in (y0+3.75,y1-3.78):
        for j,x in enumerate(np.arange(x0+2.5,right-1.37,2.131)):
            for v in (-1.64,.48):
                if 2<j<5 and v>0:continue
                m.col(x,y+v,b-.09,.099,.356,'5a6573',6,m=METAL)
                m.col(x,y+v,b+.263,.133,.055,'78868e',6,m=METAL)
    for x in (x0+2.04,right-2.19):
        for y in np.arange(y0+6.36,y1-5.93,2.023):
            m.col(x,y,b-.02,.118,.33,'495a62',6,m=METAL)
    for u,v in [(x0+5.21,y0+5.41),(right-6.97,y1-4.03)]:
        m.box(u,v,b-.05,2.25,2.05,1.289,'b9c2c2',m=CLAD)
        m.box(u,v,b+1.231,2.41,2.27,.093,'909d9f',m=METAL)
    air_plant(m,x0+7.41,y0+3.7,b+.038,.96,4)
    air_plant(m,right-12.69,y1-3.12,b+.03,1.07,4)
    for j in range(8):
        m.box(x0+5.82,y0+10.+j*.39,b+.066,4.21,.28,.118,'646e76',m=METAL)
    # The snow scene shows a lower strip of cover above the north doors.
    if x1<185:
        F=Face(m,x1-25.8,y1+offset*.74,base,pi)
        F.grid(0,.056,.19,19.11,2.89,16,2,'45586e')
        F.block(0,3.01,3.54,20.96,6.33,.228,'b1bbbb',METAL,cap='ced2cf')
        for j in (0,1,2,3):
            F.block((j-1.5)*6.519,5.69,-1.73,.166,.166,5.29,'7c8b91',METAL)
    return main.union(rect(x0-offset*.73,y0-offset*.78,x1+(0 if x1>185 else offset),y1+offset*.74).difference(rect(*inner)))

def history(m):
    """Academic group west of the south track. Keep the earlier three component slots."""
    b=z(149,-429)+.39
    m.group('34a · 人文社科组团 / 东南翼及采光庭')
    south=wing(m,(157.6,-474.2,189.66,-430.6),(165.82,-464.6,179.2,-441.68),b,5,.672,entry=2,door=-8.34,door_width=8.38)
    m.group('34b · 人文社科组团 / 北侧院落与连桥')
    north=wing(m,(112.7,-415.1,176.5,-382.73),(130.43,-410.76,163.26,-396.72),b,5,.792)
    bridge=rect(159.7,-430.87,173.45,-414.76)
    m.box(166.575,-422.815,b+5.07,13.75,16.11,7.02,'e2e7e7',cap='c6cccc')
    for x,a in [(159.7,-pi/2),(173.45,pi/2)]:
        F=Face(m,x,-422.815,b,a)
        for j in range(2):F.grid(0,.038,5.74+3.48*j,15.37,1.81,13,1,DARK)
    for x in (161.2,171.95):
        for y in (-428.6,-416.9):m.box(x,y,b-1.7,.74,.74,6.78,'dddeda')
    m.group('34c · 人文社科组团 / 历史文化学院与塔楼')
    h=39.58
    tower=rect(114.4,-472.12,153.12,-453.35)
    podium=rect(115.7,-455.4,131.3,-414.84)
    plain_roof(m,tower,b,h,WHITE,'bbc1be',WHITE)
    plain_roof(m,podium,b,14.9,'dbdfdc','bcc3be',WHITE)
    for x,y,w,a in perimeter(*podium.bounds):
        F=Face(m,x,y,b,a)
        for j in range(4):F.grid(0,.064,.94+3.64*j,w-2.32,1.92,max(4,round(w/1.46)),1,'465770')
    for face,(x,y,w,a) in enumerate(perimeter(*tower.bounds)):
        F=Face(m,x,y,b,a)
        for j in range(9):
            zz=.98+4.00*j
            if j==4:
                F.grid(0,.065,zz-.15,w,2.33,max(6,round(w/2.1)),1,'3d5267','475964',.07)
            elif face in (0,2):
                F.grid(2.71,.069,zz,w-7.12,2.1,22,1,'415368','727f8c',.07)
                F.plate(-w/2+4.96,.064,zz,1.18,2.05,'394a5a',GLASS)
            elif face==1:
                for q in range(7):F.pane((q-3)*2.12,.05,zz,1.22,1.96,'596c7b',1)
            else:
                F.grid(-2.3,.077,zz,w-7.9,2.06,6,1,'44586b')
            F.plate(0,.026,zz+2.99,w,.027,'c5c9c6')
        if face==2:
            # Long elevation looks north toward the observer in the snow clip.
            u=-w/2+2.27
            F.plate(u,.142,20.73,3.54,18.85,WHITE,CLAD)
            for i,c in enumerate('历史文化学院'):F.type(c,u,.184,33.47-1.78*i,1.48,1.74,'775a43')
            F.beam((u,.14,36.44),(u,.23,36.44),.914,'99594b',24,METAL)
            F.beam((u,.244,36.44),(u,.272,36.44),.71,'c9a366',24,METAL)
            F.type('史',u,.285,36.44,.89,.96,'8b473c')
            F.plate(w/2-2.09,.095,20.37,2.09,16.83,'44566a',GLASS)
        if face==3:
            for j in range(3):
                F.block(0,.468,24.4+4*j,7.27,.93,3.92,WHITE,CLAD)
                F.grid(0,.96,25.23+4*j,7.25,2.67,6,1,'4a6474')
        for q in range(max(2,round(w/7.1))):
            n=max(2,round(w/7.1));u=(q-(n-1)/2)*w/n
            F.plate(u,.064,36.87,w/n*.82,1.86,'617583',GLASS)
            F.block(u,.05,37.19,w/n*.83,.26,.282,'c9d1d3',METAL)
        F.block(0,.052,40.05,w+.54,.49,.169,'666e76',METAL)
    m.box(127.83,-461.12,b+h+.21,9.2,8.5,2.74,'bbc2c2',cap='e1e3df')
    air_plant(m,135.22,-458.4,b+h+.26,1.16,5)
    for x in (116.4,148.63):
        m.box(x,-462.53,b+h+.263,1.71,15,.3,'cdd0cb',m=METAL)
    return [south,north,tower,podium]

def zhiyuan(m):
    """Recessed 2-storey openings and fine alternate light slots on the photographed south face."""
    m.group('20b · 致远楼 / 竖向窗带、凹窗与首层门厅')
    b=z(2,339)+.44
    x0,x1=-34.,38.
    y0,y1=303.,375.
    court=rect(-15.,320.,19.,357.)
    ring=rect(x0,y0,x1,y1).difference(court)
    plain_roof(m,ring,b,42.29,'586a78','aab8b9','d5d6d3')
    for side,(x,y,w,a) in enumerate(perimeter(x0,y0,x1,y1)):
        F=Face(m,x,y,b,a)
        F.block(0,.77,-1.98,w+2.39,2.06,9.87,'c3b19c',CLAD)
        F.grid(0,.224,7.9,w-.88,2.68,34,2,'3b5067')
        for u in (-31.,-16.,14.,24.,31.):F.block(u,1.12,7.88,.94,1.16,2.81,'e1e0d9')
        if side==0:
            F.grid(-26.6,1.86,2.81,12.6,2.68,11,2,'42556a')
            F.grid(22.73,1.86,2.89,21.54,2.49,20,1,'425363')
            F.grid(-5.25,1.87,-.02,24.59,5.16,20,3,'344861','74838c',.074,True)
            F.type('致远楼',-5.25,1.901,6.61,1.61,4.46,'4c4a43')
            F.block(-5.25,3.52,3.59,13.86,3.57,.285,'a2a9ad',METAL)
            for j in range(4):
                F.block(-5.25,1.29+.42*(4-j)+2.,-.945,17,.437,.565+.127*j,'cac9bf',PATH)
            for s in (-1,1):
                xloc=-5.25+s*6.36
                F.block(xloc,4.89,-.434,.319,.309,4.12,'b4b4af',METAL)
                F.beam((xloc,1.91,4.92),(xloc,5.04,3.74),.039,'7a8587',5)
        else:
            for q in range(3):
                F.grid((q-1)*21,1.85,2.89,16.44,2.71,13,2,'414f5d')
        pitch=w/33
        # Openings indexed from the bottom of the upper storeys, left to right.
        holes=[(4,8,4,6),(24,28,1,3),(4,6,1,2),(16,18,2,3),(29,31,5,6)]
        if side!=0:holes=holes[:2]
        for left,right,j,k in holes:
            u=-w/2+(left+right)*pitch*.5
            W=(right-left)*pitch
            F.grid(u,.058,10.66+j*4.51,W-.11,4.51*(k-j)-.21,max(2,(right-left)*2),3*(k-j),'2e4252')
            F.block(u,.56,10.56+j*4.51,W,.99,.13,'bcc5c3',METAL)
            if k-j==2:
                F.block(u,1.01,11.54+j*4.51,W,.066,.066,'758187',METAL)
                F.plate(u,.988,10.78+j*4.51,W,.72,'48606b',GLASS)
        for j in range(7):
            for i in range(33):
                if any(l<=i<r and n<=j<v for l,r,n,v in holes):continue
                xx=(i-16)*pitch
                z0=10.62+j*4.51
                width=.556 if (i+j//3)%2 else 1.22
                u=xx-pitch*.5+width*.5
                F.block(xx+width*.5,.689,z0,pitch-width,1.38,4.51,'e5e6e3',CLAD)
                F.plate(u,.414,z0+.041,width,4.46,'556474',GLASS)
                F.plate(u,.435,z0+2.48,width,.055,'a6b1b5',METAL)
                if j!=6 and .3<width<.8 and j%2==i%3:
                    F.plate(u,.45,z0+1.48,width*.595,1.18,'b2c2ca',GLASS)
                if not any(l<=i<r and n<j<v for l,r,n,v in holes):
                    F.block(xx,.738,z0-.049,pitch,1.582,.189,'edece8',CLAD)
        F.block(0,.733,42.155,w+.32,1.72,.24,'e7e6e3',CLAD)
    for x,y,w,a in perimeter(*court.bounds):
        F=Face(m,x,y,b,a+pi)
        for j in range(9):
            F.grid(0,.062,1.05+j*4.547,w-2.31,2.74,17,1,'4b5d64')
    air_plant(m,-11,312,b+42.53,1.55,7)
    air_plant(m,-22,366,b+42.53,1.48,9)
    return [ring]

def exchange(m):
    """Academic hotel, matched in 768079 at 01 (NE) and 02 (SE).

    The north elevation has a tall glazed stair and a short two-level
    return. The opaque eastern end is interrupted by small balconies.
    Coordinates come from a two-view intersection, rounded at ground level.
    """
    m.group('33 · 学术交流中心')
    b=9.43
    x0,y0,x1,y1=301.8,-8.9,394.6,13.4
    block=rect(x0,y0,x1,y1)
    # The east end recedes between two concrete cheeks. Cut the balcony
    # floor recess before building the horizontal railings.
    block=block.difference(rect(392.32,-1.92,x1+1.,3.44))
    h=22.90
    shade='d8d9d2'; trim='e5e4de'
    plain_roof(m,block,b,h,shade,'a8aba7',trim,2.68)
    X=(x0+x1)*.5;Y=(y0+y1)*.5;W=x1-x0
    F=Face(m,X,y0,b,0.)
    for i in range(6):
        for k in range(31):
            u=(k-15)*2.875
            if 28.4<u<41. and 1<=i<=3:continue
            if abs(u+4.7)<13.25 and i<2:continue
            if i==0 and k in (2,7,28):continue
            F.pane(u,.092,1.06+i*3.626,1.075 if k%5 else 1.52,1.878,
                   '405164' if (k+i)%4 else '4c6073',2,True,False,1)
        F.plate(0,.054,.19+i*3.626,W,.11,'bdbeba',CLAD)
    F.grid(34.36,.136,4.25,13.89,10.49,9,6,'2c4354','536375',.073,True)
    for j in (-1,1):
        F.block(34.36+j*7.04,.104,4.14,.298,.46,10.82,'e6e7e2',CLAD)
    F.block(34.36,.1,14.76,14.48,.588,.18,'e6e7e2',CLAD)
    F.grid(-4.71,.107,.11,23.81,6.47,22,4,'37546b','82878a',.092)
    F.block(-4.71,1.94,4.56,24.62,4.6,.46,'976853',METAL,cap='b18a71')
    F.block(-4.71,1.93,5.03,24.85,4.82,.12,'d6cfb9',CLAD)
    for k in range(4):
        u=(k-1.5)*7.62-4.71
        F.block(u,3.84,-1.5,.772,.726,6.11,'a46c52',CLAD)
        F.block(u,3.84,.12,.883,.86,.22,'e0d6c0',CLAD)
        F.block(u,3.81,4.4,1.049,.898,.153,'dccdb7',CLAD)
    F.block(-4.71,2.31,-1.5,25.4,4.63,1.62,'c9c2b5',PATH)
    for k in range(4):
        F.block(-4.71,4.85+k*.38,-1.12,25.62,.387,1.165-.115*k,'bfbeb9',PATH)
    N=Face(m,X,y1,b,pi)
    for j in range(6):
        for k in range(21):
            if k==6:continue
            u=(k-10)*4.235
            N.pane(u,.074,j*3.617+.91,1.91,1.94,'415467' if (k+j)%4 else '536876',2)
    for i in range(8):
        N.block(0,.052,2.77*i+.36,W,.166,.037,'c0c7c5',CLAD)
    core=-16.85
    N.block(core,.78,-1.05,5.83,1.62,27.39,'757d83',CLAD)
    N.grid(core,1.635,.25,4.5,25.96,4,14,'35475b','869299',.067,True)
    for i in (-1,1):
        N.block(core+i*2.58,1.61,.19,.56,.41,26.18,'364753',METAL)
        N.block(core+i*2.15,1.86,.53,.082,.057,25.38,'c7c8c3',METAL)
    N.block(core,1.41,26.34,6.02,1.94,.24,'e2e4e2',METAL)
    N.block(core,-4.66,22.92,27.9,9.4,3.57,'e3e3d9',CLAD,cap='aaada8')
    for k in range(9):
        N.pane(core-11.42+k*2.83,.125,23.356,1.55,1.37,'415369',2)
        N.block(core-11.42+k*2.83,.03,26.12,2.86,.36,.167,'dfded7',CLAD)
    low=rect(353.61,13.4,386.71,37.58)
    plain_roof(m,low,b,7.81,'dcdbd4','a4a6a4','d3d4d0',2.23)
    for x,y,w,a in perimeter(*low.bounds)[1:]:
        Q=Face(m,x,y,b,a)
        for j in range(2):
            Q.grid(0,.065,j*3.36+1.27,w-1.42,1.85,round(w/2.22),1,'495b66')
    E=Face(m,392.32,.76,b,pi*.5)
    for j in range(6):
        E.grid(0,.036,j*3.626+.39,4.73,2.75,4,2,'38495e')
        E.block(0,1.77,j*3.626+.04,5.44,3.59,.34,'e0dfda',CLAD)
        for s in (-1,1):
            E.block(s*2.638,2.77,j*3.626+.38,.129,1.61,1.03,'cacdc8',CLAD)
            E.block(s*2.588,3.39,j*3.626+.38,.16,.16,3.43,'deded8',CLAD)
        E.plate(0,3.53,j*3.626+.38,5.28,.725,'adbac1',GLASS)
        E.block(0,3.54,j*3.626+1.16,5.36,.09,.084,'869190',METAL)
        for u in (-2.45,-.86,.86,2.45):
            E.block(u,3.53,j*3.626+.36,.069,.065,.859,'949c9b',METAL)
    west=Face(m,x0,Y,b,-pi*.5)
    for j in range(6):
        west.pane(3.61,.074,1.07+j*3.626,1.56,1.91,'4f626c',2)
        west.pane(-2.15,.074,1.07+j*3.626,1.56,1.91,'3f5862',2)
    for j in range(4):
        for u in (361.6,367.61,375.98):
            x,y=(u+1.12*j,9.32)
            m.col(x,y,b+26.46,.273,1.36,'d9dddb',9,.26,METAL)
            m.col(x,y,b+27.78,.341,.112,'899594',10,m=METAL)
    air_plant(m,306.5,-2.03,b+h+.19,.95,4)
    air_plant(m,340.,2.1,b+h+.22,1.13,4)
    for i in range(14):
        x=310.4+i*5.38
        m.box(x,4.21,b+h+.14,1.15,1.76,.41,'cbcfcb',m=METAL,cap='e3e5dd')
    return [block,low,rect(360.4,13.36,368.1,15.56)]
