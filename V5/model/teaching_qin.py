"""North approach to Qinling Hall. All dimensions in metres.

The north front follows the on-site winter walk and entrance studies. The east court
and upper wings use the plan and the aerial view, with inferred hidden returns.
The brickwork contains real voids and internal reveals. No reference image is
embedded in the model.
"""
from math import pi, sin, cos, atan2, hypot
from random import Random
from common import (Face, z, tone, rect, Polygon, Point, unary_union,
                    CLAD, METAL, BRICK, TILE, GLASS, LIGHT)
from landmarks import relief_letters
from teaching import QIN, LONG, access, skin, fascia, guard, paving, tile_floor
from teaching_detail import (axis, shell, regular, curtain, door_bank,
                             school_window, notice, led_sign, planting, rank,
                             foyer, grille, drain, reveal, rental_lane)

from qin_detail import RUST, threshold, reed_beds, south_bikes, ant_sign, street_lights

TAN = 'e0d3ba'
GREY = 'b4ae9e'
BRONZE = '393d3e'
PEAK = 22.24
LEDGE = 8.54
EAST = -19.5


def sconce(F,x,d,h):
    F.block(x,d,h,.305,.17,.664,'5c5044',METAL)
    F.block(x,d+.118,h+.067,.18,.175,.526,'fff3ce',LIGHT)
    for v in (.006,.582):
        F.block(x,d+.123,h+v,.219,.191,.074,'75695c',METAL)


def pierced(F,x1,x2,d,b,t,nx,ny,seed):
    """Staggered stretcher courses with an offset joint every other row.

    Each vent has a sunlit sill, dark soffit and two jambs. A recessed inner
    plane belongs to the wall behind the screen, 36 cm from the outer face.
    """
    width = x2-x1
    q = .5*(x1+x2)
    dx,dy = width/nx,(t-b)/ny
    rx,rz = .194*dx,.318*dy
    back = d-.145
    r = Random(seed)
    F.plate(q,d-.36,b,width,t-b,'462521',BRICK)
    # Successive courses share the continuous bed between the openings.
    for j in range(ny+1):
        v = b+j*dy
        low = max(b,v-.5*dy+rz)
        high = min(t,v+.5*dy-rz)
        F.plate(q,d,low,width,high-low,tone(RUST,r.uniform(.95,1.04)),BRICK)
        if j==ny:
            break
        lower,upper = v+.5*dy-rz,v+.5*dy+rz
        edge = x1
        for i in range(nx-j%2):
            a = x1+(i+.5+.5*(j%2))*dx
            l,u = a-rx,a+rx
            F.plate(.5*(edge+l),d,lower,l-edge,2.*rz,tone(RUST,r.uniform(.919,1.065)),BRICK)
            fascia(F,l,d,l,back,upper,upper,lower,lower,'713b32',BRICK)
            fascia(F,u,back,u,d,upper,upper,lower,lower,'804739',BRICK)
            skin(F,l,u,back,d,lower,lower,'9d5846',BRICK)
            skin(F,l,u,d,back,upper,upper,'60332b',BRICK)
            edge = u
        F.plate(.5*(edge+x2),d,lower,x2-edge,2.*rz,RUST,BRICK)


def gateway(F):
    # At pedestrian height the 2+4+2 row of upper windows must be visible
    # immediately above the header. The two piers are slightly taller.
    # Recess the perforated field so shadows reach across the openings.
    for s in (-1.,1.):
        F.block(s*8.121,1.914,-.074,2.326,3.865,16.951,RUST,BRICK)
        F.block(s*8.121,1.914,16.877,2.366,3.917,.113,'914c3f',BRICK)
        F.block(s*8.121,3.859,.015,2.325,.047,.314,'954e42',BRICK)
        l,u = sorted([s*4.977,s*6.964])
        pierced(F,l,u,2.46,.083,13.36,7,93,int(548+s))
        F.block(s*5.875,.995,.0,2.158,2.01,13.391,'74392e',BRICK)
    F.block(0.,1.855,15.881,13.987,3.723,.782,'aa5042',BRICK)
    F.block(0.,1.886,16.663,13.95,3.76,.101,'bf7058',BRICK)
    F.block(0.,3.649,15.836,13.908,.119,.069,'893f35',BRICK)
    F.block(0.,1.024,13.315,13.985,2.126,2.579,'713a2e',BRICK)
    pierced(F,-6.966,6.966,2.46,13.36,15.901,50,18,56)
    # Successive, physically separated portals. The aperture remains clear to
    # the aluminium door bank and recessed lobby at the back of the forecourt.
    for s in (-1.,1.):
        F.block(s*4.633,1.679,-.034,.741,3.396,13.452,'ab4d3e',BRICK)
        F.block(s*3.782,1.369,-.023,1.018,2.817,12.385,'a95242',BRICK)
        F.block(s*3.254,1.082,.014,.141,2.208,11.492,'834439',BRICK)
        F.block(s*3.766,2.808,.0,1.033,.085,.189,'81443a',BRICK)
        F.block(s*4.627,3.398,.0,.73,.087,.189,'81443a',BRICK)
        sconce(F,s*3.85,2.862,3.054)
    F.block(0.,1.674,12.296,8.561,3.432,1.122,'a34c3f',BRICK)
    F.block(0.,1.359,11.555,6.562,2.782,.781,'a75343',BRICK)
    F.block(0.,1.069,11.422,6.573,2.187,.149,'6f392d',BRICK)
    # Panel joints at a 3-course cadence reinforce the solid pier silhouette.
    for h in (.743,3.721,6.717,9.682,12.655,15.651):
        for s in (-1.,1.):
            F.plate(s*8.12,3.852,h,2.316,.012,'844131',BRICK)


