"""Shared plan of reconstructed grade changes, in local east/north metres."""
import numpy as np
import shapely
from shapely.geometry import box

# Opposite edges of each wall, measured normal to the face. An unspecified
# height keeps the precomputed road or hillside level on that side.
WALLS = [
    # Axis, min coordinate, max coordinate, run, level at min/max, end blend.
    ('x',-532.8,-532.,278.,410.,22.34,20.74,14.),
    ('x',-516.,-515.45,272.,412.,17.46,15.54,15.),
    ('x',-389.,-388.5,262.,425.,15.47,14.32,6.),
    ('y',-374.,-373.45,196.,302.,14.56,None,0.),
    ('x',302.,302.5,-498.,-374.,14.56,None,0.),
    ('x',313.6,314.1,-412.,-372.,None,13.94,3.),
    ('x',401.,401.5,-412.,-372.,13.94,None,3.),
    ('y',-372.,-371.45,314.1,401.,13.94,None,0.),
    ('y',81.35,82.,554.,604.,None,3.88,9.),
    # Stepped upper residence plots along the service lane under the hill.
    ('x',-506.8,-506.,-224.,-201.,None,20.49,0.),
    ('x',-496.8,-496.,-265.,-241.,None,20.85,0.),
    ('x',-490.8,-490.,-318.,-294.,None,21.16,0.),
    ('x',-479.8,-479.,-358.,-334.,None,21.53,0.),
    ('x',-437.,-436.2,-224.,-201.,20.49,None,0.),
    ('x',-435.,-434.2,-265.,-241.,20.85,None,0.),
    ('x',188.93,189.42,-477.,-381.,15.77,None,0.),
    ('y',-417.65,-417.15,418.,458.,None,13.04,3.),
]

# Keep these paths in the network and vegetation masks. The treads and
# sloping landings in the openings below are constructed in earthworks.py.
LINKS = [
    ('历史文化学院北翼台阶',5.68,[(187.10,-397.25),(193.50,-397.25)]),
    ('紫芝苑缓坡',2.32,[(347.8,-363),(347.8,-368.3),(330.8,-368.3),
                        (330.8,-376.8),(347.8,-376.8),(357.,-376.85)]),
    ('东操南口缓坡',2.38,[(577.8,57.2),(577.8,76.),(598.4,76.),(619.1,76.),(619.1,91.65)]),
    ('东操南口台阶',5.62,[(628.,58.4),(628.,71.),(628.,84.),(628.,94.90)]),
    ('西操东口台阶',3.6,[(-397.,358.),(-385.4,358.)]),
    ('南操北口台阶',4.6,[(249.,-363.),(249.,-375.)]),
]
OPENINGS = shapely.union_all([
    box(187.10,-400.09,189.42,-394.41),
    box(349.45,-374.45,364.55,-369.75),
    box(329.60,-377.96,348.99,-367.14),
    box(576.50,74.80,620.40,77.20),
    box(625.19,71.,630.81,84.),
    box(-390.5,356.2,-386.8,359.8),
    box(246.70,-374.,251.30,-371.75),
])


def east_ramp(x):
    return np.interp(x,[579.1,597.2,599.7,617.8],[6.35,5.115,5.115,3.88])


