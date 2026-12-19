"""闻韶楼西山墙。用户视频 173139 第 11–12 秒，099746 第 7、15 秒交叉定位。

The two compositions below use a drawing grid in each wall plane. Separate
coloured meshes give the silhouettes a slight relief. The real work appears
painted. Setback, height and the smaller motifs are interpretive. Figures
and the two legible lines of the inscription are vector studies.
"""
from common import *
from east_gate_letters import relief, _CAPS

NAVY, BLUE, SKY, TEAL = '164c87', '1179e4', '28b3ec', '1bc4b6'
PINE, LEAF_GREEN, LIME = '16585c', '2ba363', '7ace59'
GOLD, AMBER, RED, SNOW = 'ffcf4a', 'f39945', 'd72c50', 'fbfdf7'
INK, SKIN = '282742', 'f5c6b2'


def _arc(a,b,c,d):
    u = np.linspace(0.,1.,11)[:,None]
    return (np.hstack(((1-u)**3,3*u*(1-u)**2,3*u*u*(1-u),u**3)) @ [a,b,c,d])


class Panel:
    """Draw in horizontal grid units and percent height above the plinth."""
    def __init__(self,F,u,width,z0,height,depth,size,slots=()):
        self.F,self.d = F,depth
        self.xyz = lambda x,h,r:F.xyz(u+width*x/size,depth+r,z0+height*h/100)
        self.area = rect(0,0,size,100)
        if slots:
            self.area = self.area.difference(unary_union(slots))
            relief(F.m,self.area,self.xyz,-.171,0,'eceeed','b4b8bf',CLAD,CLAD)
            for slot in slots:
                l,k,r,h = slot.bounds
                x,w = u+width*(l+r)/size*.5,width*(r-l)/size
                F.grid(x,depth-.155,z0+height*k/100,w,height*(h-k)/100,
                       1,6,'213448','414653',.066)
        self.layers = {}

    def fill(self,level,c,p):
        if not hasattr(p,'geom_type'): p = Polygon(p)
        self.layers.setdefault(level,[]).append((c,p if p.is_valid else p.buffer(0)))

    def dot(self,level,c,x,y,r,s=None,n=12):
        self.fill(level,c,ring(x,y,r,s if s is not None else r,n))

    def band(self,level,c,*path):
        # The third coordinate is the variable half width of a Bezier ribbon.
        line = np.vstack([_arc(*path[i:i+4])[:-1] for i in range(0,len(path)-2,3)] + [[path[-1]]])
        t = np.gradient(line[:,:2],axis=0)
        shift = t[:,[1,0]] * [-1.,1.] * line[:,2:] / np.maximum(np.linalg.norm(t,axis=1)[:,None],1e-6)
        self.fill(level,c,np.vstack((line[:,:2]+shift,(line[:,:2]-shift)[::-1])))

    def finish(self):
        # Trim adjoining pigments in each layer, including the six recessed
        # openings. No blue or red triangles run across the glazing.
        for h,items in self.layers.items():
            covered = Polygon()
            for c,shape in reversed(items):
                p = shape.intersection(self.area).difference(covered)
                if p.is_empty: continue
                relief(self.F.m,p,self.xyz,-.003,.009+.006*h,c,tone(c,.8),TYPE,TYPE)
                covered = covered.union(p)


def _clouds(g,clouds,stars,notes):
    for x,y,r in clouds:
        g.band(1,BLUE,(x-r,y,0),(x,y+r,.9),(x,y+.5,1.25),(x+r,y,0))
    for x,y,r in stars:
        g.fill(1,AMBER,[(x+cos(i*pi/4)*r*(1 if i%2==0 else .31),
                         y+sin(i*pi/4)*r*(1 if i%2==0 else .31)) for i in range(8)])
    for x,y,c in notes:
        for i in range(2):
            a,b=x+4*i,y+1.2*i
            g.dot(2,c,a,b,1.28,.86)
            g.fill(2,c,rect(a+.7,b,a+1.23,b+3.66))
        g.fill(2,c,[(x+.7,y+3.3),(x+.7,y+4.3),(x+5.25,y+5.5),(x+5.25,y+4.5)])


def _hills(g,w,profiles):
    for level,(c,peaks) in enumerate(profiles):
        p = [(0,0)]
        dx = w/len(peaks)
        for i,y in enumerate(peaks):
            a,b = i*dx,(i+1)*dx
            p.extend(_arc((a,.80*min(y,peaks[i-1])),(a+.29*dx,1.12*y),
                          (b-.37*dx,1.06*y),(b,.80*min(y,peaks[(i+1)%len(peaks)])))[:-1])
        g.fill(1+level,c,p+[(w,.8*min(peaks[0],peaks[-1])),(w,0)])


