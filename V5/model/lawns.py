"""Clock-house lawns from opposite sides of the same building.

099746:00 & 173139:17 show the open *west* lawn crossed by only the bent
north/south walk. The oblique and axial views in 768079 show a much denser
eastern planting with broad green crown groups, a red-leaved outside row,
silvery conifers and an irregular yellow deciduous drift on the north.
Individual positions, species and some side beds are inferred.
"""
from common import *

def eastern_axis(x):
    return -109.45+.01877*(x-419.)

def rebuild(m,put):
    def retain(row):
        t,x,y,b,h,w,zone=row
        # Clear a continuous crossing from the south sidewalk of Shuzhi Ave
        # opposite the Helan stairs. V4 had a solid row of 1.2 m shrubs.
        if 338.8<x<350.1 and -17.7<y<-13.:return False
        if -37.8<x<-28.74 and -68.<y<-59.5:return False
        if 542.5<x<561.5 and -204.<y<-169.:return False
        if 604.<x<613. and -173.<y<-166. or 615.6<x<627. and -159.<y<-149.:return False
        if 447.<x<477. and -432.<y<-371.:return False
        if 423.4<x<471.3 and 91.7<y<108.:return False
        if 425.3<x<565.8 and abs(y-eastern_axis(x))<35.65:return False
        if 106.<x<277. and -161.4<y<-62.:return False
        return True
    m.plants[:]=[row for row in m.plants if retain(row)]
    # Relocate a handful of scattered V4 street trees growing on the new
    # dining-hall doorlines. Keep species and resample each new root.
    for row in m.plants:
        t,x,y,b,h,w,zone=row
        if str(zone)=='40' and 95.4<x<114.7 and -62.<y<-57.:
            row[4]=min(h,4.62+.72*sin(x))
        if str(zone)=='40' and -16<x<4 and 272.2<y<277.:
            row[4]=min(h,6.22+.9*cos(x))
        if str(zone)=='40' and -62.25<x<20.5 and -65.<y<-60.:
            row[0]='willow';row[4]=min(h,12.18+1.13*cos(.38*x))
            row[5]=.982;row[6]='贺兰堂垂柳'
        if str(zone)=='40' and -70.3<x<-51.1 and -53.<y<-41.:
            row[0]='spruce';row[4]=min(h,9.08+1.16*cos(.49*x))
            row[5]=1.19;row[6]='贺兰堂侧松'
        if str(zone)=='45' and abs(x-494.97)+abs(y+449.64)<.41:
            row[4]=min(h,6.33)
        if str(zone)=='45' and h>3.:
            for u,v,a,c in [(-283.1,-12.7,-294.7,-17.13),(-167.1,138.,-178.2,138.8),
                        (-95.5,135.,-83.2,139.3),(-3.8,277.8,14.6,280.62),(-5.2,293.5,-19.36,292.48)]:
                if abs(x-u)+abs(y-v)<.44:
                    row[1:4]=[a,c,m.ground_z(a,c)-.094]
        if str(zone)=='40' and 200.<x<237 and -360.<y<-354.:
            row[4]=4.741+.862*sin(x)
        if str(zone) in ('40','45') and 415.<x<459. and -372.8<y<-350.:
            row[4]=min(h,5.05+.63*sin(x*.19))
        elif str(zone)=='40' and 389.<x<440. and -350.<y<-298.:
            row[4]=min(h,7.92+1.03*cos(x*.29))
        if 449.<x<477 and -376.<y<-372 and h>4.:
            row[4]=min(h,5.71)

    r=random.Random(9176)
    rand=r.uniform
    def plant(t,x,y,h,size,zone):
        p=Point(x,y)
        if not (m.walk_mask.contains(p) or m.road_mask.contains(p) or m.protected.contains(p)):
            put(t,x,y,h,size,zone)
    def group(x,y,rx,ry,h,count,t,zone):
        for k in range(count):
            a=2*pi*k/count+rand(-.27,.27)
            d=rand(.27,1.)
            sz=h*rand(.66,1.34)
            plant(t,x+rx*d*cos(a),y+ry*d*sin(a),sz,rand(1.27,2.69),zone)

    # Low street trees in 173139 12.533 s leave most of the wall and
    # the round residence plaque visible above the crowns.
    for i in range(9):
        x=464.41+rand(-.21,.26)
        y=-376.83-i*6.42
        plant('juniper' if i>=4 else 'ginkgo',x,y,rand(4.33,5.78),1.16 if i>=4 else .81,'彩绘墙西')
    # Distinct offsets on either side retain the curved, tapered gaps in the
    # footage. Reference section values are metres out from the sightline.
    xx=[426.,436,447,462,476,487,500,516,528,543,556,566]
    north=[7.,7.4,11.5,13.3,15.5,14.1,12.6,15.3,16.8,16.4,13.1,10.7]
    south=[6.,8.6,8.8,13.6,12.1,13.8,15.3,13.4,13.8,12.7,11.6,8.2]
    for s,edge in ((1,north),(-1,south)):
        def at(x,dist):return eastern_axis(x)+s*dist
        def limit(x):return float(np.interp(x,xx,edge))
        for i,x in enumerate(np.arange(428.4,564.5,5.46)):
            xv=x+rand(-.47,.47)
            plant('maple',xv,at(xv,34.84+rand(-.72,.83)),rand(8.15,11.58),rand(.84,1.12),'东草坪红叶')
            plant('locust',xv,at(xv,25.93+rand(-.61,.49)),rand(9.32,13.91),rand(.89,1.2),'东草坪林冠')
            if s>0 and 448<x<552:
                q=xv+rand(1.18,2.87)
                plant('ginkgo',q,at(q,min(limit(q)+6.3,22.3)+rand(-.89,.93)),
                      rand(8.55,12.63),rand(.95,1.46),'东草坪银杏')
            elif i%3 and 432<x<556:
                q=x+2.22
                plant('locust',q,at(q,limit(q)+6.7),rand(8.24,12.06),rand(.95,1.2),'东草坪林冠')
        for i,x0 in enumerate(np.arange(428.,564.21,1.53)):
            x=x0+rand(-.49,.47)
            # Rounded islands of low shrubs, with breaks where lawn enters shade.
            if abs(sin(x*.092+s))>.37:
                h=rand(.48,1.26)
                y=at(x,limit(x)+rand(.08,1.37))
                plant('box' if cos(.16*x+s)>.07 else 'barberry',x,y,h,rand(1.88,3.58),'东草坪地被')
            if i%8==1:
                y=at(x,limit(x)+rand(1.3,2.82))
                group(x,y,3.15,1.85,rand(.92,1.79),7,'barberry' if i%5==0 else 'box','东草坪地被')
            y=at(x,27.83+rand(-.24,.19))
            if i%11!=3:plant('box',x,y,.83,2.34,'东草坪地被')
        for x0 in ([429,447,476,495,518,542,559] if s>0 else [431,444,461,482,500,533,552]):
            for j in range(3 if x0 in (447,495,461,533) else 2):
                x=x0+j*2.91+rand(-.5,.5)
                y=at(x,limit(x)+rand(1.89,4.17))
                plant('spruce',x,y,rand(7.5,11.62),rand(1.17,1.5),'东草坪银杉')
        for x0 in ([432,439,443,504,551] if s>0 else [428,433,446,470,492,519,540,559]):
            plant('blossom',x0,at(x0,limit(x0)+2.58),rand(4.16,6.77),rand(.86,1.14),'东草坪小乔木')

    # The north band on the west lawn reads as two very different rows:
    # separated upright cones near Tianshan, then a taller, almost continuous
    # screen. The south side by Anting Avenue is conspicuously more open.
    for x in np.arange(106.8,277.,4.04):
        if 147.<x<159.:continue
        y=-84.6+.024*(x-163.)+rand(-.43,.49)
        plant('spruce',x+rand(-.41,.35),y,rand(7.79,10.26),rand(.94,1.21),'西草坪松带')
        if int(x)%3==0:group(x,y-1.36,2.83,1.7,1.41,4,'box','西草坪矮篱')
    for j,x in enumerate(np.arange(109.13,277.,6.67)):
        if abs(x-150)<5.17 or abs(x-169.5)<7.21:continue
        for k,y in enumerate([-66.6,-74.7]):
            if j%4==1 and k==0:continue
            plant('juniper',x+rand(-.59,.82)+k*2.14,y+.034*(x-157),
                  rand(3.18,5.96),rand(1.4,1.85),'西草坪锥柏')
    for x,y,h in [(228,-103,7.1),(233,-105,7.45),(242,-104,7.77),(245,-109,6.7),
                  (189,-149,4.4),(193,-150,5.6),(269,-127,4.79),(265,-130,5.86)]:
        plant('spruce' if h>6 else 'juniper',x,y,h,1.53,'西草坪松丛')
    for x,y,h in [(121,-96,2.38),(138,-106,1.6),(175,-98,1.75),(181,-108,1.58),
                  (191,-98,2.25),(215,-107,1.57),(221,-91,1.9),(227,-115,1.55),(236,-127,1.33),
                  (244,-94,1.6),(260,-128,1.9),(256,-111,1.36),(265,-96,1.59),(272,-134,2.1),
                  (241,-145,1.13),(261,-144,1.38),(125,-149,.94),(134,-133,1.01)]:
        group(x,y,rand(1.7,2.7),rand(1.5,2.4),h,3 if h<1.57 else 4,
              'barberry' if h<1.47 else 'box','西草坪矮篱')
    for x,y in [(129,-110),(166,-99),(173,-103),(184,-96),(216,-99),
                (222,-115),(252,-113),(258,-99),(268,-105),(266,-146)]:
        plant('blossom',x,y,rand(3.77,5.6),rand(.92,1.31),'西草坪小乔木')
    import arrival_garden
    arrival_garden.garden(m,plant,group,rand)

    # Rows of Lombardy poplars and weeping willows, aligned with the
    # west edge of the east athletics district in 768079 at 4–7 s.
    for j in range(39):
        x=326.19+5.11*j
        y=78.61+rand(-.67,.86)
        if abs(x-411.)>4.1:
            plant('poplar',x,y,rand(20.72,24.86),rand(.76,1.038),'东操西杨林')
            if j%3:group(x,y+1.33,2.51,.96,.88,3,'box','杨林下缘')
    for j in range(9):
        x=428.31+6.64*j
        if j in (1,5):continue
        plant('willow',x,109.78+rand(-.89,.74),rand(9.61,15.77),rand(1.17,1.42),'东操西垂柳')
    for j in range(16):
        x=417.5+j*6.57
        plant('locust',x,140.+rand(-1.5,2.1),rand(8.38,13.6),rand(.91,1.25),'教工区槐林')
        if j<12:
            plant('locust',x-1.46,7.+rand(-.51,.58),rand(7.76,11.88),rand(1.,1.21),'教工区槐林')
        if j<8:
            for y in [-48.23,-38.78,-23.71]:
                plant('locust',x-2.89,y+rand(-.54,.57),rand(9.5,14.28),rand(.96,1.34),'教工区槐林')
    for j in range(10):
        x=312+j*8.42
        plant('ginkgo' if j%2 else 'locust',x,48.+rand(-1.04,1.17),rand(8.62,12.13),1.13,'学术交流林荫')
        if not 328<x<355:plant('maple',x,-14.57,rand(4.87,6.72),1.02,'学术交流门庭')
    for j in range(7):
        plant('poplar',409.+rand(-.7,.7),35.21+j*4.06,rand(11.73,17.32),1.05,'学术交流林荫')
    for x,y in [(214,-319.11),(224.2,-333.48),(228.1,-340.25),(205.7,-336.92),(209.43,-321.06)]:
        group(x,y,4.1,2.3,1.34,7,'barberry' if x>210 else 'box','南操北缘')
    # Diagonal alley visible north of the south track. Pause the first
    # row at the junctions of both concrete walks and keep the grass open.
    for x,y in [(204,-350),(210,-344),(215,-338),(219,-334),(222,-330),(225,-327),(228,-323),
                (197,-344),(201,-339),(203,-336.83),(211,-326),(216,-321),(222,-316),(208,-329),
                (193.5,-348.1),(189.34,-353.2)]:
        plant('poplar',x,y,rand(10.68,15.27),rand(.643,.807),'南操北缘杨树林')
    for x,y in [(215,-346),(222,-343),(230,-333),(232,-327),(238,-322)]:
        plant('maple',x,y,rand(6.87,9.67),rand(.71,.914),'南操北缘红叶')
