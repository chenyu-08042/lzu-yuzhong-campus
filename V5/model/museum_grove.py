"""Museum walk and tapered pine groves measured in DY-099746, 19–22 s.

The front is oblique in ENU. Use station and perpendicular distance from
the nearest straight road segment. The south continuation of the fork and
the footpath across the foreground are interpretations beyond the crop.
"""
from common import *

def at(s,t):
    return (-223.8621+s*.708765+t*.705445,-295.1846+s*.705445-t*.708765)

def st(x,y):
    return (x+223.8621)*.708765+(y+295.1846)*.705445,(x+223.8621)*.705445-(y+295.1846)*.708765

def extra():
    return [
        ('road','馆前岔道',6.88,[(-139.53,-372.03),(-136.1,-331.),(-135.4,-302.4),(-141.,-275.3),
                 (-144.1,-259.8),(-146.1,-249.9),(-147.7,-241.2),(-149.,-235.7),
                 (-150.7,-227.8),(-151.6,-223.25)]),
        ('walk','馆东横径',6.8,[(-146.73,-246.6),(-126.,-244.5),(-101.,-240.8),(-83.7,-240.6)]),
        ('walk','博物馆前步道',3.1,[at(21,-8.4),at(70,-9.1),at(114,-10.3)]),
        ('walk','博物馆入口',13.63,[at(51.,-9.21),at(53.8,-3.73)]),
        ('walk','博物馆南弧',1.98,[at(21,-8.4),at(15.9,-13.71),at(13.66,-21.7),
                   at(10.66,-30.12),at(10.84,-37.59),at(10.01,-44.0),at(7.45,-52.),at(-.81,-56.24)])]

