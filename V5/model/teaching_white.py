"""Tianshan and Helan. Recesses, twin corner glazing and raised side links.

The post-construction aerial and the recent close view take precedence. The
2017 panoramas constrain the proportions that still line up, particularly
at the two ends facing the central garden. Local units are metres.
"""
from math import pi, cos, sin, atan2, hypot
from common import (Face, LineString, sweep, ball, ROCK, tone, unary_union, z,
                    METAL, CLAD, GLASS, PATH, LIGHT)
from landmarks import relief_letters
from teaching import HELAN, TIAN, access, skin, paving
from teaching_detail import (WHITE, shifted, axis, shell, regular,
    panel_bays, school_window, curtain, drain, ac,
    door_bank, foyer, led_sign, notice, planting, planter_urn, rank,
    antenna, roofhouse, grille)


def corner(F,ext,sign,front,back,height,tian):
    """One circular curtain wall in a deep two-sided recess under the sixth floor."""
    # S faces into the garden. Its horizontal axis points south on the west
    # face of Tianshan, north on the east face of Helan.
    S = shifted(F,ext,front,0.,sign*pi*.5)
    A = shifted(S,sign*5.73,-2.08)
    lo = -.73
    hi = 19.39
    p = A.xyz
    m = A.m
    radius = 3.43
    n = 28
    m.col(*p(0.,0.,-3.43),radius+.122,lo+3.43,'b8b5a9',n,m=CLAD)
    m.col(*p(0.,0.,lo-.18),radius+.177,.183,'dedcd0',n,m=CLAD)
    m.col(*p(0.,0.,lo),radius-.011,hi-lo,'2a3940',n,m=GLASS)
    def point(i,r,z0):
        return p(r*sin(i*2*pi/n),r*cos(i*2*pi/n),z0)
    for i in range(n):
        angle = i*2*pi/n
        for k in range(20):
            h0 = lo+(hi-lo)*k/20.
            h1 = lo+(hi-lo)*(k+1)/20.
            col = tone('526b79' if tian else '465d68',
                       .76+.318*abs(cos(angle-.415))+.096*sin(1.87*i+.37*k)+.048*cos(k*1.69))
            m.quad(point(i+.016,radius,h0+.013),point(i+.984,radius,h0+.013),
                   point(i+.984,radius,h1-.013),point(i+.016,radius,h1-.013),col,GLASS)
        if i in (0,2,n-4):
            b = lo+(hi-lo)*(12 if i else 15)/20.
            m.quad(point(i,radius+.36,b+.024),point(i+1,radius+.36,b+.024),
                   point(i+1,radius+.012,b+.693),point(i,radius+.012,b+.693),
                   '3c535f',GLASS)
            for j in (i,i+1):
                m.beam(point(j,radius+.34,b+.024),point(j,radius+.012,b+.692),
                       .023,'6d797a',5,METAL)
    if tian:
        for j in range(1,5):
            h0 = lo+(hi-lo)*j*.2
            m.col(*p(0.,0.,h0-.127),radius+.131,.246,'c0c6c4',n,m=METAL)
            m.col(*p(0.,0.,h0-.148),radius+.088,.025,'627175',n,m=METAL)
    # The corner recess has a narrow strip of stair lights visible at the back.
    for j in range(5):
        school_window(S,sign*8.94,-5.245,.294+4.04*j,1.83,2.023,175+j,2)
    for j in range(6):
        for i in (0,1):
            u = 11.81+i*3.72 if tian else 12.68+i*2.209
            school_window(S,sign*u,.039,.251+j*4.043,1.86 if tian else 1.65,2.015,
                          284+j*6+i,3 if tian else 2,False,2)
        if j<5:
            length = front-back-10.25
            S.plate(sign*(10.25+.5*length),.021,2.842+4.04*j,length,.024,'bec4bd',CLAD)
    used = 2 if tian else 1
    for i in range(used):
        u = sign*(18.+i*2.46 if tian else 16.65)
        for j in range(6):
            school_window(S,u,.046,.24+j*4.043,1.48,2.,450+j+12*i,2)
    if tian:
        for k in range(3):
            school_window(S,sign*(3.44+3.36*k),.038,20.42,1.855,2.1,73+k,3,False,2)
    else:
        school_window(S,sign*8.82,.039,20.44,1.94,2.05,811,3,False,2)
    S.plate(sign*(front-back)*.5,.027,22.975,front-back,.034,'c8cbc5',CLAD)
    # Dark sill and service access stair enclosure are distinct on each side.
    if tian:
        roofhouse(F,ext+6.48,front-10.96,height,5.42,9.45,1.89,False)
    else:
        S.block(sign*14.68,-3.73,height,7.76,7.26,2.617,'e4e6e1',CLAD)
        for u in (12.68,14.91):
            school_window(S,sign*u,.014,height+.334,1.62,1.71,200,2,False,2)
        for u in (11.48,15.5,17.47):
            antenna(S,u,-1.63,height+2.617,4.64 if u==15.5 else 3.89)
    # The circular lower storeys are visible on the plan, but the walkway
    # through the glazed link is deliberately left out of the solid mask.
    from common import Point
    return Point(*A.xyz()[:2]).buffer(radius+.11,quad_segs=8)


