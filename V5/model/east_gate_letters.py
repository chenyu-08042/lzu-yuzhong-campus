"""Raised lettering and the low stone roundel at the east entrance.

The four hand-drawn studies share neither the ordinary sign font nor an
image texture. The low, connected second glyph and the extended first hook
are particularly visible in the old frontal view. See 东门依据.md.
"""
from common import *


# Each stroke is an outline on a local lettering grid (vertical down).
# The widths, heights and mounting centres are set independently on site.
_INK = (
    (
        [(8,21),(20,17),(24,14),(22,7),(26,5),(29,9),(34,11),(36,18),
         (33,22),(31,21),(17,28),(13,27)],
        [(25,33),(33,28),(51,8),(57,1),(60,0),(63,4),(64,9),(69,12),
         (68,13),(57,15),(49,18),(39,25),(32,31)],
        [(4,56),(9,49),(13,46),(11,61),(13,69),(12,72),(7,72),(1,68)],
        [(13,32),(22,32),(29,30),(33,31),(46,25),(49,24),(52,28),
         (58,24),(66,22),(75,19),(77,21),(73,34),(71,53),(72,78),
         (73,94),(72,98),(65,100),(62,99),(57,88),(53,83),(54,82),
         (61,84),(65,84),(66,62),(67,39),(70,25),(62,26),(58,28),
         (52,32),(47,31),(46,28),(38,33),(29,35),(23,37),(17,36)],
        [(31,33),(43,32),(46,36),(50,36),(47,42),(43,46),(48,47),
         (49,50),(43,56),(40,62),(42,70),(42,76),(39,80),(35,81),
         (32,78),(31,72),(26,79),(24,79),(21,76),(23,73),(31,67),
         (31,61),(27,65),(23,63),(24,59),(32,54),(33,51),(24,56),
         (21,56),(15,50),(16,47),(23,46),(35,39),(35,36)],
        [(47,61),(49,60),(56,69),(58,76),(56,80),(49,80),(49,73)],
    ),
    (
        [(1,15),(2,10),(7,11),(11,14),(16,12),(22,6),(30,7),(30,15),
         (24,14),(22,17),(17,18),(14,22),(13,28),(7,31),(3,28),(0,22)],
        [(19,15),(25,7),(31,7),(32,16),(35,18),(42,11),(45,6),(50,5),
         (55,7),(54,12),(49,14),(47,13),(41,21),(38,24),(33,23),(31,32),
         (26,40),(20,46),(14,48),(8,44),(7,40),(15,36),(21,29),(24,19)],
        [(45,12),(53,6),(55,12),(59,14),(63,12),(61,17),(56,19),
         (53,28),(53,37),(49,44),(43,44),(41,40),(42,30),(48,17),(46,16)],
        [(58,14),(62,13),(69,4),(77,0),(84,3),(86,6),(80,14),(79,27),
         (80,39),(78,45),(72,50),(65,46),(61,45),(65,41),(68,31),
         (69,21),(71,11),(68,10),(63,16),(64,23),(61,29),(55,26),(54,22)],
    ),
    (
        [(0,51),(2,47),(9,47),(27,41),(43,34),(56,31),(66,25),(73,20),
         (70,16),(79,20),(77,23),(71,26),(65,32),(59,35),(51,43),
         (37,47),(26,52),(13,59),(9,60),(4,57)],
        [(0,80),(5,78),(19,69),(29,60),(34,53),(38,43),(40,34),(43,20),
         (42,12),(39,6),(43,0),(49,4),(55,9),(57,14),(55,21),(53,27),
         (55,31),(50,43),(46,51),(42,64),(38,69),(30,73),(24,77),(12,79)],
        [(61,53),(64,53),(73,60),(79,66),(82,74),(78,76),(70,81),(68,80),
         (67,71),(64,62)],
    ),
    (
        [(8,27),(14,32),(14,42),(12,49),(10,45)],
        [(18,17),(21,20),(22,30),(25,40),(30,36),(33,31),(39,32),(32,39),
         (25,43),(21,46),(19,38)],
        [(27,26),(32,18),(27,15),(34,14),(37,9),(37,0),(43,3),(46,6),
         (45,13),(50,13),(51,19),(58,17),(64,14),(67,19),(60,27),(55,33),
         (51,36),(47,35),(54,28),(55,23),(47,22),(43,27),(37,34),
         (32,32),(39,22),(39,18),(36,19)],
        [(27,29),(34,31),(42,31),(46,36),(51,33),(56,37),(56,41),
         (51,41),(56,47),(57,52),(54,55),(44,54),(50,49),(48,45),
         (44,41),(40,38),(36,38),(33,36)],
        [(10,55),(22,52),(33,48),(42,46),(48,41),(50,44),(44,50),
         (35,54),(25,60),(15,62),(11,60)],
        [(1,73),(6,72),(19,66),(31,61),(39,57),(45,58),(49,63),(49,67),
         (44,71),(47,81),(48,87),(45,92),(41,97),(36,97),(31,93),
         (20,90),(19,89),(31,88),(35,86),(36,81),(33,74),(28,74),
         (17,81),(11,82),(6,79)],
    ),
)


