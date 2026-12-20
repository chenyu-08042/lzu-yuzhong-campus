"""Generate the single-file 3D catalogue. All embedded GLBs are copies of the independently usable components."""
from pathlib import Path
from frames import details
import sys,base64,json,gzip,hashlib,csv,re,struct,html
SRC=Path(__file__).resolve().parent
ROOT=SRC.parents[1]
COMP=ROOT/'work/components'
OUT=ROOT/'work/inspect'
# Camera azimuth measured clockwise from the south side, then elevation in degrees.
PRESETS={1:(105,17),2:(109,14),3:(113,24),4:(111,21),5:(24,22),6:(51,19),7:(32,27),8:(155,18),10:(68,25),
         14:(-53,24),15:(-73,25),16:(122,26),19:(-17,26),20:(38,23),21:(152,23),
         22:(-20,22),23:(20,26),24:(58,18),25:(58,18),26:(58,18),
         28:(140,26),29:(72,38),30:(-28,57),31:(64,49),32:(29,33),33:(127,32),34:(-21,31),35:(112,29),
         36:(157,41),37:(103,31),38:(92,17),39:(6,65),40:(110,30),41:(15,53),42:(30,55),43:(22,50),44:(72,41),
         45:(35,29),46:(16,21),47:(117,45),48:(71,39),49:(103,29),50:(52,16),51:(125,49),52:(34,34),53:(103,22)}
SEASONS='夏秋冬春'
def sheet(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def js(data):return json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def tidy(name):
    name=re.sub(r'^[0-9]+[a-z]? · ','',name)
    if name.startswith('群雕人物'):return name.split(' / ')[0]
    return re.sub(' / [a-zA-Z].*$','',name).replace(' / ',' · ')
def bundle(draft=False):
    OUT.mkdir(exist_ok=True,parents=True)
    cache=OUT/'gz';cache.mkdir(exist_ok=True)
    docs={int(r['编号']):r for r in sheet(ROOT/'data/场景部件.csv')}
    species=sheet(ROOT/'data/植物名录.csv')
    packs=[];flora=[];payload=[];base=[]
    for row in species:
        flora.append(dict(name=row['中文名'],note=row['冬季和季相'],count=int(row['模型实例数']),
                     swatch=[row[s+'色基准'] for s in SEASONS],types=[[],[],[],[]]))
    sp={a['name']:a for a in flora}
    def take(f):
        b=f.read_bytes();doc=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
        sha=hashlib.sha256(b).hexdigest()
        g=cache/(sha+'.gz')
        if not g.exists():g.write_bytes(gzip.compress(b,compresslevel=7,mtime=0))
        z=g.read_bytes()
        assert hashlib.sha256(gzip.decompress(z)).hexdigest()==sha
        idx=len(packs)
        payload.append('<script id="file-%d" type="application/octet-stream">%s</script>'%
                       (idx,base64.b64encode(z).decode('ascii')))
        packs.append({'name':f.name,'length':len(b),'hash':sha})
        return idx,doc
    for r in sheet(COMP/'组件装配表.csv'):
        num=int(r['序号'])
        if draft and num not in [1,2,3,4,5,6,8,14,25,38,40]:continue
        filename=r['文件']
        key,doc=take(COMP/filename)
        pieces=[]
        for i,n in enumerate(doc['nodes']):
            if 'mesh' not in n:continue
            ident=n['extras']['component'];d=docs[ident]
            pieces.append({'idx':i,'name':tidy(n['name']),'id':ident,'basis':d['依据'],
                           'ref':d['来源编号'],'note':d['说明']})
        base.append({'id':num,'name':filename.removesuffix('.glb').split(' · ',1)[1],
               'key':key,'angle':PRESETS.get(num,(29,24)),'parts':pieces,
               'lenses':details(num,COMP/filename,doc)})
    nurseries=[]
    for k,season in enumerate(SEASONS):
        key,doc=take(COMP/('植物样本 · '+season+'.glb'))
        nurseries.append(key)
        for i,n in enumerate(doc['nodes']):
            if 'mesh' not in n:continue
            x=n['extras']
            prim=doc['meshes'][n['mesh']]['primitives']
            sizes=n.get('scale',[1.,1.,1.])
            attrs=[doc['accessors'][pr['attributes']['POSITION']] for pr in prim]
            lo=[round(min(a['min'][j] for a in attrs)*sizes[j],6) for j in range(3)]
            hi=[round(max(a['max'][j] for a in attrs)*sizes[j],6) for j in range(3)]
            sp[x['species']]['types'][k].append({'idx':i,'proto':x['prototype'],'lo':lo,'hi':hi})
    counts=[sum(len(t['parts']) for t in base),sum(len(t) for f in flora for t in f['types'])]
    if not draft:assert counts==[len(docs),len(sheet(COMP/'植物样本表.csv'))] and len(packs)==len(base)+len(SEASONS)
    db={'flora':flora,'base':base,'nurseries':nurseries,'packs':packs,'counts':counts}
    icons=(SRC.parent/'icons.svg').read_text()
    code='\n'.join((SRC/(name+'.js')).read_text() for name in ['geometry','lighting','pick','studio','catalog'])
    assert '</script>' not in code
    page=(SRC/'index.html').read_text().replace('<!--ICONS-->',icons)
    page=re.sub(r'\{\{([a-z]+)\}\}',r'<svg class="ico" aria-hidden="true"><use href="#i-\1"/></svg>',page)
    page=page.replace('<!--CREDITS-->',html.escape((ROOT/'CREDITS.txt').read_text()))
    page=page.replace('/*STYLE*/',(SRC/'style.css').read_text()).replace('/*TABLE*/',js(db))
    page=page.replace('/*CODE*/',code).replace('<!--FILES-->','\n'.join(payload))
    out=OUT/'draft.html' if draft else ROOT/'模型图鉴.html'
    tmp=out.with_suffix('.html.building')
    tmp.write_text(page,encoding='utf-8')
    tmp.replace(out)
    print(out.name,len(base),'landmarks +',len(flora),'plants /',counts,'%.2f MiB'%(out.stat().st_size/2**20))
if __name__=='__main__':bundle('draft' in sys.argv)