def white_shell(F,body,ext,side,front,back,height,lobbyw,depth,tian):
    """Cut the porch and corner out before adding their high bridging slabs."""
    street = 0.
    notch = axis(F,ext+side*.404,front-1.465,ext-side*5.275,front-10.255)
    opening = axis(F,-lobbyw*.5,street+1.,lobbyw*.5,-depth)
    main = body.difference(notch).difference(opening)
    m = F.m
    m.extrude(main,F.z-3.7,height+3.7,WHITE,CLAD,roof='adafa8')
    for cut,clearance in [(notch,19.39),(opening,4.18)]:
        m.extrude(body.intersection(cut),F.z+clearance,height-clearance,WHITE,CLAD,roof='adafa8')
    rim = body.buffer(.064,join_style=2).difference(body.buffer(-.221,join_style=2))
    m.extrude(rim,F.z+height,.241,'eaebe6',CLAD,roof='d6d6cf')
    circle = corner(F,ext,side,front,back,height,tian)
    return [main,circle]


def glazed_link(F,l,r,back,front,tian):
    """Tall glazed bridge with an unobstructed ground passage to the garden."""
    w = r-l
    u = .5*(l+r)
    d = .5*(back+front)
    extent = front-back
    m = F.m
    low = 3.98
    F.block(u,d,low,w,extent,.34,'c2c6bd',CLAD)
    F.block(u,d,low+.34,w-.22,extent-.08,15.74,'425866',GLASS)
    F.block(u,d,low+16.08,w+.06,extent+.05,1.021,'d2d3cf',CLAD,cap='baafa2')
    F.block(u,d,low+17.101,w+.37,extent+.38,.212,'ddded8',CLAD)
    for s in (-1,1):
        S = shifted(F,u+s*w*.5,d,0.,s*pi*.5)
        curtain(S,0.,-.066,low+.341,extent-.08,15.726,11,15,
                '526878' if tian else '405665',97+s,bands=(8,) if not tian else (7,))
        for k in range(1,11):
            S.plate((k-5.5)*extent/11.,.038,low+16.08,.025,1.021,'959995',METAL)
        S.block(0.,.038,low+.069,extent+.28,.165,.126,'e4e4df',CLAD)
        for i in (-1.,1.):
            x = i*(extent*.5-1.16)
            S.block(x,-1.128,-2.52,.629,.73,low+2.53,'d5d2c6',CLAD)
            S.block(x,-1.128,low-.345,.791,.91,.355,'bfc0b8',CLAD)
            S.block(x,-1.128,-2.53,.702,.796,1.975,'927e6b',CLAD)
            S.plate(x,-.752,.524,.367,.55,'476b86',METAL)
            S.block(x,-.708,1.71,.185,.135,.378,'d7e3dd',LIGHT)
        S.block(0.,.038,low-.05,extent+.095,.155,.125,'c4c4bb',CLAD)
    for j in range(4):
        x = l+w*(j+.5)/4.
        F.block(x,d,low-.098,.171,extent-.43,.108,'b6b7ae',CLAD)
        for side in (-1,1):
            F.block(x,d+side*2.36,low-.158,.41,1.08,.065,'818a89',METAL)
            F.block(x,d+side*2.36,low-.17,.34,.957,.018,'ffefc1',LIGHT)
    # Low, parallel strips of roof glazing, visible in the high oblique view.
    for j in range(6):
        x = l+.47+j*(w-.94)/6.
        F.block(x,d,low+17.313,.198,extent-.31,.18,'c0c2b6',METAL)
        skin(F,x+.094,x+(w-.94)/6.-.099,back+.37,front-.37,
             low+17.47,low+17.318,'849ba1',GLASS)
    # At both ends the public path runs through a level, open ground storey.
    enter = (93.,-13.) if tian else (46.,-15.4)
    inner = F.xyz(r+4.63 if tian else l-11.72,d,0.)[:2]
    near = F.xyz(l-1.69 if tian else r+1.63,d,0.)[:2]
    coords = [enter,near,inner]
    ribbon = LineString(coords).buffer(2.29,quad_segs=4,cap_style=1)
    apron = axis(F,l-1.66,back,r+1.66,front)
    paving(m,ribbon.union(apron))
    for s in (-1.,1.):
        lane = LineString(coords).offset_curve(s*1.49)
        if lane.geom_type=='LineString':
            m.path(list(lane.coords),.144,lambda x,y:z(x,y)+.121,'b67f72',PATH,1.2)


