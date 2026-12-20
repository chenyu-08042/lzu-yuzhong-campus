"""Build the shared V5 exterior, survey-derived placement register and collision inputs."""
from common import *
import ground, streets, landmarks
import ridge, sports, gardens, architecture, bronze, courtyard
import east_gate, teaching, wenxin, eagle_court, outskirts, earthworks, mural, dorm_winter, field_streets, faculty_lane
from collections import Counter

class Site(Model):
    def roof(self,poly,z,c,m=0):
        if m==SPORT and callable(z):
            # A chord across a change in grade used to lift the tan track base over the green.
            for pg in streets.gradeclip(poly):
                super().roof(pg,z,c,m)
        else:super().roof(poly,z,c,m)
    def path(self,points,w,z,c,m=ROAD,step=0):
        if m==SPORT and not step:step=1.95
        super().path(points,w,z,c,m,step)

def route_extensions(base):
    import museum_grove
    extra=[*museum_grove.extra(),
      ('walk','嘉禾苑门前',5.2,[(-162,158),(-162,151)]),
      ('walk','玉树苑门前',16,[(-383.21,107.6),(-383.21,88.2)]),
      ('walk','紫芝苑门前',15.,[(357.,-378),(357.,-363)]),
      ('road','南侧连接',6.5,[(307.5,-361.54),(412.9,-364.)]),
      ('road','南区食堂西侧',4.6,[(306.8,-361.6),(307.,-385),(308,-423),(464,-423),(471.76,-419.41)]),
      ('walk','研究生公寓便道',3.08,[(357.,-415.),(357.,-423.)]),
      ('walk','南北穿连廊',6.65,[(75.93,-177.7),(76.,-213),(73.11,-279.4),(73.3,-352.)]),
      ('walk','秦岭堂前庭',5.35,[(164.5,-193.8),(164.5,-175.22)]),
      # Y-junction and poplar walk from the 768079 / 06 oblique.
      ('walk','南操北侧杨林便道',3.97,[(184.8,-374.),(187.1,-363.),(191.,-355.),(197.,-348.),(202.,-342.),(210.,-333.),(218.,-325.),(225.,-318.)]),
      ('walk','南操林下横径',3.43,[(208.9,-334.),(176.,-334.),(122.,-334.)]),
      ('road','人文社科组团东路',5.8,[(193.5,-364.52),(193.5,-494.0)]),
      ('walk','南操西侧步道',2.34,[(197.6,-364.42),(197.6,-494.0)]),
      ('walk','陇山堂前庭',5.72,[(-26.44,-204.),(-25.67,-180.64)]),
      ('walk','菊园3–4号公寓',4.2,[(-463.,-5.35),(-434.25,-5.35)]),
      ('walk','隆基大道南侧空地东口',3.08,[(-67.,4.2),(-76.,4.2)]),
      ('walk','明远楼前',3.7,[(-544.,-42.),(-598.,-42.),(-619.,-41.)])]
    from arrival_garden import walks
    extra.extend(('walk',name,width,path) for name,width,path in walks())
    from residences import entries
    extra.extend([
        ('road','研究生公寓北路',6.86,[(308,-423),(309.,-434),(313.,-438),(638.9,-438),(643.9,-436.5)]),
        ('road','彩绘墙南口',5.2,[(471.76,-419.41),(471.,-433),(468.3,-438)]),
        ('walk','人文社科东南翼',3.19,[(181.09,-428.47),(181.09,-422.84),(184.68,-415.),(184.68,-397.25),(190.3,-397.25)])])
    for x in entries():
        extra.append(('walk','南侧红楼入口',5.81,[(x,-455.2),(x,-438.)]))
    for kind,name,w,p in extra:
        base.append(dict(category=kind,name=name,osm=[],source='V5 / interpreted pedestrian and service links',
                        width=w,points=[[float(x),float(y)] for x,y in streets.smooth(p,2.)]))
    return base

