"""West stadium trusses and membrane sections, east bleachers, goals, former pitch."""
from common import *
from landscape import bicycle

def stand(m,west):
    x,y,side,length=(-497.5,341.5,-1,131.4) if west else (659.5,180,1,36.8)
    m.group('03a · 西区看台 / 张弦膜棚' if west else '03b · 东区看台 / 短阶梯')
    b=z(x,y)-.24
    F=Face(m,x,y,b,-side*pi/2)
    rows=12 if west else 7
    n=12 if west else 4
    bay=length/n
    F.block(0,-rows*.47,-3.36,length,rows*.93,5.08,'dacdb9',cap='c9c0ab')
    for j in range(rows):
        w=-j*.923
        h=.427*j+2.43
        F.block(0,w,-.31,length,.948,h+.31,'c2c1b5',cap='e8dfcb')
        for k in range(n):
            xc=(k-(n-1)/2)*bay
            c='498bc2' if (k+j//4)%4 else '739fbd'
            F.block(xc,w-.019,h+.013,bay-1.67,.501,.24,c,METAL)
            F.block(xc,w-.319,h+.026,bay-1.69,.114,.546,c,METAL)
            for u in range(1,16):
                F.plate(xc+(u/16.-.5)*(bay-1.67),w+.238,h+.026,.021,.213,'3c6780',METAL)
            for s in (-1,1):
                F.block(xc+s*(bay*.5-.389),w+.22,h-.23,.766,.43,.235,'d8c0a1')
    for j in range(n):
        xc=(j-(n-1)/2)*bay
        F.grid(xc,.539,-.12,bay-2.09,1.84,6,2,'445a66')
        if j%3==1:F.grid(xc,.572,-.58,2.91,2.67,3,2,'485e68','bebab0',.068,True)
        F.block(xc,.437,2.08,bay,.679,.33,'d8d5c6')
    for i in range(n*6+1):
        F.block(-length*.5+i*bay/6,.36,2.38,.069,.069,1.05,'657781',METAL)
    for t in (2.71,3.42):F.block(0,.36,t,length,.077,.073,'7b8a8b',METAL)
    if west:
        F.block(0,-10.71,.05,length,1.18,8.86,'ccbea6',CLAD)
        F.block(0,-10.71,8.91,length+.32,1.42,.23,'eee6d0')
        F.block(0,-6.63,6.78,20.85,7.27,4.73,'dbd2bd',CLAD,cap='bdb4a1')
        F.grid(0,-2.941,7.55,18.1,3.26,9,2,'34495a','708587',.11,True)
        F.block(0,-6.8,11.49,22.68,8.23,.31,'dfcfb7')
        def rib(u,v):
            return (u,-12.75+v*20.77,11.91+2.12*v-.91*sin(v*pi)+.65*(1-abs(u)/length))
        for i in range(n+1):
            u=bay*(i-n/2)
            if abs(u)>9.:
                F.beam((u,-10.84,1.),rib(u,.1),.22,'c3b9ad',7)
                F.beam((u,-10.84,7.),rib(u,.52),.15,'d4cab5',6)
                F.beam((u,-10.84,7.),rib(u,0.),.16,'d4cab5',6)
            for j in range(10):
                v=j*.1;A=rib(u,v);B=rib(u,v+.1)
                L=(u,A[1],A[2]-.92*(1-.62*v))
                T=(u,B[1],B[2]-.92*(1-.62*(v+.1)))
                for a,b1,rd in [(A,B,.096),(L,T,.076),(A,L,.058),(L,B,.06)]:
                    F.beam(a,b1,rd,'aab1ae',5)
                if i==n:continue
                # Each membrane is singly arched transversely with a sag on its long axis.
                def p(t,v):
                    aa,bb,h=rib(u+t*bay,v)
                    return aa,bb,h+sin(t*pi)*(1.51+.39*v)+.079
                for k in range(8):
                    s=k/8;q=s+.125
                    m.quad(F.xyz(*p(s,v)),F.xyz(*p(q,v)),F.xyz(*p(q,v+.1)),F.xyz(*p(s,v+.1)),
                           'f4eddf' if k%7 else 'dfddd2',CLAD)
                    if j in [0,5,9]:
                        t=v if j!=9 else 1.
                        F.beam(p(s,t),p(q,t),.076,'7a8888')
                        F.beam((u+s*bay,rib(u,t)[1],rib(u,t)[2]-.09),p(q,t),.044,'9da6a5')
                if j in (0,9):
                    F.beam(A,rib(u+bay,v),.047,'868c85')
    else:
        for q in range(10):
            F.block((q-4.5)*4,-6.38,-.67,.11,.151,7.14,'62767a',METAL)
        for j in range(5):F.block(0,-6.4,5.26+.25*j,37,.064,.054,'647477',METAL)

def courts(m):
    stand(m,True);stand(m,False)
    m.group('03c · 田径场 / 网架围栏')
    for x,y,w,h in [(607,180,96,176),(-446,341.5,94,168)]:
        for s in (-1,1):
            yy=y+s*51
            Q=Face(m,x,yy,z(x,yy),pi if s==1 else 0)
            for i in range(19):
                u=-3.6+i*.4
                Q.beam((u,0,2.46),(u,.81,2.26),.013,'eee6db',3)
                Q.beam((u,.81,2.26),(u,1.98,.03),.013,'eee6db',3)
            for j in range(7):
                Q.beam((-3.6,.81+.194*j,2.26-.37*j),(3.6,.81+.194*j,2.26-.37*j),.012,'e7deca',3)
            yy=y+s*(h*.5+3.6)
            for dx in (-(w*.5+2),w*.5+2):
                m.col(x+dx,yy,z(x+dx,yy)-.25,.095,4.24,'435f51',7,m=METAL)
            for k in range(25):
                u=x+(k/24-.5)*(w+5.)
                m.col(u,yy,z(u,yy)-.15,.081,4.08,'435f51',7,m=METAL)
                if k==24:continue
                for j in (.16,1.39,2.64,3.87):
                    v=u+(w+5.)/24
                    m.beam((u,yy,z(u,yy)+j),(v,yy,z(v,yy)+j),.037,'36594e',4,METAL)
        for s in (-1,1):
            for i in range(8):
                xx=x+s*(w*.5-.86-i*1.15); yy=y-21.
                m.box(xx,yy,z(xx,yy)+.062,.08,2.01,.017,'e5cbb8',m=SPORT)
    m.group('03d · 篮球场 / 篮圈与网球网')
    for x,y,nx,ny,w,h in [(-366,343,2,5,18,33),(353,154,3,2,19,33)]:
        for i in range(nx):
            for j in range(ny):
                X,Y=x+(i-(nx-1)/2)*w,y+(j-(ny-1)/2)*h
                for side in (-1,1):
                    q=Y+side*(h-5)*.5
                    F=Face(m,X,q,z(X,q),0. if side==1 else pi)
                    F.block(0,.077,2.95,.71,.039,.59,'cf8451',METAL)
                    F.plate(0,.102,3.02,.56,.42,'e1d9cc')
                    for k in range(12):
                        a=k*pi/6;b=(k+1)*pi/6
                        F.beam((.23*cos(a),.31+.23*sin(a),3.05),(.23*cos(b),.31+.23*sin(b),3.05),.026,'cd3f2a',4)
                        if k%2==0:F.beam((.23*cos(a),.31+.23*sin(a),3.04),(.15*cos(b),.31+.15*sin(b),2.69),.011,'f3f0e4',3)
    for i in range(6):
        x=129+(i-2.5)*21
        F=Face(m,x,239,z(x,239),0.)
        for s in (-1,1):F.block(9.1*s,0,-.53,.11,.11,1.67,'4d6849',METAL)
        for k in range(6):F.block(0,0,.11+k*.187,18.24,.026,.027,'314441',METAL)
        F.block(0,0,1.093,18.28,.067,.086,'e8dac6',METAL)
        for k in range(75):F.block(k*.24-8.88,0,.096,.009,.024,1.,'434e41',METAL)
    m.group('03e · 贺兰堂西 / 旧球场与自行车存放处')
    m.roof(rect(-172,-14,-78,44),sl(.02),'9e9c7d',SPORT)
    for s in (-1,1):
        x=-125+s*43
        m.path([(x,-7),(x,36)],.14,sl(.048),'cfc6af',SPORT)
    R=random.Random(972)
    for row in range(4):
        for j in range(19):
            xx=-157+j*.82+.12*row;yy=-8+row*4.3
            bicycle(m,xx,yy,R.uniform(.98,1.63))