def gate_glazing(F):
    for i,(low,high) in enumerate(((4.641,8.231),(9.151,11.434))):
        curtain(F,0.,2.147,low,6.48,high-low,8,1 if i else 2,
                '7096a7',762+i,bar=.047)
        for k in range(-4,5):
            F.block(k*.81,2.191,low,.061,.124,high-low,BRONZE,METAL)
        if i:
            for k in (-3,-1,1,3):
                F.plate((k-.5*(1 if k>0 else -1))*.81,2.224,10.702,.77,.052,BRONZE,METAL)
        else:
            F.block(0.,2.192,6.328,6.561,.122,.053,BRONZE,METAL)
    for k in range(8):
        F.block((k-3.5)*.81,2.186,8.231,.792,.168,.92,
                tone('888882',.95+.017*(k%5)),CLAD)
    for i in range(-23,24):
        F.plate(i*.138,2.267,9.151,.023,.686,'d1d7c8',METAL)
    F.block(0.,2.262,9.808,6.46,.052,.042,'c6cbbf',METAL)
    # Thin glazed cantilever. The tie rods meet two bolted anchor plates on
    # the grey band. The canopy reaches past the suspended sign.
    for j in range(-4,5):
        F.block(.971*j,3.792,4.818,.067,3.194,.117,'526269',METAL)
        if j<4:
            skin(F,j*.971+.033,(j+1)*.971-.033,2.252,5.274,
                 4.927,4.927,tone('739198',1.-.019*(j%3)),GLASS)
    for d in (2.31,3.184,4.212,5.314):
        F.block(0.,d,4.802,7.882,.103,.167,'49595d',METAL)
    F.block(0.,5.378,4.873,7.926,.075,.102,'b7bebc',METAL)
    # The outer brackets sit on top of the canopy edge. The two tie rods
    # meet the grey spandrel between the eight upper and lower lights.
    for s in (-1.,1.):
        x = s*1.225
        F.block(x,2.296,8.435,.167,.14,.341,'555655',METAL)
        F.beam((x,2.349,8.564),(x,5.263,4.961),.029,'879392',8)
        F.beam((x,2.367,8.552),(x,2.527,8.323),.062,'696d69',7)
        F.block(x,5.261,4.941,.141,.19,.131,'647574',METAL)
        F.beam((s*2.895,2.781,4.371),(s*2.895,2.781,4.866),.038,'697172',6)
    F.block(0.,1.097,3.486,6.528,2.256,1.174,'5a392f',BRICK)
    door_bank(F,0.,.203,.0,6.383,3.623,3,metal='494e4d')


def lights(F,x,d,h,w,height,div,seed,recess=.177,rail=True):
    """Deep bronze reveals, short white guards, and narrow dark ventilation lights."""
    r = Random(seed)
    c = r.choice(['567891','517693','65849b','598299','4d7086','5b7993'])
    F.plate(x,d,h,w,height,'2c3439',GLASS)
    F.plate(x,d+.018,h+.082,w-.108,height-.15,c,GLASS)
    if not seed%17:
        F.plate(x,d+.023,h+.238*height,w-.105,.451*height,'27333a',GLASS)
    if rail:
        base = r.choice(['a9bccc','96adba','8fa9b9'])
        F.plate(x,d+.043,h+.071,w-.111,.19*height,base,GLASS)
        F.plate(x,d+.062,h+.19*height,w,.044,'a9b4b5',METAL)
        k = max(3,round(w/.164))
        for j in range(1,k):
            F.plate(x+w*(j/k-.5),d+.066,h+.072,.013,.19*height-.072,'c3d1d5',METAL)
    for j in range(1,div):
        F.plate(x+w*(j/div-.5),d+.077,h,.055,height,BRONZE,METAL)
    if div>1 or seed%4==0:
        F.plate(x,d+.079,h+.724*height,w,.046,BRONZE,METAL)
    # The narrow classroom panes are single lights without a central stile.
    # Deep projecting lintels over a few open upper sashes catch the sky.
    if div==1 and seed%13==0:
        p = F.xyz
        a,b = x-w*.465,x+w*.465
        u,v = h+.73*height,h+height-.061
        F.m.quad(p(a,d+.214,u),p(b,d+.214,u),p(b,d+.078,v),p(a,d+.078,v),'364c52',GLASS)
        F.plate(x,d+.216,u,w*.956,.055,'56595a',METAL)
    F.plate(x,d+.084,h+height-.063,w,.063,'343535',METAL)
    reveal(F,x,d+.042,h,w,height,recess,TAN,sill=False)


