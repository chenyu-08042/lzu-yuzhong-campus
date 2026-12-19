"""V4 additions from Yuzhong outdoor photography. Dimensions are interpretive."""
from common import *
import landmarks as old
from landmarks import plain_roof, panes, relief_letters
import landscape as streetlife

RED='a65944'; BR='a65c47'; WHITE='efe8dc'; STONE='e3dac6'; FRAME='535f64'
def stairs(F,x,z0,d,w,steps,height=.15,depth=.38,col='c9c3b9'):
    for j in range(steps):
        F.block(x,d+(j+.5)*depth,z0-steps*height-1.2,w,depth+.01,
                (steps-j)*height+1.2,'98968b',cap=col)
        F.block(x,d+(j+1)*depth,z0-j*height-.055,w+.023,.05,.055,'e6dfd0',CLAD)
    for s in (-1,1):
        xp=x+s*(w*.5+.16)
        F.beam((xp,d,z0+.11),(xp,d+steps*depth,z0+.11-steps*height),.17,'c7b89e',4,MASON)
def grate(F,xc,d,z0,nx,ny,step=.29,c='6f342f'):
    # Staggered, deeply shadowed stretcher openings. A single back plane closes each reveal.
    for i in range(nx):
        for j in range(ny):
            q=xc+(i-.5*(nx-1)+.5*(j%2-.5))*step
            F.plate(q,d,z0+j*step*.68,.46*step,.4*step,c,BRICK)
            F.plate(q,d+.004,z0+j*step*.68,.46*step,.064*step,'ca8060',BRICK)
def entry(F,x,d,z,w,h,n=3):
    F.grid(x,d,z,w,h,n*2,2,'244354','7a8987',.076,True)
    for i in range(n):
        for s in (-1,1):
            xx=x+(i-(n-1)/2)*w/n+s*.092
            F.beam((xx,d+.19,z+.61),(xx,d+.19,z+1.41),.021,'ced5cf',5)
            for e in (.68,1.32):F.beam((xx,d+.19,z+e),(xx,d+.05,z+e),.022,'d9c7a1',5)
    F.plate(x,d+.143,z+1.15,w,.092,'d9d8c8',METAL)
    F.block(x,d+.63,z+h+.13,w+.85,1.84,.22,'939e9b',METAL,cap='cdd9d1')
def pipes(F,x,d,z1,z2):
    F.beam((x,d,z1),(x,d,z2),.086,'807978',8)
    F.beam((x,d,z1),(x,d+.21,z1-.29),.085,'868380',8)
    for v in np.arange(z1+.39,z2,3.23):F.block(x,d-.025,v,.207,.248,.074,'aea190',METAL)
def stairs_glazed(F):
    for i,(q1,h1,q2,h2) in enumerate([(-21.,.0,-8.3,5.05),(-8.3,5.05,-2.,5.12),(-2.,5.12,10.8,10.14),(10.8,10.14,20.,10.14)]):
        def pt(t,v,d):return F.xyz(q1+t*(q2-q1),d,h1+t*(h2-h1)+v)
        for v,c,w,mat in [(-.16,'e4dcd0',.22,MASON),(.09,'365c74',3.6,GLASS),(3.69,'f0e4ce',.18,MASON),(3.87,'aa6550',1.32,BRICK)]:
            F.m.quad(pt(0,v,1.59),pt(1,v,1.59),pt(1,v+w,1.59),pt(0,v+w,1.59),c,mat)
        for v in [0.,3.69,5.19]:
            F.m.quad(pt(0,v,-.26),pt(0,v,1.63),pt(1,v,1.63),pt(1,v,-.26),WHITE if v!=5.19 else '9d624d',CLAD)
        for j in range(1+int(q2-q1)):
            u=j/int(q2-q1)
            F.m.beam(pt(u,0,1.63),pt(u,3.72,1.63),.048,'495458',4,METAL)
        for v in [.15,2.48,3.6]:F.m.beam(pt(0,v,1.63),pt(1,v,1.63),.046,'697176',4,METAL)
        if i in [0,2]:
            for j in range(28):
                u=(j+.5)/28
                F.block(q1+u*(q2-q1),.77,h1+u*(h2-h1)-.21,.47,1.59,.28,'cfcabe')