def plant(m,put):
    # Replace the previous continuous avenue of broad leaves at this face.
    def retain(row):
        _,x,y,b,h,w,zone=row
        if x>=-113. or y<=-335.:return True
        s,t=st(x,y)
        if -148.4<x<-120.1 and -285.<y<-243.7 and h>4.1:return False
        if 11<s<129.8 and -18.9<t<15.3:return False
        if -241<x<-215. and -295<y<-253 and h>5:return False
        return True
    m.plants[:]=[row for row in m.plants if retain(row)]
    r=random.Random(74606);rand=r.uniform
    def pine(s,t,h):
        for d in [0,-.36,.36,-.67,.67,-1.02,1.02,-1.42,1.42]:
            x,y=at(s,t+d)
            p=Point(x,y)
            if m.road_mask.contains(p) or m.walk_mask.contains(p):continue
            if t>0 and x>-155 and y>-233.1:continue
            put('juniper' if h<4.3 else 'spruce',x,y,h,rand(1.35,1.87),'馆前双排松')
            return
    for s,h in zip([30,39,45,50,53.5,58.5,62.3,66.2,69.8,73.5,79.1,84,87.8,91.7],
                   [4.8,5.,4.3,3.3,5.5,3.8,3.1,5.2,5.,3.,4.7,6.2,3.2,5.8]):
        pine(s,8.7-1.5*(s-30.)/61.7,h)
    for s in (19.5,24.8,30.6,34,39):
        pine(s,-5.88,rand(5.8,7.))
    for s in (70.2,75,79.3,83.9,88.2,92,96.3,100,103.8,108.2,112.1,115.9,119.7,123.8):
        pine(s,-6.38-.9*(s-70.2)/53.6,rand(4.5,6.6))
    for s,h in zip([69.4,78.2,85.3,92.2,100.1,107.6,112.7],[6,6.5,5.8,7.7,4.3,5.2,6.9]):
        pine(s,-12.1-2.25*(s-69.4)/43.3,h)
    for s,t in [(8.9,-14.12),(10.5,-19.),(9.29,-25.),(7.22,-29.),
                (5.44,-35.),(4.89,-40.),(2.7,-45.),(29.4,-15.4),(34.9,-14.5),
                (128.63,-6.88),(125.43,-11.2),(122.,-15.2)]:
        pine(s,t,rand(6.35,9.28))
    # The irregular foreground has a group of young deciduous trees,
    # then low, clipped shrubs by the wider east-west flagstones.
    for k in range(18):
        x,y=at(rand(25.,65.),rand(14.32,41.7))
        if x>-148. or not -305<y<-228:continue
        if not m.road_mask.contains(Point(x,y)) and not m.walk_mask.contains(Point(x,y)):
            put('blossom' if k%2 else 'locust',x,y,rand(3.5,5.98),rand(.96,1.27),'馆前幼树')
    for k in range(43):
        x,y=rand(-138.,-97.),rand(-281,-252.)
        if not m.road_mask.contains(Point(x,y)) and not m.walk_mask.contains(Point(x,y)):
            put('juniper' if k%2 else 'box',x,y,rand(.85,2.61),rand(1.36,1.75),'馆东灌丛')
    # A second line of young trees and a bend with white lane markings
    # are clear in the southeast telephoto view.
    from streets import smooth,pave,at as along
    a=LineString(smooth(extra()[0][3],2.))
    for d in np.arange(28.,a.length-18.,5.41):
        p=LineString([a.interpolate(float(d)),a.interpolate(float(d)+2.56)])
        pave(m,p.buffer(.066,cap_style=2),.023,'dedacc',ROAD)
    for k,s0 in enumerate(np.arange(a.length-21.,a.length-86.,-5.6)):
        x,y,angle=along(a,s0,5.74)
        p=Point(x,y)
        if not m.road_mask.contains(p) and not m.walk_mask.contains(p):
            put('locust',x,y,rand(3.47,5.38),rand(.61,.89),'馆前幼树')
        if k%3==1:
            x,y,angle=along(a,s0-2.82,3.85)
            if m.walk_mask.contains(Point(x,y)):
                Y=Face(m,x,y,z(x,y),angle)
                Y.beam((0.,0.,-.12),(0.,0.,5.48),.058,'a2a39d',7)
                Y.beam((0.,0.,5.47),(0.,.41,6.22),.049,'c6c9c7',7)
                Y.beam((0.,.41,6.22),(0.,1.71,6.81),.052,'c6c9c7',7)
                Y.block(0.,1.8,6.707,.273,.73,.113,'8b9a98',METAL)
                Y.block(0.,1.8,6.679,.221,.69,.042,'dce9e9',LIGHT)
    for s1 in (a.length-56.2,):
        x,y,_=along(a,s1,5.15)
        F=Face(m,x,y,z(x,y),.27)
        F.beam((0,0,-.15),(0,0,2.41),.038,'898c8e',6)
        F.block(0.,0.,1.74,.78,.109,1.081,'e6e3db',METAL)
        F.block(-.154,.068,2.11,.087,.018,.573,'254354',METAL)
        for h in (2.37,2.65):F.block(.009,.068,h,.297,.018,.071,'254354',METAL)
        F.block(.175,.068,2.371,.083,.019,.317,'254354',METAL)
        for j in range(4):F.block((j-1.5)*.131,.069,1.87,.076,.019,.076,'403e3a',METAL)
    # Slim blue-and-white parking sign on the outer edge of the walk.
    x,y=at(38.11,-7.016)
    b=float(z(x,y))
    F=Face(m,x,y,b,.783)
    m.col(x,y,b-.26,.038,2.96,'8a918f',7,m=METAL)
    F.block(0,0.,2.06,.645,.085,.834,'ede9dc',METAL)
    F.plate(0,.045,2.091,.589,.756,'325582',METAL)
    # Extruded P pictogram without relying on a host font.
    F.block(-.119,.063,2.192,.075,.027,.493,'e7e9dc',METAL)
    for a in np.linspace(-pi*.5,pi*.5,13)[:-1]:
        c=a+pi/12
        F.beam((.028+.126*cos(a),.063,2.547+.127*sin(a)),
               (.028+.126*cos(c),.063,2.547+.127*sin(c)),.036,'efeee7',6,METAL)
    for v in (2.42,2.674):F.block(-.043,.063,v-.033,.143,.021,.066,'e7e9dc',METAL)
