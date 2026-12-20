"""Street-view details of Tianshan and Helan Halls.

The winter walk corrects the older front elevations.  The aerial still
constrains the lengths of the wings.  Finish colours, dimensions, the
position of open leaves and the backs of the structures are estimates.
All features are in the local classroom frame, in metres.
"""
from math import pi, sin, cos
from random import Random

from common import (BRICK, CLAD, GLASS, LIGHT, METAL, SCREEN, TIMBER,
                    pts, tri, sweep, tone, z)
from teaching import skin
from teaching_detail import (ac, axis, bicycle, curtain, door_bank, foyer, reveal,
                             scooter, shifted)

# The white-tiled east hall and the buff-brick west hall face the same road.
# The two colours meet *below* the second-storey windows on Helan.
BUFF = 'd7cbb1'
CLAY = 'c58261'
BAND = 'c2b699'
COURSE = 3.825
# The sheltered vestibule projects from the lower return. Use one frame
# for both the door leaves and the collision apertures.
LOBBY = 10.496
DOOR_CENTRE = 2.696
DOOR_WIDTH = 4.956
DOOR_FACE = 1.063


def masonry(F, poly, height, base=-3.7):
    """Helan shell, with continuous brick courses, including the recessed returns."""
    for piece in pts(poly):
        xy, faces, rings = tri(piece)
        for h, indices, col in ((height, faces, 'adafa8'),
                                (base, faces[:,::-1], 'afa48c')):
            F.m.surface([(x,y,F.z+h) for x,y in xy],indices.tolist(),col,CLAD)
        for ring in rings:
            for a,b in zip(ring,ring[1:]+ring[:1]):
                for lo,hi,c in ((base,min(height,COURSE),CLAY),
                                (max(base,COURSE),height,BUFF)):
                    if hi<=lo:
                        continue
                    F.m.quad((*a,F.z+lo),(*b,F.z+lo),(*b,F.z+hi),(*a,F.z+hi),c,BRICK)


def helan_back(F,w,seed):
    """Secondary walls share the base course but have simpler window frames."""
    count = max(1,round((w-1.3)/4.83))
    step = (w-1.16)/count
    for j in range(6):
        low = .31+4.05*j
        if 0<j<5:
            F.plate(0.,.014,low+2.46,w,.86,BAND,BRICK)
        for i in range(count):
            x = step*(i-(count-1)*.5)
            width = min(3.25,step*.685)
            c = ('4a5e69','617988','526974','678293')[(seed+27*i+9*j)%4]
            F.plate(x,.029,low,width,2.02,'4d4b43',METAL)
            F.plate(x,.041,low+.077,width-.155,1.873,c,GLASS)
            F.plate(x,.053,low+.076,.042,1.89,'545858',METAL)
            F.plate(x,.055,low+1.553,width,.051,'545858',METAL)
            if j<2:
                F.plate(x,.063,low-.068,width+.018,.066,'b9aa92',CLAD)