def cafeteria(m):
    bds=[]
    # Jiahe. An exposed brick volume with a stepped western glazed gallery.
    m.group('24a · 嘉禾苑 / 四层砖楼与折线楼梯')
    p=Polygon(fields[802892579][2]);bds.append(p)
    x,y=-162.62,157.69;b=z(x,y)+.53
    plain_roof(m,p,b,17.26,'9a5848','b2aaa0','ece3d6')
    F=Face(m,x,y,b,.0206)
    F.block(0,-.19,-1.38,35.7,1.48,18.72,'955444',BRICK)
    F.grid(0,.6,.03,33.7,4.61,23,2,'2d5262','343d43',.075,True)
    entry(F,-1.07,1.51,0,9.96,3.34)
    F.block(0,1.34,4.56,36.1,3.91,8.67,'ad6b52',BRICK)
    F.grid(-.03,3.36,5.58,26.97,5.22,18,3,'526f7b','3a4345',.105,True)
    for s in (-1,1):
        grate(F,s*15.09,3.341,5.69,8,21,.352,'67332b')
        grate(F,s*8.,2.27,.18,7,18,.34)
        F.block(s*8.,1.97,-.56,2.59,.56,5.06,'90513c',BRICK)
        F.block(s*13.58,3.48,5.51,.11,.39,5.47,'ecddcf')
    for h in [4.51,10.89,13.17]:F.block(0,1.41,h,36.2,4.02,.18,'e5dfd3')
    relief_letters(F,'嘉禾苑',0,3.45,12.06,1.39,3.84,'fbf2dd','45342a',.105)
    F.grid(1.,.624,13.41,28.,2.52,17,1,'263e49','51555c',.105)
    F.block(11.,-4.3,14.28,7.96,7.86,6.85,'6f8487',GLASS)
    F.grid(11.,-.31,14.23,8.,6.97,7,4,'7898a8','555c60',.069,True)
    stairs(F,0,0,1.5,17.,4)
    W=Face(m,-181.1,188,b,-pi/2+.021)
    W.grid(2,.1,-.03,55.,6.76,37,3,'315160','4f5452',.061)
    W.block(1,.16,10.72,56.,.89,6.48,'935442',BRICK)
    for i in range(20):W.block(-23+i*2.52,.57,11.49,.69,.19,4.75,'322b29')
    W.block(0,.49,16.23,51,1.62,.32,'f0eadf')
    stairs_glazed(W)
    for a in [pi/2+.022,pi+.022]:
        Q=Face(m,-145.43 if a<2 else -163.,188.8 if a<2 else 219.1,b,a)
        for j in range(3):
            Q.grid(0,.11,.53+4.77*j,52 if a<2 else 30,3.48,24 if a<2 else 14,2,'455967','76736b')
    # Zhilan. Different cladding, a pale name fascia with square incisions at eaves.
    m.group('24b · 芝兰苑 / 陶板、门廊与侧铺')
    x,y=-103.54,155.59;b=z(x,y)+.62
    p=Polygon(fields[232146053][2]);bds.append(p)
    plain_roof(m,p,b,15.4,'af5c48','ae9e86','d79673')
    panes(m,p,b,15.,3,lambda x,y,a:y<157.,detail=1)
    F=Face(m,x,y,b,.0354)
    for h in [4.64,10.43]:F.block(0,.024,h,46.4,.18,.22,'e9b996')
    F.block(-1,.51,-1.,36.,1.38,16.47,'b86653',BRICK)
    F.grid(-1,1.31,.06,30.38,9.96,22,5,'41545a','573f36',.082,True)
    F.block(-1,1.44,4.31,32.89,2.21,1.97,'ebe0c5',CLAD)
    relief_letters(F,'芝兰苑',-1,2.6,5.28,1.17,2.69,'6a503d','b4a697',.09)
    F.type('学生活动中心',-.85,1.32,10.95,.92,2.43,'a3c7d4')
    entry(F,-1,1.59,.03,11.9,3.51)
    stairs(F,-1,.02,1.69,23.5,5)
    for i in range(15):
        F.pane((i-7)*2.17-1,1.25,12.03,1.13,1.86,'39424c',1,False,False,2)
    for s in (-1,1):pipes(F,s*18.6,.24,.39,15.37)
    for i in range(3):
        Q=Face(m,-80.1,159.+3.2*i,b,pi/2)
        Q.block(0,.74,-.83,3.18,1.92,3.71,'6c5341')
        Q.grid(0,1.74,.01,3.,2.36,3,2,'36454b')
        Q.block(0,1.17,2.53,3.24,1.81,.53,'a63326',METAL)
        Q.type(['小吃','面食','烧烤'][i],0,2.118,2.81,.38,.59,'ffdb9a')
    # Elevated second-floor bridge. Leave the crossing road open.
    m.group('24c · 嘉禾苑至芝兰苑 / 二层连廊')
    b=z(-137,172)
    m.box(-137.15,172,b+4.58,19.4,5.44,.47,'c6aa93')
    m.box(-137.15,172,b+4.96,19.1,5.17,3.7,'678492',m=GLASS)
    m.box(-137.15,172,b+8.6,19.4,5.74,.53,'b16b54',cap='eadbcc')
    for i in range(15):m.box(-145.9+i*1.27,172,b+4.91,.116,5.36,3.79,'7c5143',m=METAL)
    for h in (5.27,7.89):m.box(-137.15,172,b+h,19.1,5.28,.11,'967b66',m=METAL)
    # Yushu. A high row of narrow vertical lights above two levels of glazing.
    m.group('24d · 玉树苑 / 陶红竖窗与双入口')
    p=Polygon(fields[232146095][2]);bds.append(p)
    x,y=-383.23,108.64;b=z(x,y)+.69
    plain_roof(m,p,b,14.67,'9f5040','a49386','be8269')
    panes(m,p,b,14.5,3,lambda x,y,a:y<115,detail=1)
    F=Face(m,x,y,b,0)
    F.block(0,.56,-1.,40.34,1.26,15.72,'a85947',BRICK)
    F.grid(0,1.23,.07,38.6,8.23,31,5,'556568','3c4147',.066,True)
    for q in (-18,-10.8,-3.6,3.6,10.8,18):F.block(q,1.47,-.28,.87,.98,8.95,'955243',BRICK)
    F.block(0,1.26,3.89,39.84,.52,.87,'ab5b46',BRICK)
    F.block(0,1.37,8.14,40.17,1.03,6.67,'a65642',BRICK)
    for i in range(20):
        xx=(i-9.5)*1.94
        F.pane(xx,1.93,9.74,1.28,3.33,'4a5c62',1,True,False,2)
    for sg in (-1,1):
        entry(F,sg*7.2,1.83,.03,6.19,3.15,2)
        F.block(sg*21.35,.45,-.58,4.26,3.9,16.26,'a15846',BRICK)
        pipes(F,sg*20.27,2.56,.44,15.82)
    relief_letters(F,'玉树苑',0,1.994,8.88,1.12,2.87,'45362a','e68861',.16)
    stairs(F,0,0,2.25,34,5)
    # Smaller Halal dining hall with a projecting turquoise fascia.
    m.group('24e · 桃李食园 / 门庭')
    p=Polygon(fields[346918607][2]);bds.append(p)
    b=z(-284.5,-7.1)+.19
    plain_roof(m,p,b,4.68,'e6dfd0','b4b6ad','e4ded3')
    panes(m,p,b,4.6,1,lambda x,y,a:y<0,detail=1)
    F=Face(m,-284.6,-7.06,b,.021)
    F.block(0,.95,3.38,16.8,3.8,1.42,'e1ddce')
    F.block(0,2.9,3.48,16.42,.15,1.25,'669d96',METAL)
    F.type('桃李食园',0,3.037,4.08,.72,2.14,'fff3df')
    for s in [-1,1]:F.block(s*7.5,1.37,-.91,.59,.69,4.28,'d8d5c7')
    entry(F,0,.22,.01,10.06,3.31)
    # Zizhi beside the south field, interpreted rear services and graduate wings.
    m.group('24f · 紫芝苑 / 南区食堂')
    x,y=357.,-378.;b=z(x,y)+.64
    p=rect(316,-414,398,-378);bds.append(p)
    plain_roof(m,p,b,17.26,'a95d45','c09374','bf8268')
    for a in [0,pi,pi/2,-pi/2]:
        lg=82 if abs(sin(a))<.1 else 36
        F=Face(m,x+sin(a)*41,-396-cos(a)*18,b,a)
        for i in range(1,int(lg/5)):
            xp=-lg*.5+i*5
            if abs(a-pi)<.1 and abs(xp)<8.: continue
            F.grid(xp,.028,.64,2.03,2.36,2,2,'41606b')
            F.grid(xp,.068,5.38,2.77 if i%4 else 3.91,9.61,3,5,'416070','755744',.076,True)
            if i%3==2:
                F.block(xp,.16,5.24,.85,.44,9.97,'e0d9ce',CLAD)
            if i%4==0:
                F.block(xp+1.88,.33,3.38,.66,1.,14.24,'7c6c61',METAL)
                for h in (3.26,7.24,11.29,15.22,17.52):F.block(xp+1.88,.34,h,.71,1.04,.08,'b3a693',METAL)
                F.block(xp+1.88,-.07,17.4,.69,1.81,.61,'938375',METAL)
        if a==pi:
            F.grid(0,.12,.05,15.,11.38,9,4,'345363','786759',.1,True)
            entry(F,0,1.48,.0,9.3,3.59)
            F.block(0,1.2,11.02,17.8,3.7,2.47,'874333',BRICK)
            F.type('紫芝苑',0,3.11,12.26,1.37,2.61,'eee1c7')
            stairs(F,0,0,1.63,15.,5)
    for y in [-404,-385]:
        for dx in [-24,0,24]:
            m.box(357+dx,y,b+17.55,9.,4.36,1.67,'b19983',cap='d6cabb')
    for j in range(4):
        X=320+j*34.9
        p=rect(X-12.4,-497,X+12.4,-434)
        old.common(m,p,'34 · 研究生公寓 '+str(j+1),30.6,9,'af5b42','dorm',roof='938a7e')
        bds.append(p)
        B=z(X,-465)
        for side in [-1,1]:
            F=Face(m,X+side*12.4,-465.5,B,side*pi/2)
            for k in [-22.7,-6.98,6.98,22.7]:
                F.block(k,.27,-.87,1.28,.75,32.32,'e6d4b7')
        F=Face(m,X,-434,B,pi)
        F.block(0,.13,4.51,5.2,.98,26.5,'d6c3a8')
        F.grid(0,.68,4.87,3.82,25.37,3,18,'48616d')
        entry(F,0,1.,.55,6.,3.41,2)
        stairs(F,0,.55,1.,8.1,4)
    return bds