def rear_walls(F,p,h,seed,omit):
    from common import pts
    for q in pts(p):
        ring = list(q.exterior.coords)
        for j,(a,b) in enumerate(zip(ring,ring[1:])):
            w = hypot(b[0]-a[0],b[1]-a[1])
            if w<3.:
                continue
            cx,cy = .5*(a[0]+b[0]),.5*(a[1]+b[1])
            x = (cx-F.x)*F.u+(cy-F.y)*F.v
            d = (cx-F.x)*F.v-(cy-F.y)*F.u
            ang = atan2(b[1]-a[1],b[0]-a[0])
            side = round((ang-F.a)*2/pi)%4
            if omit(x,d,side):
                continue
            G = Face(F.m,cx,cy,F.z,ang)
            regular(G,w,h,seed=seed+41*j)


def green_cover(F,x,d,w,b,low,height):
    """Shallow turquoise vault, slender ribs, exposed stone upstand and rail."""
    m = F.m
    stone = 'b5aa98'
    l,r = x-w*.5,x+w*.5
    d0,d1 = d-b*.5,d+b*.5
    for j in (-1,1):
        F.block(x,d+.5*b*j,-2.47,w,.211,2.47+low,'afa28f',CLAD)
        F.block(x,d+.5*b*j,low-.136,w+.114,.285,.136,'d7ccbc',CLAD)
    for side in (l,r):
        F.block(side,d,-2.48,.199,b,2.48+low,stone,CLAD)
    F.block(x,d,-1.33,w-.026,b-.162,.172,'3c716a',CLAD)
    # Per-course joints in the exposed masonry.
    for j in range(3):
        F.plate(x,d1+.116,low-.26-.238*j,w,.016,'807668',CLAD)
        for k in range(max(1,int(w/.664)-1)):
            F.plate(l+.59+.667*k+.332*(j%2),d1+.116,
                    low-.26-.238*j,.014,.224,'958a79',CLAD)
    def p(u,t):
        return (u,d0-.162+t*(b+.324),low+height+3.16*t*(1.-t)*1.02)
    for j in range(10):
        a,c = j*.1,(j+1)*.1
        m.quad(F.xyz(*p(l-.148,c)),F.xyz(*p(r+.148,c)),
               F.xyz(*p(r+.148,a)),F.xyz(*p(l-.148,a)),
               tone('438e8e',.969+.10*cos(j*.59)),GLASS)
    for j in range(6):
        xx = l+j*w/5.
        for i in range(8):
            F.beam(p(xx,i*.125),p(xx,(i+1)*.125),.035,'b4c5bf',4)
        for edge in (d0,d1):
            F.block(xx,edge,low,.076,.071,height+.18,'c1d0c8',METAL)
    for edge in (d0,d1):
        F.block(x,edge,low+height-.031,w+.259,.159,.083,'578888',METAL)
    # An opaque inner screen keeps the below-grade shaft outside the playable area.
    F.plate(x,d0+.16,-1.46,w-.182,1.46+low+height,'386c6c',GLASS)


