"""Consistency checks for a release tree. Does not render or re-encode media.
Run from V4: python tests/release.py [base|final]. The 'base' check skips the gallery and movies.
"""
from pathlib import Path,PurePosixPath
from urllib.parse import unquote,urlparse
import re,sys,json,hashlib,zipfile,csv,collections,gzip,base64
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];base=ROOT.parent
def checksum(file):
    with file.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def links():
    pages=[base/'README.md',*ROOT.glob('*.md')]
    n=0
    for file in pages:
        for link in re.findall(r'\]\(([^)\r\n]+)\)',file.read_text(encoding='utf8')):
            parsed=urlparse(link)
            if parsed.scheme or not parsed.path:continue
            local=(file.parent/unquote(parsed.path)).resolve()
            assert local.exists(),(file,link)
            n+=1
    print(len(pages),'local documents,',n,'working relative links',flush=True)
def inspect_bundle(name,readme=None):
    folder=ROOT/name
    with zipfile.ZipFile(folder) as z:
        root=folder.stem+'/'
        items=z.namelist()
        assert len(items)==len(set(items))
        for p in items:
            assert not PurePosixPath(p).is_absolute() and '..' not in PurePosixPath(p).parts
        if name=='静态网页.zip':
            assert set(items)=={p.name for p in (ROOT/'work/dist').iterdir() if p.is_file()}
            for item in items:assert (ROOT/'work/dist'/item).read_bytes()==z.read(item)
        else:
            inventory=z.read(root+'SHA256SUMS.txt').decode().splitlines()
            assert len(inventory)==len(items)-1
            assert {s.split('  ',1)[1] for s in inventory}=={p[len(root):] for p in items if p!=root+'SHA256SUMS.txt'}
            for record in inventory:
                h,rel=record.split('  ',1)
                with z.open(root+rel) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h,rel
                file=base/rel
                if rel=='先读我.txt':file=ROOT/readme
                if name=='萃英山下.zip' and rel=='打开校园.html':file=ROOT/'work'/rel
                if name=='影片漫游.zip' and (rel=='影片漫游.html' or rel.startswith('assets/')):file=ROOT/rel
                if rel=='编译说明.md':file=ROOT/'BUILD.md'
                if rel=='乔木四季图鉴.jpg':file=ROOT/'previews'/rel
                if rel.startswith('V4/components/'):file=ROOT/'work/components'/Path(rel).name
                assert file.exists() and checksum(file)==h,('Different from release',rel)
            if name=='重建工程.zip':
                for part in ('web','model','tests','film','gallery'):
                    for p in (ROOT/part).rglob('*'):
                        if p.is_file() and '__pycache__' not in p.parts and not p.name.startswith('.') and p.suffix!='.pyc':
                            assert root+str(p.relative_to(base)) in items,('Missing input',p.name)
                assert not any('credential' in p.lower() or '.git/' in p or '.openai/' in p for p in items)
            if name=='萃英山下.zip':
                html=z.read(root+'打开校园.html').decode()
                assert html.replace('<base href="V4/">','')==(ROOT/'打开校园.html').read_text()
                assert sum(p.endswith('.glb') for p in items)==4
                assert sum('/previews/4K/' in p and p.endswith('.jpg') for p in items)==24
                refs=re.findall(r'(?:href|src)="([^"]+)"',html)
                assert refs.count('V4/')==1
                for ref in refs:
                    if ref!='V4/':assert root+'V4/'+ref in items,ref
                for season in '春夏秋冬':assert root+'V4/previews/4K/04-中轴鸟瞰-'+season+'.jpg' in items
                print('Launcher',len(refs)-1,'linked documents and images, all four cover seasons.')
            if name=='四季3D资产.zip':assert sum(p.endswith('.glb') for p in items)==4
            if name=='地标与植被组件.zip':assert sum(p.endswith('.glb') for p in items)==47
        print(name,len(items),'entries are current',flush=True)
