"""Shared, metre-scale grade model for the campus, streets and the western hills.

Cadastral shapes are horizontal hints. Heights at named stations and plinths
are design levels digitised from the local terrain trend, not surveyed values.
See 地形设计.md for the evidence and limits of this reconstruction.
"""
from bisect import bisect_right
from functools import lru_cache
from pathlib import Path
import json
import math
import numpy as np
from scipy.interpolate import RegularGridInterpolator, PchipInterpolator
from scipy.ndimage import gaussian_filter, gaussian_filter1d, median_filter
from scipy.spatial import cKDTree
import shapely
from shapely.geometry import Polygon, LineString, Point
from access5 import WALLS, tie_grades

# Keep the V3 local datum. Ground is below the reference level of the paving,
# including its crown. No vertical gain is applied to the mountain.
DATUM = 1739.
SOIL_DROP = .054
DATA = Path(__file__).resolve().parents[3] / 'Yuzhong-Campus-3D/model/src'


def smooth(t):
    t = np.clip(t, 0., 1.)
    return t*t*(3.-2.*t)


def blendmask(x, y):
    """Fraction of unmodified background DEM, outside the graded fan."""
    return smooth(np.maximum(np.maximum((-685.-x)/176., (x-869.)/155.),
                             np.maximum((y-506.)/150., (-525.-y)/143.)))


class GroundSurface:
    """Exact sampler for the SW–NE diagonals of the terrain triangles.

    Shared with the map, ground-following camera and collision texture.
    Supports scalars, point clouds, and e.g. (1,n) by (m,1) arrays.
    """
    def __init__(self, x, y, h):
        self.x, self.y, self.h = x, y, h

    def __call__(self, x, y):
        u, v = self.x, self.y
        if np.isscalar(x) and np.isscalar(y):
            i = max(0, min(bisect_right(u, x)-1, len(u)-2))
            j = max(0, min(bisect_right(v, y)-1, len(v)-2))
            a = (x-u[i])/(u[i+1]-u[i])
            b = (y-v[j])/(v[j+1]-v[j])
            h = self.h
            k = h[j, i]
            if a >= b:
                return float((1.-a)*k + (a-b)*h[j, i+1] + b*h[j+1, i+1])
            return float((1.-b)*k + (b-a)*h[j+1, i] + a*h[j+1, i+1])
        x, y = np.asarray(x), np.asarray(y)
        i = np.clip(np.searchsorted(u, x)-1, 0, len(u)-2)
        j = np.clip(np.searchsorted(v, y)-1, 0, len(v)-2)
        a, b = (x-u[i])/(u[i+1]-u[i]), (y-v[j])/(v[j+1]-v[j])
        A, B = self.h[j, i], self.h[j, i+1]
        C, D = self.h[j+1, i+1], self.h[j+1, i]
        result = A + (D-A)*b + (B-A)*a + (C-D-B+A)*np.minimum(a, b)
        return float(result) if result.ndim == 0 else result


@lru_cache(1)
def observed():
    with np.load(DATA/'relief.npz') as src:
        return src['x'], src['y'][::-1], src['height'][::-1].astype(float)-DATUM


@lru_cache(1)
def footprints():
    rows = json.loads((DATA/'layout.json').read_text(encoding='utf8'))
    return [(key, name, Polygon(p).buffer(0.)) for key, name, kind, _, p in rows
            if kind == 'building' and len(p) >= 3]


def terrain_trend():
    """Robust, locally planar estimator of the alluvial fan underlying the DSM.

    Neighbourhoods have a Gaussian radius of ~42 m. Iteratively discount
    positive residuals (canopies, roofs) and, more gently, low radar outliers.
    Unlike a simple low-pass filter this preserves a tilted datum at a gap in
    the observations. Use coordinates local to the crop for the linear solve.
    """
    xs, ys, dem = observed()
    east, north = (xs > -1240.) & (xs < 1470.), (ys > -850.) & (ys < 860.)
    x, y = np.meshgrid(xs[east], ys[north])
    raw = dem[np.ix_(north, east)]
    buildings = shapely.union_all([p.buffer(6., quad_segs=3) for _, _, p in footprints()])
    shapely.prepare(buildings)
    prior = np.where(shapely.contains_xy(buildings, x, y), .33, 1.)
    # The morphology is only an initialisation. All three solves use raw data.
    h = median_filter(raw, 3)
    for _ in range(3):
        r = raw-h
        weight = prior/(1.+(r/np.where(r > 0., 1.45, 2.5))**2)
        def mean(a):
            return gaussian_filter(weight*a, (1.36, 1.65), mode='nearest')
        sx, sy, sxy = mean(x), mean(y), mean(x*y)
        A = np.stack([mean(1.), sx, sy, sx, mean(x*x), sxy, sy, sxy, mean(y*y)], -1)
        b = np.stack([mean(raw), mean(x*raw), mean(y*raw)], -1)
        c = np.linalg.solve(A.reshape(raw.shape+(3, 3)), b[..., None])[..., 0]
        h = c[..., 0] + x*c[..., 1] + y*c[..., 2]
    return RegularGridInterpolator((ys[north], xs[east]), h,
                                   bounds_error=False, fill_value=np.nan)


