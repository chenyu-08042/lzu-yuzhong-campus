"""Window reveals, sheltered thresholds, service fittings and bicycle bays.

Solid objects use local facade coordinates. Glass is a shallow reflective
surface. No photograph is embedded and no occupied room is reconstructed.
"""
from math import pi, cos, sin, ceil
from random import Random
from common import (Face, z, tone, sweep, Polygon, METAL, CLAD, GLASS, MASON,
                    LIGHT, SOIL, PATH, SCREEN, BRICK)
from teaching import skin, fascia, tile_floor, rental_sites

WHITE = 'e2e4df'
EDGE = 'd0d2cb'
SASH = '717d80'
INK = '2e393f'


def shifted(F,x,d,z0=0.,angle=0.):
    return Face(F.m,*F.xyz(x,d,z0),F.a+angle)


def axis(F,x1,d1,x2,d2):
    return Polygon([F.xyz(x,d,0.)[:2] for x,d in
                    ((x1,d1),(x2,d1),(x2,d2),(x1,d2))])


def shell(F, polygon, h, finish=WHITE, roof='a9aaa2', base=-3.9, edge=EDGE):
    """Shell with coping and a setback drainage channel, including any courts."""
    m = F.m
    m.extrude(polygon,F.z+base,h-base,finish,CLAD,roof=roof)
    rim = polygon.buffer(.093,join_style=2)
    m.extrude(rim.difference(polygon.buffer(-.228,join_style=2)),F.z+h,
              .29,finish,CLAD,roof=edge)
    m.extrude(polygon.buffer(-.23,join_style=2).difference(
              polygon.buffer(-.46,join_style=2)),F.z+h+.002,.016,'737b79',METAL)


def grille(F,x,d,h,w,b,n,c='728083'):
    F.plate(x,d,h,w,b,'3d474a',METAL)
    for j in range(n):
        F.plate(x,d+.013,h+b*(j+.11)/n,w,.56*b/n,c,METAL)


def drain(F,x,d,low,high):
    F.beam((x,d,low+.27),(x,d,high),.061,'8e9695',7)
    F.beam((x,d,low+.29),(x,d+.18,low+.06),.062,'8c9797',7)
    F.beam((x,d,high-.06),(x,d-.245,high+.12),.064,'909a98',6)
    for j in range(ceil((high-low-.22)/3.85)):
        F.block(x,d-.032,low+.58+3.85*j,.157,.198,.061,'bdc3c0',METAL)


def ac(F,x,d,h):
    F.block(x,d+.198,h,.941,.386,.585,'d8dbd2',METAL)
    F.beam((x+.116,d+.389,h+.293),(x+.116,d+.418,h+.293),.225,'65737a',14)
    for j in range(5):
        F.plate(x+.116,d+.428,h+.13+j*.083,.416,.019,'c3c8c3',METAL)
    grille(F,x-.259,d+.397,h+.091,.175,.402,7,'a5abad')
    for side in (-1.,1.):
        F.block(x+.295*side,d+.22,h-.052,.063,.482,.053,'777f7e',METAL)
    F.beam((x-.426,d+.13,h+.26),(x-.546,d+.096,h+.251),.029,'b6beb8')
    F.beam((x-.546,d+.096,h+.251),(x-.56,d+.025,h-.425),.029,'bdc6bf')


def awning_pane(F,x,d,h,w,v,tilt=.33,glass='38556b'):
    """Projected top-hung opening with both exposed sides and aluminium trim."""
    F.plate(x,d+.009,h,w,v,'19252e',MASON)
    l,r = x-.5*w,x+.5*w
    p = F.xyz
    a,b,c,e = p(l,d+tilt,h+.05),p(r,d+tilt,h+.05),p(r,d+.028,h+v),p(l,d+.028,h+v)
    F.m.quad(a,b,c,e,glass,GLASS)
    for u,t in [(a,b),(a,e),(b,c)]:
        F.m.beam(u,t,.021,'59666e',4,METAL)
    for u in (l+.04,r-.04):
        F.beam((u,d+.018,h+.23*v),(u,d+tilt*.67,h+.33*v),.011,'b8c3c2',4)