def annotate(a):
    # Replace obsolete groups without touching their V3 source files. Material switches use local,
    # labelled geometry and height ranges, so a repeated wall colour cannot change another building.
    V,F,C,G,M,L=[a[n] for n in ('vertices','faces','colors','groups','materials','labels')]
    ok=np.ones(len(F),bool)
    order=G.argsort(kind='stable');p=0
    for j,size in enumerate(np.bincount(G)):
        if not size:continue
        I=order[p:p+size];p+=size
        name=L[j]
        if name.startswith(('24 ·','18b · 坚守·奋斗 / commemorative','44 ·','34 · 东南组团 3','34 · 东南组团 4')):
            ok[I]=False
            continue
        if name.startswith('01a'): M[I]=PATH
        if not name[:2].isdigit():continue
        if name.startswith(('03 · 东区田径','03 · 西区田径')):
            side=1 if name.startswith('03 · 东区') else -1
            x,y,z1=V[F[I]].mean(1).T
            cut=(x>658) if side==1 else (x< -495.5)
            ok[I[cut&(M[I]!=SPORT)]]=False
        if not 10<=int(name[:2])<40:continue
        P=V[F[I]]
        x,y,h=P.mean(1).T
        n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])
        nz=abs(n[:,2])/np.maximum(1e-9,np.linalg.norm(n,axis=1))
        red,green,blue=C[I].astype('f4').T
        masonry=M[I]==MASON
        clay=(red>1.26*green)&(green>=blue*.972)&(red>100)
        M[I[masonry&clay]]=BRICK
        M[I[masonry&clay&(nz>.75)&(nz<.999)&(red>130)]]=TILE
        if name.startswith(('10 ','11 ','14 ','16 ','13 ','20b ','15 ')):
            M[I[(M[I]==MASON)&(red>=146)&(nz<.2)]]=CLAD
        if name.startswith('16 ·'):
            b=z(348,-111)+.5
            roof=((x-338)**2+(y+111)**2<23.1**2)&(h>b+18.53)&(M[I]==METAL)
            ok[I[roof]]=False
            # Both tower faces are ivory in the newer side photograph.
            for c,col in [('a85e4f','e2d6c3'),('c58f77','efe2c6'),('83453b','b6a28e'),('a46c55','dbc6aa'),('bb7962','ecdfcb'),('c58567','f4e4cc')]:
                q=I[(x>371)&(h>b+15.98)&np.all(C[I]==colour(c),axis=1)]
                C[q]=colour(col); M[q]=CLAD
        if name.startswith('15 · '):
            # Replacement high name slab. Preserve old symbol meshes in the untouched V3 asset only.
            ok[I[M[I]==TYPE]]=False
        if name.startswith('14 ·'):
            # Old tiny title overlaps the raised sign only along the large curtain pane.
            M[I[(M[I]==MASON)&(nz<.42)]]=CLAD
        if name.startswith('11 ·'):
            # Limestone carrier of the library inscription, seen in both library views.
            C[I[np.all(C[I]==colour('7d8995'),axis=1)]]=colour('d5cec4')
    # Stable IDs are shared by the web inspector, assembly CSV and Blender objects.
    # Sorting the blocks also keeps the triangulated terrain contiguous for the nav rasterizer.
    ids=json.loads((ROOT/'model/component_ids.json').read_text(encoding='utf-8'))
    names={label:i for i,label in enumerate(ids)}
    revised={'03 · 西区篮排球场':12,'10 ·':16,'13 ·':19,'15 · 秦岭堂':22,
             '18 ·':26,'22 ·':32,'10a ·':161,'15c · 秦岭堂':162,'15c · 陇山堂':163,'15 · 陇山堂':21,'15b ·':23,'15d ·':198,'18a ·':165,'22a ·':182,'20b ·':33,'34a ·':142,'34b ·':143,'34c ·':144,
             '03e ·':197,'30 · 菊园':60,'15e ·':199,'43 ·':211}
    mapping=np.full(len(L),-1,np.int32)
    for j in np.unique(G[ok]):
        name=str(L[j])
        slot=names.get(name)
        if slot is None:
            slot=next((n for prefix,n in revised.items() if name.startswith(prefix)),len(ids))
            if slot==len(ids):ids.append(name)
            else:ids[slot]=name
        if slot in mapping:raise ValueError(('Conflicting component ID',slot,name))
        mapping[j]=slot
    missing=[(i,name) for i,name in enumerate(ids) if i not in mapping]
    if missing:raise ValueError(('Missing fixed components, check component_ids.json',missing))
    selected=np.flatnonzero(ok)
    indices=selected[np.argsort(mapping[G[selected]],kind='stable')]
    return packfaces(V,F[indices],C[indices],mapping[G[indices]],M[indices],ids)