def brush(ch, width, height):
    """Lightly ease the carved corners, then fit to the individual register."""
    pieces = []
    for outline in _INK[ch]:
        p = np.array(outline, dtype=float)
        q = np.roll(p, -1, axis=0)
        # Keep some of the cut brush tips rather than rounding the whole glyph.
        vertices = np.stack([.84*p+.16*q, .16*p+.84*q], axis=1).reshape(-1, 2)
        pieces.append(Polygon(vertices).buffer(0))
    line = unary_union(pieces).simplify(.32)
    a,b,c,d = line.bounds
    return affinity.scale(affinity.translate(line,-.5*(a+c),-.5*(b+d)),
                          width/(c-a),-height/(d-b),origin=(0,0))


def relief(m, shape, project, back, front, face, edge, material=TYPE, sides=METAL):
    """A capped extrusion in an arbitrary orthogonal lettering plane."""
    for p in pts(shape):
        uv, f, rings = tri(p)
        a = [project(x,y,back) for x,y in uv]
        b = [project(x,y,front) for x,y in uv]
        m.surface(a,f[:,::-1].tolist(),edge,sides)
        m.surface(b,f.tolist(),face,material)
        i = 0
        for r in rings:
            for j in range(len(r)):
                l, k = i+j, i+(j+1)%len(r)
                m.quad(a[l],a[k],b[k],b[l],edge,sides)
            i += len(r)


def inscription(F, depth):
    """Gold face, light returning lip and dark bronze body on the front wall."""
    for i,(u,mid,w,h) in enumerate([(-5.78,2.16,1.26,1.90),(-1.95,2.03,1.30,.88),
                                   (2.06,2.17,1.36,1.48),(5.82,2.19,1.20,1.87)]):
        shape = affinity.translate(brush(i,w,h),u,mid)
        def at(x,y,r):
            return F.xyz(x,depth+r,y)
        # A slim backplate seats the individual strokes in the stone.
        relief(F.m,shape.buffer(.018,quad_segs=1),at,-.008,.023,'7b4927','573521',METAL)
        relief(F.m,shape,at,.021,.117,'f4b54d','b77026',METAL)
        relief(F.m,shape.buffer(-.009,quad_segs=1),at,.115,.137,'ffda7c','fff0ab')


def lintel(F, u, depth, mid, span):
    """The mixed-case inscription above each side opening has proportional spacing."""
    glyphs = []
    x = 0.
    for ch in 'Lanzhou University':
        if ch == ' ':
            x += .37
            continue
        # Use only the contour data already bundled with the campus.
        contours = []
        for p,f in F.m.glyph[ch]:
            coords = np.asarray(p)
            contours.append(unary_union([Polygon(coords[t]) for t in f]))
        shape = unary_union(contours).simplify(.006)
        lo,_,hi,_ = shape.bounds
        glyphs.append(affinity.translate(shape,xoff=x-lo))
        x += (hi-lo)+.13
    text = unary_union(glyphs)
    a,b,c,d = text.bounds
    text = affinity.translate(text,-.5*(a+c),-.5*(b+d))
    text = affinity.scale(text,span/(c-a),.735/(d-b),origin=(0,0))
    relief(F.m,text,lambda x,y,r:F.xyz(u+x,depth+r,mid+y),
           -.009,.078,'f1c365','946134')


