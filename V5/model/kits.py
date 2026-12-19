"""Standalone reusable GLB parts with local pivots and a lossless reassembly table.
Pass no arguments to generate the entire component library in work/components.
"""
from export_glb import GLB,axis
from finish import *
import csv
DEST=WORK/'components'
# Keep original component IDs intact. Each fixed mesh is included once.
MODULES=[
 ('东门',[26,165]),('坚守·奋斗群雕',list(range(184,193))),('至公楼',[24,183]),
 ('昆仑堂',[17,160,205]),('天山堂',[16,161,211]),('兰州大学博物馆',[20,164,206]),
 ('秦岭堂与陇山堂',[21,22,162,163,199]),('南区连廊',[23,198]),('贺兰堂',[19]),
 ('明远楼',[25,166]),('宏远楼',[27]),('闻欣堂',[32]),('闻韶楼',[57]),('将军院',[31,182]),
 ('学术交流中心',[141]),('致远楼',[33]),('望远楼与宁远楼',[36,68]),('高远楼',[59]),
 ('嘉禾苑与芝兰苑',[150,151,152]),('玉树苑',[153]),('紫芝苑',[155]),('桃李食园',[154]),
 ('体育馆与停车位',[29,200,204]),('校车甲',[201]),('校车乙',[202]),('校车丙',[203]),
 ('游泳馆',[28]),('穹顶',[30]),('田径场与看台',[9,10,11,193,194,195]),
 ('篮球场与网球场',[12,13,14,15,196]),('闻欣堂南羽毛球场',[197]),
 ('南区公寓与连廊',[18,*range(133,141),209]),('研究生公寓',[156,157,158,159]),
 ('北区公寓',[35,37,39,41,45,47,49,51,52,60,61,62,67,73,74,77,96,*range(167,182)]),
 ('教工住宅',[34,40,42,43,44,46,48,50,58,65,66,71,72,75,76,*range(88,96),*range(97,108),114,117]),
 ('人文社科组团与西南组团',list(range(142,150))),
 ('萃英山与榆中盆地',[0]),('坡字与登山步道',[1,2,3]),('道路与铺装',[4,5,6,7]),('中心广场',[8,210]),
 ('路灯与路牌',[207,208]),('园林与小品',[212,213,214,215,216,217]),
]
covered=[i for _,ids in MODULES for i in ids]
assert len(covered)==len(set(covered))
MODULES+=[('其余校园配套',sorted(set(range(218))-set(covered)))]
def save(doc,name):
    scene=doc.doc['scenes'][0]
    scene['name']=name
    for field in ('cameras','animations'):
        if not doc.doc[field]:del doc.doc[field]
    data=doc.finish()
    file=DEST/(name+'.glb')
    with file.with_suffix('.part').open('wb') as f:
        for part in data:f.write(part)
    os.replace(file.with_suffix('.part'),file)
    return file
def modules():
    features=json.loads((WORK/'features.json').read_text())
    extra={}
    for i,f in enumerate(features[218:],218):
        code=int(f['name'][:2])
        if f['name'].startswith('03f'):key='闻韶楼西小球场'
        elif code==46:key='门内南北园与景石'
        elif code==49:key='天贺庭院与展翅雕塑'
        elif 50<=code<60:key='校园台地与山麓挡墙'
        elif 60<=code<66:key=f['name'].split('·')[-1].split('/')[0].strip()
        else:key='补充建筑与绿化'
        extra.setdefault(key,[]).append(i)
    items=MODULES+list(extra.items())
    assert sorted(k for _,ids in items for k in ids)==list(range(len(features)))
    for j,(label,ids) in enumerate(items):
        name=f'{j+1:02d} · {label}'
        g=GLB(0)
        # Basements, steps, poles and terrain may extend below the visual threshold.
        lo=np.min([features[k]['min'] for k in ids],0)
        hi=np.max([features[k]['max'] for k in ids],0)
        origin=np.round((hi+lo)*.5,3)
        origin[2]=round(float(lo[2]),3)
        g.meta['groups']=[g.meta['groups'][k] for k in ids]
        for d in g.meta['groups']:d['origin']=(np.array(d['origin'])-origin).round(3).tolist()
        sc=g.doc['scenes'][0]
        sc['extras'].update(placementENU=origin.tolist(),placementGLTF=axis(origin).tolist(),components=ids)
        g.buildings()
        out=save(g,name)
        yield [out.name,j+1,g.statics,out.stat().st_size,' '.join(map(str,ids)),*origin,*axis(origin)]
def nursery(k):
    g=GLB(k)
    g.setup()
    sc=g.doc['scenes'][0]
    sc['extras'].update(note='四季植物样本。每个节点的原点在植物基部。展示位与校园实际布点无关。')
    # Pick a common palette per species and form. Multiple species share some source geometry.
    with np.load(SURF/'placed.npz') as f:instances=f['instances']
    pairs=sorted(set((x['species'],x['proto']) for x in g.meta['plants']))
    rows=[]
    for i,(s,proto) in enumerate(pairs):
        pool=[x for x in g.meta['plants'] if x['species']==s and x['proto']==proto]
        group=max(pool,key=lambda x:len(x['ids']))
        sample=instances[[idx for item in pool for idx in item['ids']]]
        scale=np.median(sample[:,3:6],axis=0).astype('f8').round(4)
        species=g.meta['species'][s]
        name=f'{i+1:02d} · {species} · {proto:02d}'
        parts=[];tint=np.array(group['tint']);triangles=0
        with np.load(SURF/f'plant{proto:02d}.npz') as f:
            for m in group['mats']:
                if not plant_visible(m,k,s):continue
                base=[f[tag+str(m)] if tag+str(m) in f else None for tag in 'vtcnu']
                p,faces,c,n,uv=base
                shade=plant_colors(m,base,tint)[:,k]
                parts.append(g.primitive(m,p,n,faces,shade,uv,(proto,m)))
                triangles+=len(faces)
        if not parts:continue
        mesh=g.mesh(name,parts)
        x,y=(i%5-2)*15.,(3-i//5)*16.
        loc=[x,0.,-y]
        g.node(name,group['cat'],mesh=mesh,translation=loc,scale=scale[[0,2,1]].tolist(),
               extras=dict(species=species,prototype=proto,season=SEASONS[k],color=tint[k].tolist()))
        g.active+=1;g.plant_tris+=triangles
        rows.append([SEASONS[k],name,species,proto,triangles,x,y,*scale,'#'+''.join('%02X'%v for v in tint[k])])
    save(g,'植物样本 · '+SEASONS[k])
    return rows
def csvfile(name,header,rows):
    with (DEST/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f);writer.writerow(header);writer.writerows(rows)
def main():
    DEST.mkdir(exist_ok=True,parents=True)
    data=list(modules())
    assert sum(x[2] for x in data)==json.loads((SURF/'index.json').read_text())['staticTriangles']
    csvfile('组件装配表',['文件','序号','三角面','字节','包含部件编号','东_m','北_m','上_m','glTF平移X_m','glTF平移Y_m','glTF平移Z_m'],data)
    plants=[row for k in range(4) for row in nursery(k)]
    csvfile('植物样本表',['季节','节点名称','种类','原型','三角面','样本东向_m','样本北向_m','东向缩放','北向缩放','竖向缩放','代表色'],plants)
    print(len(data),'local modules,',sum(x[2] for x in data),'triangles;',len(plants),'seasonal examples')
if __name__=='__main__':main()