def wall_row(F,x1,x2,b,t,low,high,windows,c,seed):
    """Build the face up to, around and above each opening without closing it."""
    mid = .5*(x1+x2)
    w = x2-x1
    de = .239
    if low>b:
        F.plate(mid,de,b,w,low-b,c,BRICK)
    if high<t:
        F.plate(mid,de,high,w,t-high,c,BRICK)
    edge = x1
    for i,(x,width,div) in enumerate(windows):
        a = x-.5*width
        if a>edge:
            F.plate((edge+a)*.5,de,low,a-edge,high-low,c,BRICK)
        lights(F,x,.02,low,width,high-low,div,seed+31*i)
        edge = a+width
    if x2>edge:
        F.plate(.5*(edge+x2),de,low,x2-edge,high-low,c,BRICK)


class Opposite(Face):
    """Reflect only the plain, unlettered wing, keeping door text readable."""
    reverse = True
    def xyz(self,l=0.,d=0.,h=0.):
        return super().xyz(-l,d,h)
    def plate(self,x,d,z,w,h,c,mat=0):
        super().plate(x,d,z,-w,h,c,mat)


def facade(F,width):
    # The wide end window, the 2+4+2 openings above the portal and the row of
    # repeated tall slots follow the north photograph, including the plain end.
    small = [(x,.858,1) for x in (-7.76,-6.008,-2.586,-.862,.862,2.586,6.008,7.76)]
    east = [(-14.973,3.927,4),(-9.834,1.848,2)]
    west = [(9.837,1.902,3)]
    # The near drone frame shows one wider classroom light, then 23 narrow slots.
    n = 23 if width<65. else 27
    west.extend((12.108+(width-14.871)*j/(n-1),.958,1) for j in range(n))
    top = east+small+west
    second = east+[(-7.765,.862,1)]+west
    w = width-EAST
    x = .5*(EAST+width)
    wall_row(F,EAST,width,16.975,PEAK,17.481,20.431,top,'ebdcc1',975)
    wall_row(F,EAST,width,12.935,15.995,13.12,15.995,second,'e3d3b6',2271)
    wall_row(F,EAST,-9.34,LEDGE,12.101,9.026,11.883,[(-9.989,1.375,2)],'dcd4c7',2245)
    wall_row(F,9.34,width,LEDGE,12.101,9.188,11.739,west,'8e887f',5341)
    for h,b in [(15.995,.98),(12.101,.834)]:
        F.block(x,.125,h,w,.289,b,GREY if h>14 else 'b8ae9f',BRICK)
        F.block(x,.257,h-.032,w,.114,.062,'8c847b',CLAD)
        F.plate(x,.274,h+b-.042,w,.041,'d6ccba',BRICK)
    F.block(x,.227,PEAK-.062,w+.861,.884,.203,'443d39',METAL)
    F.block(x,.211,PEAK+.141,w+.971,.943,.067,'807669',METAL)
    F.block(-15.369,.141,12.086,6.293,.539,.121,'534b42',METAL)
    # The return pier on the photograph's left is blind on its lower levels.
    for h in (3.928,7.976):
        F.block(-13.84,.148,h,9.189,.28,.818,GREY,BRICK)
    sconce(F,-12.788,.159,3.038)
    for s in (-1.,1.):
        F.block(s*10.82,-2.163,3.942,3.212,4.912,.756,
                '9e5647' if s>0 else GREY,BRICK)
        curtain(F,s*10.754,-4.594,.032,2.773,3.77,3,2,'384a50',651+int(s))
        curtain(F,s*10.754,-4.597,4.817,2.764,3.533,3,2,'364c57',651-int(s))