# Capitals in the circular seal are narrower and simpler than the inscription
# on the lintels. Make them from centre lines, including the open counters.
_CAPS = {
    'L': [[(0,10),(0,0),(6,0)]],
    'A': [[(0,0),(3,10),(6,0)],[(1,3.5),(5,3.5)]],
    'N': [[(0,0),(0,10),(6,0),(6,10)]],
    'Z': [[(0,10),(6,10),(0,0),(6,0)]],
    'H': [[(0,10),(0,0)],[(6,10),(6,0)],[(0,5),(6,5)]],
    'O': [[(0,3),(0,7),(1,9),(3,10),(5,9),(6,7),(6,3),(5,1),(3,0),(1,1),(0,3)]],
    'U': [[(0,10),(0,2),(1.3,.4),(3,0),(4.7,.4),(6,2),(6,10)]],
    'I': [[(3,10),(3,0)],[(1,10),(5,10)],[(1,0),(5,0)]],
    'V': [[(0,10),(3,0),(6,10)]],
    'E': [[(6,10),(0,10),(0,0),(6,0)],[(0,5),(5,5)]],
    'R': [[(0,0),(0,10),(4,10),(6,8.4),(6,6.4),(4.2,5),(0,5)],[(3.1,5),(6,0)]],
    'S': [[(6,9),(4.3,10),(1.4,10),(0,8.5),(0,6.9),(1.3,5.6),
           (4.8,4.6),(6,3.5),(6,1.6),(4.6,0),(1.5,0),(0,1)]],
    'T': [[(0,10),(6,10)],[(3,10),(3,0)]],
    'Y': [[(0,10),(3,5),(6,10)],[(3,5),(3,0)]],
    '1': [[(1,8),(3.4,10),(3.4,0)],[(.7,0),(6,0)]],
    '9': [[(.3,.6),(2,0),(4.5,.8),(6,3),(6,8),(4,10),(2,10),
           (0,8.5),(0,6),(2,4.5),(4.5,4.5),(6,6)]],
}
_CAPS['0'] = _CAPS['O']


def _roman(ch, scale):
    outline = unary_union([LineString(p).buffer(.82,quad_segs=1,cap_style=2,join_style=2)
                           for p in _CAPS[ch]])
    return affinity.scale(affinity.translate(outline,-3,-5),scale,scale,origin=(0,0))


def roundel(m, x, y, h):
    """The large, low circular stone emblem faces the road in the east.

    At ground level only the projecting drum is seen. In a high view one
    reads the raised, pierced schoolhouse and letters in the horizontal plane.
    """
    def at(u,v,r):
        return x-v,y+u,h+r
    def raised(pg,lo=.0,hi=.155,c='d1cfc1'):
        relief(m,pg,at,lo,hi,c,'8a8678',ROCK,ROCK)
    def band(r,w):
        return Point(0,0).buffer(r,quad_segs=28).difference(
            Point(0,0).buffer(r-w,quad_segs=28))
    m.col(x,y,h-.69,4.93,.235,'908675',100,4.86,ROCK)
    m.col(x,y,h-.466,4.85,.465,'a5a296',100,4.85,ROCK)
    m.col(x,y,h-.085,4.91,.086,'b0ad9e',100,4.88,ROCK)
    raised(band(4.88,.134),-.017,.166)
    raised(band(3.427,.126),-.017,.169)
    for s in (-1,1):
        raised(Point(s*4.054,0).buffer(.137,quad_segs=5))
    for i,(w,ht) in enumerate([(.69,.934),(.74,.482),(.769,.773),(.624,.90)]):
        a = (i-1.5)*.492
        pg = affinity.rotate(brush(i,w,ht),-a,origin=(0,0),use_radians=True)
        raised(affinity.translate(pg,4.07*sin(a),4.07*cos(a)))
    words = 'LANZHOU UNIVERSITY'
    for i,ch in enumerate(words):
        if ch == ' ':
            continue
        a = (i-.5*(len(words)-1))*.139
        pg = affinity.rotate(_roman(ch,.052),a,origin=(0,0),use_radians=True)
        raised(affinity.translate(pg,4.115*sin(a),-4.115*cos(a)),hi=.13)
    for j,ch in enumerate('1909'):
        raised(affinity.translate(_roman(ch,.049),(j-1.5)*.499,-1.89),hi=.113)

    # The schoolhouse fills the inner circle. Leave the window openings deep.
    structure = [rect(-2.907,-.645,2.907,-.56),rect(-2.907,.36,2.907,.472),
                 rect(-2.907,-.095,2.907,-.018),rect(-.69,-.75,.69,-.65)]
    for step in range(3):
        w = .78+.109*step
        structure.append(rect(-w,-.803-.099*step,w,-.729-.099*step))
    for s in (-1,1):
        for j in range(10):
            p = s*(.516+j*.26)
            w = .047 if j%3==0 else .031
            structure.append(rect(p-w,-.64,p+w,.535 if j%3==0 else .447))
    structure.extend([rect(-.49,-.56,.49,.61),rect(-.28,.55,.28,.855),
                      rect(-.16,.79,.16,1.83),rect(-.049,1.79,.049,2.405)])
    arch = rect(-.294,-.648,.294,-.172).union(Point(0,-.172).buffer(.294,quad_segs=8))
    raised(unary_union(structure).difference(arch),hi=.126)
    raised(rect(-.52,-.66,.52,.264).difference(arch.buffer(.041)),.125,.227,'dfdace')
    raised(rect(-.049,.914,.049,1.73),.125,.16,'6a685e')
