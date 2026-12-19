"""Details of the linked teaching courts, sports-hall bus bays and roofs.
Side elevations, vehicle positions and dimensions are interpretative.
"""
from common import *
from architecture import entry,pipes,stairs
from landscape import bench
import streets

def bridges(m):
    from teaching_links import details
    details(m)


def gardens(m):
    from gardens import litter_bin
    m.group('48d · 南区连廊 / 草坪边界、小径与灌木')
    R=random.Random(235)
    for sy in [-1,1]:
        p=[(x+sy*3.45,y) for x,y in [(75.96,-186.1),(76.,-213.),(73.11,-279.4),(73.3,-304.)]]
        m.path(p,.198,sl(.082),'cbbba3',CLAD,.7)
        for i in range(13):
            xx=74.27+sy*(7.61+1.71*sin(i*.52));yy=-215.-4.87*i
            if i not in (1,6,12):
                for k in range(4):
                    x=xx+R.uniform(-.37,.37);y=yy-1.31*k
                    m.plants.append(['box' if i%5 else 'barberry',x,y,m.ground_z(x,y)-.051,
                        R.uniform(.77,1.18),R.uniform(1.61,2.51),'连廊'])
        for j in range(5):
            x=(75.64-.57*j)+sy*4.13;y=-216.4-14.48*j
            if j%2==1:bench(m,x,y,sy*pi/2)
            if (j+sy)%3==1:litter_bin(m,x,y+2.58,-sy*pi/2)
            if j%2==0:
                m.col(x,y,z(x,y)-.18,.067,3.47,'3e5a5d',8,.046,METAL)
                m.col(x,y,z(x,y)+3.29,.161,.419,'f8eeda',8,.213,LIGHT)
                m.col(x,y,z(x,y)+3.709,.284,.113,'485957',9,.051,METAL)
        for k in range(8):
            x=74.3+sy*(4.12+2.33*k)
            y=-259.8+.55*sin(k*.48)
            m.box(x,y,z(x,y)-.051,2.05,1.28,.137,'e1d8c4',m=CLAD)
        for i in range(2):
            x=74.58+sy*12.76
            y=-223.7-i*34.2
            if not m.road_mask.contains(Point(x,y)):
                m.plants.append(['ginkgo' if i==0 else 'maple',x,y,m.ground_z(x,y)-.057,9.19,1.12,'连廊'])