# Each station below is (approximate east, north, relative metres). Project it
# onto its actual curved alignment before interpolating in chainage. East and
# west connections are named separately so coincident OSM way IDs are harmless.
# Positive transverse slope climbs towards the left of the supplied polyline.
PROFILES = {
    '安亭大道及西接段': (-.009, [
        (-514,-189,23.05),(-506,-189,22.73),(-479,-189,21.17),(-429,-189,18.98),
        (-369,-188,18.03),(-301,-186,16.87),(-259,-185,16.28),
        (-218,-185,15.92),(-160,-185,15.25),(-111,-183,14.60),
        (-40,-181,13.84),(-26,-181,13.81),(-13,-180,13.74),(33,-179,13.16),(76,-178,12.74),
        (128,-176,12.24),(184,-175,11.83),(214,-174,11.71),(261,-173,11.01)]),
    '树帜大道及东接段': (-.008, [
        (-66,-56,12.47),(-50,-56,12.35),(-16,-55,12.18),(5,-55,11.89),
        (50,-54,10.68),(74,-53,10.21),(117,-52,10.82),
        (150,-52,11.07),(181,-51,11.02),(217,-50,10.78),
        (255,-48,10.62),(290,-25,10.17),(340,-23,9.80),
        (410,-21,9.20),(470,-20,8.92),(530,-19,8.43),
        (574,-18,7.87),(631,-17,7.33)]),
    '迪生大道·博物馆弯道及南段': (-.010, [
        (-301,-186,16.87),(-300,-209,17.09),(-297,-230,17.35),
        (-266,-260,17.43),(-227,-298,17.11),(-178,-345,16.77),
        (-138,-373,16.65),(-69,-371,16.31),(-20,-370,15.83),
        (76,-368,15.03),(118,-367,14.77),(213,-364,13.96),
        (262,-363,13.62),(308,-362,13.16)]),
    '隆基大道': (.012, [
        (408,70,8.14),(349,69,8.56),(295,68,8.76),(248,67,9.17),
        (215,66,9.54),(161,64,9.81),(99,63,9.89),(71,62,9.99),
        (12,61,10.56),(-24,60,10.74),(-68,58,11.09),
        (-108,57,11.45),(-128,57,11.66),(-167,56,11.99),
        (-187,55,12.31),(-250,54,13.70),(-297,52,14.82),(-336,51,16.08)]),
    '迪生西弯': (.010, [(-385,-384,20.05),(-310,-384,18.84),(-288,-369,18.12),
                         (-227,-298,17.11),(-194,-266,16.39),(-164,-235,15.80),(-111,-183,14.60)]),
    '博雅路': (.011, [(-66,-56,12.47),(-67,-16,12.02),(-67,4,11.86),(-68,30,11.44),(-68,58,11.09),(-70,117,10.87),(-71,149,10.60)]),
    '文魁大道': (.011, [(401,279,4.46),(318,277,5.27),(205,274,6.74),(146,272,6.99),
                      (82,270,7.46),(-4,267,8.84),(-64,265,9.61),(-140,263,10.48),
                      (-203,261,11.46),(-255,260,12.18),(-340,257,13.57)]),
    '俊逸路': (-.013, [(205,274,6.74),(209,186,7.78),(211,140,8.36),(215,66,9.54)]),
    '励志路': (-.008, [(401,279,4.46),(403,220,5.10),(405,160,6.33),(408,70,8.14),
                     (410,-21,9.20),(413,-109,9.67),(414,-161,10.11),(409,-192,10.52),
                     (339,-197,10.83),(300,-198,11.03),(301,-211,11.15)]),
    '至公楼东南连接': (-.013, [(409,-192,10.52),(470,-192,10.03),(552,-191,9.68),
                         (594,-190,9.39),(635,-189,9.20)]),
    '西廊连接': (.007, [(296,-102,10.05),(295,-68,10.20),(293,-25,10.14)]),
    '东侧南北向连接': (-.011, [(633,-102,8.13),(633,-146,8.66),(635,-189,9.20)]),
    '至公楼西南连接': (.009, [(261,-173,11.01),(281,-181,11.06),(300,-198,11.03)]),
    '学府大道': (-.012, [(808,-96,7.14),(812,-212,9.08),(816,-310,10.37),
                        (820,-439,12.61),(815,-492,13.46),(744,-530,14.40)]),
    232120947: (.011, [(-438,126,17.72),(-448,116,18.11),(-456,95,18.66),
                          (-457,74,18.84),(-449,54,18.63),(-436,37,18.38)]),
    232120954: (-.007, [(-580,353,26.19),(-560,347,25.08)]),
    232120977: (-.008, [(-570,393,25.44),(-566,382,25.23),(-566,372,25.33),(-576,370,26.09)]),
    245935909: (-.009, [(-437,82,18.14),(-391,83,17.13),(-359,83,16.47),(-337,84,15.96)]),
    231922325: (-.011, [(48,269,8.07),(49,206,8.69),(51,149,9.36),(54,62,10.08)]),
    '南场外环': (-.009, [(-61,-519,18.97),(82,-518,17.18),(158,-516,16.29)]),
    232120952: (.018, [(-546,-133,25.12),(-550,-10,24.88),(-548,82,24.16),
                         (-544,143,23.88),(-544,161,24.05),(-569,185,25.05),
                         (-571,217,25.83),(-564,304,25.25),(-552,438,24.94),(-545,533,25.72)]),
    232120956: (-.012, [(-516,-132,23.42),(-546,-133,25.12),(-610,-133,28.90),
                         (-648,-134,31.04),(-690,-135,33.94),(-754,-137,38.62),(-807,-139,42.91)]),
    232120978: (-.018, [(-516,-132,23.42),(-514,-189,23.05)]),
    448219467: (.016, [(-471,-530,25.05),(-473,-449,24.35),(-489,-361,23.74),
                         (-502,-289,23.54),(-516,-211,23.11),(-514,-189,23.05)]),
    346706574: (-.009, [(-336,51,16.08),(-338,118,15.73),(-341,243,13.80),
                        (-389,242,14.47),(-441,241,15.92),(-439,153,17.30),
                        (-437,82,18.11),(-435,0,18.65),(-431,-70,19.08)]),
    464554947: (.012, [(-431,-70,19.08),(-471,-71,20.31),(-519,-72,22.90),(-516,-132,23.42)]),
    231918806: (-.010, [(218,-83,10.76),(217,-50,10.78),(216,-12,10.54),(215,66,9.54)]),
    1455385209: (-.011, [(301,-211,11.15),(305,-305,12.40),(308,-362,13.16)]),
    1426248342: (.008, [(296,-102,10.05),(298,-145,10.32),(300,-198,11.03)]),
    245935380: (-.010, [(633,-102,8.13),(631,-17,7.33),(629,57,6.20),(581,58,6.33),(529,57,7.12)]),
    1426248343: (.007, [(808,-83,7.05),(743,-67,7.18),(695,-88,7.55),(676,-90,7.55),(632,-91,8.05)]),
    1426248344: (.009, [(809,-112,7.45),(739,-136,7.63),(719,-122,7.43),(695,-119,7.55),(676,-120,7.55),(633,-121,8.33)]),
    398946714: (.010, [(1020,-91,3.95),(926,-94,5.44),(864,-95,6.59),(808,-96,7.14)]),
    232120959: (-.007, [(-429,-141,18.99),(-453,-142,19.71),(-486,-143,21.37),(-489,-132,21.84),
                         (-486,-121,21.53),(-454,-120,20.09),(-430,-120,19.17)]),
    '至公楼东门': (-.003, [(394,-110,9.87),(413,-110,9.67),(424,-109,9.54)]),
    '中轴草坪': (-.004, [(98,-117,13.24),(103,-117,13.24),(127,-116,12.52),(166,-115,11.43),
                          (213,-114,10.85),(248,-113,10.62),(291,-112,10.04)]),
    '外围台地': (-.005, [(-440,243,15.89),(-454,252,15.47),(-511,251,15.47),(-528,251,16.17)]),
    231918812: (.009, [(82,-367,14.99),(79,-316,14.16),(78,-291,13.75),
                       (76,-235,13.12),(76,-210,12.94),(76,-178,12.74)]),
    346694253: (.004, [(69,62,10.02),(70,21,9.94),(71,-3,10.15)]),
    346694254: (-.004, [(-4,-15,11.11),(23,-14,10.90),(51,-13,10.27),(62,-13,10.15)]),
    346694255: (.004, [(93,-13,10.45),(80,-12,10.15)]),
    464554901: (-.004, [(-516,-133,23.42),(-489,-132,21.84)]),
    1217613684: (.009, [(158,-516,16.29),(236,-515,15.46),(235,-505,15.37),(157,-505,16.16),(158,-516,16.29)]),
    '研究生公寓北路': (-.010, [(308,-423,13.98),(309,-434,14.37),(313,-438,14.49),
                           (350,-438,14.63),(419,-438,14.37),(468.3,-438,14.12),
                           (503,-438,13.95),(576,-438,13.63),(638.9,-438,13.32),(643.9,-436.5,13.30)]),
    '彩绘墙南口': (-.012, [(471.76,-419.41,13.47),(471.,-433,13.94),(468.3,-438,14.12)]),
    '人文社科组团东路': (-.013, [(193.5,-364.52,14.09),(193.5,-368.6,14.18),
                           (193.5,-374.,14.59),(193.5,-494.,14.59)]),
    '南侧连接': (-.012, [(308,-362,13.16),(357,-363,12.73),(413,-364,12.48)]),
    '南区食堂西侧': (-.008, [(307,-362,13.16),(308,-397,13.39),(308,-423,13.98),
                         (360,-423,13.74),(415,-423,13.53),(472,-419,13.47)]),
    '南北穿广场': (-.004, [(76,-178,12.74),(75,-146,13.24),(75,-118,13.24),(74,-90,13.24),
                         (74,-74,10.24),(74,-53,10.21),(72,-22,10.15)]),
}