def curtain(F,x,d,h,w,v,nx,ny,c='486578',seed=0,frame='56666e',bar=.028,
            open_lights=(),bands=()):
    r = Random(seed)
    F.plate(x,d,h,w,v,'243742',GLASS)
    for j in range(ny):
        for k in range(nx):
            a = x+w*((k+.5)/nx-.5)
            y = h+j*v/ny
            b = r.uniform(.93,1.065)*(.86+.23*j/ny)
            tone0 = tone(c,b)
            if (k,j) in open_lights:
                awning_pane(F,a,d+.011,y+.016,w/nx-.038,v/ny-.04,
                            min(.36,.3*v/ny),tone0)
            else:
                F.plate(a,d+.014,y+bar*.5,w/nx-bar,v/ny-bar,tone0,GLASS)
    for j in bands:
        F.block(x,d+.073,h+v*j/ny-.071,w+.051,.18,.144,frame,METAL)


def reveal(F,x,d,h,w,v,depth=.173,stone='b7b9af',sill=True):
    """Four real reveals around a recessed window. d is the glass plane."""
    for s in (-1,1):
        u = x+s*w*.5
        fascia(F,u,d+.005 if s>0 else d+depth,u,d+depth if s>0 else d+.005,
               h+v,h+v,h,h,tone(stone,.91 if s<0 else 1.01))
    skin(F,x-w*.5,x+w*.5,d+.001,d+depth,h,h,tone(stone,1.13),CLAD)
    p = F.xyz
    F.m.quad(p(x-.5*w,d,h+v),p(x+.5*w,d,h+v),p(x+.5*w,d+depth,h+v),
             p(x-.5*w,d+depth,h+v),tone(stone,.67),CLAD)
    if sill:
        F.block(x,d+depth-.035,h-.079,w+.105,.193,.076,tone(stone,1.08),CLAD)