def atrium(m):
    # West photo shows a shallow glazed lantern, terracotta drip and a pale clock case.
    m.group('16a · 至公楼 / 玻璃采光顶与钟盘')
    b=z(348,-111)+.5
    R=random.Random(15)
    def dome(a,t):
        r=21.75*(1.-t)+.22
        return (338.+r*cos(a),-111.+r*sin(a),b+18.59+7.63*t)
    for j in range(40):
        a=j*pi/20;u=a+pi/20
        m.beam(dome(a,0.),dome(a,1.),.075,'626a6c',6,METAL)
        for i in range(5):
            v=i/5.;w=v+.2
            m.quad(dome(a,v),dome(u,v),dome(u,w),dome(a,w),R.choice(['365568','365164','3b5d70','446476']),GLASS)
            m.beam(dome(a,v),dome(u,v),.051,'677786',5,METAL)
    m.col(338,-111,b+26.13,.51,.28,'a1998e',22,m=METAL)
    for j in range(36):
        a=pi*.5+pi*(j+.5)/36
        F=Face(m,338+29.94*cos(a),-111+29.94*sin(a),b,a+pi*.5)
        for hh in [.84,5.86,10.3,14.89]:
            F.block(.0,.29,hh,1.64 if hh>14 else 1.53,.56,.084,'cbbaa4',CLAD)
            F.block(0,.083,hh,.056,.18,2.83,'6b716c',METAL)
        for h in (13.51,13.87,17.97,18.17):
            F.block(0,1.04,h,2.73,.47,.096,'b8a990',CLAD)
    for sa in [0,pi/2,pi,-pi/2]:
        Q=Face(m,379.75,-111,b,sa)
        for side in (-1,1):
            Q.block(side*3.1,3.36,29.8,.36,.24,9.89,'e3d4b9',CLAD)
            Q.block(side*5.57,6.19,19.59,.84,.39,8.,'dfcdb4',CLAD)
            for i in range(6):
                Q.block(side*(.135+.366*i),3.346,30.06,.058,.095,3.76,'917964',CLAD)
        for j in range(60):
            u=sin(j*pi/30);v=cos(j*pi/30)
            if j%5==0: continue
            Q.beam((1.52*u,3.675,35.96+1.52*v),(1.62*u,3.675,35.96+1.62*v),.017,'5f4c42',4)
        m.beam(Q.xyz(0,3.661,35.96),Q.xyz(0,3.86,35.96),.133,'a07c54',16,BRONZE)
        for h,w in [(28.24,12.93),(29.94,12.53),(39.74,7.04),(47.71,3.85)]:
            Q.block(0,w*.5-.03,h,w,.29,.14,'e9d5b4',CLAD)
        for r in [.69,.81]:
            for j in range(24):
                u=pi*j/12;v=u+pi/12
                Q.beam((sin(u)*r,1.8,45.16+cos(u)*r),(sin(v)*r,1.8,45.16+cos(v)*r),.037,'b29e80',4)
        for j in range(4):
            Q.block(0,1.79,40.42+j*.6,3.16,.12,.027,'bdab90')
    F=Face(m,384.,-111,b,pi/2)
    for s in (-1,1):
        for j in range(4):
            F.pane(s*11.4,4.714,1.22+4.37*j,1.17,2.4,'3b5664',2,True,False,2)
        F.block(s*13.94,4.63,-.97,.47,.52,20.82,'e7decc')
    for i in range(-1,2):
        x=5.245*i
        entry(F,x,2.31,.03,3.76,3.35,2)
        for u in np.arange(0.,pi-.001,pi/24):
            v=u+pi/24
            F.beam((x+1.975*cos(u),4.27,13.18+1.93*sin(u)),
                   (x+1.975*cos(v),4.27,13.18+1.93*sin(v)),.095,'cbbdab',6)
        for j in range(1,5):
            F.block(x,2.954,4.83+j*1.82,3.91,2.21,.12,'697b7c',METAL)
    F.block(0,8.41,4.06,17.6,.19,.51,'bfab85',METAL)
    for k in range(-8,9):
        F.block(k*.963,6.18,4.54,.071,4.21,.092,'c4ba9c',METAL)
        F.block(k*.963,6.18,4.037,.117,4.19,.11,'303f48',METAL)
    for k in (-6.9,-4.5,0,4.5,6.9):
        F.beam((k,4.14,7.26),(k,8.37,4.48),.037,'746d65')
    stairs(F,0,-.05,4.22,17.41,4,.141)
    # Window wells & tiled friezes of both flanks.
    for side in (-1,1):
        Q=Face(m,382,-111+side*39,b,pi/2)
        for k in range(-3,4):
            Q.block(4.56*k,.235,-.83,.58,.53,15.59,'eae1cf')
        for h in (.15,4.14,8.12,11.82,14.37):Q.block(0,.21,h,29.5,.47,.18,'eee5ce')
        for u in [-12.,12.]:pipes(Q,u,.385,.44,14.43)
        F=Face(m,330.,-111.+side*61.75,b,-pi/2)
        for i in range(3):
            F.pane((i-1)*4.28,.061,11.2,1.83,2.6,'445c65',2,True,False,2)
