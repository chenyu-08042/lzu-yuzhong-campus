"""Southern reading wing beyond the museum.

The museum snow aerial and the long shot from the southeast overlap on
three identifiable facade planes. Breakpoints are the solution regularised
against the campus plan. Hidden roof and rear circulation are inferred.
"""
from common import *

def add(m):
    # Four datum planes. Each section is kept level, stepping down towards
    # the book stack. The library is on the north side of Anting Avenue.
    b=15.64
    limit=-147.6
    shade='e1e1df'
    def wing(x0,x1,y,u):
        p=rect(x0,y,x1,limit)
        m.extrude(p,b-3.5,u-b+3.11,shade,m=CLAD,roof='bbbdbc')
        e=p.buffer(.146,join_style=2)
        m.extrude(e.difference(p.buffer(-.241,join_style=2)),u-.41,.41,'e8e7e1',m=CLAD)
        m.extrude(e.difference(p.buffer(-.241,join_style=2)),u,.058,'eae9e1',m=CLAD)
        return p,Face(m,(x0+x1)/2,y,b,0.)
    West,A=wing(-238.43,-209.61,-171.52,41.43)
    Core,B=wing(-210.32,-187.91,-172.56,44.58)
    East,C=wing(-181.27,-163.01,-170.13,38.59)
    Link,D=wing(-188.22,-180.71,-166.33,42.12)
    # Projecting horizontal shelves, masonry slot and end-wall returns.
    for k in range(5):
        v=.94+4.79*k
        A.grid(-5.13,.054,v,16.96,2.51,11,2,'294763','6e7c88',.072)
        for j in (-.18,2.54,3.78):
            A.block(-5.1,.416,v+j,17.21,1.19,.189,'e6e6df',CLAD)
        A.grid(-5.11,.12,v+2.929,17.,.67,15,1,'304661','5b6472',.046)
        for i in range(2):
            A.pane(5.43+i*1.57,.083,v,.817,2.74,'374961',1,False)
    W=Face(m,-238.43,-159.56,b,-pi/2)
    for j in range(5):
        for k in range(5):W.pane((k-2)*4.16,.073,1.14+j*4.72,1.98,2.59,'435b70',2,True,False,2)
        W.block(0,.11,4.218+j*4.72,23.73,.354,.183,'d6d5d1',CLAD)
    # Deep external blades with a sky-lit gap. The blade ends shadow the
    # first row of dark glazing and extend past the sill at the top.
    B.grid(.09,.13,6.03,15.75,20.89,13,11,'243e57','586878',.069)
    B.grid(.09,.13,1.45,15.82,2.53,17,2,'29465e','737b80',.077)
    for k in range(14):
        u=.09+(k-6.5)*1.176
        B.block(u,.619,5.38,.289,1.248,22.32,'e7e8e5',CLAD)
        B.block(u,.325,27.64,.317,.658,.481,'dfdfdc',CLAD)
        B.plate(u,1.248,25.18,.291,.055,'b4b4b1')
    for k in range(22):
        for s in [-1,1]:
            B.plate(9.546*s,.024,1.12+k*1.222,3.11,.021,'bababb')
    for j in range(5):
        B.pane(-9.65,.108,1.25+j*4.93,1.02,3.21,'354459',1,True)
        D.pane(.38,.125,1.17+j*5.,5.21,2.82,'304255',3,True)
        D.block(0,.367,1.+j*5.,7.59,.933,.206,'d2d3d0',CLAD)
    E=Face(m,-187.91,-158.21,b,pi/2)
    for i in range(7):E.pane((i-3)*2.59,.127,22.83,.85,4.24,'394e68',1,False)
    # Paired upper light slots and recessed lower gallery.
    for j in range(5):
        for k in range(3):
            for i in (0,1):C.pane(-7.75+k*3.63+i*1.14,.083,1.39+j*4.25,.764,2.53,'34435b',1,True)
        C.grid(5.47,.113,1.21+j*4.25,6.61,2.67,5,2,'30455c','aeb7be',.079)
        C.block(5.49,.34,1.04+j*4.25,6.95,.82,.175,'e2e2de',CLAD)
    for k in range(4):
        m.box(-220.45,-159.14+2.06*k,41.01,3.86,1.48,1.66,'a8b0af',m=METAL,cap='dadcd9')
    for k in range(6):m.box(-178.81+2.55*k,-166.14,38.18,1.62,2.77,.172,'cfd3d2',m=METAL)
    return unary_union([West,Core,East,Link])
