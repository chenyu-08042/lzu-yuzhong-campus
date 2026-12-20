"""Vehicles along the library curb in winter street photographs 30–31.

The body profiles, colours and wheelbases are visual estimates. The caller
owns all bay positions, bearings and occupancy. Coordinates are metres from
the centre of a bay, with +x at the nose and +y on the driver's left.
"""
from math import cos, sin, pi
from common import z, colour, tone, write_block, METAL, GLASS

INK = '20292d'
RUBBER = '222629'
RIM = 'c3cacf'
RIM_DARK = '4d555a'
RED = 'b12631'


def _mix(a,b,t):
    return a+(b-a)*t


class _Car:
    """A closed lower shell, a sealed canopy, and four independent tyres."""

    def __init__(self,F,coat,key):
        self.F = F
        self.ev = key==13
        self.suv = key in (0,4,8,10,11)
        self.key = key
        self.coat = 'fff8e8' if self.ev else coat
        if self.ev:
            self.end,self.width,self.sill,self.roof = 1.513,.779,.852,1.591
            self.axles,self.track,self.radius,self.tyre = (-.971,.972),.646,.263,.156
            self.lower = (-1.462,1.093,.721)
            self.upper = (-1.363,.452,.661)
        elif self.suv:
            self.end,self.width,self.sill,self.roof = 2.289,.921,.986,1.702
            self.axles,self.track,self.radius,self.tyre = (-1.398,1.374),.786,.331,.208
            self.lower = (-2.094,1.249,.851)
            self.upper = (-1.661,.532,.724)
        else:
            self.end,self.width,self.sill,self.roof = 2.217,.896,.903,1.462
            self.axles,self.track,self.radius,self.tyre = (-1.346,1.364),.768,.307,.196
            self.lower = (-1.844,1.245,.824)
            self.upper = (-.972,.481,.694)
        self.vertices = []
        self.lookup = {}
        self.faces = []
        self.colors = []
        self.materials = []
        self.grade = [[self.ground(x,s*self.track) for s in (-1,1)]
                      for x in self.axles]

    def ground(self,x,y):
        return z(*self.F.xyz(x,-y)[:2])+.114-self.F.z

    def vertex(self,q):
        idx = self.lookup.get(q)
        if idx is not None:
            return idx
        x,y,h = q
        # A gentle pitch and roll interpolated from the four tyre contacts.
        a,b = self.axles
        u = .5+.5*y/self.track
        L,R = self.grade
        delta = _mix(_mix(*L,u),_mix(*R,u),(x-a)/(b-a))
        if h<.001:
            delta = self.ground(x,y)
        self.lookup[q] = i = len(self.vertices)
        self.vertices.append(self.F.xyz(x,-y,h+delta))
        return i

    def polygon(self,p,c,material=METAL,flip=False):
        ids = [self.vertex(q) for q in p]
        if flip:
            ids.reverse()
        for j in range(1,len(ids)-1):
            self.faces.append((ids[0],ids[j],ids[j+1]))
        self.colors.extend([colour(c)]*(len(ids)-2))
        self.materials.extend([material]*(len(ids)-2))

    def join(self,a,b,colors):
        for i,col in enumerate(colors):
            j = (i+1)%len(a)
            self.polygon([a[i],a[j],b[j],b[i]],col)

    def disc(self,ring,centre,c,flip=False):
        for i in range(len(ring)):
            self.polygon([centre,ring[i-1],ring[i]],c,flip=flip)

    def body(self):
        """Wheel wells cut into the actual side panels and inner undertray."""
        end,w,belt = self.end,self.width,self.sill
        coat = self.coat
        edge = INK if self.suv else tone(coat,.732)
        colors = [RUBBER,INK,edge,tone(coat,.974),tone(coat,1.036),coat,
                  coat,coat,tone(coat,1.036),tone(coat,.974),edge,INK,RUBBER,INK]
        radius = self.radius
        clearance = radius+.044
        # A silhouette with rounded plan corners and a gently folded bonnet.
        def section(x,low):
            d = end-abs(x)
            t = max(0.,1.-d/(.236 if self.ev else .313))
            u = w*(1.-.206*t*t)
            if x<0:
                deck = belt-(.019 if self.ev else .068)*t*t
            else:
                run = max(0.,(x-self.lower[1])/(end-self.lower[1]))
                deck = belt-(.101 if self.ev else .167)*(.426*run+.574*run**2)
            inner = min(u-.094,self.track-.5*self.tyre-.051)
            waist = max(low+.057,deck-.144)
            line = [(inner,.132+.053*t*t),(inner,low-.013),(u-.027,low),
                    (u+.004,low+.046),(u,waist),(u-.023,deck-.045),
                    (u-.101,deck)]
            return [(x,y,h) for y,h in line]+[(x,-y,h) for y,h in reversed(line)]

        anchors = [(-end,.206),(-end+.076,.181),(-end+.155,.175)]
        count = 8 if self.ev else 6
        for center in self.axles:
            anchors.append((center-clearance-.022,.172))
            for j in range(count+1):
                a = pi*j/count
                anchors.append((center-clearance*cos(a),radius+clearance*sin(a)))
            anchors.append((center+clearance+.022,.172))
        anchors.extend([(end-.155,.177),(end-.076,.183),(end,.206)])
        first = prev = section(*anchors[0])
        for x,h in anchors[1:]:
            curr = section(x,h)
            self.join(prev,curr,colors)
            prev = curr
        self.disc(first,(-end,0.,.451),coat,True)
        self.disc(prev,(end,0.,.451),coat)

    def roof_ring(self,bounds,z0):
        """Two bevels in plan at each pillar, shared by all horizontal bands."""
        a,b,w = bounds
        d = .111 if self.ev else .134
        side = [(a,-w+d),(a+.043,-w+.039),(a+d,-w),
                (b-d,-w),(b-.047,-w+.038),(b,-w+d)]
        return [(x,y,z0) for x,y in side]+[(x,-y,z0) for x,y in reversed(side)]

    def canopy(self):
        a,b,y0 = self.lower
        c,d,y1 = self.upper
        base = self.sill+.016
        top = self.roof-.104
        coat = self.coat
        rings = [self.roof_ring((a+.01,b-.012,y0-.011),self.sill-.093),
                 self.roof_ring(self.lower,base),self.roof_ring(self.upper,top),
                 self.roof_ring((c+.031,d-.031,y1-.034),self.roof-.038),
                 self.roof_ring((c+.111,d-.121,y1-.116),self.roof)]
        pillar = coat if self.ev else INK
        bands = [[coat]*12,
                 [coat,pillar,INK,INK,coat,INK,coat,INK,INK,pillar,coat,INK],
                 [coat if j not in (2,8) else INK for j in range(12)],
                 [tone(coat,1.025)]*12]
        for r,s,colors in zip(rings,rings[1:],bands):
            self.join(r,s,colors)
        self.polygon(rings[0],INK,flip=True)
        self.polygon(rings[-1],coat)
        # Black rubber seals are part of the closed canopy, behind the panes.
        glass = '24313b' if self.ev else ('31434b','2b3940','293940')[self.key%3]
        for sign in (-1.,1.):
            def face(x,t,offset=.006):
                return (x,sign*(_mix(y0,y1,t)+offset),_mix(base,top,t))
            def left(t):
                return _mix(a,c,t)+(.136 if self.ev else .153)
            def right(t):
                return _mix(b,d,t)-.153
            def divider(t):
                return -.582-.025*t if self.ev else -.198-.097*t
            def pane(l,r,col):
                points = [(l(.079)+.047,.079),(r(.079)-.046,.079),(r(.141),.141),
                          (r(.832),.832),(r(.932)-.079,.932),(l(.932)+.097,.932),
                          (l(.831),.831),(l(.164),.164)]
                self.polygon([face(x,t) for x,t in points],col,GLASS,flip=sign>0)
            pane(left,lambda t:divider(t)-.073,tone(glass,.81))
            pane(lambda t:divider(t)+.057,right,glass)
            if self.ev:
                self.polygon([face(divider(t)+v,t,.009) for t,v in
                             ((0.,-.047),(0.,.034),(1.,.034),(1.,-.047))],
                             coat,flip=sign>0)
            else:
                self.polygon([face(l(t),t,.011) for l,t in
                              ((left,.004),(right,.004),(right,.034),(left,.034))],
                             RIM,flip=sign>0)

            def glass_end(u,t,offset=.007):
                x = _mix(a,c,t) if sign<0 else _mix(b,d,t)
                return x+offset*sign,u*(_mix(y0,y1,t)-(.111 if self.ev else .134)),_mix(base,top,t)
            rim = [(-.884,.061),(.884,.061),(.968,.143),(.97,.838),
                   (.851,.936),(-.851,.936),(-.97,.838),(-.968,.143)]
            self.polygon([glass_end(u,t) for u,t in rim],glass,GLASS,flip=sign<0)
            if sign<0 and (self.suv or self.ev):
                self.polygon([glass_end(u,t,.015) for u,t in
                             ((-.349,.921),(.349,.921),(.314,.979),(-.314,.979))],
                             'ac2530',flip=True)
                self.polygon([glass_end(u,t,.016) for u,t in
                             ((-.412,.147),(.651,.109),(.654,.146),(-.412,.181))],
                             INK,flip=True)
            elif sign>0:
                for start in (-.861,-.087):
                    self.polygon([glass_end(start+u,t,.016) for u,t in
                                 ((.0,.154),(.708,.082),(.71,.119),(.0,.188))],INK)
        if self.ev:
            # Projecting lip protects the inset high stop lamp.
            left = [(c-.063,-y1+.128,self.roof-.103),
                    (c+.153,-y1+.128,self.roof-.103),
                    (c+.153,-y1+.128,self.roof-.014),
                    (c-.069,-y1+.128,self.roof-.043)]
            right = [(u,-v,w) for u,v,w in left]
            self.join(right,left,[INK,coat,coat,coat])
            self.polygon(left,coat)
            self.polygon(right,coat,flip=True)
        if self.suv:
            for sign in (-1.,1.):
                y = sign*(y1-.134)
                for t in (c+.213,d-.215):
                    self.box(t,y,self.roof+.014,.11,.061,.06,INK)
                self.box((c+d)*.5,y,self.roof+.046,d-c-.26,.053,.031,'9da6a8')

    def box(self,x,y,h,w,b,v,col):
        points = [(x+s*w*.5,y+t*b*.5) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
        bot = [(u,d,h-v*.5) for u,d in points]
        top = [(u,d,h+v*.5) for u,d in points]
        self.join(bot,top,[col]*4)
        self.polygon(top,col)
        self.polygon(bot,col,flip=True)

    def wheel(self,x,sign):
        # Each tread has two vertices on the pavement. Its centre sits at r.
        r,b = self.radius,self.tyre
        count = 20 if self.ev else 14
        def q(t,scale,angle):
            return (x+scale*r*sin(angle),sign*(self.track+b*t),r-scale*r*cos(angle))
        def ring(t,scale):
            # The outward-facing end cap needs the opposite winding on each side.
            return [q(t,scale,-sign*2*pi*j/count) for j in range(count)]
        rings = [ring(-.5,.87),ring(-.34,1.),ring(.324,1.),ring(.5,.895),
                 ring(.507,.627),ring(.512,.542)]
        for a,d,col in zip(rings,rings[1:],('181d21',RUBBER,'292d2f',RUBBER,RIM)):
            self.join(a,d,[col]*count)
        self.polygon(rings[0],INK,flip=True)
        self.polygon(rings[-1],RIM_DARK)
        # Machined centre boss and tapered spokes.
        n = 6 if self.ev else (5 if self.key%3 else 7)
        for j in range(n):
            angle = j*2*pi/n
            points = [q(.537,.092,angle-.418),q(.513,.573,angle-.117),
                      q(.513,.575,angle+.157),q(.537,.091,angle+.381)]
            self.polygon(points,'dfded7' if self.ev else RIM,flip=sign>0)
        self.polygon([q(.542,.136,2*pi*j/8) for j in range(8)],'899091',flip=sign>0)

    def sides(self,sign):
        w,s = self.width,self.sill
        front = self.lower[1]-.274
        line = tone(self.coat,.45)
        # Shut lines follow the flat door sheet and then fold into the
        # shoulder. Leave the wheel arches clear of paint strips.
        def seam(points):
            for (x,y,h),(u,v,z0) in zip(points,points[1:]):
                self.polygon([(x-.005,sign*y,h),(x+.005,sign*y,h),
                              (u+.005,sign*v,z0),(u-.005,sign*v,z0)],
                             line,flip=sign>0)
        def bottom(a,b):
            self.polygon([(a,sign*(w+.007),.245),(b,sign*(w+.007),.245),
                          (b,sign*(w+.007),.255),(a,sign*(w+.007),.255)],
                         line,flip=sign>0)
        def edge(a,b,c):
            return [(a,w+.007,.249),(b,w+.007,.311),
                    (c,w+.004,s-.144),(c,w-.017,s-.045)]
        if self.ev:
            seam(edge(-.504,-.57,-.581))
            seam(edge(.48,.571,.635))
            bottom(-.504,.48)
            handles = (-.379,)
        else:
            seam(edge(-.192,-.192,-.198))
            seam(edge(.864,.934,.974))
            seam([(-.926,w+.007,.249),(-.965,w+.007,.445),
                  (-1.21,w+.004,s-.144),(-1.21,w-.017,s-.045)])
            bottom(-.926,.864)
            handles = (-.993,.025)
        for x in handles:
            self.box(x,sign*(w+.003),s-.124,.148,.031,.03,
                     'b7bec0' if self.ev else RIM)
        # A compact body-colour mirror with a black arm and a rear glass face.
        self.box(front+.046,sign*(w-.031),s+.047,.069,.164,.048,INK)
        x = front-.031
        y0 = sign*(w+.019)
        h = s+.109
        d = sign*(w+.136)
        def section(y,t):
            return [(x-.073*t,y,h-.048*t),(x+.051*t,y,h-.048*t),
                    (x+.061*t,y,h+.006*t),(x+.034*t,y,h+.054*t),
                    (x-.069*t,y,h+.043*t)]
        a,b,c = section(y0,.871),section((y0+d)*.5,1.124),section(d,.81)
        if sign>0:
            a,b,c = c,b,a
        palette = [INK,self.coat,self.coat,self.coat,'5b717a']
        self.join(a,b,palette)
        self.join(b,c,palette)
        self.polygon(a,INK,flip=True)
        self.polygon(c,self.coat)
        if self.suv:
            # The rocker guard does not project beyond the tyre wells.
            self.polygon([(x,sign*(w+.008),h) for x,h in
                         ((-.972,.207),(.946,.207),(.924,.293),(-.942,.293))],
                         '32393d',flip=sign>0)

    def ev_bumper(self,sign):
        """Closed bumper with a return at each end and an inset rub strip."""
        def section(y,length):
            return [(sign*(self.end+u*length),sign*y,h) for u,h in
                    ((-.035,.198),(.012,.198),(.032,.235),(.032,.349),
                     (.012,.377),(-.035,.377))]
        rings = [section(y,k) for y,k in
                 ((.602,.11),(.553,.86),(.512,1.),(-.512,1.),(-.553,.86),(-.602,.11))]
        for a,b in zip(rings,rings[1:]):
            self.join(a,b,[INK,tone(self.coat,.72),self.coat,
                           tone(self.coat,1.04),self.coat,INK])
        self.polygon(rings[0],self.coat,flip=True)
        self.polygon(rings[-1],self.coat)

    def endcap(self,sign):
        """Lamp optics are passive lenses. The blank plate carries no text."""
        rear = sign<0
        w,h = self.width,self.sill
        def panel(y,z0,width,height,color,offset=.011,rounding=0.):
            if rounding:
                ry = min(height,width)*rounding/width
                rz = min(height,width)*rounding/height
                pairs = ((-1+ry,-1),(1-ry,-1),(1,-1+rz),(1,1-rz),
                         (1-ry,1),(-1+ry,1),(-1,1-rz),(-1,-1+rz))
            else:
                pairs = ((-1,-1),(1,-1),(1,1),(-1,1))
            self.polygon([(sign*(self.end+offset),y+.5*width*u,z0+.5*height*v)
                          for u,v in pairs],color,flip=rear)
        if self.ev:
            self.ev_bumper(sign)
            panel(0.,.283,.987,.098,INK,.034,.739)
        elif rear:
            panel(0.,.285,w*1.377,.115,INK,.009,.738)
        if rear:
            panel(0.,.465,.53,.164,'30383c',.008,.252)
            panel(0.,.466,.452,.115,'495256',.012)
            if self.ev:
                # A tall split-lamp hatch and two inset rear reflectors.
                panel(0.,h-.071,.148,.032,'8e9291')
                for s in (-1.,1.):
                    y = s*.437
                    panel(y,.636,.212,.205,'35282d',.007,.375)
                    panel(y,.638,.189,.183,'d43836',.011,.375)
                    panel(y,.638,.127,.121,'762631',.015,.394)
                    panel(y,.642,.093,.072,'cec2b9',.019,.412)
                    panel(y,.619,.079,.019,'9d4b42',.021)
                    panel(.403*s,.29,.132,.037,RED,.039,.364)
                    panel(.565*s,.56,.009,.344,'939b9a',.013)
                # Horizontal bevel just below the rear glass.
                panel(0.,.819,1.06,.012,'949c9b',.009)
                return
            for s in (-1.,1.):
                z0 = h-.182
                panel(.503*s,z0,.307,.127,'842b35',.008,.39)
                panel(.503*s,z0+.022,.291,.049,'cb3734',.012)
                panel(.473*s,z0-.031,.126,.027,'f4ded3',.014)
                panel(.471*s,.285,.165,.029,RED,.015)
            panel(0.,h-.145,.706,.025,RIM)
            return
        if self.ev:
            panel(0.,.561,1.121,.209,'303b42',.009,.578)
            for s in (-1.,1.):
                panel(.417*s,.565,.205,.179,'d5dcda',.013,.524)
                panel(.417*s,.565,.121,.116,'60747b',.018,.486)
                panel(.417*s,.563,.076,.071,'364045',.021,.621)
                panel(.416*s,.494,.092,.017,'c79362',.018)
            return
        def mask(points,c,dx=.011):
            self.polygon([(self.end+dx,y,z0) for y,z0 in points],c)
        # SUVs have a high grille, dark running boards and a skid plate.
        # Saloons sit lower with slim lights and a deeper lower intake.
        if self.suv:
            mask([(-.364,.427),(.364,.427),(.439,.573),(.429,.699),
                  (-.429,.699),(-.439,.573)],RIM,.006)
            mask([(-.348,.446),(.348,.446),(.414,.576),(.408,.683),
                  (-.408,.683),(-.414,.576)],INK,.009)
            if self.key in (4,8,11):
                for j in range(3):
                    panel(0.,.493+.064*j,.664+.025*j,.014,RIM,.015)
            else:
                for j in range(-5,6):
                    panel(.064*j,.567,.017,.188,'718087',.015)
            panel(0.,.279,1.326,.115,INK,.009,.66)
            mask([(-.372,.192),(.372,.192),(.42,.26),(-.42,.26)],'798387',.016)
            for side in (-1,1):
                panel(.545*side,.415,.211,.128,INK,.008,.467)
                panel(.556*side,.434,.123,.029,'c4cacc',.015)
        else:
            panel(0.,.554,.808,.093,INK,.01,.66)
            panel(0.,.567,.753,.014,'9daab1',.014)
            mask([(-.523,.234),(.523,.234),(.412,.443),(-.412,.443)],INK)
            for j in range(3):
                panel(0.,.262+.062*j,.919-.063*j,.013,'58636a',.015)
            for side in (-1,1):
                panel(.582*side,.377,.12,.105,'373e42',.009,.384)
                panel(.588*side,.388,.073,.021,RIM,.016)
        # Wrap the lenses around the chamfer instead of ending the lighting
        # abruptly at the front panel. The outer ends sit over the fenders.
        height = h-.339
        for side in (-1,1):
            outer = .789*w
            locations = [(self.end+.017,.398,0.),
                         (self.end+.017,outer,.027),
                         (self.end-.067,w*.878,.064),
                         (self.end-.147,w*.952,.083)]
            for a,b,c0 in ((-.074,.068,INK),(-.012,.044,'d9e2e1')):
                for i in range(3):
                    pts = []
                    for j,dz in ((i,a),(i+1,a),(i+1,b),(i,b)):
                        x,y,rise = locations[j]
                        move = .006 if c0!=INK else 0.
                        pts.append((x+move,(y+move)*side,height+rise+dz*(1.-.203*j)))
                    self.polygon(pts,c0,flip=side<0)
            panel(outer*side*.908,height-.021,.041,.022,'c49256',.022)

    def build(self):
        self.body()
        self.canopy()
        for side in (-1.,1.):
            self.sides(side)
            self.endcap(side)
            for x in self.axles:
                self.wheel(x,side)
        write_block(self.F.m,self.vertices,self.faces,self.colors,self.materials)


def automobile(F,coat,key):
    """Build one parked vehicle in the road frame provided by field_streets."""
    _Car(F,coat,key).build()