def arcade(F,width):
    """An open two-storey gallery runs from the portal towards the court.

    The first bay opens onto the high landing. A second stair along the
    gallery meets the low paving without allowing a 1.8 metre unguarded drop.
    """
    m = F.m
    solid = []
    for a,b in [(-12.4,-9.284),(9.284,15.93)]:
        tile_floor(F,a,b,-4.618,0.,c='c9bbab')
        fascia(F,a,-4.613,b,-4.613,0.,0.,-2.,-2.,'b8aa91')
    # Slabs below the gallery, excluding the small run down the side.
    paving(m,axis(F,15.93,-4.632,width-2.55,-.16))
    for i in range(12):
        a = 15.93+i*.39
        h = -.15*i
        skin(F,a,a+.337,-4.487,-.313,h,h,'ccc5b9')
        skin(F,a+.337,a+.36,-4.487,-.313,h,h,'8d867c')
        skin(F,a+.36,a+.39,-4.487,-.313,h,h,'e0dbcd')
        fascia(F,a+.39,-.313,a+.39,-4.487,h,h,h-.15,h-.15,'aea69b')
        fascia(F,a,-.313,a+.39,-.313,h,h,-2.1,-2.1,'b5aa95')
    guard(F,[(15.87,-.348,.0),(16.129,-.348,0.),(20.815,-.348,-1.8)])
    guard(F,[(15.914,6.058,.0),(15.914,-.118,.0)])
    guard(F,[(15.887,-4.429,0.),(16.12,-4.429,0.),(20.826,-4.429,-1.8)])
    # Posts are modelled as solids, with the rest open under the upper wing.
    n = 7 if width<65. else 8
    pitch = (width-2.941-12.667)/n
    for i in range(n+1):
        x = 12.667+i*pitch
        footing = 0. if i==0 else z(*F.xyz(x,.56)[:2])+.114-F.z
        # Re-entrant piers have a sunlit 19 cm return on each edge. Keep
        # their tails clear of the landing and the side stair handrail.
        F.block(x,.369,-2.5,1.477,1.245,10.873,'914133',BRICK)
        F.block(x,.894,-2.5,1.844,.646,10.831,RUST,BRICK)
        F.block(x,.889,footing-.113,1.871,.693,.283,'814337',BRICK)
        F.block(x,-2.038,7.891,1.455,5.788,.681,'a04d3d',BRICK)
        F.block(x,-1.875,7.781,.315,4.911,.146,'834437',BRICK)
        sconce(F,x,1.278,footing+3.246)
        if i==n:
            drain(F,x+.847,1.309,footing+.027,8.806)
        solid.append(axis(F,x-.933,-.254,x+.933,1.232))
        if i==n:
            break
        u = x+.5*pitch
        F.block(u,-4.235,3.197,pitch,.874,.741,'984639',BRICK)
        curtain(F,u,-4.581,3.966,pitch-.168,4.432,5,2,'345960',91+i)
        for k in range(1,5):
            F.block(x+.084+(pitch-.168)*k/5,-4.512,3.901,.066,.145,4.414,'485550',METAL)
        if i in (2,5,8):
            door_bank(F,u,-4.572,-1.794,pitch-.917,3.675,3,False)
            curtain(F,u,-4.552,2.014,pitch-.474,1.172,6,1,'435f66',703+i)
        elif i==0:
            curtain(F,u,-4.567,.047,pitch-.187,3.131,6,2,'436372',326+i)
        else:
            curtain(F,u,-4.567,-1.673,pitch-.175,4.841,6,3,'436372',326+i)
        F.block(x,-4.331,-1.971,.458,.645,10.539,'a15a47',BRICK)
        F.block(u,-1.742,8.382,1.421,.51,.168,'6c655c',METAL)
        F.block(u,-1.742,8.36,1.321,.398,.061,'f7ecbf',LIGHT)
    F.block((width+9.19)*.5,.236,8.026,width-9.19,2.034,1.027,'a34b3e',BRICK)
    F.block((width+9.19)*.5,1.244,8.035,width-9.19,.153,.094,'b97059',CLAD)
    F.block((width+9.19)*.5,1.25,9.025,width-9.19,.231,.083,'d9b9a4',METAL)
    return solid


def sunroof(m,x,y,base,width,length,rise):
    """An open red metal pergola, shown from above in the snow-season aerial.

    The repeated fins are separate strips. Gaps remain between the roof and
    the main parapet and between consecutive louvers, including at the gables.
    """
    F = Face(m,x,y,base,0.)
    a,b = length*.5,width*.5
    e = 1.384
    h = e+rise
    n = max(3,round(length/7.09))
    for j in range(n+1):
        x = (j/n-.5)*length
        for s in (-1.,1.):
            d = b*s
            F.block(x,d,.0,.193,.201,e+.036,'a53e3c',METAL)
            F.block(x,d,.0,.281,.293,.212,'756962',METAL)
            F.beam((x,d,e),(x,0.,h),.135,'a23b3b',4)
            F.beam((x,d,e-.391),(x,d*.93,e+.093),.056,'b14643',4)
    for s in (-1.,1.):
        for j in range(3):
            y = 1.-j/3.
            F.block(0.,y*s*b,h-rise*y-.103,length+.106,.143,.147,'9e3a37',METAL)
        kmax = max(2,round(length/.201))
        for j in range(kmax):
            u = ((j+.5)/kmax-.5)*length
            l,r = u-.066,u+.066
            d = s*b
            p = F.xyz
            c = tone('ad433e',.938+(j%4)*.041)
            if s<0:
                l,r = r,l
            F.m.quad(p(l,d,e+.098),p(r,d,e+.098),p(r,0.,h+.098),p(l,0.,h+.098),c,TILE)
            F.m.quad(p(l,d,e+.098),p(l,0.,h+.098),p(l,0.,h+.018),p(l,d,e+.018),
                     '853632',METAL)
    F.block(0.,0.,h+.029,length+.186,.286,.129,'b3463e',METAL)


def secondary(m,p,floor,h,n,style='sand',seed=113,skip=None):
    """Emit only the true exterior edges of the composite footprint."""
    from shapely.geometry.polygon import orient
    for ring in (orient(p).exterior,*orient(p).interiors):
        points = list(ring.coords)
        for i,((x,y),(X,Y)) in enumerate(zip(points,points[1:])):
            d = hypot(x-X,y-Y)
            if d<2.49:
                continue
            cx,cy = .5*(x+X),.5*(y+Y)
            if skip and skip(cx,cy):
                continue
            L = Face(m,cx,cy,floor,atan2(Y-y,X-x))
            regular(L,d,h,n,style,seed+67*i,bottom=-.765,
                    pace=4.13 if style=='sand' else 5.27)
            if d>25.:
                for side in (-1.,1.):
                    drain(L,side*(.5*d-.357),.221,-1.64,h-.206)