def motorcoach(m,x,y,a,k):
    m.group('21a · 体育馆 / 校车 %d'%k)
    b=z(x,y)
    F=Face(m,x,y,b,a)
    teal='14648c' if k!=2 else '0b6196'
    for h,w,d,ht,col,mat in [
        (.384,11.44,2.31,.38,'154669',METAL),(.55,11.73,2.524,.927,teal,METAL),
        (1.477,11.63,2.517,.831,'1877a1',METAL),(2.272,11.53,2.436,1.11,'263941',GLASS),
        (3.36,11.32,2.34,.138,'5092a3',METAL),(3.49,10.98,2.15,.113,'c8e2e3',METAL)]:
        F.block(.0,0,h,w,d,ht,col,mat)
    F.block(-.31,0,3.55,4.39,1.82,.215,'bacfd2',METAL)
    for u in (-3.32,3.31):
        F.block(u,0,3.566,.899,.895,.061,'698b91',GLASS)
    for s in [-1,1]:
        Q=Face(m,x,y,b,a+(0 if s==1 else pi))
        for j in range(9):
            u=(j-4)*1.214
            Q.plate(u,1.241,2.284,1.163,.965,'2c5163' if j%4 else '3a5c6e',GLASS)
            Q.block(u-.54,1.253,2.266,.054,.038,1.094,'395458',METAL)
            Q.plate(u-.411,1.261,2.349,.24,.903,'6a91a2',GLASS)
        for j in range(7):
            u=(j-3)*1.52
            Q.plate(u,1.267,.575,.024,.869,'213d51',METAL)
            Q.plate(u+.65,1.279,1.103,.13,.067,'515f5e',METAL)
        Q.type('兰州大学',.24,1.285,1.879,.472,1.17,'d9ca86')
        Q.plate(0,1.272,1.414,11.3,.07,'28688e',METAL)
        for j in [-5.47,-1.55,.09,1.65,5.31]:
            Q.plate(j,1.278,.673,.109,.047,'ede3b3',LIGHT)
        for u in [-3.33,3.61]:
            c=s*u
            for v,w,rad,col in [(1.127,1.366,.531,'293131'),(1.366,1.394,.334,'a0a8a4'),(1.394,1.421,.217,'687678')]:
                Q.beam((c,v,.548),(c,w,.548),rad,col,16,METAL)
            for i in range(8):
                t=i*pi/4
                Q.beam((c+.245*cos(t),1.394,.548+.245*sin(t)),(c+.245*cos(t),1.407,.548+.245*sin(t)),.038,'36494e',6)
        Q.beam((-5.73*s,1.327,3.26),(-5.99*s,1.537,3.26),.042,'2c3030')
        Q.block(-5.99*s,1.512,2.7,.187,.137,.538,'272e2d',METAL)
        Q.block(-5.07*s,1.277,1.185,1.269,.076,1.36,'162e37',GLASS)
        Q.beam((-4.53*s,1.302,1.49),(-4.188*s,1.267,2.25),.061,'b3d0cd')
    F.block(-5.825,0,1.186,.196,2.274,2.08,'284050',GLASS)
    F.block(-5.94,0,.759,.027,1.21,.407,'393835',METAL)
    for s in (-1,1):
        F.block(-5.873,s*.88,.77,.08,.424,.263,'d5e4db',LIGHT)
        F.block(5.872,s*1.07,1.21,.053,.187,.89,'a64531',LIGHT)
        F.block(s*5.906,0,.566,.124,.479,.146,'f4b335',METAL)
        F.beam((-5.963,s*.682,1.257),(-5.953,s*.16,1.597),.018,'1c2628')
def coaches(m):
    park=Polygon([(250.,73.),(277.8,73.),(277.8,133.),(257.,133.)])
    m.group('21b · 体育馆 / 校车泊位')
    streets.pave(m,park,.071,'afa89a',PATH)
    for i in range(5):
        line=[(254.86+i*4.53,86),(254.86+i*4.53,113)]
        m.path(line,.126,sl(.082),'ede3d1',PATH,.93)
    for i in (0,1,3):
        motorcoach(m,257.12+4.53*i,97.2+i*2.08,pi/2+.014*(i-1),i+1)
    return park