def _road_key(row):
    if row.get('osm') == [231922326] and row['points'][-1][0]>0.:
        return '南场外环'
    if row['name'] == '力行西路':
        return '迪生西弯'
    return row['name'] or (row['osm'][0] if row['osm'] else '')


def _sample(line, step=.8):
    length = line.length
    s = np.linspace(0., length, 1 + max(2, math.ceil(length/step)))
    xy = shapely.get_coordinates(shapely.line_interpolate_point(line, s))
    d = np.gradient(xy, axis=0)
    d /= np.maximum(1.e-12, np.linalg.norm(d, axis=1)[:, None])
    return s, xy, d


def _project(x, y, s, xy, tangent):
    query = np.column_stack((x, y))
    dist, i = cKDTree(xy).query(query)
    delta, d = query-xy[i], tangent[i]
    offset = np.clip(s[i]+np.sum(delta*d, axis=1), 0., s[-1])
    return offset, delta[:, 1]*d[:, 0]-delta[:, 0]*d[:, 1], dist


def _grade_roads(X, Y, natural, network):
    """Blend station profiles in plan, meeting at one shared junction surface."""
    surface = GroundSurface(X[0], Y[:, 0], natural)
    n = X.shape
    total, weight, influence = np.zeros(n), np.zeros(n), np.zeros(n)
    # Construction-time pedestrian extensions do not alter the grading.
    # Preserve the same southern service grades in standalone scene imports.
    network = list(network)
    # Preserve a broad, gentle longitudinal fall on the grass axis. This
    # grading guide is never added to the paving or walk network.
    network.append(dict(name='中轴草坪',category='walk',width=4.17,
                        points=[p[:2] for p in PROFILES['中轴草坪'][1]]))
    widths={'南侧连接':6.5, '南区食堂西侧':4.6, '研究生公寓北路':6.86,
            '彩绘墙南口':5.2, '人文社科组团东路':5.8}
    for key,width in widths.items():
        if not any(r['name'] == key for r in network):
            network.append(dict(name=key,category='road',width=width,
                                points=[p[:2] for p in PROFILES[key][1]]))
    for row in network:
        line = LineString(row['points'])
        if line.length < .5:
            continue
        spec = PROFILES.get(_road_key(row))
        walk = row['category'] == 'walk'
        if walk and spec is None:
            continue
        s, xy, tangent = _sample(line)
        if spec:
            fall, controls = spec
            stations = np.array([line.project(Point(x, y)) for x, y, _ in controls])
            stations[0], stations[-1] = 0., line.length
            profile = PchipInterpolator(stations, [p[2] for p in controls])
        else:
            # The minor lanes follow their own smoothed longitudinal section.
            fall = .008 if tangent[len(s)//2, 0] < 0 else -.008
            profile = PchipInterpolator(s, gaussian_filter1d(surface(*xy.T), 11., mode='nearest'))
        margin = row['width']*.5 + (3.7 if spec else 2.9)
        feather = 21. if spec else 14.
        x0, y0, x1, y1 = line.bounds
        r = margin+feather
        a = np.s_[np.searchsorted(Y[:, 0], y0-r):np.searchsorted(Y[:, 0], y1+r),
                  np.searchsorted(X[0], x0-r):np.searchsorted(X[0], x1+r)]
        k, lateral, d = _project(X[a].ravel(), Y[a].ravel(), s, xy, tangent)
        h = profile(k) + fall*np.clip(lateral, -margin, margin)
        w = 1.-smooth((d-margin)/feather)
        w2 = w*w*(.32 if walk else 1. if spec else .31) * np.exp(-(d/(margin+.2))**2)
        shape = X[a].shape
        total[a] += (w2*h).reshape(shape)
        weight[a] += w2.reshape(shape)
        influence[a] = np.maximum(influence[a], w.reshape(shape))
    road = np.where(weight > 0., total/np.maximum(weight, 1.e-14), natural)
    return road, influence


# (label, west, south, east, north, top, depth of the landscaped transition).
# Hard edges enter the mesh as actual grid lines, not just sampled constraints.
# All playing areas, their runoff zones, and the south pond are level.
SPORTS = [
    ('东区田径场',553,86,668,274,3.88,25),
    ('西区田径场',-512,249,-391,432,15.47,20),
    ('南部运动场',196,-498,302,-374,14.56,16),
    ('西区篮排球场',-386,257,-346,429,14.32,13),
    ('东区篮球场',323,118,383,190,6.57,17),
    ('网球场',64,219,194,259,7.17,18),
    ('东区小球场',546,-5,612,37,7.21,16),
    ('旧球场',-174,-16,-76,46,11.96,15),
    ('彩绘墙西侧球场',418,-416,458,-375,13.04,10),
    ('南区水面',-472,-424,-427,-371,23.12,13),
]
PADS = [
    ('东门',674,-154,700,-56,7.55,24),
    ('迎宾岛',715,-118,745,-88,7.37,8),
    ('群雕',596,-122,622,-90,8.24,23),
    ('至公楼',326,-184,398,-40,9.87,17),
    ('至公楼西庭',303,-140,326,-82,9.87,17),
    ('中心广场',47,-146,103,-90,13.24,24),
    ('下平台',67,-74,81,-63,10.24,12),
    ('北庭',57,-27,86,2,10.15,12),
    ('昆仑堂阶前',-115,-164,-89,-76,13.76,17),
    ('昆仑堂主楼',-228,-159,-148,-81,15.09,22),
    ('天山堂',96,-39,204,-19,11.08,18),
    ('天山堂阶前',144,-46.5,190,-36,11.08,12),
    ('贺兰堂',-52,-42,28,-26,12.25,15),
    ('贺兰堂阶前',-50,-49,-13,-36,12.25,12),
    ('秦岭堂',96,-294,244,-190,11.95,22),
    ('陇山堂',-77,-302,49,-193,13.89,22),
    ('秦岭堂阶前',143,-219,232,-181.4,11.95,12),
    ('陇山堂阶前',-63,-197,-8,-187.5,13.89,10),
    ('闻欣堂',-151,64,-102,129,11.47,23),
    # Contiguous slabs at the auditorium datum. Leave the verges free to
    # fall away into the surrounding streets. Only the decks are level.
    ('西侧简易羽网',-175,64,-142,133.5,11.47,10),
    ('东侧匹克球场',-110,74.8,-78,138,11.47,9),
    ('宏远楼',434,-284,670,-202,10.19,20),
    ('学术交流中心',304,-3,391,45,9.12,18),
    ('体育馆及车位',254,82,320,138,7.98,19),
    ('穹顶',313,195,381,258,5.42,17),
    ('游泳馆',-532,142,-453,239,18.32,16),
    ('致远楼',-36,301,40,377,7.57,24),
    ('学24',-416,-226,-324,-201,18.17,18),
    ('学25',-417,-264,-316,-241,18.84,13),
    ('学26',-384,-313,-320,-289,19.23,15),
    ('学27',-384,-355,-311,-331,19.74,16),
    ('学28',-506,-224,-437,-201,20.49,13),
    ('学29',-496,-265,-435,-241,20.85,12),
    ('学30',-490,-318,-414,-294,21.16,16),
    ('学31',-479,-358,-407,-334,21.53,15),
    ('玉树苑',-415,100,-351,157,17.33,23),
    ('嘉禾苑',-183,154,-144,220,11.82,18),
    ('芝兰苑',-130,151,-75,230,11.02,15),
    ('桃李食园',-307,-13,-262,19,14.79,18),
    ('紫芝苑',315,-415,399,-374,13.94,12),
    ('研究生公寓西一',319,-503,381,-445,14.68,12),
    ('研究生公寓西二',388,-503,450,-445,14.42,12),
    ('研究生公寓东一',472,-503,534,-445,14.00,12),
    ('研究生公寓东二',545,-503,607,-445,13.68,12),
    ('南区组团',107,-477,188.93,-381,15.77,16),
    ('闻韶楼',491,-410,584,-324,12.50,20),
]
# Deliberate close pairs of grid lines are the two sides of a retaining wall.
# The long faces themselves, coping stones and outlets are in earthworks.py.
WALL_X = [d for axis,a,b,*_ in WALLS if axis=='x' for d in (a,b)]
WALL_X += [-524.,-390.5,-386.8,187.10,190.,193.5,196.4,199.,246.7,251.3,346.,349.,365.,576.5,579.1,597.2,599.7,617.8,620.4,624.,632.]
WALL_X += [414.5,421.,427.5,457.+1./3.,464.+2./3.,465.3]
WALL_Y = [d for axis,a,b,*_ in WALLS if axis=='y' for d in (a,b)]
WALL_Y += [-400.09,-394.41,-368.6,-369.75,-367.,-371.75,68.,71.,74.8,77.2,84.,356.2,359.8]
WALL_Y += [-419.5,-377.5]


def _axis(marks, step):
    marks = sorted(set(marks))
    return np.r_[np.concatenate([np.linspace(a, b, max(1, math.ceil((b-a)/step)), endpoint=False)
                                  for a, b in zip(marks, marks[1:])]), marks[-1]]


@lru_cache(1)
def grids():
    # Extra sampling is local to built ground and the near western slope.
    # A fractional tick never depends on floating point arange termination.
    x_edges = [155.,158.8,162.9,166.7,171.1,175.6,179.9,-480.,-473.4,-475.,-476.,-427.,-422.,-393.,-389.,-379.,-343.,-335.,-340.,-139.,-134.,-72.,-64.,67.,81.,295.,300.,-801., 886., *WALL_X, *[p[i] for p in SPORTS+PADS for i in (1,3)]]
    y_edges = [-509.,-502.,-430.,-426.,217.,245.5,57.,61.,145.,159.,244.,278.,283.,-186.4,-180.,-176.,-171.,-74.,-59.,-56.,-53.,-48.,-553., 552., *WALL_Y, *[p[i] for p in SPORTS+PADS for i in (2,4)]]
    xs = np.r_[np.arange(-4560.,-1870.,82.),np.arange(-1870.,-1370.,26.),
               np.arange(-1370.,-804.,4.6),_axis(x_edges, 8.),np.arange(897.,1036.,13.),
               np.arange(1052.,1860.,36.),np.arange(1870.,4500.,86.)]
    ys = np.r_[np.arange(-4480.,-1420.,93.),np.arange(-1420.,-720.,35.),
               np.arange(-709.,-555.,8.),_axis(y_edges, 6.8),np.arange(559.,744.,7.),
               np.arange(750.,1588.,34.),np.arange(1597.,4500.,81.)]
    return xs, ys


def _landforms(X, Y, terrain, roads, corridor):
    """Terraces, drainage falls, rolling lawn and the ramped western campus."""
    z = terrain.copy()
    xs, ys = X[0], Y[:, 0]
    def patch(x0, y0, x1, y1, margin):
        return np.s_[np.searchsorted(ys, y0-margin):np.searchsorted(ys, y1+margin, 'right'),
                     np.searchsorted(xs, x0-margin):np.searchsorted(xs, x1+margin, 'right')]
    def to_box(k, x0, y0, x1, y1):
        return np.hypot(np.maximum(0., np.maximum(x0-X[k], X[k]-x1)),
                        np.maximum(0., np.maximum(y0-Y[k], Y[k]-y1)))
    # Older residential blocks have stepped plots. Only attenuate the in-plot
    # fall inside mapped, modest footprints. Do not flatten the whole ward.
    sample = GroundSurface(xs, ys, terrain)
    for _, _, p in footprints():
        x0,y0,x1,y1 = p.bounds
        if not (-785 < x0 < 771 and -535 < y0 < 470 and 100. < p.area < 7400.):
            continue
        if x1-x0 > 121 or y1-y0 > 109:
            continue
        k = patch(x0, y0, x1, y1, 14.)
        a = .92*(1.-smooth(to_box(k,x0,y0,x1,y1)/14.))
        h = sample(p.centroid.x, p.centroid.y)
        z[k] += a*(h-z[k])
    # Level the long reading rooms and lawns without flattening their edges.
    # These rolls are only tens of centimetres, with drainage between them.
    for x,y,rx,ry,rise in [
        (131,-137,27,19,.24),(155,-86,32,14,.30),(207,-138,41,16,.39),
        (248,-85,22,16,.26),(253,-141,20,13,.21),(-31,-151,40,8,.22),
        (-28,-89,43,9,.27),(464,-92,36,10,.32),(516,-125,34,11,.26),
        (557,-91,24,10,.16),(560,-121,23,11,.17),(-69,273,24,15,.31),
        (-153,310,29,18,.32),(-218,-186,52,12,.20),(-164,-285,27,17,.24),
        (34,-337,66,15,.27),(155,-322,56,23,.37),(240,-298,37,18,.48)]:
        k = patch(x,y,x,y,max(rx,ry))
        r = ((X[k]-x)/rx)**2+((Y[k]-y)/ry)**2
        z[k] += rise*smooth(1.-r)
    # Pads are independent. Raised forecourts must not drag an adjacent road
    # uphill with them. Accumulate rather than overwriting overlapping margins.
    values = np.zeros_like(X)
    weights = np.zeros_like(X)
    lock = np.zeros_like(X)
    def bench(k, dist, level, fade):
        a = 1.-smooth(dist/fade)
        weights[k] += a**3
        values[k] += a**3*level
        lock[k] = np.maximum(lock[k], a)
    for _,x0,y0,x1,y1,level,fade in SPORTS+PADS:
        k = patch(x0,y0,x1,y1,fade)
        bench(k,to_box(k,x0,y0,x1,y1),level,fade)
    # West campus was developed after the DSM acquisition. Cut four offset
    # benches along the diagonal comb, leaving the ravines behind it intact.
    for x0,y0,x1,y1,level in [(-770,-33,-647,-62,32.20),(-748,31,-625,-1,31.31),
                              (-717,96,-600,60,29.98),(-680,166,-565,119,28.54)]:
        k = patch(x0,y1,x1,y0,53.)
        dx,dy = x1-x0,y1-y0
        l = np.hypot(dx,dy)
        u,v = X[k]-x0,Y[k]-y0
        s,t = (u*dx+v*dy)/l,(v*dx-u*dy)/l
        a = np.hypot(np.maximum(0.,np.maximum(-s-1.,s-l-1.)),np.maximum(0.,np.abs(t)-13.8))
        bench(k,a,level,31.)
    # Inclined museum forecourt follows the SE-facing entrance, stopping
    # before the adjacent diagonal road.
    k = patch(-286,-265,-157,-205,18)
    a,b = X[k]+187.83,Y[k]+234.82
    u,v = a*math.cos(.824)+b*math.sin(.824),a*math.sin(.824)-b*math.cos(.824)
    d = np.hypot(np.maximum(0.,np.maximum(-41.-u,u-40.)),np.maximum(0.,np.maximum(-23.-v,v-6.7)))
    bench(k,d,16.24,17.)
    core = patch(-257,-251,-220,-215,14)
    bench(core,to_box(core,-257,-251,-220,-215),16.24,14.)
    target = np.where(weights > 0.,values/np.maximum(weights,1.e-12),z)
    z += lock*(target-z)
    z += corridor*(roads-z)
    # Gradual ascent from the hillside service street to the science
    # forecourt. Dampen the short bump left by a former driveway.
    k=patch(-620.,-47.,-556.,-37.,9.)
    x,y=X[k],Y[k]
    ramp=25.08+(-556.-x)*.063-.007*(y+42.)
    strength=(1.-smooth(to_box(k,-620.,-47.,-556.,-37.)/9.))*smooth((-551.-x)/5.)
    z[k]+=(ramp-z[k])*strength
    # The two halves of the little western loop share a turning apron.
    # Hold its transverse verge close to level across the tight bend.
    k=patch(-515.,-145.,-437.,-118.,12.)
    x,y=X[k],Y[k]
    turning=np.interp(x,[-529,-516,-493,-489,-485,-457,-430],
                          [24.16,23.41,21.90,21.79,21.70,20.22,19.03])
    turning+=.005*(y+132.)
    z[k]+=(turning-z[k])*(1.-smooth(to_box(k,-515.,-145.,-437.,-118.)/12.))
    # The paving through the middle of the main axis has a mild fall
    # towards the circular court. Preserve its two flanking green swales.
    a = smooth((Y+148)/14.)*smooth((-87-Y)/14.)
    a *= smooth((X+115)/24.)*smooth((65.-X)/18.)
    level = 13.76-.52*smooth((X+89.)/136.)
    z += (level-z)*a
    # Two approach paths through the lawns avoid the northern flights.
    # Preserve their crossfall at each tie-in and use a constant grade in
    # between. The separate turf strips retain their own rolling profiles.
    for x0,x1 in [(-31.,-24.),(.1,9.1)]:
        k=patch(x0,-101.2,x1,-63.,14.)
        x,y=X[k],Y[k]
        bound=(y<=-63.) & (y>=-101.2)
        start=GroundSurface(xs,ys,z)(x,np.full_like(y,-63.))
        finish=13.76-.52*smooth((x+89.)/136.)
        ramp=start+(finish-start)*(-63.-y)/38.2
        z[k]+=(ramp-z[k])*bound*(1.-smooth(to_box(k,x0,-101.2,x1,-63.)/14.))
    # Only the fields and entrance platforms are absolute. Allow each
    # building plot to drain into the road verge and keep its structure level.
    hard = {'东门','迎宾岛','群雕','至公楼','中心广场','北庭','下平台','昆仑堂阶前',
            '天山堂阶前','贺兰堂阶前','秦岭堂阶前','陇山堂阶前','闻欣堂','紫芝苑','游泳馆',
            '学24','学25','学26','学27','学28','学29','学30','学31'}
    hard.update({'西侧简易羽网','东侧匹克球场'})
    hard.update({'南区组团','研究生公寓西一','研究生公寓西二','研究生公寓东一','研究生公寓东二'})
    for name,x0,y0,x1,y1,level,_ in SPORTS+PADS:
        k = patch(x0,y0,x1,y1,0.)
        a = 1. if name in hard or any(name==s[0] for s in SPORTS) else 1.-smooth((corridor[k]-.65)/.35)
        z[k] += (level-z[k])*a
    # The solar light and low swell seen to its east in the student walk
    # (FIELD-22/23). An asymmetric crest wholly inside the lawn, clear of
    # the path, road, and building platforms. Amplitude is an estimate.
    k=patch(151.,-133.,188.,-94.,0.)
    u,v=X[k]-167.1,Y[k]+113.4
    q=((u+.21*v)/np.where(u>0,15.1,12.4))**2+(v/15.95)**2
    z[k]+=1.06*smooth(1.-q)
    # Continue the old court entrance across the narrow turf strip to
    # Boya Road, avoiding the sharp lip of the hard athletic platform.
    k=patch(-76.,-1.,-71.,9.,7.)
    x,y=X[k],Y[k]
    a=np.clip((x+76.)/5.,0.,1.)
    at_edge=GroundSurface(xs,ys,z)(np.full_like(y,-71.),y)
    strength=(x>=-76.)*(x<=-71.)*(1.-smooth(to_box(k,-76.,-1.,-71.,9.)/7.))
    z[k]+=strength*(11.96+a*(at_edge-11.96)-z[k])
    # The northern arc consists of broad, curved flights, 3 risers apiece.
    # Lower the subgrade slightly in the middle to leave room for the treads.
    k = patch(67,-90,81,-74,0.)
    z[k] = 10.24+(-74.-Y[k])*(3./16.) - .13*np.sin(np.pi*(-74.-Y[k])/16.)
    return tie_grades(X,Y,z)


# A traverse follows the broad contours of the raw hill, staying between
# the two planted characters. The geometry and visitor map share this line.
STOPS = [
    (-809.735,-141.476),(-833,-146),(-845,-86),(-872,-36),(-896,-17),(-906,3),
    (-909,32),(-909,51),(-902,70),(-901,80),(-909,73),(-930,54),
    (-950,21),(-981,-10),(-1011,-27),(-1047,-37),(-1077,-32),(-1100,-32),
    (-1115,-43),(-1123,-38),(-1124,-18),(-1104,-7),(-1080,2),(-1060,15),
    (-1044,39),(-1036,72),(-1036,97),(-1041,103),(-1049,86),(-1053,68),
    (-1064,54),(-1086,46),(-1114,44),(-1138,50),(-1160,61),(-1192,78),
    (-1216,88),(-1233,90),(-1252,77),(-1251,47),(-1252,22),(-1258,-7),
    (-1259,-20),(-1262,-32),(-1271,-26),(-1274,-7),(-1282,26),
    (-1294,55),(-1309,75),(-1328,83),(-1336.45,78.77)]
TRAIL_LEVELS = {0:42.97,2:49.,5:68.45,9:82.25,13:99.58,18:124.55,21:134.16,
                24:148.25,27:156.8,31:171.34,34:182.,38:196.7,43:210.9,
                46:221.56,48:225.,49:227.77,50:228.16}
TRAIL_RESTS = (2,9,18,27,38,43,49)
TRAIL_VIEW = (-1115.04,-42.)


def trail_points():
    """Rounded east/north vertices shared by the path, grading and map."""
    from streets import smooth as round_bends
    return [(float(x),float(y)) for x,y in round_bends(STOPS,10.)]


def _trail_matrix(X,Y,points):
    """Sparse matrix for linear interpolation on the actual terrain triangles."""
    from scipy.sparse import csr_matrix
    x,y=points.T
    i=np.searchsorted(X[0],x)-1
    j=np.searchsorted(Y[:,0],y)-1
    u=(x-X[j,i])/(X[j,i+1]-X[j,i])
    v=(y-Y[j,i])/(Y[j+1,i]-Y[j,i])
    a=j*X.shape[1]+i
    b=a+X.shape[1]
    vertices=np.column_stack((a,a+1,b,b+1))
    coeff=np.column_stack((1.-np.maximum(u,v),np.maximum(u-v,0.),
                           np.maximum(v-u,0.),np.minimum(u,v)))
    rows=np.repeat(np.arange(len(x)),4)
    return csr_matrix((coeff.ravel(),(rows,vertices.ravel())),shape=(len(x),X.size))


def _trail_shoulders(X,Y,Z,line,stations,zone,r):
    """Spread the cuts over a narrow strip. Leave every trail face fixed."""
    from scipy.sparse import csr_matrix, diags
    from scipy.sparse.linalg import spsolve
    # Fix each vertex of each triangle touched by paving. This keeps
    # the rest areas and the crossfall intact on the irregular grid.
    footprint=shapely.union_all([line.buffer(1.2)]+[
        line.interpolate(stations[i]).buffer(2.62) for i in TRAIL_RESTS])
    shapely.prepare(footprint)
    width=X.shape[1]
    index=np.flatnonzero(zone)
    p=index[r<14.]
    faces=np.vstack((np.c_[p,p+1,p+width+1],np.c_[p,p+width,p+width+1]))
    xy=np.stack((X.ravel()[faces],Y.ravel()[faces]),axis=-1)
    fixed=np.zeros(X.size,bool)
    fixed[faces[shapely.intersects(footprint,shapely.polygons(xy))]]=True
    # Do not touch the letter planting, the east approach or summit.
    x,y=X.flat[index],Y.flat[index]
    amount=smooth((r-3.)/1.5)*(1.-smooth((r-12.)/6.))
    amount*=smooth((-855.-x)/22.)*smooth((x+1318.)/18.)
    amount*=smooth((y+88.)/25.)*smooth((128.-y)/18.)
    use=(amount>.001)&~fixed[index]
    ids=index[use]
    # A finite-volume Laplacian with a four-metre length scale. Penalise
    # the steepest edges more heavily, respecting the true cell widths.
    neighbour=np.repeat(ids,4)
    other=neighbour+np.tile([1,-1,width,-width],len(ids))
    a,b=np.unique(np.sort(np.c_[neighbour,other],axis=1),axis=0).T
    edge=np.hypot(X.flat[a]-X.flat[b],Y.flat[a]-Y.flat[b])
    dx,dy=np.gradient(X,axis=1),np.gradient(Y,axis=0)
    weights=np.where(b-a==1,dy.flat[a],dx.flat[a])/edge
    row=np.tile(np.arange(len(a)),2)
    signs=np.repeat([1.,-1.],len(a))
    A=csr_matrix((signs,(row,np.r_[a,b])),shape=(len(a),X.size))
    B=A[:,ids]
    anchor=diags(dx.flat[ids]*dy.flat[ids]/(amount[use]*4.)**2)
    z0=Z.flat[ids].copy()
    grade=A@Z.ravel()
    for it in range(5):
        slopes=(A@Z.ravel())/edge
        loss=weights*(1.+np.minimum(9.,(slopes/.84)**4))
        C=B.T@diags(loss)
        target=z0+spsolve(C@B+anchor,-C@grade)
        Z.flat[ids]+=(1. if it==0 else .4)*(target-Z.flat[ids])


def _hillside_trail(X,Y,Z,rough):
    """Fit a narrow bench without creating a second, floating trail surface."""
    from scipy.sparse import csr_matrix, eye
    from scipy.sparse.linalg import spsolve
    line=LineString(trail_points())
    s,xy,d=_sample(line,.6)
    stations={i:line.project(Point(*STOPS[i])) for i in TRAIL_LEVELS}
    # Short horizontal landings at seven changes of direction. Interpolate
    # in adjusted chainage so no artificial steep lip develops at their ends.
    pace=np.ones_like(s)
    for i in TRAIL_RESTS:
        pace*=.025+.975*smooth((np.abs(s-stations[i])-2.5)/7.)
    run=np.r_[0.,np.cumsum((pace[1:]+pace[:-1])*.5*np.diff(s))]
    profile=PchipInterpolator(np.interp(list(stations.values()),s,run),list(TRAIL_LEVELS.values()))
    heights=profile(run)
    zone=(X>-1370.) & (X<-807.) & (Y>-170.) & (Y<130.)
    k,_,r=_project(X[zone],Y[zone],s,xy,d)
    # Feather just the local erosion detail at the path. Keep the mountain
    # outside the verge, the western summit and the street approach intact.
    Z[zone]-=rough[zone]*(1.-smooth((r-3.)/14.))
    weight=(1.-smooth((r-2.8)/8.))*smooth(k/28.)
    Z[zone]+=(np.interp(k,s,heights)-Z[zone])*weight
    # The 2.3 m trail is narrower than a grid cell. Fit centre and both
    # margins simultaneously. Penalise large edits and abrupt changes in
    # offset between neighbouring nodes, scaled by their actual spacing.
    active=np.flatnonzero(zone)[r<10.]
    left=np.column_stack((-d[:,1],d[:,0]))
    points=[xy,xy-1.08*left,xy+1.08*left]
    targets=[heights]*3
    theta=np.arange(18)*np.pi/9.
    ring=2.55*np.column_stack((np.cos(theta),np.sin(theta)))
    for i in TRAIL_RESTS:
        points.append(ring+np.array(line.interpolate(stations[i]).coords[0]))
        targets.append(np.full(len(theta),TRAIL_LEVELS[i]))
    A=_trail_matrix(X,Y,np.vstack(points))
    residual=np.concatenate(targets)-A@Z.ravel()
    B=A[:,active]
    idx=np.full(X.size,-1,int)
    idx[active]=np.arange(len(active))
    a=np.tile(idx[active],2)
    b=idx[np.r_[active+1,active+X.shape[1]]]
    a,b=a[b>=0],b[b>=0]
    dx=X.ravel()[active[a]]-X.ravel()[active[b]]
    dy=Y.ravel()[active[a]]-Y.ravel()[active[b]]
    w=3./np.maximum(.35,np.hypot(dx,dy))
    rows=np.tile(np.arange(len(a)),2)
    L=csr_matrix((np.r_[w,-w],(rows,np.r_[a,b])),shape=(len(a),len(active)))
    delta=spsolve(B.T@B+.001*(eye(len(active))+L.T@L),B.T@residual)
    Z.flat[active]+=delta
    _trail_shoulders(X,Y,Z,line,stations,zone,r)


@lru_cache(1)
def design():
    """Return the single reference surface and ridge masks used by the scene."""
    import streets
    xs, ys = grids()
    X, Y = np.meshgrid(xs, ys)
    x, y, dem = observed()
    dem_surface = RegularGridInterpolator((y,x), gaussian_filter(dem,.62))
    natural = dem_surface((Y,X))
    edge = blendmask(X,Y)
    graded = edge < 1.
    trend = terrain_trend()
    natural[graded] += (trend((Y[graded],X[graded]))-natural[graded])*(1.-edge[graded])
    roads, corridor = _grade_roads(X,Y,natural,streets.street_geometry())
    Z = _landforms(X,Y,natural,roads,corridor)
    # Use the same height datum at every scale, including west of the campus.
    # Low-amplitude gullies fade at the toes, crests, road cuts and valleys.
    west = smooth((-753.-X)/125.)*smooth((X+1550.)/240.)*smooth((860.-np.abs(Y+20.))/230.)
    slope = np.hypot(*np.gradient(natural,ys,xs))
    erosion = smooth((slope-.051)/.39)
    t = Y+.22*(X+950)+19*np.sin((X-Y)/68)+8*np.sin(.022*X+.036*Y)+4.3*np.sin(.083*Y-.011*X)
    rib = (np.abs(np.sin(t/39))**.53-.76)*7.1+(np.abs(np.cos(t/13-.014*X))**.62-.74)*3.1
    rill = (np.abs(np.sin(t/6.1+.025*X))-.64)*1.23
    rough = west*erosion*(rib+rill)
    bench = smooth((Z-57)/32.)*smooth((232-Z)/56.)*west
    rough += .39*bench*np.sin(Z*.92+np.sin(Y/29.)*.6)
    rough *= 1.-corridor
    Z += rough
    _hillside_trail(X,Y,Z,rough)
    if not np.isfinite(Z).all():
        raise ValueError('Non-finite terrain samples')
    return GroundSurface(xs,ys,Z), west, erosion, rough


def z(x,y):
    return design()[0](x,y)
