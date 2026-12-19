"""The campus in its valley. All coordinates are local ENU metres.

The OSM subset, DSM and photographic controls are identified in 校外依据.md.
Spatial detail varies with the distance from the gate and the market route.
"""
from common import *

GROUPS = (
    '60 · 学府大道、沟上公路与乡道',
    '61 · 校门商街与夏官营集市',
    '62 · 公交、路灯与街道设施',
    '63 · 村落、南侧建筑群与镇区天际线',
    '64 · 农田、林带与旱地',
    '65 · 黄土坡地与沟缘',
)


def footprint(f, u, d, w, depth):
    return Polygon([f.xyz(u+a*w,d+b*depth)[:2]
                    for a,b in ((-.5,.5),(.5,.5),(.5,-.5),(-.5,-.5))])


class District:
    """Keep the geometry, map and collision masks in one coordinate system."""
    def __init__(self,m):
        self.m=m
        self.rows=[]
        self.objects=[]
        self.plantings=[]
        self.roads=Polygon()
        self.walks=Polygon()
        self.ground=m.ground_z

    def group(self,number):
        self.m.group(GROUPS[number-60])

    def route(self,p,width,label,osm=(),source='V5 / inferred',kind='outer'):
        line=LineString(p)
        self.rows.append(dict(name=label,category=kind,width=float(width),
                              points=[[round(v,4) for v in q] for q in line.coords],
                              osm=list(osm),source=source))
        return line

    def keep(self,f,u,d,w,depth):
        p=footprint(f,u,d,w,depth)
        self.objects.append(p)
        return p

    def plant(self,s,x,y,h,w=1.,zone='校外林带',base=None):
        b=float(self.ground(x,y))-.095 if base is None else base
        self.plantings.append([s,float(x),float(y),b,float(h),float(w),zone])

    def finish(self):
        m=self.m
        m.outside_routes=self.rows
        m.outside_buildings=unary_union(self.objects)
        m.outside_roads=self.roads
        m.outside_walks=self.walks
        # Clear only the scattered slope trees on the route newly continued
        # round the ridge. The two planted characters are an independent layer.
        road=self.roads.buffer(.57,quad_segs=1)
        shapely.prepare(road)
        m.plants[:]=[p for p in m.plants
                     if p[-1]!='萃英山' or not shapely.contains_xy(road,p[1],p[2])]
        # A narrow shrub bed can sit close to a wall. Tree crowns need room.
        masks=[]
        for setback in (.28,1.37):
            mask=unary_union([m.outside_buildings.buffer(setback,quad_segs=1),
                              road,m.road_mask])
            shapely.prepare(mask)
            masks.append(mask)
        m.plants.extend(q for q in self.plantings
                        if not shapely.contains_xy(masks[q[4]>2.],q[1],q[2]))


def add(m):
    from outskirts_roads import roads
    from outskirts_street import street
    from outskirts_basin import basin
    district=District(m)
    roads(district)
    street(district)
    basin(district)
    district.finish()
