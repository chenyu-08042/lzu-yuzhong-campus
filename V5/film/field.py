"""Build an offline field guide from eye-level shots and north-up cuts of V5.
No reference photograph or external connection is required.
"""
from pathlib import Path
import base64, hashlib, io, json, math, os, subprocess as sp, sys
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT/'work'
OUT = WORK/'field'
SOURCE = ROOT/'gallery'
sys.path.insert(0, str(ROOT/'web'))
from guide import player_poses

# Local east/north metres. Horizontal FOV matches the tour on a landscape screen.
HFOV = 74
W, H = 1152, 648

def photos():
    cases = json.loads((SOURCE/'field.json').read_text())
    ground = player_poses([r['eye']+[0] for r in cases])
    rows = []
    for i, (case, (x,y,h,clearance,*_)) in enumerate(zip(cases,ground,strict=True),1):
        assert clearance >= .695 and math.dist((x,y),case['eye']) < .05, (i,x,y,clearance)
        a,b,c = case['target']
        case['bearing'] = round(math.degrees(math.atan2(a-x,b-y)))%360
        case['xyz'] = [round(k,3) for k in (x,y,h)]
        rows.append('work/field/%02d.ppm '%i+' '.join(map(str,[x,y,h,a,b,c,HFOV,0,0,0]))+'\n')
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'cameras.txt').write_text(''.join(rows))
    stamp = OUT/'render.json'
    previous = json.loads(stamp.read_text()) if stamp.exists() else {}
    signature = hashlib.sha256()
    for path in [WORK/'world.bin', WORK/'render']:
        with path.open('rb') as f:
            signature.update(hashlib.file_digest(f,'sha256').digest())
    batch = []
    table = {}
    for i,(case,row) in enumerate(zip(cases,rows,strict=True),1):
        key = '%02d'%i
        src = OUT/(key+'.ppm')
        table[key] = signature.hexdigest()+str((W,H,6,3))+row
        if not src.exists() or previous.get(key)!=table[key]: batch.append(row)
    if batch:
        shots = OUT/'update.txt'
        shots.write_text(''.join(batch))
        sp.run(['work/render','work/world.bin',str(W),str(H),'6',str(shots),'3',
                os.getenv('FIELD_THREADS','1')],cwd=ROOT,check=True)
        stamp.write_text(json.dumps(table))
    for i,case in enumerate(cases,1):
        with Image.open(OUT/('%02d.ppm'%i)) as im:
            assert im.size == (W,H)
            case['image'] = webp(im,89)
    return cases

def webp(im,quality):
    buf=io.BytesIO()
    im.save(buf,'WEBP',quality=quality,method=5)
    return 'data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode('ascii')

def maps(cases):
    lines = (WORK/'plans/sections.txt').read_text().splitlines()
    keys = {row['map'] for row in cases}
    result = {}
    for line in lines:
        name, *v = line.split()
        if name not in keys: continue
        w,h,left,top,density,_ = map(float,v)
        with Image.open(WORK/('plans/'+name+'.webp')) as im:
            assert im.size == (w//2,h//2)
            im.thumbnail((976,884),Image.Resampling.LANCZOS)
            result[name] = dict(src=webp(im,91),origin=[left,top],span=[w/density,h/density])
    x0,y0,x1,y1 = json.loads((WORK/'guide.json').read_text())['bounds']
    with Image.open(WORK/'pack/guide.webp') as im:
        sx = im.width/(x1-x0)
        sy = im.height/(y1-y0)
        l,t,r,b = map(round,((-560-x0)*sx,(y1+94)*sy,(-245-x0)*sx,(y1+287)*sy))
        result['west'] = dict(src=webp(im.crop((l,t,r,b)),93),origin=[x0+l/sx,y1-t/sy],
                              span=[(r-l)/sx,(b-t)/sy])
    assert set(result)==keys
    for item in cases:
        m=result[item['map']]
        for i in range(2):
            frac=(-1)**i*(item['eye'][i]-m['origin'][i])/m['span'][i]
            assert .015 < frac < .985, (item['name'],frac)
    return result

def build():
    shots=photos()
    payload=dict(cases=shots,maps=maps(shots),hfov=HFOV)
    doc=(SOURCE/'field.html').read_text()
    for token,rc in [('/*STYLE*/','field.css'),('/*CODE*/','field.js')]:
        assert doc.count(token)==1
        doc=doc.replace(token,(SOURCE/rc).read_text())
    data=json.dumps(payload,separators=(',',':'),ensure_ascii=False).replace('</','<\\/')
    assert doc.count('/*DATA*/')==1
    dest=ROOT/'previews/实景补拍手册.html'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(doc.replace('/*DATA*/',data))
    print('Guide',len(shots),'cameras',len(payload['maps']),'maps',dest.stat().st_size,'bytes')

if __name__ == '__main__': build()