def azure_canopy(F):
    """Upturned silver sheets carried by a double-layer diagonal space frame."""
    m = F.m
    def hh(d):
        return 6.71+.021*d+.096*max(0.,d-4.11)**2
    dvals = [.055,1.147,2.239,3.331,4.423,5.515,6.607]
    n = 14
    pitch = 1.058
    def p(i,d,t=0.):
        return ((i-n*.5)*pitch,d,hh(d)+t)
    # The soffit and the upper flashing follow the same curve.
    for j,(d,e) in enumerate(zip(dvals,dvals[1:])):
        for i in range(n):
            m.quad(F.xyz(*p(i,e,.088)),F.xyz(*p(i+1,e,.088)),
                   F.xyz(*p(i+1,d,.088)),F.xyz(*p(i,d,.088)),
                   tone('abbcc4',.965+.014*((2*i+j)%5)),METAL)
        for i in range(n+1):
            F.beam(p(i,d,-1.038 if (i+j)%2 else 0.),p(i,e,0. if (i+j)%2 else -1.038),
                   .033,'c1cccb',4)
    for i in range(n+1):
        for t,r,c in ((0.,.042,'c9d1cd'),(-1.038,.038,'bdc7c6')):
            sweep(m,[F.xyz(*p(i,d,t)) for d in dvals],[r]*len(dvals),c,n=5)
        if i in (0,n):
            sweep(m,[F.xyz(*p(i,d,.054)) for d in dvals],[.091]*len(dvals),'c9d0c9',n=5)
    for j,d in enumerate(dvals):
        for t in (-1.038,0.):
            F.beam(p(0,d,t),p(n,d,t),.045,'c5ceca',5)
        for i in range(n):
            F.beam(p(i,d,-1.038 if (i+j)%2 else 0.),p(i+1,d,0. if (i+j)%2 else -1.038),
                   .039,'c6cdca',5)
            if j==len(dvals)-1:
                F.beam(p(i,d,0.),p(i,d,-1.038),.032,'c4cecd',5)
                for t in (-1.038,0.):
                    m.col(*F.xyz(*p(i,d,t-.064)),.074,.128,'dce0d7',6,m=METAL)
    F.block(0.,dvals[-1],hh(dvals[-1])+.036,14.98,.161,.088,'d1d8ce',METAL)
    for x in (-5.81,-3.08,0.,3.08,5.81):
        F.block(x,3.29,hh(3.29)-1.211,.215,.561,.137,'8b9493',METAL)
        F.block(x,3.29,hh(3.29)-1.241,.171,.478,.059,'fff1be',LIGHT)
    # Jointed silver-grey piers and dark plinths, separated from the rear pilasters.
    for side in (-1.,1.):
        x = side*6.53
        F.block(x,3.43,-.189,1.02,.98,7.71,'aaa8a2',CLAD)
        F.block(x,3.43,-.04,1.09,1.06,.322,'4e4942',CLAD)
        for j in range(8):
            F.block(x,3.43,.296+j*.889,1.057,1.016,.868,
                    tone('cecac5',.974+.012*((j*7)%5)),CLAD)
        F.block(x,3.43,7.388,1.146,1.087,.172,'e3d5c0',CLAD)
        F.block(x,1.75,6.918,.871,3.54,.53,'b6b2ac',CLAD)
        F.block(x,.151,.021,.99,.579,7.033,'b5b0a8',CLAD)
        for i in range(6):
            F.plate(x,3.946,.869*i+.669,.99,.009,'b4a28c',CLAD)
        xplate = side*6.53
        F.block(xplate,3.957,1.506,.52,.057,.347,'797463',METAL)
        F.plate(xplate,3.997,1.539,.479,.283,'d4ba7c',METAL)
        F.type('兰州大学',xplate,4.008,1.683,.067,.092,'655538')
    led_sign(F,0.,1.982,3.999,12.21,.992)
    for s in (-1.,1.):
        F.beam((s*5.6,1.98,4.96),(s*5.6,1.98,5.9),.038,'87908d',6)


def tian_front(F):
    # Complete front elevation, from the left cylinder to the east end plane.
    W = shifted(F,0.,-.225)
    west = [-59.41+(i+.5)*6.104 for i in range(8)]
    panel_bays(W,-59.41,-10.578,west,97,width=5.245)
    panel_bays(W,10.578,23.189,[13.735,20.032],821,width=5.28,cap=False)
    panel_bays(W,23.189,36.43,[26.571,33.079],1381,width=4.327,relief=False,cap=False)
    # Twin dark glazed strips, with the 6th-floor strip lights above.
    for i in range(2):
        x = -66.7+i*4.742
        for j in range(5):
            curtain(F,x,-.112,-.476+4.098*j,4.49,3.949,5,4,'335371',
                    103+i*5+j,open_lights=((2,1),) if j==3 and not i else ())
        F.plate(x,-.017,21.11,2.31,.817,'354f5c',GLASS)
        F.plate(x,.012,21.11,.059,.817,'9fa8a8',METAL)
    for i in range(3):
        F.block(-69.071+4.742*i,-.022,-.77,.234,.32,20.83,'e5e7df',CLAD)
    for j in range(6):
        F.block(-64.33,-.015,-.551+j*4.098,9.621,.288,.146,'edece4',CLAD)
    for i in range(3):
        x = (i-1)*6.97
        for j in range(3):
            low = 5.258+j*4.847
            vents = {(0,2):((1,1),(2,1)),(0,1):((3,1),),(1,2):((1,1),),
                     (1,1):((4,1),(5,1)),(1,0):((4,1),),(2,1):((1,2),),
                     (2,2):((2,1),(5,1))}.get((i,j),())
            curtain(F,x,-.111,low,6.719,4.592,6,4,
                    ['5a6d7e','637588','698298'][j],410+i*3+j,
                    bar=.023,open_lights=vents)
        school_window(F,x,-.113,20.603,5.23,2.092,174+i,5,True,2)
    for i in range(4):
        F.block((i-1.5)*6.97,.027,5.121,.262,.415,14.697,'e5e4dd',CLAD)
    for j in range(4):
        F.block(0.,-.009,5.001+j*4.847,20.95,.342,.249,'e3e4dc',CLAD)
    F.block(9.753,.038,4.939,1.368,.245,4.716,'d8d6cd',CLAD)
    relief_letters(F,'天山堂',0.,.291,14.781,1.437,3.037,'d7c09c','625848',.109)
    for s in (-1,1):
        curtain(F,s*8.845,-.055,.026,3.044,4.951,3,5,'354c58',834+s,bands=(3,))
        F.block(s*7.257,.024,-.046,.259,.31,5.093,'c2c3b9',CLAD)
    curtain(F,0.,-.019,3.29,11.905,1.712,12,2,'49626c',890)
    foyer(F,11.71,5.258,4.16)
    door_bank(F,0.,.067,0.,11.58,3.39,6)
    azure_canopy(F)