def drape(F,x,d,h,w,v,seed,blue):
    """Two partly drawn, pleated panels and a fanlight with independent stiles."""
    rng = Random(seed)
    palette = (('6c91ae','6c96b2','83a8be','6891ab','6d93a9') if blue else
               ('95a8b5','809caa','91a4b4','788e9c','95a7ad'))
    fabric = rng.choice(palette)
    count = 5 if blue else (2 if w<2.35 else 3)
    frame = '95a3a4' if blue else '524e44'
    F.plate(x,d,h,w,v,'293743' if blue else '3d3a32',GLASS)
    F.plate(x,d+.014,h+.048,w-.094,v-.09,
            rng.choice(('485c6c','516d7b','395260','3b4d5d')),GLASS)
    # In the photo many of the blue curtains are drawn to the middle.
    # Real folded geometry keeps the fabric lighter than the gap between panes.
    for s in (-1,1):
        coverage = rng.uniform(.419,.498)
        if rng.random()<(.16 if blue else .33):
            coverage *= rng.uniform(.11,.55)
        span = coverage*(w-.139)
        n = max(2,round(span/(.204 if blue else .246)))
        outer = x+s*(.5*w-.067)
        def edge(i):
            return outer-s*span*i/n, d+.029+.03*(i%2)
        for k in range(n):
            a,b = edge(k)
            p,q = edge(k+1)
            if a>p:
                a,p,b,q = p,a,q,b
            shift = s*.017
            c = tone(fabric,rng.uniform(.88,.99)+.12*(k%2))
            F.m.quad(F.xyz(a,b,h+.081),F.xyz(p,q,h+.081),
                     F.xyz(p+shift,q,h+v-.07),F.xyz(a+shift,b,h+v-.07),c,CLAD)
    # Eaves, side reveals and upstand return all the way to the facing brick.
    reveal(F,x,d+.02,h,w,v,.192,'b9b7ad' if blue else 'ae9f84',False)
    transom = h+v*(.763 if blue else .732)
    if seed%13 in (2,7):
        u = x+w*((seed%count+.5)/count-.5)
        F.plate(u,d+.069,h+.078,w/count-.051,transom-h-.084,'2d4251',GLASS)
    for j in range(count+1):
        F.plate(x+w*(j/count-.5),d+.083,h,.064 if j in (0,count) else .044,
                v,frame,METAL)
    for y in (h,h+v-.064,transom):
        F.plate(x,d+.089,y,w,.061,frame,METAL)
    F.plate(x,d+.206,h-.067,w+.081,.071,'d4d5cc' if blue else 'bfad92',CLAD)


def front_bays(F,left,right,bays,seed,blue,framed=True,start=0,stop=6):
    """Whole piers between apertures and continuous returns over the lintels.

    bays is a sequence of (centre, width) for individual windows. Paired
    openings at Helan are separated by a narrow strip of real brickwork.
    """
    span = right-left
    mid = (left+right)*.5
    mat = CLAD if blue else BRICK
    wall = 'e1e3de' if blue else BUFF
    first = wall if blue else CLAY
    base = .33
    v = 2.31 if blue else 1.994
    height = 24.72 if blue else 24.51
    if not start:
        F.plate(mid,.233,-3.23,span,base+3.23,first,mat)
        F.plate(mid,.249,-3.39,span,2.68,'bcae98' if not blue else 'bdbbb1',CLAD)
    for j in range(start,stop):
        low = base+4.05*j
        high = height if j==5 else low+4.05
        u = left
        for i,(x,full) in enumerate(bays):
            w = full*(.858 if blue and j==5 else 1.)
            if x-.5*w-u>.002:
                F.plate(.5*(x-.5*w+u),.233,low,x-.5*w-u,v,first if not j else wall,mat)
            drape(F,x,.022,low,w,v,seed+31*i+79*j,blue)
            u = x+.5*w
        if right-u>.002:
            F.plate(.5*(right+u),.233,low,right-u,v,first if not j else wall,mat)
        if not blue and not j:
            F.plate(mid,.233,low+v,span,COURSE-low-v,first,mat)
            F.plate(mid,.233,COURSE,span,high-COURSE,wall,mat)
        else:
            F.plate(mid,.233,low+v,span,high-low-v,wall,mat)
        if j==5:
            continue
        if blue and framed:
            for offset,size,col in ((.124,.129,'d2d6d0'),(.287,.074,'eeefe8')):
                F.block(mid,.256,low+v+offset,span,.269,size,col,CLAD)
        if not blue and j:
            F.plate(mid,.245,low+v+.282,span,1.035,BAND,BRICK)
    if framed:
        for i in range(len(bays)+1):
            if not blue and i%2:
                continue
            x = left if i==0 else right if i==len(bays) else .5*(bays[i-1][0]+bays[i][0])
            if blue:
                F.block(x,.253,-.66,.295,.386,21.737,'e4e6e0',CLAD)
            else:
                masonry(F,axis(F,x-.1585,.0915,x+.1585,.4205),19.896,-.752)
        if not blue:
            F.block(mid,.286,19.804,span,.287,.239,'cdbfa5',BRICK)