def csvrows(name):
    with (ROOT/'data'/(name+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def tables():
    groups=csvrows('场景部件')
    assert len(groups)==218 and [int(r['编号']) for r in groups]==list(range(218))
    assert sum(int(r['导出三角面']) for r in groups)==1262937
    plants=csvrows('植被布点')
    assert len(plants)==24904 and [int(r['序号']) for r in plants]==list(range(1,24905))
    catalogue=csvrows('植物名录')
    assert collections.Counter(r['中文名'] for r in plants)=={r['中文名']:int(r['模型实例数']) for r in catalogue}
    local=collections.Counter(r['类别'] for r in plants if r['分区'] not in ('萃英山','字林'))
    deciduous=sum(local[k] for k in ('poplar','ginkgo','maple','willow','locust','blossom'))
    conifers=local['juniper']+local['spruce']
    assert deciduous==3572 and conifers==521
    assert len(csvrows('机位'))==25
    track=np.genfromtxt(ROOT/'data/航线.csv',delimiter=',',skip_header=1,encoding='utf-8-sig')
    assert track.shape==(7022,19) and np.isfinite(track).all()
    assert (track[:,0]==np.arange(1,7023)).all()
    assert np.max(abs(track[:,1]-np.arange(len(track))/60))<.000001
    assert np.max(abs(np.linalg.norm(track[:,8:12],axis=1)-1))<.000001
    assert np.min(np.sum(track[1:,8:12]*track[:-1,8:12],axis=1))>.995
    assert np.min(track[:,-1])>1.69
    season=track[:,16]
    assert season[0]==0 and season[-1]==3 and np.diff(season).min()>=0 and np.diff(season).max()<.004
    distance=float(np.linalg.norm(np.diff(track[:,2:5],axis=0),axis=1).sum())
    print('Checked tables, 218 groups,',len(plants),'placements,',deciduous,'local deciduous trees.')
    print('Camera track',len(track),'frames, length',round(distance,3),'m, nearest probe',track[:,-1].min(),'m',flush=True)
def catalog():
    html=(ROOT/'模型图鉴.html').read_text(encoding='utf8')
    table=json.loads(re.search(r'const RESOURCE=(\{.+?\});\n',html).group(1))
    assert table['counts']==[218,114] and len(table['base'])==43 and len(table['flora'])==16
    source=ROOT/'work/components'
    total=0
    for item in re.finditer('<script id="file-(\\d+)" type="application/octet-stream">([^<]+)</script>',html):
        n=int(item.group(1));assert n==total
        record=table['packs'][n]
        raw=gzip.decompress(base64.b64decode(item.group(2),validate=True))
        assert len(raw)==record['length']
        assert checksum(source/record['name'])==hashlib.sha256(raw).hexdigest()==record['hash']
        total+=1
    assert total==47
    audit=json.loads((ROOT/'work/inspect/export-report.json').read_text())
    assert (audit['fixed'],audit['plants'],audit['bundle'])==(218,114,47)
    paths={q['name']:q['hash'] for q in table['packs']}
    assert all(q['sha']==paths[q['file']] for q in audit['report'])
    all_nodes=[k for q in audit['report'] for k in q['parts']]
    assert len(all_nodes)==332 and not any(q['errors'] or q['warnings'] for q in all_nodes)
    print('3D catalogue: 47 complete GLBs, 332 individual exports verified.')
def screening():
    doc=(ROOT/'影片漫游.html').read_text()
    meta=json.loads(re.search(r'const source=(\{"file":.+?\});\n',doc).group(1))
    assert meta['file']=='assets/萃英山下-四季穿越-1080p30.mp4'
    assert meta['height']==1080 and len(meta['chapters'])==8 and len(meta['cues'])==17
    assert all(t[2].startswith('data:image/webp;base64,') for t in meta['chapters'])
    motion=json.loads(re.search(r',FLIGHT=(\{.+?\}),INLINE=',doc).group(1))
    assert motion['hz']==60 and len(motion['poses'])==7022
    assert np.max(abs(np.asarray(motion['poses'])-np.load(ROOT/'work/flight.npy')))<1e-6
    print('Matched 7022 camera poses in the film viewer.')
def media():
    for name in ('四季同机位','乔木四季图鉴','建筑与雕塑-版本对照','园林与场地-版本对照','穿越航线','正片时间轴'):
        with Image.open(ROOT/'previews'/(name+'.jpg')) as im:
            assert im.width>2000;im.load()
    sequence=json.loads((ROOT/'work/sequence/comparisons.json').read_text())
    assert sequence['total']==sequence['completeFrames']==7022
    assert [item['t'] for item in sequence['comparison']]==list(range(1,118,2))
    print('Timeline',len(sequence['comparison']),'matching time samples in the preview and master.')
    images=list((ROOT/'previews/4K').glob('*.jpg'))
    assert len(images)==24
    for file in images:
        with Image.open(file) as im:
            assert im.size==(3840,2160);im.load()
    for title,w,h,fps in [('1440p60',2560,1440,60),('1080p30',1920,1080,30),('proof',960,540,30)]:
        path=ROOT/'previews/四季航线-样片.mp4' if title=='proof' else ROOT/'assets'/('萃英山下-四季穿越-'+title+'.mp4')
        audit=json.loads((ROOT/'work/audit'/(path.stem+'.json')).read_text())
        assert audit['bytes']==path.stat().st_size and audit['dimensions']==[w,h]
        assert audit['regularTimestamps'] and audit['fps']==fps and audit['decoded']==audit['count']==7022*fps//60
        assert audit['chapters']==8 and audit['captions']==17 and not audit['subtitleDefault']
        assert audit['meanAbsoluteLumaChange'][0]>0 and audit['truePeakDB']<0
        print('Media',title,audit['count'],'frames and',audit['chapters'],'verified chapters.')
if __name__=='__main__':
    links();tables();catalog()
    inspect_bundle('静态网页.zip')
    inspect_bundle('四季3D资产.zip','使用说明.txt')
    inspect_bundle('地标与植被组件.zip','组件说明.txt')
    inspect_bundle('重建工程.zip')
    if 'base' not in sys.argv:
        inspect_bundle('四季校景4K画册.zip','gallery/说明.txt')
        inspect_bundle('影片漫游.zip','web/cinema/说明.txt')
        inspect_bundle('萃英山下.zip')
        screening()
        media()
    print('Release checks passed.',flush=True)