def _title(g):
    # Condensed strokes, drawn in the same local grid as the island lettering.
    glyphs = {**_CAPS,
        'P':_CAPS['R'][:1], 'X':[[(0,0),(6,10)],[(0,10),(6,0)]],
        'C':[[(6,8),(5,9.6),(3,10),(1,9.4),(0,7),(0,3),(1,.7),(3,0),(5,.6),(6,2)]],
        'M':[[(0,0),(0,10),(3,4.7),(6,10),(6,0)]],
        'B':[[(0,0),(0,10),(4,10),(6,8.7),(6,6.4),(4,5),(0,5)],
             [(4,5),(6,3.7),(6,1.3),(4,0),(0,0)]],
        'W':[[(0,10),(1.55,0),(3,6),(4.45,0),(6,10)]],
        'D':[[(0,0),(0,10),(3,10),(5,9),(6,7),(6,3),(5,1),(3,0),(0,0)]]}
    for y,line in [(80.5,'PURSUE EXCELLENCE'),(75.1,'EMBRACE THE WORLD')]:
        for i,ch in enumerate(line):
            if ch==' ':continue
            shape=unary_union([LineString(p).buffer(.77,quad_segs=1,cap_style=2,
                                join_style=2,mitre_limit=1.4) for p in glyphs[ch]])
            g.fill(3,'222438',affinity.translate(affinity.scale(shape,.305,.365,
                                       origin=(0,0)),27.6+i*2.97,y))


def _figures(g):
    # Two riders, a board and kite. All measurements belong to the artwork.
    g.band(8,SNOW,(102,53,0),(119,73,.3),(153,49,.25),(157,46,0))
    g.fill(9,INK,[(128,42),(152,41.4),(151,39.8),(130,40.3)])
    for x in [132,147]:
        g.dot(10,INK,x,39.8,2.,1.2)
        g.dot(11,GOLD,x,39.8,.9,.53)
    g.band(8,'ac3048',(140,57,3.5),(142,51,5),(144,48,4.3),(153,43,3.5))
    g.band(9,RED,(145,59,2),(144,54,6.3),(123,64,5.8),(133,46,3.))
    g.fill(10,SNOW,[(132,47),(135,47.5),(136,44),(133,44)])
    g.fill(11,TEAL,[(133,45),(137,44.7),(138,42.4),(129,42.4),(129,43)])
    g.fill(10,SNOW,[(151,43),(154,45),(156,43),(154,40)])
    g.fill(11,TEAL,[(155,43),(157,42),(155,38),(152,37)])
    g.fill(12,SNOW,[(156.5,42.2),(157.2,42),(155,37.6),(152.2,36.8),(152,37.4),(154.5,38)])
    g.band(12,SNOW,(131,42.4,.26),(134,42.2,.26),(137,42.2,.26),(138,42.4,.26))
    g.band(9,SKIN,(127,60,.51),(130,61,.93),(132,60,1.1),(136,61,.8))
    g.band(9,SKIN,(143,62,1.1),(147,60,1.3),(152,60,1.2),(154,62,.63))
    g.fill(10,TEAL,[(131,61),(135,66.1),(140,66.8),(147,62.2),(145,61.5),
                    (147,60.1),(140,58.2),(133,60)])
    g.dot(9,SKIN,135.4,67,3.15,2.65)
    g.band(10,INK,(133,69.3,.5),(138,71,1.8),(146,60,3.7),(152,68,.15))
    g.band(9,INK,(138,67,.3),(140,62,1.7),(148,71,3.2),(151,67,1.8))
    g.band(11,AMBER,(131,68,.28),(134,71,1.5),(141,71,2),(141,67,.12))
    g.band(9,SKIN,(172,84,.5),(173,81,1.4),(173,78,1.4),(175,74,1.4))
    g.band(9,NAVY,(178,58,2),(180,51.4,4.6),(183,51.4,3.2),(188,57,2.2))
    g.fill(10,SNOW,[(186,57),(188,58.5),(192,55),(191,53.6)])
    g.fill(11,RED,[(186,57.5),(187.5,58.4),(191,56),(191,54.5)])
    g.band(10,BLUE,(181,59,3.4),(173,53,5),(155,75,6.7),(170,49,3.5))
    g.fill(11,SNOW,[(169,51),(172,50),(175,47),(169,41),(167,41),(168,45),(170,48)])
    g.fill(12,RED,[(170,48.6),(174,47),(168,42),(169,45)])
    for y in [46,46.9,47.8]:
        g.fill(13,SNOW,[(169,y),(170.8,y-.4),(171,y),(169.4,y+.4)])
    g.band(10,GOLD,(174,76,1.5),(177,67,3.7),(176,64,3.7),(178,62,5))
    g.band(10,GOLD,(178,73,2.3),(181,73,2.8),(184,71,2.4),(187,69,2.6))
    g.band(11,SKIN,(187,69,1.4),(188,68,1.3),(190,65,1.4),(192,64,.56))
    g.band(11,NAVY,(177,73,.62),(176,68,.88),(181,64,.9),(183,61,.4))
    g.dot(11,SKIN,179,76,2.95,2.75)
    g.band(12,INK,(175,78,.2),(178,81,2),(184,77,2.9),(180,73,.5))
    g.dot(12,INK,177.3,78.1,1.45,1.3)


