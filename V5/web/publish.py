"""Build a completely local HTML file, or a small static shell with separate binary resources."""
from pathlib import Path
import base64,html,io,json,sys,re,os
SRC=Path(__file__).resolve().parent
ROOT=SRC.parent;WORK=ROOT/'work'
credit=(ROOT.parent/'Yuzhong-Campus-3D'/'model'/'CREDITS.txt').read_text(encoding='utf8')
LIST=['loader','shaders','engine','software','movement','itinerary','ambient','cartography','overlay','input','reference','app']
def js(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def encode(data):return base64.b64encode(data).decode('ascii')
def limited(path,limit,quality=84):
    from PIL import Image
    img=Image.open(path).convert('RGB')
    img.thumbnail(limit,Image.Resampling.LANCZOS)
    buf=io.BytesIO();img.save(buf,'WEBP',quality=quality,method=5)
    return 'data:image/webp;base64,'+encode(buf.getvalue())
def compress(pages=True):
    import numpy as np
    guide=json.loads((WORK/'guide.json').read_text())
    import subprocess
    guide['itineraries']=json.loads(subprocess.check_output(['node','web/itineraries.cjs'],cwd=ROOT))
    for i,s in enumerate(guide['places']):
        s['image']=limited(WORK/'places'/('p%02d.ppm'%i),(227,128))
    # Regenerate the street cards from the user's edited model. The portable
    # developer utility round-trips them in GUIDE without needing a renderer.
    sys.path.insert(0,str(ROOT/'film'))
    from walk_views import records, FIRST
    guide['views']=[]
    for camera,s in enumerate(records(),FIRST):
        take=s['take']
        guide['views'].append(dict(name=s['name'],alias=f"雪后{take[-2:]} 走访 实拍 冬 {take} {camera} "+s['note'],
            fly=False,pose=s['p'],target=s['target'],p=s['p'][:2],fov=s['fov'],roll=0,
            phase=s['phase'],take=take,slot=camera,note=s['note'],field=True,
            image=limited(WORK/'walk-views'/(take+'.ppm'),(196,147))))
    cover=WORK/'still'/'52.ppm'
    if not cover.exists():cover=WORK/'places/p00.ppm'
    # The same exported artwork is used for the loading page across native render builds.
    plate=SRC/'cover.webp'
    if plate.exists() and not os.getenv('RENDER_COVER'):
        sky='data:image/webp;base64,'+encode(plate.read_bytes())
    else:sky=limited(cover,(1010,570),81)
    track=np.load(WORK/'flight.npy')
    f=dict(hz=20,duration=round(len(track)/60,7),poses=track[::3].astype('f8').round(4).tolist())
    buffers={name:(WORK/('' if name=='fast.wasm' else 'pack')/name).read_bytes() for name in RESOURCES}
    if pages:
        standalone=ROOT/'榆中漫游.html'
        raw=render(guide,f,{k:encode(v) for k,v in buffers.items()},sky)
        standalone.write_bytes(raw.encode('utf8'))
        print(standalone,'%.2f MiB'%(standalone.stat().st_size/2**20))
    if len(sys.argv)>1:
        dest=Path(sys.argv[1])
        assert dest.name=='dist'
        write_static(dest,render(guide,f,{},sky),buffers)


RESOURCES=('campus.pack','grove.pack','leaves.pack','walk.pack','horizon.jpg','guide.webp','fast.wasm')


def render(guide,f,inline,sky=None):
    """Compose the same page for a clean Git checkout and a native model build."""
    sys.path.insert(0,str(ROOT/'film'))
    from observations import records
    thumbs=json.loads((SRC/'view_cards.json').read_text(encoding='ascii'))
    extras=[]
    # DCC IDs 56–80 are stable. New walking stops never shift these slots.
    for camera,s in enumerate(records(),56):
        take=s['take']
        note='按实景拟合的模型机位 · '+take+' · %.3f 秒'%s['seconds']
        extras.append(dict(name=s['name'],alias=take+' '+str(camera)+' '+note,fly=True,
                     pose=s['p'],target=s['target'],p=s['p'][:2],fov=s['fov'],roll=s['roll'],
                     phase=s['phase'],take=take,slot=camera,note=note,
                     image='data:image/webp;base64,'+thumbs[take]))
    street=[r for r in guide.get('views',()) if r.get('field')]
    assert len(street)==32 and len(extras)==25
    guide=dict(guide,views=extras+street)
    story=json.loads((ROOT/'film/story.json').read_text(encoding='utf8'))
    assert len(story['labels'])==len(story['captions'])
    assert abs(f['duration']-story['frames']/story['fps'])<.001
    f=dict(f,stops=[[round(max(0,t-.55),3),n] for (t,_,_),n in zip(story['captions'],story['labels'])])
    if sky is None:
        sky='data:image/webp;base64,'+encode((SRC/'cover.webp').read_bytes())
    doc=(SRC/'index.html').read_text(encoding='utf8')
    doc=re.sub(r'\{\{([a-z]+)\}\}',r'<svg class="ico" aria-hidden="true"><use href="#i-\1"/></svg>',doc)
    doc=doc.replace('<!--@ICONS@-->',(SRC/'icons.svg').read_text(encoding='utf8'))
    text=credit[credit.index('建筑与道路底图'):].strip()
    text=re.sub(r'https://[^\s]+',lambda m:'<a rel="noopener noreferrer" target="_blank" href="'+m[0]+'">'+m[0]+'</a>',html.escape(text))
    doc=doc.replace('<!--@CREDIT@-->',text)
    css=(SRC/'style.css').read_text(encoding='utf8').replace('/*@COVER@*/',sky)
    doc=doc.replace('/*@STYLE@*/',css)
    code='\n'.join((SRC/(s+'.js')).read_text(encoding='utf8') for s in LIST)
    doc=doc.replace('/*@SCRIPT@*/',code)
    data='const GUIDE='+js(guide)+',FLIGHT='+js(f)+',INLINE='
    raw=doc.replace('/*@DATA@*/',data+js(inline)+';')
    if '/*@' in raw or '<!--@' in raw:
        raise ValueError('Unfilled template marker in web/index.html')
    return raw


def write_static(dest,hosted,buffers):
    dest.mkdir(exist_ok=True,parents=True)
    for filename in RESOURCES:
        (dest/filename).write_bytes(buffers[filename])
    (dest/'index.html').write_bytes(hosted.encode('utf8'))
    print('Site shell %.1f KiB, resources %.2f MiB'%(len(hosted.encode())/1024,sum(map(len,buffers.values()))/2**20))


if __name__=='__main__':compress()