def tie_grades(X,Y,z):
    """Cut and fill at retaining faces and at the two principal approaches."""
    xs,ys=X[0],Y[:,0]
    for axis,a,b,u,v,h0,h1,fade in WALLS:
        for d,h in [(a,h0),(b,h1)]:
            if h is None:continue
            if axis=='x':
                k=np.s_[:,np.searchsorted(xs,d)]
                along=ys
            else:
                k=np.s_[np.searchsorted(ys,d),:]
                along=xs
            if fade:
                t=np.clip(1.+np.minimum(along-u,v-along)/fade,0.,1.)
            else:
                t=((along>=u)&(along<=v)).astype(float)
            z[k]+=t*(h-z[k])

    def region(x0,y0,x1,y1):
        return np.s_[np.searchsorted(ys,y0):np.searchsorted(ys,y1,'right'),
                     np.searchsorted(xs,x0):np.searchsorted(xs,x1,'right')]
    # Upper terraces run up to the actual wall. The opening for the seven
    # lower risers in front of Zizhi is formed separately.
    z[region(314.1,-412.,401.,-372.)]=13.94
    k=region(349.,-372.,365.,-369.75)
    z[k]=12.84+1.10*(-369.75-Y[k])/2.25
    z[region(349.,-374.,365.,-372.)]=13.94
    z[region(346.,-369.75,348.99,-367.)]=12.876
    z[region(346.,-367.,349.,-367.)]=12.876
    # The small courts west of the painted wall meet the upper lane on
    # their east side. Grade both north entrances to the lower sidewalk.
    k=region(418.,-375.,458.,-368.6)
    t=(-Y[k]-368.6)/6.4
    h=z[k][-1:]
    z[k]=h+t*(13.04-h)
    k=region(458.,-410.,465.3,-381.)
    t=(X[k]-458.)/7.3
    z[k]=13.04+t*(z[k][:,-1:]-13.04)
    # Narrow service lane between the history building and the south court.
    # The west edge is supported by a wall. The east walk meets the slab.
    k=region(189.42,-498.,199.,-368.6)
    x,y=X[k],Y[k]
    t=np.clip((-y-368.6)/5.4,0.,1.)
    z[k]=(1.-t)*(14.19+.008*(199.-x))+t*(14.56+.013*np.maximum(0.,196.-x))
    k=region(187.1,-400.09,189.42,-394.41)
    z[k]=15.77+(14.64554-15.77)*(X[k]-187.1)/2.32

    # Lift the two separated western benches, leaving a planted slope
    # between them and a broad, lower verge next to the covered stand.
    k=region(-524.,270.,-524.,413.)
    z[k]=19.34
    k=region(-390.5,356.2,-386.8,359.8)
    z[k]=15.47-1.15*(X[k]+390.5)/3.7
    k=region(246.7,-374.,251.3,-371.45)
    z[k]=13.80+.76*np.clip((-371.75-Y[k])/2.25,0.,1.)

    # The east track sits below the street. Two 18.1 m runs share one
    # intermediate landing and join the paved approaches at either end.
    k=region(576.5,74.8,620.4,77.2)
    z[k]=east_ramp(X[k])
    z[region(576.5,68.,579.1,74.8)]=6.35
    z[region(617.8,77.2,620.4,86.)]=3.88
    k=region(554.,81.35,604.,81.35)
    z[k]=3.88+.46*(east_ramp(X[k])-3.88)
    k=region(624.,68.,632.,86.)
    t=np.clip((84.-Y[k])/13.,0.,1.)
    z[k]=3.88+2.30*t-.055*np.sin(np.pi*t)
    return z

# These two sand-coloured athletic aprons are lower than ordinary footways.
# Ease the last few metres down to their perimeter, at the actual arc.
TRACK_EAST = shapely.LineString([(607.,140.),(607.,220.)]).buffer(50.,quad_segs=24)
TRACK_WEST = shapely.LineString([(-446.,304.5),(-446.,378.5)]).buffer(49.,quad_segs=24)
TRACK_CONTACTS = shapely.union_all([TRACK_EAST,TRACK_WEST,box(198.768,-497.,301.5,-375.)])
TRACK_ENDS = shapely.union_all([box(615.,88.75,632.,97.6),box(-398.,355.,-394.,361.)])


def approach_height(x,y):
    y_end=140.-np.sqrt(np.maximum(0.,2500.-(x-607.)**2))
    fall=np.where(x>0.,(y-88.75)/(y_end-88.75),(-394.-x)/3.)
    return .114-.092*np.clip(fall,0.,1.)