def _campus(g):
    _clouds(g,[(111,69,3.5),(148,79,3.8),(157,50,5.)],
            [(42,79,2.8),(63,68,2.7),(37,42,2.6),(44,53,2.4),(95,42,2.4),
             (137,66,2.),(148,68,2.3),(153,66,2.1)],[(18,54,TEAL),(142,44,NAVY)])
    for x,y,c in [(52,75,RED),(68,76,BLUE),(71,60,RED),(35,56,RED),(58,44,TEAL)]:
        g.dot(1,c,x,y,1.6,1.05)
    for x,y in _arc((112,69),(128,66),(123,72),(134,75)):
        g.dot(1,BLUE,x,y,.33)
    g.fill(2,BLUE,[(126,76),(137,80),(134,74),(131,75),(129,74),(130,75)])
    g.fill(3,SKY,[(126,76),(137,80),(130,75)])
    for x,y in [(24,37),(84,60)]:
        for i in range(6):
            for j in range(i%2,4,2):
                g.fill(1,BLUE,rect(x+i,y+j+.26*i,x+i+.84,y+j+.26*i+.75))
    g.band(3,GOLD,(0,82,.25),(17,81,3),(22,87,5),(40,73,0))
    g.band(2,TEAL,(0,70,0),(23,62,2.3),(40,81,1.2),(55,67,.6),
           (63,60,.7),(62,57,.7),(69,53,0))
    g.band(3,BLUE,(0,76,3.2),(15,72,4.7),(30,79,4.),(45,66,.05))
    g.band(3,RED,(0,65,3.3),(12,61,2.4),(24,70,1.9),(43,64,0))
    for c,h,k in [(BLUE,69,53),(AMBER,62,50),(RED,55,48),(BLUE,53,44)]:
        g.band(3,c,(47+(69-h)*1.25,h,.15),(59+(69-h)*.7,h-4,1.7),
               (60+(69-h)*.75,k-8,1.35),(83+(69-h)*.32,k,.04))
    g.band(3,RED,(79,48,.1),(88,49,.5),(93,54,1.1),(103,50,.05))

    _hills(g,180,[(BLUE,[37,29,31,29,35,43,37,29,25,13,11]),
                   (TEAL,[31,25,19,21,31,35,27,20,19,14,9]),
                   (GOLD,[16,23,21,16,25,19,11,14,10,9,6]),
                   (NAVY,[13,17,19,13,16,12,8,7,12,9,13])])
    for i in range(13):
        x = 2.2+5.3*i
        g.dot(5,(SKY,TEAL,BLUE,GOLD,LIME,NAVY)[i%6],x,7+i%4*2.7,6.8,9.+i%5)
    g.dot(5,LIME,109,7,55,12,28)
    g.dot(6,LEAF_GREEN,113,3,54,11,28)
    g.band(7,SNOW,(81,-4,6),(119,3,4),(88,13,1),(117,17,.6))
    g.band(7,SKY,(135,-4,12),(142,7,6),(169,7,3),(148,16,.7))
    g.band(8,NAVY,(140,-4,6),(149,5,4),(167,6,2),(153,14,.3))
    for x in [0,28,38,52,147,163]:
        g.dot(7,TEAL,x,1,9,6)
        g.dot(8,AMBER,x+6,0,5,4)
    for x in [6,10,17,21,27]:
        g.band(8,PINE,(16,0,.5),(16,6,2.9),(x,10,2.4),(x,12+(x%6),.05))

    # White university building with red end roofs and a clock turret.
    g.fill(6,SNOW,rect(76,17,157,25))
    g.fill(7,RED,[(74,25),(79,29),(154,29),(159,25)])
    g.fill(7,SNOW,rect(89,17,144,28))
    g.fill(8,RED,[(88,28),(94,30),(140,30),(145,28)])
    g.fill(8,SNOW,rect(113.5,30,119.5,40))
    g.fill(8,SNOW,rect(114.8,39,118.2,43))
    g.fill(8,SNOW,[(114.8,43),(116.5,48),(118.2,43)])
    g.fill(9,NAVY,[(103,29),(116.5,33.7),(130,29)])
    g.fill(9,NAVY,rect(116,40.8,117,42.1))
    g.dot(9,BLUE,116.5,38.1,1.7,1.)
    g.dot(10,SNOW,116.5,38.1,1.32,.78)
    for x in [114.7,116.3,117.9]:
        g.fill(9,SKY,rect(x,34,x+.38,36.7))
    for i in range(22):
        x = 78+i*3.6
        for j in range(3 if 89<x<144 else 2):
            g.fill(8,NAVY,rect(x,18+3.45*j,x+1.45,20.25+3.45*j))
    g.fill(9,NAVY,rect(109,17,124,22))
    g.fill(10,SNOW,rect(107,21,126,22))
    for x in (109,112,121,124): g.fill(10,SNOW,rect(x,17,x+1.3,21.8))
    # Walker in blue in front of the clock tower.
    for x in (123,129):
        g.band(11,'d8b09e',(126,13,1.6),(126,8,1.6),(x,7,1.1),(x,4,.75))
        g.dot(12,NAVY,x+.65,4,1.6,.5)
    g.dot(11,NAVY,123,16,2.7,3.3)
    g.fill(12,BLUE,[(123,13),(125,20),(127,20),(130,13)])
    g.band(12,BLUE,(126,19,.6),(128,18,1.1),(130,17,.8),(132,20,.55))
    g.dot(12,SKIN,126.8,21,1.65,1.36)
    g.band(13,INK,(128,21.7,.4),(125,23.5,1.2),(124,21,1.3),(122,20.3,.1))