def tian(m):
    m.group('10 · 天山堂 / Tianshan Hall')
    F = access(m,TIAN)
    ext = -71.876
    depth = -21.781
    # East flank folds back into a lower lecture volume and a separate north bar.
    primary = axis(F,ext,-.225,36.48,depth)
    body = unary_union([primary,axis(F,14.45,depth,24.57,-51.46),
                        axis(F,-7.997,-42.31,15.49,-70.83)])
    mask = white_shell(F,body,ext,-1,-.225,depth,24.72,11.87,5.369,True)
    rear_walls(F,body,24.72,234,
               lambda x,d,s: (s==0 and d>-.8) or (s==3 and x<ext+.1))
    lecture = axis(F,24.57,depth,36.48,-51.46)
    shell(F,lecture,13.48)
    mask.append(lecture)
    S = shifted(F,36.48,-36.621,0.,.5*pi)
    S.block(0.,.012,-2.18,29.57,.214,4.326,'d1d1c9',CLAD)
    for h in (3.42,7.08):
        curtain(S,.0,.059,h,24.26,2.272,13,2,'536c7a',503+round(h))
        for i in range(14):
            S.plate((i-6.5)*24.26/13.,.112,h,.182,2.272,'e7e6e0',CLAD)
    S.block(0.,.142,12.879,30.09,.411,.266,'e5e6de',CLAD)
    regular(shifted(F,30.525,-51.46,0.,pi),11.91,13.48,3,seed=718)
    # The north classroom block is separated at ground level by the glazed link.
    north = axis(F,-71.956,-32.627,-42.35,-84.06)
    shell(F,north,24.69)
    mask.append(north)
    rear_walls(F,north,24.69,433,lambda x,d,s:s in (0,3))
    S = shifted(F,-71.956,-58.343,0.,-pi*.5)
    panel_bays(S,-25.68,25.67,[-22.14+i*6.336 for i in range(8)],1221,
               width=[4.03,4.03,4.43,5.21,5.21,5.21,5.21,5.21],cap=False)
    regular(shifted(F,-44.92,-32.627),4.96,24.69)
    glazed_link(F,-67.809,-47.416,-32.627,depth,True)
    # Plinth under the projecting corner and the west-side apron.
    paving(m,axis(F,-74.557,.18,-67.68,-21.78))
    tian_front(F)
    roofhouse(F,25.91,-8.462,24.72,14.642,7.35,2.676,True)
    roofhouse(F,-54.12,-51.465,24.69,10.34,9.86,2.43,False)
    roofhouse(F,2.53,-54.26,24.72,9.675,7.84,2.12,True)
    for x in (21.719,26.3,31.73):
        antenna(F,x,-9.78,27.566,2.98)
    green_cover(F,25.16,2.598,10.974,4.141,.073,1.128)
    mask.append(axis(F,19.56,.31,30.76,4.91))
    return mask