def east_elevation(m,F):
    """The extra eastern bar and its upper slots, beyond the lower red court."""
    S = Face(m,211.31,-293.69,F.z,.5*pi)
    length = 60.425
    slots = [(10.712+2.071*i,1.03,1) for i in range(4)]
    slots.extend((24.138+2.026*i,.981,1) for i in range(16))
    slots.append((58.318,.934,1))
    for h,b in ((15.995,.98),(12.101,.834)):
        S.block(length*.5,.121,h,length,.293,b,'acaaa3',BRICK)
    short = [(15.83,2.269,2)]+[(25.17+4.077*i,2.643,2) for i in range(8)]
    wall_row(S,.0,length,16.975,PEAK,17.072,19.943,slots,TAN,2544)
    wall_row(S,.0,length,12.935,15.995,13.179,15.995,slots,'dbd5c5',1742)
    wall_row(S,.0,length,8.521,12.101,9.204,11.182,short,'d6ceba',1572)
    S.block(length*.5,.136,8.217,length,.577,.32,'b4a68d',CLAD)
    for i in range(8):
        u = 5.077+6.499*i
        if 27.18<u<42.8:
            continue
        curtain(S,u,.066,-1.598,5.77,9.743,4,3,'405968',164+i)
        S.block(u,.277,3.553,5.991,.683,.335,'afa493',CLAD)
        for side in (-1.,1.):
            S.block(u+2.946*side,.238,-2.617,.202,.612,10.813,'cec4ae',CLAD)
    for x in (.36,20.196,57.0):
        drain(S,x,.388,-1.527,21.788)
    paving(m,axis(S,.0,.0,26.74,4.129))


def low_glass_case(m,x,y,h):
    """Low glazed lightwells along the edge of the red wing, clear of doors."""
    b = z(x,y)
    S = Face(m,x,y,b,.5*pi)
    S.block(0.,0.,-.652,8.891,2.63,.973,'cbc5b4',CLAD)
    S.block(0.,0.,.321,8.662,2.409,h,'638481',GLASS)
    S.block(0.,0.,.321+h,9.127,2.946,.148,'b2bdb1',METAL)
    for j in range(9):
        u = (j-4.)*1.074
        for s in (-1.,1.):
            S.block(u,s*1.209,.298,.083,.084,h+.032,'bdcbc3',METAL)
    for u in (-4.35,4.35):
        S.block(u,0.,.31,.052,.043,h,'ccd2c6',METAL)
    for s in (-1.,1.):
        S.block(0.,1.213*s,h*.5+.366,8.7,.07,.073,'afbfbd',METAL)
    return axis(S,-4.447,-1.31,4.447,1.31)


def red_returns(m,F,elbow):
    # Two projecting, continuous masonry bands also follow the rounded end.
    for a,b in ((elbow,False),(rect(184.,-220.26,243.8,-201.69),True)):
        for y,h in ((3.091,.213),(7.008,.214)):
            band = a.buffer(.159,join_style=2).difference(a)
            if b:
                band = band.intersection(rect(184.02,-221.5,244.5,-201.695))
            m.extrude(band,F.z+y,h,'96513f',BRICK,roof='b16a55')
    E = Face(m,243.8,-266.12,F.z,.5*pi)
    for j in range(13):
        u = 2.07+2.283*j
        E.block(u,.055,-1.687,.344,.198,4.762,'8a4336',BRICK)
        E.plate(u,.162,-1.153,.221,3.406,'423738',GLASS)
        E.plate(u,.193,.311,.236,.041,'988980',METAL)
    # A two-storey return with a recessed, glazed entry under the small link.
    B = Face(m,228.501,-224.23,F.z,.5*pi)
    B.block(0.,-.105,-2.19,8.013,.224,10.151,'a85949',BRICK)
    B.block(0.,2.297,2.441,7.998,4.618,.386,'b9a686',CLAD)
    B.block(0.,2.146,7.757,7.982,4.507,.359,'c3aa8e',CLAD)
    door_bank(B,0.,.038,-1.799,7.28,3.954,4,False)
    curtain(B,0.,.057,2.923,7.731,4.635,5,3,'41606a',3677)
    for i in (-1.,1.):
        B.block(3.844*i,2.366,-2.35,.316,4.741,10.317,'9f5040',BRICK)
    # The darker band of glazing is below the white termination at the north end.
    A = Face(m,243.8,-210.934,F.z,.5*pi)
    A.block(0.,.104,-.744,14.331,.246,.159,'9c5642',BRICK)


def entrance_trees(m,F,a):
    if not hasattr(m,'plants'):
        return
    side = 1. if a==QIN else -1.
    tree = Random(1683 if a==QIN else 1834)
    for i,u in enumerate((21.58,29.99,42.68,50.89)):
        X,Y,h = F.xyz(u*side,4.45 if i<2 else 4.802,-1.246)
        m.plants.append(['locust' if i%3 else 'ginkgo',X,Y,h,tree.uniform(8.85,11.378),
                         tree.uniform(.868,1.112),'教学前庭·'+a.name])
    if a==LONG:
        x,y = -66.43,-193.51
        m.plants.append(['locust',x,y,z(x,y)-.068,8.26,.912,'教学前庭·'+a.name])
    else:
        for j in range(6):
            x,y = 201.821+7.14*j,-191.81+tree.uniform(-.786,.612)
            m.plants.append(['locust' if j%3 else 'maple',x,y,z(x,y)-.111,
                             tree.uniform(6.912,9.244),.965,'教学前庭·'+a.name])
            for k in (-1.,1.):
                dx = x+k*1.12
                m.plants.append(['box',dx,y+.466,z(dx,y)-.042,.85,1.931,
                                 '教学前庭·'+a.name])
        for j in range(4):
            x,y = 247.114+tree.uniform(-.346,.412),-230.941-4.844*j
            m.plants.append(['juniper',x,y,z(x,y)-.067,tree.uniform(3.87,5.68),
                             1.03,'教学前庭·'+a.name])