def _river(g):
    _clouds(g,[(27,69,4),(64,63,4),(84,91,5),(99,65,7),(122,77,5),(154,80,5)],
            [(14,86,3),(21,89,2),(40,88,2),(125,66,1.6),(171,85,2)],
            [(12,69,TEAL),(128,58,TEAL),(157,69,BLUE)])
    _hills(g,200,[(SKY,[25,42,49,36,39,46,43,36,39,33,39,48]),
                   (TEAL,[16,29,41,31,43,35,36,23,29,37,21,32,35,36]),
                   (BLUE,[20,16,28,34,31,26,28,24,39,22,17,25,32,28]),
                   (GOLD,[27,23,19,17,22,23,31,38,23,19,27,21]),
                   (NAVY,[6,14,19,18,23,27,21,19,23,26,19,28])])
    for x,y,c in [(18,31,TEAL),(26,32,GOLD),(35,43,TEAL),(42,38,GOLD),(67,44,BLUE),
                  (70,35,AMBER),(79,39,TEAL),(8,20,AMBER),(15,23,AMBER),(86,28,SKY)]:
        g.dot(4,c,x,y,5.2,8.6)
    g.fill(5,RED,[(33,50),(38,52),(69,52),(73,50)])
    for x in (38,49,58,67): g.fill(5,SNOW,rect(x,46,x+1.8,50))
    for c,x,y,r in [(TEAL,0,4,40),(PINE,16,1,37),(BLUE,58,1,51),(SKY,89,1,33),
                    (TEAL,121,1,38),(BLUE,178,1,58),(RED,196,0,29)]:
        g.dot(6,c,x,y,r,19,18)
    for x,r,c in [(25,8,TEAL),(76,5,SNOW),(132,10,NAVY),(125,7,SNOW),(122,3,GOLD)]:
        g.band(7,c,(x,-3,r),(x+9,13,r*.85),(x-32,10,r*.27),(x+5,25,.15))
    # Truss bridge and the two banks of the river.
    for x in range(31,100,23):
        g.band(8,SNOW,(x,22,.3),(x,31,.42),(x+22,31,.42),(x+22,22,.3))
        for i in range(1,8):
            g.fill(8,SNOW,rect(x+i*2.7,21,x+i*2.7+.4,22+6.2*sin(i*pi/8)))
    g.fill(9,NAVY,rect(30,21,100,22.25))
    g.fill(9,SNOW,rect(140,17,193,18))
    for x in (140,153,166,179):
        g.band(9,SNOW,(x,13,.62),(x,18,.62),(x+13,18,.62),(x+13,13,.62))
    g.band(7,SNOW,(169,21,0),(173,26,13),(182,62,15),(202,31,4))
    for x,col,h,n,w in [(117,GOLD,20,3,21),(134,GOLD,22,2,7),
                        (166,AMBER,17,3,7),(183,RED,20,7,16)]:
        g.fill(8,col,rect(x-w*.52,h,x+w*.52,h+8))
        for dx in [-.29,0,.29]:
            u=x+dx*w
            g.fill(9,NAVY,rect(u-w*.06,h,u+w*.06,h+3))
            g.dot(9,NAVY,u,h+3,w*.06,1.3)
        for k in range(n):
            d,y=.61*w*(1.-.53*k/n),h+7+k*3.3
            g.fill(8,col if col!=RED else 'efc1aa',rect(x-d*.62,y,x+d*.62,y+3.6))
            if col==RED:
                for t in (-.55,0,.55):
                    g.fill(9,RED,rect(x+d*t-.31,y,x+d*t+.31,y+3.3))
            g.fill(9,NAVY if col!=RED else RED,[(x-d,y+2.3),(x-d*.43,y+3.1),
                (x,y+4),(x+d*.43,y+3.1),(x+d,y+2.3),(x+d*.8,y+1.6),(x-d*.8,y+1.6)])
    for i,c in enumerate([RED,TEAL,BLUE,RED,SKY]):
        x=143+i*5
        g.band(6,c,(x,26,.3),(x+12,49,5),(x+4,92-i*7,6),(203,80-i*5.5,4))
    g.band(4,GOLD,(92,52,.05),(126,45,1),(125,75,2.7),(162,62,0))
    g.fill(7,RED,[(133,83),(141,86),(142,81),(138,75)])
    g.fill(8,GOLD,[(133,83),(139,82),(138,75)])
    g.fill(8,TEAL,[(139,82),(142,81),(138,75)])
    for c,y in [(RED,74),(TEAL,77)]:
        g.band(9,c,(138,75,.65),(142,73,1),(145,y-7,.6),(154,y-3,0))
    _title(g)
    _figures(g)