def two_doors(F):
    """Helan. Twin entrances divided by a brick pier under a four-light canopy."""
    foyer(F,LOBBY-.19,4.795,4.16)
    F.block(0.,.55,4.16,LOBBY,1.164,.19,'d7d5c6',CLAD)
    G = shifted(F,.0,DOOR_FACE)
    jamb = 'ae6b49'
    for s in (-1,1):
        c = s*DOOR_CENTRE
        door_bank(G,c,.023,0.,DOOR_WIDTH,3.23,3,metal='bdc4be')
        # A pair of aluminium thresholds and the two dark mirror transoms.
        G.block(c,.162,3.174,5.037,.326,.123,'cfcdc1',METAL)
        G.block(c,.138,3.297,5.026,.45,.628,jamb,BRICK)
        curtain(G,c,.047,3.925,5.036,3.106,4,2,'415665',55+s,bar=.026)
        for i in range(5):
            G.plate(c+(i-2)*1.259,.092,3.93,.032,3.091,'202f37',METAL)
        for h in (3.94,5.461,6.977):
            G.plate(c,.101,h,5.048,.048,'1f3039',METAL)
        # The folding door blankets have a dark vision panel in each leaf.
        # They flank the clear centre aisle in each entrance.
        for i in (0,1,4,5):
            u = c+(i-2.5)*DOOR_WIDTH/6
            for q in range(6):
                x0 = u+(q-3)*.136
                x1 = x0+.136
                y0 = .304+.041*(q%2)
                y1 = .304+.041*((q+1)%2)
                G.m.quad(G.xyz(x0,y0,.041),G.xyz(x1,y1,.041),
                         G.xyz(x1,y1,2.526),G.xyz(x0,y0,2.526),
                         tone('bcb7ab',.96+.035*(q%2)),CLAD)
            G.plate(u,.356,1.11,.544,.576,'5e6061',METAL)
            G.plate(u,.365,1.141,.483,.517,'34414a',GLASS)
            G.plate(u-.199,.376,1.162,.032,.462,'65777c',METAL)
            G.block(u,.317,2.525,.817,.116,.061,'c4c6be',METAL)
        x = s*5.485
        F.block(x,2.067,-.046,.561,4.552,7.131,jamb,BRICK)
        F.block(x,4.357,.0,.552,.071,.152,'755342',CLAD)
        F.block(x,4.379,2.121,.141,.144,.284,'f7e7b6',LIGHT)
    G.block(0.,.235,-.043,.435,.866,7.128,jamb,BRICK)
    G.block(0.,.721,1.41,.14,.109,.229,'f5e5be',LIGHT)
    for i in range(5):
        u = -4.049+.427*i
        G.block(u,.407,3.486,.383,.081,.258,'c9c6b5',METAL)
        G.plate(u,.457,3.517,.306,.154,'577787' if i%2 else '8b8675',METAL)
    # Box beams edge each rectangular light. The covers are independent of
    # the frame, with short secondary glazing bars visible from below.
    bronze = '875539'
    roof = 7.173
    for i in range(5):
        x = (i-2)*3.286
        F.block(x,2.773,roof-.187,.263,5.97,.434,bronze,METAL)
        F.block(x,2.773,roof+.241,.325,5.981,.088,'b59066',METAL)
        if i<4:
            u = x+3.286*.5
            skin(F,x+.131,x+3.155,.048,5.489,roof+.246,roof+.246,'cdb37d',GLASS)
            F.block(u,2.769,roof+.153,.069,5.474,.092,'775943',METAL)
            for d in (1.269,3.012,4.697):
                F.block(u,d,roof+.097,3.026,.067,.124,'7b5a40',METAL)
        for sign in (-1.,1.):
            u = x+sign*.115
            F.beam((u,-.054,8.382),(u,5.484,roof+.331),.023,'666964',5)
        F.block(x,-.045,8.248,.367,.342,.222,'93928b',METAL)
        F.block(x,5.466,roof+.278,.343,.249,.173,'bab9b1',METAL)
    for d in (-.05,5.599):
        F.block(0.,d,roof-.194,13.442,.292,.497,'a56742',METAL)
        F.block(0.,d,roof+.303,13.582,.361,.088,'c7c5b6',METAL)
    for side in (-1,1):
        F.block(side*6.69,2.767,roof-.185,.251,5.932,.459,'a56742',METAL)