def tian_details(m):
    m.group('10a · 天山堂 / 壁挂设备与入口细部')
    F = TIAN.face(m)
    # Drains and occasional wall-mounted condensers, visible on the newer front.
    for i,x in enumerate((-69.29,-59.41,-47.2,-28.89,-10.63,-3.484,3.484,23.19)):
        drain(F,x,.321,-.634,23.484)
        if i in (1,3,7):
            F.block(x+.129,.262,6.166,.184,.09,1.135,'566265',METAL)
            for j in range(4):
                F.plate(x+.13,.319,6.214+j*.227,.155,.029,'acb7b3',METAL)
    for i in (0,4,7,9):
        x = -56.364+6.104*i if i<8 else (13.74 if i==9 else 26.54)
        for j in range(1,6):
            if (i+3*j)%5:
                continue
            ac(F,x+(1.031 if j%2 else -.912),.212,4.05*j-.684)
    ac(F,3.101,.287,7.481)
    for x in (-49.,-32.,12.1):
        F.block(x,-11.14,24.72,8.111,3.286,.816,'adaea6',CLAD)
        for j in range(4):
            u = x+(j-1.5)*1.78
            F.block(u,-11.44,25.536,1.458,2.06,.688,'c6cac3',METAL)
            m.col(*F.xyz(u,-11.42,26.224),.592,.048,'657476',12,m=METAL)
            grille(F,u,-10.397,25.65,1.173,.407,5)
    for s in (-1.,1.):
        planter_urn(m,F,5.32*s,3.68,TIAN.name)
        # Recessed pendant luminaires in the side openings.
        F.beam((7.54*s,.814,5.53),(7.54*s,.814,5.291),.026,'737675')
        m.col(*F.xyz(7.54*s,.814,5.142),.182,.159,'929790',8,.079,METAL)
        m.col(*F.xyz(7.54*s,.814,5.122),.165,.033,'ffecc9',8,m=LIGHT)
    notice(F,-8.524,.246,.818,1.721,1.542,True)
    notice(F,8.673,.232,.834,1.441,1.46,False)
    # The exposed west lawn, curbside cycle rank and narrow east planting trough.
    planting(m,F,14.914,2.471,-2.82,7.653,3.248,.053,TIAN.name)
    planting(m,F,-25.77,1.02,-2.27,7.377,1.397,-.138,TIAN.name,False)
    for x,d,h in [(-34.71,6.29,10),(-42.86,6.204,6),(-61.96,5.765,8),
                  (34.25,5.84,4)]:
        rank(F,x,d,h,spacing=.761,seed=int(abs(x*32)))
    # Two groups of three campus information cases in the recent aerial.
    for side in range(2):
        for k in range(3):
            x = -16.824-2.342*k-7.803*side
            # Keep an uninterrupted 2.12 m return to the upper ramp.
            # Back of the outer boards remains beyond the curb at d=4.76.
            depth=5.327
            X,Y,_ = F.xyz(x,depth)
            bot = z(X,Y)+.114-F.z
            for s in (-1,1):
                F.block(x+s*.956,depth,bot-.06,.073,.096,2.465,'475e75',METAL)
            notice(F,x,depth+.003,bot+.864,2.179,1.467,blue=False)
            F.block(x,depth,bot+2.337,2.344,.638,.091,'3b627c',METAL)
    # Shallow warm light through a few panes, against the predominantly blue curtains.
    for x,h,w in [(13.735,8.43,5.28),(-13.633,20.58,4.48)]:
        F.plate(x,-.112,h+.095,w-.133,1.979,'a39883',GLASS)
        for i in range(5):
            u = x+(i-2)*w/5.
            F.plate(u,-.092,h+.163,.952*w/5.,1.293,
                    'ac9676' if i>1 else '8d816e',GLASS)
            F.plate(u,-.081,h+1.86,.444,.041,'ffedc5',LIGHT)
    for x,d,r in [(-73.49,-3.48,.917),(-72.68,-3.91,.642),(-73.26,-4.51,.488)]:
        X,Y,_ = F.xyz(x,d)
        ball(m,(X,Y,z(X,Y)+.24*r),(r,.799*r,.642*r),'a68c6f',ROCK,8,5,.34*x)