def annex(m,F):
    """Lower east wing and round-ended brick court, as in the aerial."""
    floor = F.z
    portico = rect(184.,-220.26,243.8,-201.69)
    # Retain the inner, sunken open court. Only the outside corner is round.
    r = 4.58
    points = [(211.31,-266.12),(243.8,-266.12),(243.8,-228.2-r)]
    for i in range(1,13):
        a = .5*pi*i/12.
        points.append((243.8-r+r*cos(a),-228.2-r+r*sin(a)))
    points.extend([(229.01,-228.2),(229.01,-250.16),(211.31,-250.16)])
    elbow = Polygon(points)
    for i,(pg,high) in enumerate(((portico,8.081),(elbow,8.061))):
        m.extrude(pg,floor-3.4,high+3.4,'a95a48',BRICK,roof='bab5a7')
        rim = pg.buffer(.486,join_style=2)
        m.extrude(rim,floor+high-.071,.438,'e2d7c1',CLAD,roof='d4cfbf')
        m.extrude(rim.difference(pg.buffer(.211,join_style=2)),floor+high+.367,
                  .133,'dfd3bc',CLAD)
        secondary(m,pg,floor,high,2,'brick',584+i,
                  lambda x,y: x<211.334 or (i==0 and y>-201.75)
                    or (i==1 and y>-228.35) or abs(x-243.8)<.03)
    # Set-back strip windows over a walkable loggia on the north side.
    L = Face(m,213.9,-201.69,floor,pi)
    L.block(0.,1.012,7.811,60.374,2.378,.528,'b89b80',CLAD)
    L.block(0.,1.179,8.348,60.586,2.747,.171,'e3d0b6',CLAD)
    for i in range(11):
        u = (i-5.)*5.327
        curtain(L,u,.035,-1.577,4.794,4.559,3,3,'395562',703+i)
        L.plate(u,.127,3.191,4.888,4.445,'a6594b',BRICK)
        if i%2==0:
            grille(L,u,.144,3.649,2.93,3.429,21,'9a5c52')
        L.block(u,1.217,2.787,5.327,2.39,.269,'6c5147',METAL)
    for i in range(12):
        u = (i-5.5)*5.327
        L.block(u,1.51,-2.651,.744,.978,10.495,'a8513f',BRICK)
        L.block(u,1.51,-1.878,.811,1.055,.547,'d3c6ae',CLAD)
    paving(m,axis(L,-30.4,.0,29.82,4.635))
    # The recessed two-level glass connector leaves a clear pedestrian arch.
    G = Face(m,243.47,-224.23,floor,.5*pi)
    G.block(0.,-5.173,2.372,8.361,10.381,.534,'cab89f',CLAD)
    G.block(0.,-5.215,2.906,8.087,10.263,4.681,'475f63',GLASS)
    G.block(0.,-5.188,7.587,8.393,10.693,.497,'b4a48d',CLAD)
    for depth in (-.071,-10.347):
        for j in range(6):
            G.block((j-2.5)*1.494,depth,2.927,.106,.184,4.64,'c3bba9',METAL)
    paving(m,axis(G,-3.701,-14.962,3.744,6.871))
    red_returns(m,F,elbow)
    lightwells = [low_glass_case(m,248.69,y,h) for y,h in
                  ((-208.11,1.558),(-258.06,1.693))]
    return [portico,elbow,*lightwells,rect(228.26,-228.15,228.54,-220.31)]