def school_window(F,x,d,h,w,v,seed,div=4,folds=False,detail=1,frame=SASH):
    """Irregular pairs of partly drawn curtains, high fanlights and open leaves."""
    r = Random(seed)
    glass = r.choice(('526979','516779','526a73','435967','5a707b','4f6470'))
    F.plate(x,d,h,w,v,INK,GLASS)
    F.plate(x,d+.017,h+.067,w-.123,v-.128,glass,GLASS)
    if folds:
        # The lower floors have stronger blue curtains in the recent close view.
        fabric = (r.choice(('4779aa','6591af','6697ac','436f9e','507e99'))
                  if h<10. else r.choice(('90a9bf','8faaba','6f96b4','7196ae','758fa9')))
        for s in (-1.,1.):
            width = r.uniform(.21,.477)*w
            if r.random()<.27:
                width *= .24
            n = max(2,round(width/.182))
            for j in range(n):
                def edge(k):
                    u = x+s*(.5*w-.076-width*k/n)
                    return u, d+.039+.023*(k%2)
                l,b = edge(j)
                e,p = edge(j+1)
                slant = .025*s*(j+1)/n
                if s>0:
                    l,e,b,p = e,l,p,b
                col = tone(fabric,r.uniform(.76,.95)+.17*(j%2))
                F.m.quad(F.xyz(l,b,h+.079),F.xyz(e,p,h+.079),
                         F.xyz(e+slant,p,h+v-.088),F.xyz(l+slant,b,h+v-.088),col,CLAD)
    elif r.random()<.38 and detail:
        i = r.uniform(.16,.39)
        F.plate(x+r.choice([-1,1])*(.4-.5*i)*w,d+.03,h+.107,w*i,v-.224,
                r.choice(['7c999e','7b8c94','8fa8a9']),GLASS)
    transom = h+.712*v
    if detail>1 and seed%13 in (2,7):
        # One dark sash in a run of closed windows.
        xx = x+w*((div//2+.5)/div-.5)
        F.plate(xx,d+.073,h+.057,w/div-.039,transom-h-.053,'253338',GLASS)
        if seed%13==2:
            F.plate(xx,d+.084,transom-.20,w/div*.64,.032,'ffefcf',LIGHT)
    if detail>1:
        reveal(F,x,d+.027,h,w,v,.18,sill=False)
    for i in range(0 if detail>1 else 1,div+1 if detail>1 else div):
        u = x+w*(i/div-.5)
        F.plate(u,d+.092 if detail>1 else d+.048,h,.046 if i in (0,div) else .039,v,frame,METAL)
    F.plate(x,d+.099 if detail>1 else d+.055,transom,w,.054,frame,METAL)
    if detail>1:
        F.plate(x,d+.089,h+v-.05,w,.048,'586366',METAL)
        F.block(x,d+.122,h-.071,w+.112,.224,.071,'d2d4d0',CLAD)


def panel_bays(F,left,right,centres,seed,pitch=4.05,height=24.72,
               width=4.66,pairs=False,ground=.33,relief=True,cap=True,depth=.02):
    """Principal white teaching elevations with independent piers and spandrels."""
    x = .5*(left+right)
    r = Random(seed)
    v = 2.15 if not pairs else 1.98
    F.plate(x,depth+.097,-3.28,right-left,ground+3.28,'d9d9d3',CLAD)
    F.plate(x,depth+.12,-3.48,right-left,2.85,'c1bdb3',CLAD)
    for j in range(6):
        bottom = ground+j*pitch
        h2 = height if j==5 else bottom+pitch
        F.plate(x,depth+.211,bottom+v,right-left,h2-bottom-v,
                tone(WHITE,r.uniform(.987,1.018)),CLAD)
        u = left
        for i,xc in enumerate(centres):
            w = width if not isinstance(width,(tuple,list)) else width[i]
            if j==5:
                w *= .865
            if pairs:
                dx = w*.5+.15
                lights = [(xc-dx*.5,w*.5-.15),(xc+dx*.5,w*.5-.15)]
            else:
                lights = [(xc,w)]
            for k,(centre,lw) in enumerate(lights):
                if centre-lw*.5-u>.003:
                    F.plate((centre-lw*.5+u)*.5,depth+.215,bottom,
                            centre-lw*.5-u,v,WHITE,CLAD)
                school_window(F,centre,depth,bottom,lw,v,seed+101*j+43*i+3*k,
                              3 if pairs else 5,not pairs,2)
                u = centre+lw*.5
        if right-u>.003:
            F.plate((u+right)*.5,depth+.215,bottom,right-u,v,WHITE,CLAD)
        if relief and j<5:
            F.block(x,depth+.216,bottom+v+.23,right-left,.273,.122,'dbded8',CLAD)
            F.block(x,depth+.219,bottom+v+.408,right-left,.264,.074,'ebeee7',CLAD)
        else:
            F.plate(x,depth+.232,bottom+v+.69,right-left,.021,'b8bcb6',CLAD)
    if relief:
        for i in range(len(centres)+1):
            if i==0:
                xc = left
            elif i==len(centres):
                xc = right
            else:
                xc = .5*(centres[i-1]+centres[i])
            F.block(xc,depth+.219,-.57,.264,.39,5*pitch+ground+.559,'e7e9e4',CLAD)
    if cap and len(centres):
        spacing = (right-left)/len(centres)
        for xc in centres:
            F.plate(xc,depth+.225,height-.465,spacing*.83,.231,'9faaa8',CLAD)
            F.plate(xc,depth+.233,height-.44,spacing*.799,.132,'d6e2e3',GLASS)
            F.block(xc,depth+.225,height-.528,spacing*.889,.17,.07,'f0f1ec',CLAD)


def regular(F,w,h,levels=6,style='white',seed=1,bottom=0.,pace=4.83,avoid=None):
    """Lower-cost secondary elevations. No windows on blind bridge abutments."""
    if w<2.24:
        return
    count = max(1,round((w-1.3)/pace))
    pitch = (w-1.16)/count
    dz = (h-bottom-.58)/levels
    qin = style=='sand'
    brick = style=='brick'
    base = 'a49481' if qin else ('804337' if brick else 'bfbcb1')
    F.plate(0.,.046,bottom-3.84,w,4.11,base,CLAD)
    for j in range(levels):
        h0 = bottom+j*dz
        high = min(2.57,.55*dz)
        if qin:
            F.plate(0.,.066,h0+.013,w,.54,'978f81',CLAD)
        elif brick:
            F.plate(0.,.05,h0+.043,w,.153,'cb8160',BRICK)
        else:
            F.plate(0.,.032,h0+.414,w,.023,'c4c5bb',CLAD)
        for i in range(count):
            u = pitch*(i-.5*(count-1))
            if avoid and avoid(u,h0):
                continue
            wide = (.59 if qin else (.74 if brick else .70))*pitch
            school_window(F,u,.042,h0+.24*dz,wide,high,seed+9*i+31*j,
                          3 if wide>2.75 else 2,False,0,('627273' if qin else 'a4b3b4'))
            if j<2 or qin and i%4==0:
                F.plate(u,.105,h0+.24*dz-.091,wide+.178,.086,'c3c2b6',CLAD)
    if count>=3:
        if qin or brick:
            F.block(0.,.081,h-.225,w+.1,.43,.39,'a15a43' if qin else '794639',BRICK)
        for i in range(0,count+1,2 if qin else 3):
            u = pitch*(i-.5*count)
            F.block(u,.081,bottom+.23,.191,.266,h-bottom-.079,
                    'dbd5c5' if qin else ('954d3e' if brick else WHITE),CLAD)


def roofhouse(F,x,d,h,w,b,high=1.97,glass=True):
    F.block(x,d,h,w,b,high,'e1e1d9',CLAD)
    F.block(x,d,h+high,w+.41,b+.41,.168,'eae9df',CLAD,cap='bcbcb4')
    for i in range(max(1,int(w/2.6))):
        n = max(1,int(w/2.6))
        u = x+(i-.5*(n-1))*(w-.72)/n
        if glass:
            F.plate(u,d+b*.5+.042,h+.51,1.22,high-.88,'496070',GLASS)
            F.plate(u,d+b*.5+.055,h+.51,.052,high-.88,'bec6c5',METAL)
        else:
            grille(F,u,d+b*.5+.043,h+.52,1.22,high-.91,5)


def antenna(F,x,d,h,height=5.1):
    F.beam((x,d,h),(x,d,h+height),.066,'696f70',6)
    for s in (-1,1):
        F.beam((x,d,h+height*.68),(x+s*1.83,d+1.36,h+.06),.018,'808584',4)
        F.beam((x,d,h+height*.79),(x+s*.42,d,h+height*.79),.038,'848683')
        F.block(x+s*.42,d,h+height*.635,.198,.229,1.09,'c8ccca',METAL)


def door_bank(F,x,d,z0,w,h,n=4,opened=True,metal='b6beb9'):
    """Paired aluminium doors; the centre is an open, walkable threshold."""
    nr = 2*n
    step = w/nr
    trans = min(2.72,h-.34)
    for i in range(nr):
        u = x+(i-(nr-1)*.5)*step
        F.plate(u,d,z0+trans,step-.03,h-trans,'365363',GLASS)
        F.block(u,d+.038,z0+trans,step+.014,.109,.089,metal,METAL)
        if opened and i in (n-1,n):
            angle = pi*.5*(1 if i==n-1 else -1)
            side = -1 if i==n-1 else 1
            L = shifted(F,x+side*step,d-step*.49,0.,angle)
            u0,dep = 0.,0.
        else:
            L = F
            u0,dep = u,d
        L.plate(u0,dep,z0+.075,step-.051,trans-.122,'354b59',GLASS)
        for s in (-1,1):
            L.block(u0+s*(.5*step-.025),dep+.046,z0+.027,.052,.086,trans-.043,metal,METAL)
        for hh,height,c in [(.044,.168,'828987'),(1.129,.078,'e0dfd8'),
                            (trans-.09,.067,'8d9795')]:
            L.block(u0,dep+.077,z0+hh,step-.04,.103,height,c,METAL)
        pos = u0+(1 if i%2==0 else -1)*(.5*step-.156)
        L.beam((pos,dep+.227,z0+.74),(pos,dep+.227,z0+1.53),.023,'d9d9cc',6)
        for hh in (.811,1.455):
            L.beam((pos,dep+.08,z0+hh),(pos,dep+.227,z0+hh),.021,'a6ada9',5)
        L.block(u0,dep+.102,z0+trans-.2,.289,.111,.092,'727e7f',METAL)
    for i in range(nr+1):
        u = x+(i-n)*step
        F.block(u,d+.045,z0+trans,.059,.13,h-trans,'8d9897',METAL)
    for i in range(0,nr+1,2):
        if opened and i==n:
            continue
        u = x+(i-n)*step
        F.block(u,d+.01,z0,.096,.172,trans,'929d9c',METAL)
    F.block(x,d+.041,z0+h-.097,w+.142,.182,.128,metal,METAL)


def notice(F,x,d,h,w=1.29,v=1.57,blue=False):
    F.block(x,d,h,w,.116,v,'636d6d',METAL)
    F.plate(x,d+.069,h+.055,w-.112,v-.106,'dfdbcd',CLAD)
    F.plate(x,d+.078,h+v*.77,w-.16,v*.167,'36688c' if blue else '96584c',CLAD)
    if w>=1.16:
        F.type('兰州大学',x,d+.09,h+v*.852,min(.14,v*.119),.211,'faf1da')
    for j in range(2):
        u = x+(.5*j-.25)*(w-.174)
        F.plate(u,d+.08,h+.099,w*.39,v*.601,'eeeade',CLAD)
        for k in range(6):
            F.plate(u,d+.089,h+.16+.071*v*k,w*(.29 if k%3 else .24),.017,'88908d',CLAD)
        if blue:
            F.plate(u,d+.091,h+v*.529,w*.296,.138*v,'9fbdc8',CLAD)


def foyer(F,w,depth,h,back=0.,name='兰州大学'):
    """A shallow lobby framed by the building shell; starts behind the doors."""
    end = back-depth
    mid = (back+end)*.5
    tile_floor(F,-w*.5,w*.5,end,back,c='d5c3a6',step=1.12)
    F.block(0.,end-.07,0.,w,.135,h,'e2d4c0',CLAD)
    F.block(0.,mid,h,w,depth,.13,'d7d5c6',CLAD)
    F.plate(0.,end+.027,1.07,w*.54,1.72,'996043',CLAD)
    F.plate(0.,end+.04,1.15,w*.54-.162,1.562,'a06848',CLAD)
    F.type(name,0.,end+.067,1.986,.46,.79,'f6d597')
    F.block(0.,mid,h-.098,.185,depth,.12,'c2b197',METAL)
    for s in (-1.,1.):
        F.block(s*.5*w,mid,0.,.104,depth,h,'dfd6bd',CLAD)
        F.block(s*(.5*w-.057),mid,.0,.062,depth,.956,'ba987c',CLAD)
        F.block(s*(.5*w-.081),mid,.9,.101,depth,.095,'956b4d',CLAD)
        F.block(s*(w*.5-.072),mid,0.,.122,depth,.13,'775742',CLAD)
        for j in range(4):
            u = w*s*.236
            d = back-depth*(j+.5)/4
            F.block(u,d,h-.099,1.36,.454,.104,'bebeb4',METAL)
            F.block(u,d,h-.111,1.22,.334,.023,'fff1c1',LIGHT)
        wall = shifted(F,s*(.5*w-.123),mid,0.,-s*pi*.5)
        notice(wall,0.,.079,1.13,1.48,1.22,s<0)
        F.block(s*(w*.5-1.05),end+.79,0.,.63,.515,1.36,'888d8c',METAL)
        F.block(s*(w*.5-1.05),end+.79,1.295,.744,.46,.431,'ddd9ca',METAL)
        F.plate(s*(w*.5-1.05),end+1.032,1.331,.627,.335,'436582',SCREEN)
    skin(F,-1.28,1.28,back-1.13,back-.036,.011,.011,'824434')
    for j in range(7):
        skin(F,-1.21,1.21,back-.995+.136*j,back-.972+.136*j,
             .016,.016,'955341')


def led_sign(F,x,d,h,w,v):
    F.block(x,d,h,w,.235,v,'352929',METAL)
    F.plate(x,d+.132,h+.067,w-.131,v-.135,'40181b',SCREEN)
    cap = min((w-.43)/12.,v*.76)
    F.type('自强不息  独树一帜',x,d+.148,h+.494*v,cap,(w-.27)/11.48,'fa4d33')


def planting(m,F,x,d,h,length,breadth,top,zone,flowers=True):
    """Retaining ledge, planting soil, drifts of hedging and seasonal flowers."""
    width = min(.161,min(length,breadth)*.16)
    F.block(x,d,h,length,breadth,top-h-.133,'b5ad98',CLAD)
    for i in (-1.,1.):
        F.block(x,d+i*(breadth*.5-width*.5),top-.14,length,width,.147,'dad3c1',CLAD)
        F.block(x+i*(length*.5-width*.5),d,top-.14,width,breadth-2.*width,.147,
                'd1ceb9',CLAD)
    skin(F,x-.5*length+width,x+.5*length-width,d-.5*breadth+width,
         d+.5*breadth-width,top-.064,top-.064,'604730',SOIL)
    if not hasattr(m,'plants'):
        return
    r = Random(round(1000*x+275*d))
    n = max(1,round((length-.35)/.815))
    for j in range(n):
        u = x+(length-.301)*((j+.5)/n-.5)+r.uniform(-.06,.06)
        X,Y,Z = F.xyz(u,d-.123*breadth,top-.117)
        height = r.uniform(.68,.86)
        m.plants.append(['box' if j%6!=2 else 'barberry',X,Y,Z,height,1.06/height,
                         '教学前庭·'+zone])
        if flowers:
            X,Y,Z = F.xyz(u,d+.234*breadth,top-.082)
            m.plants.append([('gold','scarlet','pink')[j//3%3],X,Y,Z,
                             r.uniform(.36,.53),1.85,'教学前庭·'+zone])


def planter_urn(m,F,x,d,zone):
    profile = [(0.,.356,'cec4af'),(.074,.292,'cec4af'),(.324,.17,'ede3c9'),
               (.324,.21,'c4bba7'),(.397,.19,'c4bba7'),(.479,.204,'ebe2cd'),
               (.684,.464,'e4d8be'),(.803,.525,'ede3d0'),(.803,.558,'cfbfa3'),
               (.864,.546,'cfbfa3'),(.864,.494,'d9d0c2'),(.813,.489,'b5a893')]
    n = 14
    def point(i,h,r):
        return F.xyz(x+r*cos(2*pi*i/n),d-r*sin(2*pi*i/n),h)
    for (h,r,_),(v,t,c) in zip(profile,profile[1:]):
        for i in range(n):
            m.quad(point(i,h,r),point(i+1,h,r),point(i+1,v,t),point(i,v,t),c,CLAD)
    m.surface([point(j,.813,.489) for j in range(n)],[(0,j,j+1) for j in range(1,n-1)],
              '60442e',SOIL)
    if hasattr(m,'plants'):
        for j in range(4):
            X,Y,Z = F.xyz(x+.193*cos(j*pi*.5),d+.19*sin(j*pi*.5),.835)
            m.plants.append(['scarlet' if j%3 else 'gold',X,Y,Z,.319,1.55,
                             '教学前庭·'+zone])


def wheel(F,x,h,r,spokes=9):
    """Double-sided spoked wheel with a tyre, inner rim and hub."""
    n = 20
    def pt(i,d,a):
        t = i*2.*pi/n
        return F.xyz(x+a*cos(t),d,h+a*sin(t))
    for i in range(n):
        a,b = i,i+1
        for dr1,rr1,dr2,rr2,c in [
            (-.022,r-.043,-.022,r-.008,'292d32'),
            (-.022,r-.008,.022,r-.008,'343639'),
            (.022,r-.008,.022,r-.045,'252a2d'),
            (.022,r-.045,-.022,r-.043,'aeb7b4')]:
            F.m.quad(pt(a,dr1,rr1),pt(b,dr1,rr1),pt(b,dr2,rr2),pt(a,dr2,rr2),c,METAL)
    for j in range(spokes):
        u = j*n/spokes
        F.m.quad(pt(u,-.004,r-.041),pt(u+.026,-.004,r-.041),
                 pt(u+1.,.013,.012),pt(u+1.,-.009,.012),'b0bbbf',METAL)
    F.beam((x,-.057,h),(x,.057,h),.037,'666f71',6)


def bicycle(F,x,d,h,yaw,i):
    A = shifted(F,x,d,h,yaw)
    col = ('267a94','a64d39','b9c0bf','e4a519','364651','388276','d0aa3e','464b50')[i%8]
    dark = '374143'
    radius = .331 if i%3 else .297
    for x0 in (-.526,.538):
        ground = z(*A.xyz(x0,0.)[:2])+.114-A.z
        wheel(A,x0,radius-.008+ground,radius)
    for u,v,r,c in [
        ((-.526,0.,radius),(-.132,0.,.752),.018,col),
        ((-.526,0.,radius),(-.04,0.,.296),.018,col),
        ((-.04,0.,.296),(-.142,0.,.817),.025,col),
        ((-.04,0.,.296),(.334,0.,.666),.027,col),
        ((-.123,0.,.713),(.328,0.,.68-.191*(i%2)),.021,col),
        ((.538,0.,radius),(.32,0.,.771),.021,col),
        ((.328,0.,.759),(.29,0.,.932),.016,'8e9c9c'),
        ((.29,-.266,.932),(.29,.266,.932),.017,'879697'),
        ((-.073,0.,.308),(-.227,.126,.008),.013,dark),
        ((-.04,-.115,.292),(-.04,.115,.292),.015,dark)]:
        A.beam(u,v,r,c,4)
    A.block(-.15,0.,.812,.255,.167,.072,dark,METAL)
    for s in (-1,1):
        A.block(.282,s*.217,.917,.073,.125,.048,dark,METAL)
        A.block(-.04,s*.118,.273,.127,.065,.024,dark,METAL)
    if i%3:
        basket(A,.508,.694)
    else:
        A.block(-.559,0.,.655,.409,.14,.041,'687373',METAL)
        for k in (-1.,1.):
            A.beam((-.536,.042*k,radius),(-.69,.058*k,.663),.012,'697476',4)


def rank(F,x,d,n,spacing=.805,seed=5):
    r = Random(seed)
    for j in range(n):
        u = x+(j-(n-1)*.5)*spacing+r.uniform(-.054,.054)
        v = d+r.uniform(-.093,.093)
        X,Y,_ = F.xyz(u,v,0.)
        level = z(X,Y)+.114-F.z
        bicycle(F,u,v,level,1.273+r.uniform(-.237,.22),seed+3*j)
    # Galvanized low hoop and two intermediate anchor posts.
    chain = []
    for j in range(n//4+2):
        u = x+(j/(n//4+1)-.5)*(n+.6)*spacing
        v = d-.866
        X,Y,_ = F.xyz(u,v,0.)
        h = z(X,Y)+.114-F.z
        F.block(u,v,h,.182,.126,.044,'889494',METAL)
        F.beam((u,v,h),(u,v,h+.57),.034,'7b898a',6)
        chain.append(F.xyz(u,v,h+.57))
    sweep(F.m,chain,[.037]*len(chain),'a2acab',n=6)


def basket(F,x,z0):
    """Open tapered basket with a separate carrier and a mesh of narrow strips."""
    F.block(x-.027,0.,z0-.047,.375,.129,.049,'545e62',METAL)
    F.beam((x-.201,0.,z0-.029),(x-.045,0.,z0-.197),.014,'6c7777',4)
    F.block(x,0.,z0-.009,.231,.261,.018,'3d464b',METAL)
    def edge(z,t):
        return (x+(.1145+.038*t)*cos(z),(.13+.047*t)*sin(z),z0+.184*t)
    # The light rim and horizontal rods follow the four corners.
    for j in range(4):
        start = j*pi*.5
        def point(t,f):
            a,b = edge(start,t),edge(start+.5*pi,t)
            return F.xyz(*(p+f*(q-p) for p,q in zip(a,b)))
        for k in range(4):
            f = .25*k
            F.m.quad(point(.0,f),point(.0,f+.049),point(1.,f+.029),
                     point(1.,f),'687479',METAL)
        for h,w in ((.099,.078),(.488,.064),(.897,.1)):
            F.m.quad(point(h,0.),point(h,1.),point(h+w,1.),point(h+w,.0),
                     'a3abaa' if h>.8 else '545e61',METAL)


def scooter(F,x,d,h,yaw,index):
    """Low-step utility cycle with a yellow body, wire basket and centre stand."""
    A = shifted(F,x,d,h,yaw)
    shade = ('eaaa24','edb22e','e3a229','e5b643')[index%4]
    for x0 in (-.474,.521):
        g = z(*A.xyz(x0,0.)[:2])+.114-A.z
        wheel(A,x0,.211+g,.219,spokes=6)
        A.beam((x0,-.038,.211),(x0,.038,.211),.094,shade,8)
    A.block(-.044,0.,.176,.736,.319,.112,shade,METAL,cap='67645e')
    A.block(-.293,0.,.249,.203,.312,.329,shade,METAL)
    A.block(-.38,0.,.482,.461,.309,.137,shade,METAL)
    A.block(-.294,0.,.594,.396,.267,.106,'404448',METAL)
    A.block(-.536,0.,.41,.221,.224,.086,shade,METAL)
    A.block(-.636,0.,.428,.061,.17,.058,'c74335',LIGHT)
    for s in (-1.,1.):
        A.beam((-.505,.092*s,.215),(-.304,.125*s,.311),.032,shade,5)
        A.beam((.521,.068*s,.211),(.417,.076*s,.534),.028,'748082',5)
        A.beam((-.216,.098*s,.237),(-.304,.149*s,.008),.016,'5c6061',4)
        A.block(.303,.244*s,.901,.082,.127,.043,'494d51',METAL)
    sweep(A.m,[A.xyz(*p) for p in [(.233,0.,.239),(.433,0.,.417),(.386,0.,.753),
                                    (.337,.0,.913)]],[.068,.098,.061,.033],shade,n=7)
    A.beam((.303,-.296,.918),(.303,.296,.918),.023,'808987',6)
    A.block(.336,0.,.837,.143,.226,.119,shade,METAL)
    A.block(.418,0.,.864,.025,.165,.068,'ecedd8',LIGHT)
    basket(A,.563,.565)


def rental_lane(m):
    """A short band opposite the red entrance. Leave both crossings open."""
    from streets import pave
    for F,n in rental_sites(m):
        w = .405*n+.32
        pave(m,axis(F,-w,-.968,w,-.902),.119,'d1b45e',PATH)
        for u in (-w,w-.065):
            pave(m,axis(F,u,-.902,u+.065,.861),.119,'d1b45e',PATH)
        r = Random(int(F.x*157.1))
        for j in range(n):
            u = (j-.5*(n-1))*.809+r.uniform(-.071,.067)
            d = r.uniform(-.084,.051)
            h = z(*F.xyz(u,d)[:2])+.114
            if j%3==2:
                bicycle(F,u,d,h,1.231+r.uniform(-.124,.176),2+j)
            else:
                scooter(F,u,d,h,1.309+r.uniform(-.197,.218),j)