def returns(m):
    m.group('21c · 体育馆 / 校车侧门和高窗')
    b=z(299,112)
    for side in [-1,1]:
        S=Face(m,299+19*side,112,b,side*pi/2.)
        for i in range(9):
            u=(i-4)*6.09
            S.block(u,.163,-1.37,.53,.69,10.34,'e5dbc8',CLAD)
            S.block(u,.515,.19,.609,.32,3.71,'c4baa8',CLAD)
            if i==8:continue
            S.grid(u+3.045,.083,4.28,4.64,3.49,4,3,'466371','7b9196',.088,True)
            if i in [1,5]:
                entry(S,u+3.045,.17,-.24,4.19,3.39)
                S.block(u+3.045,1.32,3.78,5.71,2.94,.27,'d2ccbd',CLAD)
            else:
                S.grid(u+3.045,.062,.87,3.81,2.37,5,2,'43647a','aab5af',.084,True)
        for i in range(8):S.block(0,.083,i*1.076,49.7,.17,.036,'aa9f89',CLAD)
        for i in (0.,3.63,7.93,8.77):S.block(0,.228,i-.079,50.,.489,.198,'e2d9c3',CLAD)
        for k in [-23.,.75,22.48]:pipes(S,k,.43,.12,8.71)
    F=Face(m,299,87,b,.0)
    F.type('体育馆',0,3.492,4.262,.545,1.12,'715739')
    for j in range(5):F.block((j-2)*6.1,3.416,3.946,3.84,.39,.09,'f1dfbe',LIGHT)
    m.group('11b · 昆仑堂 / 屋顶设备与侧窗')
    from landmarks import front_width
    wing_start=len(m.v)
    b=z(-96,-120)+4.41
    for side in [-1,1]:
        A=Face(m,-166.23,-120+47.23*side,b,pi if side>0 else 0.)
        A.block(.0,.154,-4.2,23.754,.462,5.1,'bcaf98',CLAD)
        for j in range(5):
            h=1.43+j*5.13
            for k in [-1,1]:
                A.grid(k*5.13,.036,h,6.83,2.98,5,2,'33576e','8c9a9a',.096,True)
                A.block(k*5.13,.18,h-.169,7.46,.419,.176,'dcd6c3',CLAD)
            A.block(.0,.103,h-.56,23.61,.32,.207,'e5dcc2',CLAD)
        for i in (-10.25,-.43,.43,10.25):
            A.block(i,.181,.072,.38,.374,27.5,'eae1d0',CLAD)
        C=Face(m,-130,-120+43.02*side,b,pi if side>0 else 0.)
        for i in (-18.3,-9.31,.0,9.28,18.1):
            C.block(i,.135,-3.41,.36,.31,31.78,'ede3ce',CLAD)
        for j in range(7):C.block(.0,.112,j*4.59-.034,37.7,.312,.237,'c4bfad',CLAD)
        C.grid(0.,.087,-2.88,22.56,2.56,14,2,'273f5a','89969b',.087)
        # Low plant housings, ventilation cowls and parapet coping along the paired roofs.
        Q=Face(m,-130,-120+side*28.62,b+28.688,0)
        Q.block(0.,0.,-.15,38.44,28.98,.171,'a9a494',CLAD)
        for k in [-1,1]:
            Q.block(k*18.936,0,.014,.44,29.14,.282,'eae3d2',CLAD)
            Q.block(.0,k*14.27,.014,38.15,.447,.282,'efe9da',CLAD)
        for k in range(7):Q.block((k-3)*4.69,0,.02,.085,28.16,.071,'b6b4a7',CLAD)
        Q.block(-9.43,side*5.1,.03,7.3,6.18,1.81,'d2cbb8',CLAD)
        Q.block(-9.43,side*5.1,1.84,7.75,6.46,.15,'e0d8c7',CLAD,cap='aaa99b')
        for k in range(5):
            Q.block(-11.91+k*1.23,side*5.1+3.15,.34,.907,.14,1.09,'66726a',METAL)
        for k in (3.,6.76,10.52):
            Q.block(k,-6.71*side,.019,2.52,4.1,.72,'c5c1b6',METAL)
            for d in [-1,1]:
                m.col(*Q.xyz(k,-6.71*side+.92*d,.735),.74,.071,'6d706e',14,m=METAL)
        for j in (1,2):Q.block(1.12,1.79+j*.47,.02,19.17,.286,.237,'b5b9b6',METAL)
    # Skylight over the east threshold, visible when the drone rises towards the capstone.
    F=Face(m,-111.,-120.,b,pi/2)
    for k in range(8):F.block(-12.76+k*3.645,-32,26.813,.062,15.38,.077,'b4c4c6',METAL)
    for k in range(7):F.block(0,-38.9+k*2.34,26.814,26.86,.083,.083,'bed1cb',METAL)
    for k in (-1,1):F.block(k*12.43,-14.91,25.47,.46,15.73,.37,'d1d0c3',CLAD)
    front_width(m,wing_start)
    # Behind the museum curtain wall, a light grille along the roofline.
    m.group('14b · 博物馆 / 玻璃隔条')
    G=Face(m,-187.83,-234.82,z(-225,-233)+.68,.824)
    for j in range(25):
        G.block(-36.455+j*1.801,2.487,5.71,.035,.154,8.57,'2b4658',METAL)
    for j in [4.91,14.68]:
        G.block(-14.83,2.714,j,44.06,.594,.098,'cbc3b2',CLAD)
    for j in range(6):
        x=-182.9-4.44*j
        F=Face(m,x,-221.3-4.565*j,0,.824)
        for y in [0.,1.1]:
            a,b1,_=F.xyz(0,y,0)
            # Placed along the narrow rooftop fin.
            if -201.<a<-194.:
                F.block(0,y,z(-225,-233)+16.04,1.21,1.17,.81,'a9a89f',CLAD)