def court_wall(m,a,x,depth,portal):
    """Two storeys of red brick beneath the courtyard's three grey storeys."""
    east = a==LONG
    angle = pi*.5 if east else -pi*.5
    F = (Opposite if east else Face)(m,x,a.y,a.floor,angle)
    # The western return has irregularly spaced stairwell lights, two rows of
    # slits, a small projecting bay and a wider glazed classroom group.
    y = abs(a.y-portal)
    strips = [(u,1.024,1) for u in (2.7,10.06,14.8,16.932,19.06)]
    n = max(9,round((depth-31.)/2.119))
    strips.extend((28.8+2.106*i,1.015,1) for i in range(n))
    wall_row(F,0.,depth,16.975,PEAK,17.115,19.952,strips,TAN,433)
    wall_row(F,0.,depth,12.935,15.995,13.182,15.995,strips,'d9d3c4',145)
    wall_row(F,0.,depth,LEDGE,12.101,9.172,11.578,strips,'817f79',512)
    for h,b in [(15.995,.98),(12.101,.834)]:
        F.block(.5*depth,.125,h,depth,.289,b,GREY,BRICK)
    F.block(.5*depth,.049,-3.783,depth,.132,12.354,'a95c48',BRICK)
    F.block(.5*depth,.113,PEAK-.062,depth+.238,.879,.229,'584a3c',METAL)
    u = min(depth-9.44,54.03)
    F.block(u,.616,12.19,5.487,1.411,4.036,'a79983',CLAD)
    curtain(F,u,1.393,12.69,4.942,2.958,5,2,'4a6576',741)
    F.block(u,.777,16.21,5.914,1.937,.266,'d8cdba',CLAD)
    for i in range(-6,7):
        u = y+4.717*i
        if u<15.55 or u>depth-2.026:
            continue
        school_window(F,u,.19,4.84,3.089,2.231,381+i,3,False,1)
        if abs(i)>1:
            school_window(F,u,.201,-.796,3.169,3.491,936+i,3,False,1)
        F.plate(u,.226,4.686,3.191,.094,'a28b78',CLAD)
    B = Face(m,x,portal,z(x,portal)+.114,angle)
    for s in (-1.,1.):
        B.block(s*4.941,.335,-1.189,.934,.948,7.115,'9a4b3b',BRICK)
        sconce(B,4.946*s,.869,2.883)
        B.beam((s*3.266,3.531,4.341),(s*3.266,.569,6.089),.038,'929593',7)
    B.block(0.,.53,4.104,9.922,.886,.297,'786456',METAL)
    door_bank(B,0.,.372,.028,9.265,4.071,4,False,metal='86847a')
    B.block(0.,2.044,4.161,10.83,3.321,.177,'a4b3b1',METAL,cap='98afb2')
    for k in range(9):
        B.block((k-4)*1.239,2.035,4.088,.064,3.311,.089,'667277',METAL)
    paving(m,axis(B,-5.69,.0,5.69,10.414))


def plant_rooms(m,F,places):
    for i,(x,y,w,b,h) in enumerate(places):
        m.box(x,y,F.z+h,w,b,2.422,'c8c2b5',m=CLAD)
        m.box(x,y,F.z+h+2.422,w+.531,b+.548,.191,'e4e0d3',m=CLAD)
        for side in (-1.,1.):
            L = Face(m,x,y-(b*.5+.011)*side,F.z+h,.5*pi*(1.-side))
            for j in range(3):
                grille(L,(j-1.)*.292*w,.036,.511,.236*w,1.517,7)
        if not i%2:
            for j in range(2):
                u = x+(j-.5)*.413*w
                m.box(u,y,F.z+h+2.617,.368*w,.684*b,.621,'bac0bb',m=METAL)
                m.col(u,y,F.z+h+3.238,.853,.112,'696f6d',12,m=METAL)


def academic_block(m,a,H,width,mask,mid):
    F = access(m,a)
    inside = a==QIN
    # Left and right buildings face the same road. Their asymmetric fronts
    # reflect across the court. The lettering, doors and portal do not reflect.
    R = F if inside else Opposite(m,F.x,F.y,F.z,pi)
    recess = unary_union([axis(R,-3.314,-5.36,3.314,.11),
                          axis(R,-12.4,-4.632,-9.275,.11),
                          axis(R,9.275,-4.632,width-2.55,.11)])
    if inside:
        # The lower eastern entrance bay is open below the blind stair core.
        recess = recess.union(axis(F,-19.93,-9.063,-12.416,-2.264))
        A = Face(m,184.,-198.16,F.z,.5*pi)
        curtain(A,0.,-7.519,-1.596,6.425,9.892,6,4,'3a5262',678)
        A.block(0.,-6.429,3.718,6.624,2.432,.323,'c4b697',CLAD)
        paving(m,axis(A,-3.398,-7.54,3.398,3.407))
    base = H.difference(recess)
    m.extrude(base,F.z-4.11,LEDGE+4.11,TAN,BRICK)
    shell(F,H,PEAK,finish=TAN,roof='beb7ac',base=LEDGE-.018,edge='a29b91')
    blocks = [base]
    secondary(m,H,F.z,PEAK,5,seed=881,skip=mask)
    for pg,high in mid:
        shell(F,pg,high,'cdc1aa','bebbad')
        secondary(m,pg,F.z,high,3,seed=457,
                  skip=lambda x,y:H.covers(Point(x,y)))
        blocks.append(pg)
    facade(R,width)
    blocks.extend(arcade(R,width))
    gateway(F)
    gate_glazing(F)
    for s in (-1.,1.):
        blocks.append(axis(F,3.254*s,-.031,9.299*s,3.877))
    return F,blocks


def qin(m):
    m.group('15 · 秦岭堂 / southern academic wings')
    # Two recessed courts. The low red eastern wing is independent of the
    # upper light-coloured block behind the brick-screen entrance.
    high = unary_union([rect(104.,-211.46,184.,-192.5),
                        rect(104.,-275.18,122.23,-211.46),
                        rect(161.82,-267.35,184.,-211.46),
                        rect(122.23,-275.18,166.63,-249.1),
                        rect(182.11,-293.69,211.31,-233.265),
                        rect(165.44,-293.69,188.71,-275.18),
                        rect(165.44,-275.18,182.16,-266.09)])
    middle = [(rect(137.64,-238.09,161.82,-220.75),12.781),
              (rect(122.23,-246.63,161.82,-235.45),12.711)]
    F,blocks = academic_block(m,QIN,high,60.5,
              lambda x,y:y>-192.61 or abs(x-104.)<.01 or abs(x-211.31)<.01,
              [(unary_union([p for p,_ in middle]),12.77)])
    sunroof(m,136.35,-201.918,F.z+PEAK,15.407,59.416,2.061)
    sunroof(m,136.23,-261.919,F.z+PEAK,15.423,60.716,2.097)
    plant_rooms(m,F,[(170.76,-214.39,9.4,5.781,PEAK),
                     (200.61,-260.55,11.317,8.186,PEAK),
                     (176.45,-242.67,8.576,6.65,PEAK),
                     (149.2,-232.19,9.18,7.44,12.77)])
    east_elevation(m,F)
    blocks.extend(annex(m,F))
    return blocks