def condensers(F):
    """The two cabinet fans, wire loops and wall brackets above the orange plinth."""
    for x in (14.661,17.293):
        ac(F,x,.241,3.495)
        sweep(F.m,[F.xyz(x+u,d,h) for u,d,h in
                   ((-.417,.388,3.71),(-.664,.276,3.689),(-.689,.267,3.46),
                    (-.538,.269,3.318),(-.238,.265,3.295),(-.119,.269,3.514))],
              [.024]*6,'54514c',n=4)
        F.beam((x-.191,.269,4.073),(x-.272,.248,4.341),.024,'a69f91',5)
        F.block(x+.126,.294,4.225,.216,.121,.146,'9e9585',METAL)


def mixed_rank(F,x,d,n,seed,spacing=.828,rail=False):
    """Short mixed clusters with different headings, kept clear of the steps."""
    rng = Random(seed)
    for i in range(n):
        u = x+(i-(n-1)*.5)*spacing+rng.uniform(-.046,.046)
        v = d+rng.uniform(-.142,.142)
        off = z(*F.xyz(u,v)[:2])+.114-F.z
        cycle = bicycle if rail or (i+seed)%4==0 else scooter
        cycle(F,u,v,off,1.308+rng.uniform(-.128,.153),i+seed)
    if rail:
        # Brackets behind the rearmost tyre including parking jitter.
        points = []
        for j in range(3):
            u = x+(j-1)*.5*(n+.37)*spacing
            v = d-1.134
            h = z(*F.xyz(u,v)[:2])+.114-F.z
            F.block(u,v,h-.023,.192,.141,.062,'8a9392',METAL)
            F.beam((u,v,h),(u,v,h+.58),.034,'7b898a',5)
            points.append(F.xyz(u,v,h+.58))
        sweep(F.m,points,[.037]*len(points),'a2acab',n=5)


def posters(F):
    """Two open-legged, blue three-bay cases with a single brass roof per run."""
    ink = '135778'
    frame = '296887'
    for group in range(2):
        x = -19.166-7.803*group
        d = 5.327
        h = z(*F.xyz(x,d)[:2])+.114-F.z
        G = shifted(F,x,d,h)
        for i in range(4):
            u = (i-1.5)*2.342
            lo = z(*G.xyz(u,.0)[:2])+.114-G.z
            G.block(u,.0,lo-.05,.134,.199,2.665-lo,ink,METAL)
            G.block(u,.0,lo-.04,.203,.23,.139,'939a97',METAL)
            G.block(u,.0,2.507,.176,.339,.098,'c4ab73',METAL)
        G.block(0.,.018,2.58,7.203,.576,.078,'b5a26c',METAL)
        G.block(0.,.307,2.576,7.231,.053,.074,'d9c485',METAL)
        for i in range(3):
            u = (i-1)*2.342
            G.block(u,.0,.716,2.214,.137,1.634,ink,METAL)
            G.block(u,.061,.756,2.178,.081,1.366,frame,METAL)
            G.plate(u,.116,.822,2.06,1.243,'951f1b',CLAD)
            G.plate(u,.129,1.814,1.992,.152,'d24226',CLAD)
            G.plate(u,.143,1.852,1.189,.044,'f2c975',CLAD)
            # Vary the red and ochre layouts without inventing readable slogans.
            if i==2 and not group:
                G.plate(u-.366,.129,.888,.919,.896,'c14a23',CLAD)
                for j in range(5):
                    G.plate(u-.349,.141,.963+.127*j,.643 if j<4 else .418,
                            .031,'f8de93',CLAD)
                G.plate(u+.458,.133,.868,.74,.918,'b66a32',CLAD)
            else:
                for k in range(3):
                    b = u+.619*(k-1)
                    G.plate(b,.128,.882,.59,.917,'edbc6c',CLAD)
                    G.plate(b,.138,1.539,.51,.112,'ba3723',CLAD)
                    for j in range(4):
                        G.plate(b,.142,.953+j*.123,.469 if j else .34,.033,'b7723d',CLAD)
            for q in (-1,1):
                G.plate(u+.75*q,.121,2.204,.532,.015,'d1d5c3',METAL)
            G.type('兰州大学',u,.123,2.222,.113,.158,'f9fbf3')
        # The end upright sits outside the mobility ramp and its upper return.
        side = -1 if group else 1
        u = side*3.735
        lo = z(*G.xyz(u,.0)[:2])+.114-G.z
        G.block(u,.011,lo-.034,.392,.177,2.71-lo,frame,METAL)
        for i in range(4):
            G.plate(u,.118,1.919-i*.226,.057,.143,'eee9d6',CLAD)
        G.block(u,.017,2.675,.452,.294,.088,'d0b67b',METAL)