def add(m):
    m.group('23 · 闻韶楼')
    p = Polygon(fields[232146096][2]).buffer(0).difference(rect(496.,-370.,504.,-357.))
    b = z(*p.centroid.coords[0])+.44
    F = Face(m,478.2,-378.11,b,atan2(-51.74,.07))
    F.block(25.87,.096,-1.2,51.74,.294,17.62,'eceeed',CLAD)
    F.block(25.87,.093,16.42,51.82,.45,.15,'f1f2eb',CLAD)
    F.block(25.87,.136,-1.26,51.74,.336,2.32,'a39f94',CLAD)
    F.block(39.10,.65,-1.13,25.26,1.062,13.55,'c2c2bb',CLAD)
    F.block(39.10,.79,12.42,25.42,1.25,.14,'f3f0e7',CLAD)
    F.block(39.10,.79,-1.2,25.31,1.22,2.26,'aaa699',CLAD)
    g = Panel(F,.04,26.35,1.06,15.32,.243,180)
    _campus(g)
    g.finish()
    slots = [rect(x-1.85,.1,x+1.85,73.5) for x in (45,55,69,79,89,99)]
    g = Panel(F,26.47,25.26,1.06,11.36,1.35,200,slots)
    _river(g)
    g.finish()
    # Return glazing, small high vents and roof access above the low wing.
    A = Face(m,497.78,-378.09,b,atan2(-.02,-19.58))
    A.block(9.84,.07,-1.2,19.71,.29,17.62,'eceeed',CLAD)
    for h in (2.,5.74,9.48):
        A.grid(11.12,.224,h,16.27,2.47,11,2,'2c4158','434e5c',.075)
    for h in (5.84,7.47,9.18): F.plate(4.36,.256,h,.43,.38,'38444c',GLASS)
    for u in (38.9,39.47):
        F.beam((u,.41,12.5),(u,.41,17.18),.035,'797976')
    for h in np.arange(12.62,17.1,.31):
        F.beam((38.9,.41,h),(39.47,.41,h),.026,'828282')
    return [Polygon([F.xyz(x,d)[:2] for x,d in [(0,0),(0,.32),(26.4,.32),
                      (26.4,1.42),(51.74,1.42),(51.74,0)]]),
            Polygon([A.xyz(x,d)[:2] for x,d in [(0,0),(0,.38),(19.58,.38),(19.58,0)]])]