def helan_front(F):
    # Older photos agree on the west-end vertical title and two offsets of the
    # south wall. The sheltered door bays are largely hidden in recent aerials.
    east = shifted(F,0.,4.037)
    panel_bays(east,11.448,28.99,[15.937,24.659],1628,
               height=24.51,width=5.88,pairs=True,relief=False,cap=False)
    panel_bays(east,29.04,70.237,[33.155+8.24*i for i in range(5)],1697,
               height=24.51,width=5.87,pairs=True)
    for i in range(6):
        F.plate(72.76,4.279,.105+i*4.05,4.87,.023,'b0b8b5',CLAD)
    school_window(F,73.78,4.102,20.71,1.883,2.037,1219,2,False,2)
    for i,x in enumerate((11.78,28.96,45.53,70.19)):
        drain(F,x,4.532,-.738,23.289)
    for x,h in [(15.56,18.82),(17.6,-.24),(20.34,-.17),(25.04,-.26),
                (57.54,14.91)]:
        ac(F,x,4.419,h)
    for j in range(6):
        base = .277+j*4.05
        for x in [-5.93,-1.94,.725,5.79,8.52]:
            if not j and x<5.4:
                continue
            school_window(F,x,-.116,base+.065,2.112,1.991,
                          671+55*j+round(5*x),3,False,2)
        for x in (-4.118,3.258,10.47):
            if not j and x<5.4:
                continue
            F.block(x,.023,base-.426,.228,.412,3.96,'e5e7e2',CLAD)
        F.plate(-2.34,-.161,2.79+j*4.05,27.9,.031,'bdc2ba',CLAD)
    for s in (-1.,1.):
        drain(F,3.24+s*7.293,.251,-.34,23.83)
    F.block(-12.232,-.074,-.118,8.064,.244,24.491,'e5e7e1',CLAD)
    for k,t in enumerate('贺兰堂'):
        relief_letters(F,t,-10.955,.194,19.616-k*3.917,2.393,2.393,
                       'a4947e','5a5850',.106)
    for j in range(6):
        F.plate(-12.221,.072,.173+j*4.041,8.,.022,'bfc3bb',CLAD)
    # Broad horizontal bands on the two offsets of the white facade.
    for j in range(5):
        h = 2.843+4.05*j
        l,r = (-15.917,11.42) if j else (-15.917,-5.477)
        F.plate(.5*(l+r),.094,h,r-l,.782,'d3d6d2',CLAD)
        F.plate(20.19,4.286,h,17.421,.751,'d2d6d3',CLAD)
        if j:
            F.block(-1.059,.103,h,12.925,.22,.13,'e6e7e2',CLAD)
    # The newer oblique view places the tie anchors against third-storey
    # windows. A deep, raised glass canopy shelters both storeys below it.
    foyer(F,9.31,4.795,4.16)
    door_bank(F,0.,.037,0.,9.214,3.274,5)
    curtain(F,0.,-.101,3.275,9.61,.947,9,1,'456373',189)
    for s in (-1.,1.):
        x = s*5.312
        F.block(x,1.344,-.013,.712,2.77,7.874,'c7c7ba',CLAD)
        F.block(x,4.067,.008,.319,.482,7.859,'97a8a9',METAL)
        for j in range(10):
            F.plate(x,2.745,.711+j*.705,.718,.026,'969c99',CLAD)
        F.block(x,2.82,2.362,.193,.125,.43,'f7edd4',LIGHT)
        planter_urn(F.m,F,s*4.469,3.32,HELAN.name)
    F.block(0.,3.089,7.931,12.52,6.239,.103,'729096',GLASS,cap='91a5a7')
    for i in range(13):
        F.block((i-6)*1.031,3.078,7.806,.084,6.317,.156,'9caaad',METAL)
    for d in (.01,2.765,4.132,6.175):
        F.block(0.,d,7.766,12.731,.13,.207,'9ba9aa',METAL)
    for i in range(-2,3):
        x = i*3.016
        F.beam((x,.238,9.934),(x,5.944,8.057),.047,'9da8a8',6)
        F.block(x,.183,9.802,.234,.267,.229,'7c8384',METAL)
        F.block(x,5.938,7.976,.183,.244,.142,'9ca5a1',METAL)
    for x in (-3.41,-1.517,1.517,3.41):
        F.block(x,3.932,7.702,.147,1.061,.091,'fbefd5',LIGHT)
    F.block(0.,1.318,4.211,10.212,2.892,.175,'aeb2a7',METAL)
    led_sign(F,0.,2.711,3.438,9.748,.706)
    notice(F,-7.083,.18,.842,1.524,1.51,True)
    green_cover(F,-11.477,3.43,7.538,4.112,-.057,1.339)