def learning(m):
    m.group('11a · 昆仑堂 / 不锈钢扶手与门廊')
    F=Face(m,-111,-120,z(-96,-120)+4.41,pi/2)
    # Stainless linear supports on the two outer flights, with visible returns on landings.
    for s in (-1,1):
        for d,a,length,rise,x in [(15.3,-4.28,4.5,1.66,15.22),(9.51,-2.62,4.47,1.5,15.22),(2.41,-1.12,4.52,1.16,9.46)]:
            for j in range(5):
                t=j/4;h=a+t*rise
                F.beam((s*x,d-length*t,h+.036),(s*x,d-length*t,h+.91),.029,'b5c4c4',7)
            for v in [.48,.94]:
                F.beam((s*x,d+.26,a+v),(s*x,d-length-.19,a+rise+v),.038,'c9d2ce',7)
        for k in range(7):
            F.block(s*16.68,.828,1.23+3.66*k,5.17,.071,.032,'c3bdb5',CLAD)
        for i in range(4):
            xx=s*31.23
            for a in (-6.14,2.1,9.94):
                F.block(xx+s*a,.294,6.17+i*5.51,.156,.29,2.97,'e9e4dc',CLAD)
        for a in (6.28,14.0,20.4,27.4,35.4,42.4):
            x=s*a
            h=4.01 if a>19 else 5.44
            F.block(x,.61 if a>19 else -2.96,h,.28,.25,.32,'c8c2b4',METAL)
            F.block(x,.76 if a>19 else -2.81,h+.03,.24,.09,.24,'f9efd9',LIGHT)
        # Vertical jointed uprights in the high gate.
        for y in (14.26,19.07):
            F.block(y*s,.847,1.1,.032,.06,27.3,'c6bdaa',CLAD)
    for j in range(8):
        F.block(-8.37+2.39*j,-3.25,9.39,.23,.16,.24,'716d65',METAL)
        F.block(-8.37+2.39*j,-3.15,9.4,.16,.08,.17,'fff0d3',LIGHT)
    m.group('10a · 天山堂 / 壁挂设备与入口细部')
    F=Face(m,150,-39.5,z(150,-45.55)+1.65,0)
    for s in (-1,1):
        for a in (10.3,32.86) if s>0 else (10.19,31,47.86):pipes(F,a*s,.34,-1.11,24.65)
        for k in range(2 if s==1 else 5):
            for j in range(1,5):
                if (k*7+j*23)%5 in (1,4):continue
                x=s*(15.14+5.32*k);h=j*4.04-.281
                F.block(x,.381,h,1.16,.51,.588,'d2d4ca',METAL)
                m.beam(F.xyz(x+.22,.637,h+.29),F.xyz(x+.22,.67,h+.29),.216,'657679',16,METAL)
                for i in range(7):
                    F.block(x+.21,.694,h+.104+.066*i,.451,.027,.026,'cbcdc7',METAL)
                for i in range(3):
                    F.block(x-.26-i*.079,.661,h+.068,.037,.03,.46,'999b98',METAL)
        for i in range(4):
            F.block(s*(5.57+.32*i),3.17,3.98,.18,.29,.08,'e5d3be',METAL)
            F.block(s*(5.57+.32*i),3.17,3.943,.13,.21,.053,'fff5d2',LIGHT)
    for x in [-45.6,-39.7,-35.6,-27.7,-20.6,-16.5,-11.3,11.3,16.9,28.7]:
        F.block(x,.15,22.98,.092,.26,1.94,'eaeae7')
    # Qinling / Longshan: tall red perforated portico and return wing from guide p11.
    for ii,(name,cx,x0,y0) in enumerate([('秦岭堂',169.5,-27,-191.),('陇山堂',-13.5,13,-203.)]):
        m.group('15c · '+name+' / 镂空砖屏与外廊')
        F=Face(m,cx-x0,y0,z(cx,-233)+.57,pi)
        for s in (-1,1):
            F.block(s*10.45,4.35,-.24,3.06,.38,19.76,'a65943',BRICK)
            F.block(s*11.56,4.93,-.77,1.67,1.12,20.09,'af5d46',BRICK)
            grate(F,s*9.66,4.57,.29,6,56,.432,'64302b')
        F.block(0,4.34,16.44,21.7,.42,2.68,'99513d',BRICK)
        grate(F,0,4.59,16.61,43,9,.382,'61332c')
        F.block(0,4.9,19.16,24.9,1.34,.69,'af6449',BRICK)
        F.block(0,4.43,14.69,12.3,.52,1.74,'a45943',BRICK)
        F.plate(0,4.794,15.03,10.04,1.35,'a45943',BRICK)
        F.type(name,0,4.91,17.77,1.26,2.87,'f0e3d2')
        F.block(0,4.602,3.9,12.98,.22,1.27,'261e24',SCREEN)
        F.type('自强不息  独树一帜',0,4.77,4.44,.46,.89,'fc503a')
        entry(F,0,4.89,.012,9.89,3.06)
        for i in (-6.88,6.88):
            F.block(i,5.12,1.79,.26,.23,.77,'f9eecd',LIGHT)
        # Light shadowbox bands distinguish the masonry course from the glass.
        for s in (-1,1):
            width=29.5 if s<0 else 34.
            for j in (1,2,3,4,5):
                F.block(s*(12.6+width*.5),.184,.016+4.19*j,width,.421,.356,'918b80',CLAD)
        for j in range(7):
            x=16.+j*4.63
            F.block(x,1.33,-1.47,1.17,2.86,10.21,'9d5443',BRICK)
        F.block(29.75,1.35,8.11,30.27,2.92,.87,'a55844',BRICK)
        for k in range(6):
            F.grid(18.32+4.63*k,.378,1.07,3.48,5.73,3,2,'273f49','545251',.065)