def long(m):
    m.group('15 · 陇山堂 / southern academic wings')
    # The western building is seen obliquely in the Kunlun-facing aerial.
    # Its inner returns and rear west bar retain the previous plan extents.
    high = unary_union([rect(-45.94,-218.62,44.,-198.5),
                        rect(24.72,-292.61,44.,-218.62),
                        rect(-45.94,-279.84,-26.87,-218.62),
                        rect(-45.94,-299.27,24.72,-273.83),
                        rect(-26.88,-277.15,25.01,-264.34)])
    middle = [(rect(-26.87,-250.,24.72,-234.664),12.58)]
    F,blocks = academic_block(m,LONG,high,70.44,
              lambda x,y:y>-198.61 or abs(x-44.)<.01,
              middle)
    west = unary_union([rect(-76.81,-228.316,-45.94,-206.67),
                        rect(-68.,-298.98,-50.754,-228.31),
                        rect(-71.44,-262.,-45.94,-245.),
                        rect(-68.,-299.29,-45.94,-279.)])
    m.extrude(west,F.z-3.51,11.632,'ad6049',BRICK,roof='bab5a7')
    m.extrude(west.buffer(.374,join_style=2),F.z+8.119,.354,
              'dfd3c1',CLAD,roof='c9c5ba')
    secondary(m,west,F.z,8.121,2,'brick',854,
              lambda x,y:abs(x+45.94)<.01)
    blocks.append(west)
    sunroof(m,6.46,-208.69,F.z+PEAK,15.76,69.46,2.171)
    sunroof(m,6.393,-280.854,F.z+PEAK,15.65,68.86,2.134)
    plant_rooms(m,F,[(-34.65,-231.17,8.126,6.147,PEAK),
                     (-20.812,-289.42,10.387,6.551,PEAK),
                     (32.13,-245.96,8.315,5.541,PEAK),
                     (1.78,-242.68,12.31,6.384,12.58)])
    return blocks


def bicycle_marker(F,x,d):
    """Yellow cycle-parking marker seen in the recent entrance view."""
    X,Y,_ = F.xyz(x,d)
    h = z(X,Y)+.114-F.z
    F.block(x,d,h,.081,.081,2.431,'656a69',METAL)
    F.block(x,d,h+1.562,.702,.088,.962,'c8a72f',METAL)
    F.plate(x,d+.049,h+1.602,.627,.876,'e8c73a',METAL)
    F.type('P',x,d+.064,h+2.177,.451,.33,'282d2c')
    for j in range(3):
        F.plate(x,d+.069,h+1.682+j*.077,.441,.019,'53452c',METAL)


def qin_details(m,a=QIN):
    m.group('15c · '+a.name+' / 镂空砖屏与外廊')
    F = a.face(m)
    side = 1 if a==QIN else -1
    relief_letters(F,a.name,.0,2.622,14.614,1.21,2.958,'f7f9fc','757b80',.112)
    led_sign(F,0.,2.78,3.645,6.815,.755)
    threshold(F,a==QIN)
    foyer(F,6.515,5.23,3.487,name=a.name)
    for s in (-1.,1.):
        planting(m,F,s*12.38,7.364,-2.475,7.014,2.178,-.442,a.name)
        guard(F,[(s*9.226,6.043,.0),(s*15.84,6.043,.0)])
    reed_beds(m,F,side,a.name)
    planting(m,F,-side*24.63,1.803,-2.853,13.62,2.969,-1.07,a.name)
    for x,d,n in ([(21.06,9.61,7),(37.996,8.942,9),(-22.76,10.102,9)]
                  if a==QIN else [(19.733,9.255,4),(-27.191,10.102,5)]):
        if a==QIN:
            south_bikes(F,x*side,d,n,seed=int(abs(83.47*x)))
        else:
            rank(F,x*side,d,n,spacing=.791,seed=int(abs(83.47*x)))
    bicycle_marker(F,-side*(27.16 if a==QIN else 21.66),10.124)
    entrance_trees(m,F,a)
    if a==QIN:
        ant_sign(F,16.921,10.831)
        street_lights(F)
        # Flank the arch steps; leave the flat lane at x=99.3 and the axis open.
        for j,u in enumerate((57.16,94.21)):
            south_bikes(F,F.x-u,5.92,6,seed=17+5*j)
        bicycle_marker(F,F.x-54.03,6.583)
        rental_lane(m)
    # Recessed boards in the open bays.
    for x in (22.695,31.923,46.229):
        notice(F,side*x,-4.461,-.821,1.713,1.57,blue=x>30.)
