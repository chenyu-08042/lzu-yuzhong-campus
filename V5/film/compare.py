"""Render both the preserved V4 binary and V5 with the same engine, camera and season.

Run python film/compare.py to make the pairs and the offline gallery, or use
--index after the images are available. Only geometry is read from V4.
"""
from pathlib import Path
import os,sys,argparse,json,hashlib,csv,subprocess as sp
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work'
CACHE=WORK/'comparison'
OUT=ROOT/'previews'/'V4-V5'
PAIRS=Path(__file__).with_name('pairs.json')
SIZE=(1920,1080)
SPP=12

def jobs():
    rows=json.loads(PAIRS.read_text(encoding='utf8'))
    assert len({v['id'] for v in rows})==len(rows)
    for x in rows:
        assert len(x['pose'])==10 and x['pose'][7]==0 and x['pose'][9]==0
        for version in ['V4','V5']:
            x[version]=x['id']+'-'+x['subject']+'-'+version+'.jpg'
    return rows

def old_scene():
    options=[os.getenv('V4_WORLD'),WORK/'reference_v4.bin',ROOT/'baseline/v4.bin',ROOT.parent/'V4/work/world.bin']
    path=next((Path(p) for p in options if p and Path(p).is_file()),None)
    if not path:sys.exit('Provide V4_WORLD=.../world.bin or run python build.py scene in the V4 tree first.')
    return path.resolve()

def digest(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def render(rows):
    OUT.mkdir(exist_ok=True,parents=True);CACHE.mkdir(exist_ok=True,parents=True)
    threads=os.getenv('PAIR_THREADS','2')
    sources=[old_scene(),WORK/'world.bin']
    versions=['V4','V5']
    sigs={version:digest(world) for version,world in zip(versions,sources)}
    assert sigs['V4']!=sigs['V5']
    engine=hashlib.sha256()
    for file in [ROOT/'film/main.cpp',*sorted((ROOT/'film').glob('*.hpp'))]:engine.update(file.read_bytes())
    header=dict(world=sigs,size=SIZE,spp=SPP,engine=engine.hexdigest())
    (OUT/'渲染记录.json').write_text(json.dumps(header,indent=2)+'\n',encoding='utf8')
    for offset in range(0,len(rows),4):
        for version,source in zip(versions,sources):
            todo=[]
            for item in rows[offset:offset+4]:
                name=version+'-'+item['id']
                ppm=CACHE/(name+'.ppm')
                meta=CACHE/(name+'.sha256')
                img=OUT/item[version]
                values=' '.join(map(str,item['pose']))
                key=hashlib.sha256((json.dumps(header,sort_keys=True)+version+values).encode()).hexdigest()
                if img.exists() and meta.exists() and meta.read_text()==key+' '+digest(img):continue
                todo.append((meta,key,img,ppm,ppm.name+' '+values+'\n'))
            if not todo:continue
            manifest=CACHE/f'{version}_{offset:02d}.txt'
            manifest.write_text(''.join(v[-1] for v in todo))
            print(version,'batch',1+offset//4,'of',(len(rows)+3)//4,flush=True)
            sp.run([str(WORK/'render'),str(source),*map(str,SIZE),str(SPP),manifest.name,'3',threads],
                   cwd=CACHE,check=True)
            for meta,key,img,ppm,_ in todo:
                tmp=img.with_suffix('.tmp')
                with Image.open(ppm) as im:
                    assert im.size==SIZE and im.mode=='RGB'
                    im.save(tmp,'JPEG',quality=97,subsampling=0,progressive=True,optimize=True)
                tmp.replace(img)
                meta.write_text(key+' '+digest(img));ppm.unlink()
    write_table(rows)

def write_table(rows):
    with (OUT/'机位表.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['组号','区域','主体','角度','V4文件','V5文件','东_m','北_m','上_m','目标东_m','目标北_m','目标上_m','水平视角_deg','横滚_deg','季相','时间_s','水平像素','垂直像素','采样数','说明'])
        for v in rows:w.writerow([v['id'],v['area'],v['subject'],v['sub'],v['V4'],v['V5'],*v['pose'],*SIZE,SPP,v['caption']])
    (OUT/'SHA256SUMS.txt').write_text(''.join(digest(OUT/v[k])+'  '+v[k]+'\n' for v in rows for k in ['V4','V5']),encoding='utf8')

def publish(rows):
    from pairbook import build
    build(rows,OUT)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--index',action='store_true')
    ap.add_argument('--render',action='store_true')
    options=ap.parse_args()
    rows=jobs()
    if not options.index:render(rows)
    if not options.render:publish(rows)