def sites(m):
    """Museum service core, terracotta wall joins, faculty porches and student housing."""
    m.group('14a · 博物馆 / 石材分缝与屋面')
    b=z(-225,-233)+.68
    F=Face(m,-187.83,-234.82,b,.824)
    for x in [-37.56,7.28,38.61]:
        F.block(x,1.88,-1.81,.81,1.51,17.36,'e9dfd3',CLAD)
    for x in (-30.21,-26.59):
        F.grid(x,2.88,.33,3.63,3.88,2,3,'718586','707f7c',.042)
    entry(F,-19.1,2.48,.13,8.74,3.37)
    F.block(-19.,2.69,3.66,9.12,.62,.58,'481f23',SCREEN)
    F.type('兰州大学博物馆',-19.,3.031,3.95,.298,.55,'ff9472')
    for x in (28.4,32.4):
        F.block(x,1.78,5.69,.26,.52,6.92,'fff3df',CLAD)
    for h in [5.46,12.37]:F.block(30.4,1.8,h,4.26,.51,.19,'ebe3d4',CLAD)
    for sg in (-1,1):
        F.beam((-37.4+sg*.27,3.14,1.13),(-37.4+sg*.27,3.14,15.08),.04,'746f5f')
    for j in range(23):F.beam((-37.64,3.14,1.22+.61*j),(-37.15,3.14,1.22+.61*j),.027,'756c5b')
    F.block(-6.,-6.24,15.24,11.73,7.26,3.39,'e5e0d8',CLAD,cap='aaa49a')
    F.block(-6.,-6.24,18.64,12.38,7.63,.32,'f5ecdf',cap='a9a7a3')
    for j in range(7):F.block(-10.+1.3*j,-2.56,15.69,.73,.13,1.99,'647377',METAL)
    for j in range(9):
        F.block(-30.+4.86*j,.85,15.12,.15,1.21,.77,'c3bdb6',METAL)
    # Terracotta round stair tower is slightly higher than the curtain wall.
    m.col(-230,-252,b+16.77,11.28,2.76,'cf9456',72,11.17,CLAD)
    m.col(-230,-252,b+19.51,11.23,.25,'eeb976',72,11.23,CLAD)
    m.col(-230,-252,b+19.75,10.91,.067,'c7bfad',72,10.74)
    for i in range(20):
        a=pi*(-1.08+i*.05);q=a+.05*pi
        m.beam((-230+11.42*cos(a),-252+11.42*sin(a),b+16.69),(-230+11.42*cos(q),-252+11.42*sin(q),b+16.69),.047,'e8b579',5,BRONZE)
    m.group('18a · 正门 / 石砌缝与门岗')
    F=Face(m,687,-105,z(687,-105),pi/2)
    for j in range(4):
        F.block(0,.894,.67+.61*j,20.02,.023,.019,'996751')
    relief_letters(F,'兰州大学',0,.97,2.07,1.73,4.21,'ffce67','a16323',.048)
    F.block(0,-.014,3.281,20.26,1.99,.124,'ce9672',CLAD,cap='dbac8a')
    for side in [-1,1]:
        for x,w in [(side*23.1,4.29),(side*46.7,2.73)]:
            for j in range(10):
                F.plate(x,3.222,.52+.68*j,w,.021,'9a6150',CLAD)
            for h in [.02,.57]:
                F.block(x,-1.03,h,w+.21,8.61,.12,'c6947d',CLAD)
            F.block(x,3.27,1.87,w*.48,.18,1.09,'7c5841',BRONZE)
            F.type('榆中校区',x,3.387,2.391,.242,.295,'ffd381')
        xx=side*30.
        F.block(xx,-.95,-.43,6.27,6.57,1.49,'c39179',CLAD,cap='f9dfc0')
        F.grid(xx,2.35,1.16,6.18,2.98,5,2,'415563','794436',.083,True)
        F.block(xx,-.95,4.15,6.49,6.97,.36,'d19977',CLAD,cap='e8d3ad')
        for i in range(8):
            F.block(xx+3.28-i*.89,2.18,4.73,.29,.36,.11,'fff8da',LIGHT)
        for k in range(5):
            x=side*(9.45+k*1.44)
            F.block(x,-5.8,-.23,.188,.18,1.03,'404851',METAL)
            F.block(x,-5.8,.57,.189,.184,.13,'ffdc77',METAL)
    # Lamellae and screening of the comb-shaped science group.
    m.group('17a · 明远楼 / 屋面遮阳与入口')
    b=z(-660,100)+1.51
    def east(y):return -624.+.424*(y+44)-.00101*(y-32)**2
    for yy in (12.,68.,112.):
        a=atan2(2,east(yy+1)-east(yy-1))
        F=Face(m,east(yy),yy,b,a)
        F.block(0,7.39,4.43,17.,7.31,.47,'e4d2b7',CLAD,cap='af9277')
        for s in (-1,1):
            F.block(s*6.62,9.36,-7.41,.75,.73,11.96,'95553e',BRICK)
        for k in range(21):F.block(-8.+k*.8,8.44,4.91,.114,5.54,.24,'d9c6ad',METAL)
    # Drain stacks, dormitory central entries and masonry reveals on the long south walls.
    for i,n,k,t,p in layout:
        if k!='building' or not n.startswith('学') or n.startswith('学生综合') or i in (464554876,232146060,232146092):continue
        pg=Polygon(p).buffer(0)
        if pg.bounds[2]-pg.bounds[0]<38 or pg.centroid.y<0 or pg.centroid.x<-436:continue
        if i==464554886:pg=affinity.translate(pg,1.42,0)
        exterior=list(pg.exterior.coords)
        segs=[(u,v) for u,v in zip(exterior,exterior[1:]) if abs(v[0]-u[0])>22]
        if not segs:continue
        u,v=min(segs,key=lambda q:q[0][1]+q[1][1])
        if u[0]>v[0]:u,v=v,u
        x,y=.5*(u[0]+v[0]),.5*(u[1]+v[1]);l=math.dist(u,v)
        b=z(pg.centroid.x,pg.centroid.y)+.44
        m.group('30c · '+n+' / 门厅与檐沟')
        F=Face(m,x,y,b,atan2(v[1]-u[1],v[0]-u[0]))
        F.block(0,.94,-1.21,6.78,2.74,5.11,'ad523c',BRICK,cap='ecdac3')
        entry(F,0,2.37,-.24,4.79,2.64,2)
        F.block(0,1.62,3.88,7.53,4.41,.34,'e7d2b8')
        F.type(n,0,3.86,4.056,.283,.451,'4e3c32')
        stairs(F,0,-.22,2.37,6.8,3,.148)
        for s in (-1,1):
            pipes(F,l*.47*s,.42,-.31,19.88)
            F.block(s*l*.418,.064,.17,.48,.35,19.36,'f2d2aa',CLAD)
        for h in (3.3,9.61,16.03):
            F.block(0,.11,h,l,.31,.129,'edcba2',CLAD)
        for j in range(3):
            F.block(-l*.28+l*.28*j,-4.54,19.92,3.61,3.58,1.56,'cab59c',cap='e5daca')
    m.group('22a · 将军院 / 木窗、门廊与烟囱')
    for i in range(3):
        for j in range(4):
            if i==1 and j==0:continue
            x=(94.-j*.97,138.7-.45*j,179.7-.42*j)[i];y=89+j*32.6-2.3*i
            b=z(x,y)+.36
            F=Face(m,x,y-8.4,b,0)
            F.block(0,.17,-.3,3.07,.86,3.52,'e3d4b7')
            F.grid(0,.637,.01,2.41,2.86,4,3,'664939','906644',.073)
            F.block(0,.84,3.22,3.53,1.96,.17,'c8bba7',cap='c79865')
            for s in (-1,1):
                F.block(1.46*s,1.61,-.61,.164,.179,3.9,'b59770')
                pipes(F,s*5.67,.12,.15,4.18)
                F.block(7.59*s,-6.62,4.1,.81,.81,2.82,'d19368',BRICK)
                F.block(7.59*s,-6.62,6.9,.997,.997,.168,'ad5c3d')
            stairs(F,0,-.02,.84,3.18,3,.146)
