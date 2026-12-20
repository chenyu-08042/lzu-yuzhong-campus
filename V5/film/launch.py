"""Publish a self-contained release index for either folder depth in a V5 collection.

Use only model artwork. The matching shots are from observations.py. No external URLs,
tracking, API requests or libraries are used when visitors open the offline index.
"""
from pathlib import Path
from PIL import Image
import io,base64,sys,json
from observations import ROOT,WORK,records
import walk_views
SOURCE=ROOT/'gallery'
POSTERS=['04-中轴鸟瞰-'+s for s in '春夏秋冬']
COVERS=['01-东门广场-夏','10-天山堂台阶-夏','03-安亭大道-秋','07-坚守·奋斗-春','16-闻欣堂两侧-秋','20-南区拱廊-夏']
def pack(im,width,quality=85):
    im.thumbnail((width,width),Image.Resampling.LANCZOS)
    buf=io.BytesIO()
    im.convert('RGB').save(buf,format='WEBP',quality=quality,method=4)
    return 'data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode('ascii')
def inline(v):
    return json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def publish(draft=False):
    folder=WORK/'draft' if draft else ROOT/'previews/4K'
    raw=(SOURCE/'home.html').read_text(encoding='utf8')
    title=(ROOT/'web/cinema/title.svg').read_text(encoding='utf8')
    arrow='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 19 19 5M5 5h14v14"/></svg>'
    doc=raw.replace('<!--TITLE-->',title).replace('<!--ARROW-->',arrow)
    assert doc.count('<!--BASE-->')==1 and doc.count(arrow)==6
    doc=doc.replace('/*STYLES*/',(SOURCE/'match.css').read_text()).replace('/*VIEWS*/',(SOURCE/'match.js').read_text())
    for ix,k in enumerate(POSTERS+COVERS):
        with Image.open(folder/(k+'.jpg')) as im:
            assert im.size==((864,486) if draft else (3840,2160))
            uri=pack(im,2048 if ix<4 else 848,88 if ix<4 else 84)
        assert doc.count('<!--ART'+str(ix)+'-->')==1
        doc=doc.replace('<!--ART'+str(ix)+'-->',uri)
    guide=json.loads((WORK/'guide.json').read_text())
    left,bottom,right,top=guide['bounds']
    shots=[]
    for i,obs in enumerate(walk_views.records(),walk_views.FIRST):
        take=obs['take']
        path=WORK/'walk-views'/'proof'/(take+'.webp')
        with Image.open(path) as im:assert im.size==(1152,864)
        image='data:image/webp;base64,'+base64.b64encode(path.read_bytes()).decode('ascii')
        shots.append(dict(id=take,slot=i,place=obs['name'],note=obs['note'],
            bearing=round(obs['bearing'],1),down=round(obs['down'],1),lens=round(obs['fov'],1),
            xyz=[round(v,1) for v in obs['p']],src=image))
    # Video slots 56–80 remain stable across tour, Blender and GLB.
    for i,obs in enumerate(records(),56):
        take=obs['take']
        with Image.open(WORK/'reference'/(take+'.jpg')) as im:
            assert im.size==(1280,720)
            image=pack(im,1072,87)
        x,y,z=obs['p']
        shots.append(dict(id=take,slot=i,place=obs['name'],sec=obs['seconds'],bearing=round(obs['bearing'],1),
                          down=round(obs['down'],1),lens=round(obs['fov'],1),
                          xyz=[round(v,1) for v in [x,y,z]],src=image))
    assert len(shots)==len({v['slot'] for v in shots})==57
    with Image.open(WORK/'pack/guide.webp') as im:
        # Tight map of the built campus, keeping all cameras inside the frame.
        bounds=[-612,-620,1082,310]
        a,b,c,d=bounds
        assert all(a<r['xyz'][0]<c and b<r['xyz'][1]<d for r in shots)
        sx=im.width/(right-left);sy=im.height/(top-bottom)
        m=im.crop(((a-left)*sx,(top-d)*sy,(c-left)*sx,(top-b)*sy))
        doc=doc.replace('<!--MAP-->',pack(m,1300,91))
    doc=doc.replace('/*CAMERAS*/',inline(shots)).replace('/*BOUNDS*/',inline(bounds))
    name='打开校园.html'
    paths=[(WORK/'launcher-draft'/name,'<base href="V5/">')] if draft else [
        (ROOT/name,''),(WORK/name,'<base href="V5/">')]
    for path,prefix in paths:
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(doc.replace('<!--BASE-->',prefix),encoding='utf8')
        print(path,len(shots),'model views',round(path.stat().st_size/2**20,2),'MiB')
if __name__=='__main__':publish('draft' in sys.argv)