def map_layers(m,buildings):
    # Rebuild the guide from the same paths, actual building footprints and off-campus streets.
    outside=getattr(m,'outside_buildings',Polygon())
    for name,shape in [('buildings',unary_union([buildings,outside])),
                       ('roads',unary_union([m.road_mask,m.outside_roads])),
                       ('walks',unary_union([m.walk_mask,m.outside_walks]))]:
        (WORK/(name+'.wkb')).write_bytes(bytes(shape.wkb))
    path=WORK/'road_network.json'
    roads=json.loads(path.read_text(encoding='utf8'))
    roads['segments'].extend(getattr(m,'wenxin_routes',[]))
    roads['segments'].extend(getattr(m,'outside_routes',[]))
    for label,paths in teaching.access_routes().items():
        for kind,line in paths.items():
            roads['segments'].append(dict(category='walk',name=label+('台阶' if kind=='steps' else '坡道'),
                width=2.1 if kind=='ramp' else 4.2,points=[[float(x),float(y)] for x,y in line],
                source='V5 / reconstructed entrance route',osm=[]))
    save_json(path,roads)
    # The badminton courts west of Wenshao Hall remain a separate site.
    save_json(WORK/'courts.json',getattr(m,'mural_courts',[]))
    # Only the road system and shopping strip are open in the distant east. The edge of the
    # bridge deck is still a barrier enforced by the real railings and the terrain height test.
    remote=unary_union([m.outside_roads,m.outside_walks]).buffer(6.5,quad_segs=3)
    remote=remote.union(rect(1356,202,1515,253))
    (WORK/'outer_access.wkb').write_bytes(bytes(remote.wkb))

def assemble():
    m=Site();m.plants=[]
    # Cache the triangulated Noto glyphs for the new signs. No installed font is needed.
    m.glyph.update(json.loads((ROOT/'model/glyphs-extra.json').read_text(encoding='utf-8')))
    m.street_controls=route_extensions(streets.street_geometry())
    print('Shaping mountain',flush=True)
    ridge.terrain(m)
    oldO=streets.O;oldfn=streets.street_geometry
    streets.O=WORK;streets.street_geometry=lambda: m.street_controls
    try:roads=streets.build(m)
    finally:streets.O=oldO;streets.street_geometry=oldfn
    print('Paved',len(m.street_controls),'road and path elements',flush=True)
    stadium=ground.athletics(m)
    old=landmarks.architecture(m)
    # Old southeast placeholders have already been replaced in sitebase.landmarks.
    buildings=old
    p=architecture.cafeteria(m)
    architecture.learning(m);architecture.sites(m);architecture.atrium(m)
    bronze.sculpture(m); sports.courts(m);courtyard.bridges(m)
    bus=courtyard.coaches(m)
    courtyard.returns(m)
    stadium=stadium.union(bus)
    print('Additional details',flush=True)
    buildings=unary_union([buildings,*mural.add(m),*p,rect(604,-112.5,618,-98.5)])
    from generals import reserved as villas
    m.protected=unary_union([villas(),east_gate.reserved(),wenxin.reserved(),teaching.reserved(),eagle_court.reserved(),dorm_winter.reserved(),field_streets.reserved(),faculty_lane.reserved()])
    shapely.prepare(m.protected)
    gardens.garden(m,buildings,roads,stadium)
    courtyard.gardens(m)
    gardens.meadow(m,buildings,roads,stadium)
    # Late bedding is intentional. Raised flowerbeds and vines must not be reprojected to soil.
    east_gate.plant(m)
    eagle_court.add(m)
    faculty_lane.plant(m)
    dorm_winter.plant(m)
    wenxin.plant(m)
    earthworks.add(m)
    m.campus_occupied=unary_union([buildings,stadium])
    outskirts.add(m)
    map_layers(m,buildings)
    save_json(WORK/'plants.json',[[t,*[round(float(v),4) for v in (x,y,b,h,w)],n] for t,x,y,b,h,w,n in m.plants])
    save_json(WORK/'glyphs.json',m.glyph)
    a=annotate(m.arrays())
    np.savez(WORK/'campus.npz',**a)
    d=[]
    for j,name,V,F,C,M in split_static(a):
        d.append(dict(name=name,faces=len(F),min=V.min(0).round(3).tolist(),max=V.max(0).round(3).tolist()))
    save_json(WORK/'features.json',d)
    print('Static:',len(d),'nonempty groups,',len(a['faces']),'triangles,',len(m.plants),'plant instances',flush=True)
if __name__=='__main__':assemble()
