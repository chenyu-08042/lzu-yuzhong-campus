"""Derive the survey sheet and the metric checks directly from the hall generator."""
from common import *
import streets
import wenxin as hall
import wenxin_hall as portico
import wenxin_sides as grounds

H=hall._hall()
WAYS={346702567,346706576,346702566,346706573}
DIRECTORY=ROOT/'previews'

def tidy(v):
    if isinstance(v,(list,tuple)):return [tidy(k) for k in v]
    if isinstance(v,dict):return {k:tidy(value) for k,value in v.items()}
    if isinstance(v,(float,np.floating)):return round(float(v),5)
    return v

def uv(p):
    x,y=p[:2]
    return [(x-H.x)*H.u+(y-H.y)*H.v,(y-H.y)*H.u-(x-H.x)*H.v]

def streets_and_sections():
    """Keep the original road axes and the interpreted road widths separate."""
    lines=[]
    samples=[]
    for r in streets.street_geometry():
        found=WAYS.intersection(r['osm'])
        if not found:continue
        key=next(iter(found))
        axis=LineString([uv(p) for p in r['points']]).intersection(rect(-81,-31,81,101))
        walk=2.09 if r['category']=='main' else 1.18
        lines.append(dict(way=key,name=r['name'],basis=r['source'],
                          points=list(axis.coords),carriageway=r['width'],pavement=walk))
        if key not in (346702567,346706576):continue
        east=key==346702567
        a,b,c,d=grounds.EAST if east else grounds.WEST
        for v in (b,d):
            probe=axis.intersection(LineString([(-76.,v),(76.,v)]))
            # For the distance to a road parallel, measure the actual
            # intersection of the cross-section and the offset polyline.
            inset=r['width']*.5+walk
            x=probe.x
            border=axis.buffer(inset).boundary.intersection(LineString([(-76.,v),(76.,v)]))
            kerb=min(border.geoms,key=lambda p:abs(p.x)).x
            samples.append(dict(way=key,side='east' if east else 'west',v=v,
                                centre=x,innerWalkEdge=kerb,outerCourtEdge=c if east else a,
                                gap=abs(kerb-(c if east else a))))
    assert len(samples)==len(lines)==4
    return lines,samples

def courts():
    width,length=30*grounds.FOOT,60*grounds.FOOT
    net=[]
    boxes=[]
    for (x,y,theta) in grounds.court_centres():
        u,v=uv((x,y))
        bound=rect(u-width/2,v-length/2,u+width/2,v+length/2)
        assert rect(*grounds.FENCE).contains(bound)
        for prior in boxes:assert bound.disjoint(prior)
        boxes.append(bound)
        net.append(dict(centre=[u,v],world=[x,y],safetyBox=list(bound.bounds),
                        marginToFence=bound.distance(rect(*grounds.FENCE).boundary)))
    assert len(net)==len(grounds.COLUMNS)*len(grounds.ROWS)
    return dict(surface=grounds.EAST,meshAxes=grounds.FENCE,gate=grounds.GATE,
        courts=net,
        width=grounds.WIDTH,length=grounds.LENGTH,noVolley=grounds.KITCHEN,
        line=grounds.LINE,net=grounds.NET_WIDTH,mid=grounds.NET_MID,end=grounds.NET_EDGE,
        bufferWidth=width,bufferLength=length)

def model():
    roads,sections=streets_and_sections()
    scene=Model()
    scene.plants=[]
    grounds.plant(scene)
    shape=hall._hall_plan()
    polygons=[list(o.exterior.coords) for pg in (hall._hall_walks(),grounds._walks()) for o in pts(pg)]
    raw=fields[hall.HALL_WAY][2]
    controls=[uv(p) for p in raw]
    hwidth=math.dist(raw[1],raw[3])
    # Model wings replace the rectangular guide polygon, leaving the
    # original geometry visible on the survey overlay.
    floor=shape.bounds
    entry,slopes=portico.access_routes()
    nets=grounds.W_NET
    field=json.loads((ROOT/'data/雪后走访.json').read_text(encoding='utf-8'))
    return tidy(dict(
        source='© OpenStreetMap contributors · ODbL 1.0 · university walk FIELD-03–10',
        notice='模型拟合，单位米。片数、球场朝向、建筑侧翼和道路宽度均含推定。不可作现场导航或施工依据。',
        frame=dict(origin=[H.x,H.y],rotation_deg=math.degrees(H.a),
                   axes='u 沿正立面朝东，v 垂直正立面朝北，局部原点为正门墙面中心'),
        hall=dict(way=hall.HALL_WAY,guide=controls,outline=list(shape.exterior.coords),
             osmWidth=hwidth,modelWidth=33.18,modelDepth=floor[3]-floor[1],
             pillars=[[(i-2.5)*portico.PITCH,-portico.AXIS] for i in range(6)],
             stairs=[[portico.TOE_W+(portico.TOP_W-portico.TOE_W)*i/(portico.RISERS-1),
                      -portico.FOOT+i*portico.TREAD] for i in range(portico.RISERS)]),
        roads=roads,sections=sections,paths=polygons,
        west=dict(surface=grounds.WEST,netCentre=nets,netWidth=hall.DOUBLES,
                  world=list(grounds.net_centre())[:2],marked=False),
        east=courts(),
        routes={k:[uv(p) for p in line] for k,line in
                [('west',grounds.west_route()),('east',grounds.east_route()),
                 ('steps',entry),('ramp',slopes)]},
        trees=[[*uv((x,y)),t,min(1.78,h*w*.115)] for t,x,y,z,h,w,n in scene.plants],
        survey=[dict(id=a['id'],label=a['name'],origin=uv(a['xy']),
                     look=uv(a['target']),note=a['note']) for a in field[3:10]]))

def publish():
    d=model()
    (ROOT/'data').mkdir(exist_ok=True)
    (ROOT/'data'/'闻欣堂放样.json').write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
    DIRECTORY.mkdir(exist_ok=True)
    folder=ROOT/'gallery'
    html=(folder/'court.html').read_text(encoding='utf8')
    payload=json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    page=html.replace('{{MODEL}}',payload).replace('{{INTERACTIVE}}',(folder/'court.js').read_text(encoding='utf8'))
    (DIRECTORY/'闻欣堂比例图.html').write_text(page,encoding='utf8')
    for section in d['sections']:print(section)
    print('Measured',len(d['east']['courts']),'court envelopes, main OSM baseline',d['hall']['osmWidth'])

if __name__=='__main__':publish()