def end_furniture(F):
    """Portrait display on the end pier and a timber bench between two bins."""
    x = 73.413
    lo = z(*F.xyz(x,4.372)[:2])+.114-F.z+.409
    F.block(x,4.372,lo,1.446,.291,2.81,'777773',METAL)
    F.plate(x,4.529,lo+.082,1.291,2.574,'2e3232',METAL)
    F.plate(x,4.548,lo+.164,1.152,2.435,'242d34',SCREEN)
    for h in (lo+.105,lo+2.594):
        F.block(x,4.185,h,.978,.365,.104,'5c615e',METAL)
    x,d = 76.122,8.683
    base = z(*F.xyz(x,d)[:2])+.114-F.z
    G = shifted(F,x,d,base)
    cherry = '9f5737'
    for s in (-1,1):
        u = .839*s
        h = z(*G.xyz(u,.0)[:2])+.114-G.z
        G.block(u,.01,h-.126,.114,.469,.513-h,'414748',METAL)
        G.block(u,-.201,.342,.087,.068,.561,'424b4c',METAL)
        u = 1.525*s
        h = z(*G.xyz(u,.0)[:2])+.114-G.z
        G.block(u,.0,h-.102,.653,.477,.961-h,'603e2c',TIMBER)
        G.block(u,.0,.839,.707,.54,.072,'b0724f',TIMBER)
        for j in range(6):
            G.block(u,.262,.066+j*.116,.579,.05,.094,
                    tone(cherry,.967+.037*(j%3)),TIMBER)
    for j in range(5):
        G.block(0.,-.175+.105*j,.381,2.349,.092,.062,
                tone(cherry,.94+.042*(j%3)),TIMBER)
        if j<4:
            G.block(0.,-.155,.46+.108*j,2.267,.074,.097,
                    tone(cherry,.96+.046*(j%4)),TIMBER)


def white_rack(F):
    """Low white loop rail beside the bushes, off the walking line."""
    x,d = -8.104,8.978
    h = z(*F.xyz(x,d)[:2])+.114-F.z
    G = shifted(F,x,d,h)
    for j in range(5):
        u = (j-2)*.456
        # Five curved steel loops, all tangent to the base rail.
        points = [G.xyz(u+.223*cos(i*pi/6),0.,.279+.228*sin(i*pi/6))
                  for i in range(13)]
        sweep(F.m,points,[.036]*len(points),'e0e0d6',n=5,cap=False)
    G.block(0.,.0,.022,2.314,.081,.084,'d4d5c8',METAL)
    for s in (-1.,1.):
        G.block(.911*s,.0,-.034,.108,.362,.093,'c9cabf',METAL)


def helan_cycles(F):
    """Cycles occupy the sides of the landing and the wall of the long wing."""
    def cycle(draw,x,d,yaw,i):
        level = z(*F.xyz(x,d)[:2])+.114-F.z
        draw(F,x,d,level,yaw,i)
    cycle(bicycle,-12.814,9.019,.442,0)
    cycle(bicycle,-10.512,9.428,.716,7)
    # Heel of the switchback ends at d=8.90. Leave the entrance and the
    # route along d=10.84 clear, even around the angled handlebars.
    for j in range(6):
        cycle(scooter if j!=2 else bicycle,9.021+j*1.103,9.788+.059*cos(j),
              .978+.107*sin(j*1.47),j)
    mixed_rank(F,20.831,6.387,7,5)
    mixed_rank(F,55.632,6.628,3,13)
    mixed_rank(F,63.618,6.084,3,18)