def helan(m):
    m.group('13 · 贺兰堂 / Helan Hall')
    F = access(m,HELAN)
    front = 4.037
    ext = 75.067
    back = -14.372
    h = 24.51
    body = unary_union([axis(F,-16.48,-.205,6.829,-48.52),
                        axis(F,-14.61,-.205,15.563,back),
                        axis(F,11.448,front,ext,back)])
    mask = white_shell(F,body,ext,1,front,back,h,9.55,4.866,False)
    rear_walls(F,body,h,255,lambda x,d,s: (s==0 and d>-.32) or (s==1 and x>74.9))
    # The north wing has a staggered southern end with a projecting observation bay.
    north = unary_union([axis(F,51.32,-24.967,74.44,-80.95),
                        axis(F,33.817,-61.227,64.36,-80.95)])
    shell(F,north,h)
    mask.append(north)
    rear_walls(F,north,h,653,lambda x,d,s: s==1 and x>74.2)
    S = shifted(F,74.44,-52.962,0.,pi*.5)
    panel_bays(S,-27.914,-20.185,[-23.78],2814,width=4.52,pairs=True,relief=False,cap=False)
    panel_bays(S,-20.16,18.908,[-16.28+i*7.823 for i in range(5)],2767,
               width=5.594,pairs=True)
    panel_bays(S,18.92,27.946,[23.19],2673,width=4.66,pairs=True,relief=False,cap=False)
    S.block(10.91,1.163,3.862,3.81,2.268,3.68,'e5e5de',CLAD)
    S.block(10.91,1.31,7.569,4.32,2.66,.15,'dcded8',CLAD)
    curtain(S,10.91,2.344,4.244,3.335,2.973,4,2,'42616c',166)
    glazed_link(F,52.08,71.35,-24.967,back,False)
    paving(m,axis(F,70.28,front,77.77,back))
    helan_front(F)
    roofhouse(F,-7.26,-14.5,h,9.69,7.22,2.39,False)
    roofhouse(F,43.92,-8.07,h,11.332,7.81,1.946,True)
    # Fans, light-coloured cooling cabinets and square external extract ducts.
    for i in range(8):
        x = 23.87+i*4.262
        y = -2.811
        F.block(x,y,h,2.746,2.469,.684,'bcc0b5',METAL)
        m.col(*F.xyz(x,y,h+.684),.961,.177,'538176',12,.823,METAL)
        m.col(*F.xyz(x,y,h+.861),.772,.154,'3f6f68',12,.567,METAL)
        m.col(*F.xyz(x,y,h+1.015),.459,.029,'354d47',12,m=METAL)
    for i in range(5):
        x = 12.602+3.294*i
        y = -7.033
        F.block(x,y,h,3.061,4.336,2.728,'d7dfdc',CLAD)
        F.block(x,y,h+2.728,3.246,4.451,.162,'ebede6',METAL)
        grille(F,x,y+2.189,h+.511,2.454,1.981,12,'b2c0bc')
        for d in (-6.201,-7.906):
            m.col(*F.xyz(x,d,h+2.892),.79,.23,'5a7d79',12,.70,METAL)
            m.col(*F.xyz(x,d,h+3.122),.659,.072,'4a645e',12,.492,METAL)
    for d in (-6.343,-8.832):
        F.beam((10.148,d,h+.876),(29.625,d,h+.876),.133,'a6b1ac',8)
    W = shifted(F,-16.48,-.205,0.,-.5*pi)
    for i in range(4):
        u = -10.016-i*9.431
        W.block(u,.429,-1.81,1.014,.775,h+2.011,'bbc2c0',METAL)
        W.block(u,-.31,h+.194,1.02,2.251,.642,'d5d8d5',METAL)
        W.block(u,-1.291,h,1.01,.27,.37,'a6aead',METAL)
        for j in range(10):
            W.block(u,.429,-.256+j*2.653,1.078,.827,.114,'8f9899',METAL)
    # The snow oblique shows the last title panel extending well above
    # its sixth window band. Two slots in the return admit light onto
    # the roof. Keep the intermediate sky visible through both.
    for side in (-16.13,11.04):
        F.block(side,-4.782,h-.31,.48,9.79,2.98,'e8e9e6',CLAD)
        F.block(side,-4.782,h+2.67,.62,9.969,.139,'cdd1cc',CLAD)
    F.block(-10.87,-.291,h-.167,10.84,.57,2.81,'e7e9e6',CLAD)
    F.block(-2.63,-.31,h+2.413,27.31,.676,.316,'e5e6e3',CLAD)
    F.block(2.68,-.41,h+1.014,16.44,.463,.363,'e4e6e3',CLAD)
    for x in (-5.23,1.63,10.61):
        F.block(x,-.29,h+.03,.553,.647,2.51,'e3e4e2',CLAD)
    F.beam((10.43,-.47,h+1.28),(1.77,-2.39,h+2.48),.143,'dadfd9',4,CLAD)
    # Small oblong openings and a skeletal stair-head surround along the west end.
    for x in (-6.736,-.443,5.884):
        F.plate(x,.052,23.626,5.933,.564,'8b9492',CLAD)
        F.plate(x,.073,23.699,5.815,.398,'cdd8d6',GLASS)
        for j in range(5):
            F.plate(x+(j-2)*1.143,.082,23.656,.056,.435,'9ea6a2',METAL)
    for x in (-7.196,7.14):
        F.block(x,-2.582,h,.38,4.895,.568,'dde1da',CLAD)
    F.block(0.,-.338,h+.368,14.613,.411,.428,'e5e8e4',CLAD)
    roofhouse(F,56.785,-67.539,h,9.687,10.425,2.029,True)
    for i in range(3):
        x = 53.274+i*8.521
        F.block(x,-51.047,h,.537,15.86,.422,'a1a8a4',METAL)
    mask.append(axis(F,-15.424,1.172,-7.548,5.704))
    planting(m,F,-8.615,7.31,-2.79,3.925,2.241,-.383,HELAN.name)
    rank(F,23.467,8.63,6,seed=4)
    rank(F,63.777,8.352,5,seed=8)
    for k in range(7):
        x = 30.1+k*3.059
        # Mark only the parking spaces visible along the east wing.
        p = [F.xyz(x,v)[:2] for v in (5.421,10.32)]
        m.path(p,.08,lambda x,y:z(x,y)+.12,'ede0c5',PATH,.67)
    return mask
