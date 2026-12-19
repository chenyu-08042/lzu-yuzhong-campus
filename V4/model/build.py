"""Build the shared V4 exterior, survey-derived placement register and collision inputs."""
from common import *
import ground, streets, landmarks
import ridge, sports, gardens, architecture, bronze, courtyard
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
    extra=[
      ('walk','博物馆前步道',4.24,[(-209,-271),(-168,-227),(-154,-210)]),
      ('walk','嘉禾苑门前',5.2,[(-162,158),(-162,151)]),
      ('walk','玉树苑门前',16,[(-383.21,107.6),(-383.21,88.2)]),
      ('walk','紫芝苑门前',15.,[(357.,-378),(357.,-363)]),
      ('road','南侧连接',6.5,[(307.5,-361.54),(412.9,-364.)]),
      ('road','南区食堂西侧',4.6,[(306.8,-361.6),(307.,-385),(308,-423),(464,-423),(471.76,-419.41)]),
      ('walk','研究生公寓便道',3.08,[(357.,-415.),(357.,-423.)]),
      ('walk','南北穿连廊',6.65,[(75.93,-177.7),(76.,-213),(73.11,-279.4),(73.3,-352.)]),
      ('walk','秦岭堂前庭',5.35,[(196.5,-192.3),(196.3,-165.2),(189.7,-145.5),(165.,-115.3)]),
      ('walk','陇山堂前庭',5.72,[(-26.44,-204.),(-25.67,-180.64)]),
      ('walk','旧球场',3.08,[(-73.6,4.2),(-95.,4.2)]),
      ('walk','明远楼前',3.7,[(-544.,-42.),(-598.,-42.),(-619.,-41.)])]
    for x in [320,354.9,389.8,424.7]:
        extra.append(('walk','南公寓',3.81,[(x,-439.),(x,-423.)]))
    for kind,name,w,p in extra:
        base.append(dict(category=kind,name=name,osm=[],source='V4 / interpreted pedestrian and service links',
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
        if name.startswith(('24 ·','18b · 坚守·奋斗 / commemorative','03 · 简易足球场','44 ·','34 · 东南组团 3','34 · 东南组团 4')):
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
        if name.startswith('18 ·'):
            M[I[np.all(C[I]==colour('c84432'),axis=1)]]=FLAG
            ok[I[(M[I]==TYPE)&(abs(y+105)<11.)]]=False
        if name.startswith('14 ·'):
            # Old tiny title overlaps the raised sign only along the large curtain pane.
            M[I[(M[I]==MASON)&(nz<.42)]]=CLAD
        if name.startswith('11 ·'):
            # Limestone carrier of the library inscription, seen in both library views.
            C[I[np.all(C[I]==colour('7d8995'),axis=1)]]=colour('d5cec4')
    G1,reorder=np.unique(G[ok],return_inverse=True)
    return packfaces(V,F[ok],C[ok],reorder.ravel(),M[ok],L[G1])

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
    # Replace southeast blocks and the oversized exclusion rectangles at both entrances.
    buildings=old.difference(unary_union([rect(309,-514,485,-372),rect(674,-156,696,-51),rect(598,-141,624,-70)]))
    p=architecture.cafeteria(m)
    architecture.learning(m);architecture.sites(m);architecture.atrium(m)
    bronze.sculpture(m); sports.courts(m);courtyard.bridges(m)
    bus=courtyard.coaches(m)
    courtyard.returns(m)
    stadium=stadium.union(bus)
    print('Additional details',flush=True)
    buildings=unary_union([buildings,*p,rect(685,-116,689,-94),rect(681,-153,692,-127.5),rect(681,-82.5,692,-57),rect(604,-112.5,618,-98.5)])
    (WORK/'buildings.wkb').write_bytes(bytes(buildings.wkb))
    (WORK/'roads.wkb').write_bytes(bytes(m.road_mask.wkb))
    (WORK/'walks.wkb').write_bytes(bytes(m.walk_mask.wkb))
    gardens.garden(m,buildings,roads,stadium)
    courtyard.gardens(m)
    gardens.meadow(m,buildings,roads,stadium)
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
